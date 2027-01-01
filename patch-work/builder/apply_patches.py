#!/usr/bin/env python3
"""
apply_patches.py — Master guarded binary patch runner (stdlib-only Python).

Supports Windows and Termux/Android identically.
- Fails closed on SHA-256 mismatch, spec schema error, RVA/PHDR mismatch,
  expected-original-bytes mismatch, length mismatch, or overlapping byte ranges.
- Never modifies immutable original binaries (always writes copies to --out-dir).
- Supports --dry-run (default), --apply, and --rollback (via rollback manifest
  or by inverting patch specs with byte-exact verification).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from elf_il2cpp_helper import (  # noqa: E402
    Elf32ArmBinary,
    ElfError,
    PINNED_LIB_SHA256,
    PINNED_METADATA_SHA256,
    sha256_file,
)

WORKSPACE_ROOT = SCRIPT_DIR.parent.parent  # .../cfapk
IMMUTABLE_ORIGINALS = [
    WORKSPACE_ROOT / "lib" / "armeabi-v7a" / "libil2cpp.so",
    WORKSPACE_ROOT / "assets" / "bin" / "Data" / "Managed" / "Metadata" / "global-metadata.dat",
    WORKSPACE_ROOT / "assets" / "bin" / "Data" / "data.unity3d",
    WORKSPACE_ROOT.parent / "cf.apk",
    WORKSPACE_ROOT.parent / "Original.xapk",
]

TARGET_ALIASES = {
    "libil2cpp.so": "libil2cpp.so",
    "lib/armeabi-v7a/libil2cpp.so": "libil2cpp.so",
    "lib": "libil2cpp.so",
    "global-metadata.dat": "global-metadata.dat",
    "assets/bin/data/managed/metadata/global-metadata.dat": "global-metadata.dat",
    "metadata": "global-metadata.dat",
}

PINNED_HASHES = {
    "libil2cpp.so": PINNED_LIB_SHA256,
    "global-metadata.dat": PINNED_METADATA_SHA256,
}

HEX_WS_RE = re.compile(r"\s+")
HEX_CLEAN_RE = re.compile(r"^[0-9A-Fa-f]+$")
SHA256_RE = re.compile(r"^[0-9A-Fa-f]{64}$")

IGNORED_JSON_NAMES = {
    "patch_spec_schema.json",
    "rollback_manifest.json",
    "apply_receipt.json",
    "translations_map.json",
}


class PatchGuardError(RuntimeError):
    """Raised on any fail-closed validation or guard violation."""


@dataclass
class PatchEntry:
    patch_id: str
    target: str
    file_offset: int
    orig_bytes: bytes
    patch_bytes: bytes
    source_file: str
    rva: Optional[int] = None
    expected_sha256: Optional[str] = None
    description: str = ""
    bug: str = ""
    symbol: str = ""
    risk: str = ""
    caveats: List[str] = field(default_factory=list)
    enabled: bool = True
    require_exec_segment: bool = False
    is_code_cave: bool = False

    @property
    def end_offset(self) -> int:
        return self.file_offset + len(self.orig_bytes)

    def to_manifest_dict(self) -> Dict[str, Any]:
        d: Dict[str, Any] = {
            "id": self.patch_id,
            "target": self.target,
            "file_offset": f"0x{self.file_offset:X}",
            "orig_hex": self.orig_bytes.hex().upper(),
            "patch_hex": self.patch_bytes.hex().upper(),
            "length": len(self.orig_bytes),
            "source_file": self.source_file,
        }
        if self.rva is not None:
            d["rva"] = f"0x{self.rva:X}"
        if self.description:
            d["description"] = self.description
        if self.bug:
            d["bug"] = self.bug
        if self.symbol:
            d["symbol"] = self.symbol
        if self.risk:
            d["risk"] = self.risk
        if self.caveats:
            d["caveats"] = self.caveats
        return d


def parse_int_or_hex(val: Any, field_name: str, ctx: str) -> int:
    if isinstance(val, bool):
        raise PatchGuardError(f"{ctx}: '{field_name}' must be int or hex string, got bool")
    if isinstance(val, int):
        if val < 0:
            raise PatchGuardError(f"{ctx}: '{field_name}' must be >= 0, got {val}")
        return val
    if isinstance(val, str):
        s = val.strip()
        try:
            n = int(s, 16) if s.lower().startswith("0x") else int(s, 10)
        except ValueError as exc:
            raise PatchGuardError(f"{ctx}: invalid integer/hex '{field_name}'={val!r}") from exc
        if n < 0:
            raise PatchGuardError(f"{ctx}: '{field_name}' must be >= 0, got {n}")
        return n
    raise PatchGuardError(f"{ctx}: '{field_name}' must be int or hex string, got {type(val).__name__}")


def parse_hex_bytes(val: Any, field_name: str, ctx: str) -> bytes:
    if not isinstance(val, str):
        raise PatchGuardError(f"{ctx}: '{field_name}' must be a hex string")
    cleaned = HEX_WS_RE.sub("", val)
    if not cleaned:
        raise PatchGuardError(f"{ctx}: '{field_name}' is empty")
    if len(cleaned) % 2 != 0 or not HEX_CLEAN_RE.match(cleaned):
        raise PatchGuardError(f"{ctx}: '{field_name}' is not valid even-length hex: {val!r}")
    return bytes.fromhex(cleaned)


def normalize_target(raw: Any, ctx: str) -> str:
    if raw is None:
        return "libil2cpp.so"
    if not isinstance(raw, str):
        raise PatchGuardError(f"{ctx}: 'target' must be string, got {type(raw).__name__}")
    key = raw.strip().replace("\\", "/").lower()
    if key not in TARGET_ALIASES:
        raise PatchGuardError(
            f"{ctx}: unsupported target {raw!r}; expected one of {sorted(set(TARGET_ALIASES.keys()))}"
        )
    return TARGET_ALIASES[key]


def normalize_sha256(raw: Any, field_name: str, ctx: str) -> Optional[str]:
    if raw is None:
        return None
    if not isinstance(raw, str) or not SHA256_RE.match(raw.strip()):
        raise PatchGuardError(f"{ctx}: invalid SHA-256 '{field_name}'={raw!r}")
    return raw.strip().upper()


def _parse_entry_obj(
    obj: Dict[str, Any],
    source_file: Path,
    default_target: str,
    default_sha256: Optional[str],
    idx: int,
) -> PatchEntry:
    ctx = f"{source_file.name}[{idx}]"
    if not isinstance(obj, dict):
        raise PatchGuardError(f"{ctx}: patch entry must be a JSON object")
    patch_id = obj.get("id")
    if not isinstance(patch_id, str) or not patch_id.strip():
        raise PatchGuardError(f"{ctx}: missing/empty 'id'")
    patch_id = patch_id.strip()
    ctx = f"{source_file.name}:{patch_id}"

    for req in ("file_offset", "orig_hex", "patch_hex"):
        if req not in obj:
            raise PatchGuardError(f"{ctx}: missing required field '{req}'")

    target = normalize_target(obj.get("target", default_target), ctx)
    file_offset = parse_int_or_hex(obj["file_offset"], "file_offset", ctx)
    rva = parse_int_or_hex(obj["rva"], "rva", ctx) if obj.get("rva") is not None else None
    orig_bytes = parse_hex_bytes(obj["orig_hex"], "orig_hex", ctx)
    patch_bytes = parse_hex_bytes(obj["patch_hex"], "patch_hex", ctx)

    if len(orig_bytes) != len(patch_bytes):
        raise PatchGuardError(
            f"{ctx}: length mismatch (orig_hex={len(orig_bytes)} bytes, patch_hex={len(patch_bytes)} bytes). "
            f"In-place patch runner fails closed on resizing patches."
        )

    expected_sha = normalize_sha256(obj.get("expected_sha256", default_sha256), "expected_sha256", ctx)
    raw_cav = obj.get("caveats")
    if raw_cav is None:
        caveats: List[str] = []
    elif isinstance(raw_cav, str):
        caveats = [raw_cav]
    elif isinstance(raw_cav, list) and all(isinstance(x, str) for x in raw_cav):
        caveats = list(raw_cav)
    else:
        raise PatchGuardError(f"{ctx}: 'caveats' must be a string or list of strings")

    return PatchEntry(
        patch_id=patch_id,
        target=target,
        file_offset=file_offset,
        orig_bytes=orig_bytes,
        patch_bytes=patch_bytes,
        source_file=str(source_file),
        rva=rva,
        expected_sha256=expected_sha,
        description=str(obj.get("description", "")),
        bug=str(obj.get("bug", "")),
        symbol=str(obj.get("symbol") or obj.get("method") or ""),
        risk=str(obj.get("risk", "")),
        caveats=caveats,
        enabled=bool(obj.get("enabled", True)),
        require_exec_segment=bool(obj.get("require_exec_segment", False)),
        is_code_cave=bool(obj.get("is_code_cave", False)),
    )


def load_spec_file(path: Path) -> List[PatchEntry]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise PatchGuardError(f"{path}: invalid JSON: {exc}") from exc

    entries: List[PatchEntry] = []
    if isinstance(data, list):
        for i, item in enumerate(data):
            entries.append(_parse_entry_obj(item, path, "libil2cpp.so", None, i))
    elif isinstance(data, dict) and "patches" in data:
        if not isinstance(data["patches"], list):
            raise PatchGuardError(f"{path}: 'patches' must be a list")
        default_target = normalize_target(data.get("target"), str(path)) if "target" in data else "libil2cpp.so"
        default_sha = normalize_sha256(
            data.get("expected_sha256")
            or (data.get("lib_sha256") if default_target == "libil2cpp.so" else data.get("metadata_sha256")),
            "expected_sha256",
            str(path),
        )
        # Validate top-level explicit hashes even if manifest mixes targets.
        for key, tgt in (("lib_sha256", "libil2cpp.so"), ("metadata_sha256", "global-metadata.dat")):
            val = normalize_sha256(data.get(key), key, str(path))
            if val is not None and val != PINNED_HASHES[tgt]:
                raise PatchGuardError(
                    f"{path}: {key} ({val}) does not match pinned {tgt} SHA-256 ({PINNED_HASHES[tgt]})"
                )
        for i, item in enumerate(data["patches"]):
            entries.append(_parse_entry_obj(item, path, default_target, default_sha, i))
    elif isinstance(data, dict):
        entries.append(_parse_entry_obj(data, path, "libil2cpp.so", None, 0))
    else:
        raise PatchGuardError(f"{path}: top-level JSON must be object or array")
    return entries


def collect_spec_files(inputs: Sequence[Path]) -> List[Path]:
    files: List[Path] = []
    for p in inputs:
        rp = p.resolve()
        if not rp.exists():
            raise PatchGuardError(f"Patch spec path does not exist: {p}")
        if rp.is_file():
            files.append(rp)
        elif rp.is_dir():
            found = sorted(
                f for f in rp.rglob("*.json") if f.is_file() and f.name.lower() not in IGNORED_JSON_NAMES
            )
            files.extend(found)
        else:
            raise PatchGuardError(f"Unsupported patch spec path: {p}")
    return files


def check_not_immutable_path(path: Path, extra_protected: Sequence[Path] = ()) -> None:
    resolved = path.resolve()
    for prot in list(IMMUTABLE_ORIGINALS) + list(extra_protected):
        if prot is None:
            continue
        if resolved == prot.resolve():
            raise PatchGuardError(
                f"REFUSED: output path '{resolved}' resolves to protected/original file '{prot}'."
            )


def check_overlaps(entries: Sequence[PatchEntry]) -> None:
    """Fail closed if any two active entries for the same target overlap byte ranges."""
    by_target: Dict[str, List[PatchEntry]] = {}
    for e in entries:
        by_target.setdefault(e.target, []).append(e)

    for target, group in by_target.items():
        ordered = sorted(group, key=lambda x: (x.file_offset, x.end_offset, x.patch_id))
        for i in range(1, len(ordered)):
            prev = ordered[i - 1]
            cur = ordered[i]
            if cur.file_offset < prev.end_offset:
                raise PatchGuardError(
                    f"OVERLAP detected in {target}: "
                    f"'{prev.patch_id}' [0x{prev.file_offset:X}..0x{prev.end_offset:X}) overlaps "
                    f"'{cur.patch_id}' [0x{cur.file_offset:X}..0x{cur.end_offset:X})"
                )


def validate_entries(
    entries: Sequence[PatchEntry],
    target_paths: Dict[str, Optional[Path]],
    mode: str,
) -> Tuple[Dict[str, bytes], Dict[str, str]]:
    """
    Validate all active entries against target binaries (SHA-256, ELF PHDR RVA,
    bounds, overlaps, expected bytes).
    Returns (loaded_buffers, original_sha256_map).
    """
    seen_ids = set()
    for e in entries:
        if e.patch_id in seen_ids:
            raise PatchGuardError(f"Duplicate patch id: '{e.patch_id}'")
        seen_ids.add(e.patch_id)
        if e.expected_sha256 is not None and e.expected_sha256 != PINNED_HASHES[e.target]:
            raise PatchGuardError(
                f"{e.patch_id}: spec expected_sha256 ({e.expected_sha256}) does not match pinned "
                f"{e.target} hash ({PINNED_HASHES[e.target]})"
            )

    check_overlaps(entries)

    needed_targets = sorted({e.target for e in entries})
    buffers: Dict[str, bytes] = {}
    hashes: Dict[str, str] = {}
    elves: Dict[str, Elf32ArmBinary] = {}

    for tgt in needed_targets:
        tpath = target_paths.get(tgt)
        if tpath is None or not tpath.is_file():
            raise PatchGuardError(f"Target binary for '{tgt}' not found: {tpath}")
        actual_sha = sha256_file(tpath)
        hashes[tgt] = actual_sha
        if mode in ("dry-run", "apply"):
            pinned = PINNED_HASHES[tgt]
            if actual_sha != pinned:
                raise PatchGuardError(
                    f"SHA-256 MISMATCH for {tgt} ({tpath})!\n"
                    f"  pinned: {pinned}\n"
                    f"  actual: {actual_sha}\n"
                    f"Refusing to proceed (fail-closed)."
                )
        buffers[tgt] = tpath.read_bytes()
        if tgt == "libil2cpp.so":
            try:
                elves[tgt] = Elf32ArmBinary.from_bytes(buffers[tgt], path=tpath)
            except ElfError as exc:
                raise PatchGuardError(f"ELF32 parse failed for {tpath}: {exc}") from exc

    # Per-entry checks.
    for e in entries:
        buf = buffers[e.target]
        if e.end_offset > len(buf):
            raise PatchGuardError(
                f"{e.patch_id}: byte range [0x{e.file_offset:X}..0x{e.end_offset:X}) exceeds "
                f"{e.target} size 0x{len(buf):X} ({len(buf)} bytes)"
            )

        if e.target == "libil2cpp.so":
            elf = elves[e.target]
            if e.rva is not None:
                try:
                    mapped_off = elf.vaddr_to_offset(e.rva)
                except ElfError as exc:
                    raise PatchGuardError(f"{e.patch_id}: RVA 0x{e.rva:X} mapping error: {exc}") from exc
                if mapped_off != e.file_offset:
                    raise PatchGuardError(
                        f"{e.patch_id}: RVA/file_offset mismatch! "
                        f"RVA 0x{e.rva:X} maps to file offset 0x{mapped_off:X}, "
                        f"but spec says 0x{e.file_offset:X}"
                    )
                if e.require_exec_segment:
                    if not elf.is_range_executable(e.rva, len(e.orig_bytes)):
                        raise PatchGuardError(
                            f"{e.patch_id}: range RVA [0x{e.rva:X}..0x{e.rva + len(e.orig_bytes):X}) "
                            f"is NOT wholly inside a PF_X PT_LOAD segment"
                        )
            elif e.require_exec_segment:
                try:
                    rva_guess = elf.offset_to_vaddr(e.file_offset)
                except ElfError as exc:
                    raise PatchGuardError(f"{e.patch_id}: require_exec_segment check failed: {exc}") from exc
                if not elf.is_range_executable(rva_guess, len(e.orig_bytes)):
                    raise PatchGuardError(
                        f"{e.patch_id}: file range [0x{e.file_offset:X}..0x{e.end_offset:X}) "
                        f"is NOT wholly inside a PF_X PT_LOAD segment"
                    )

        actual_bytes = buf[e.file_offset : e.end_offset]
        expected_now = e.orig_bytes if mode in ("dry-run", "apply") else e.patch_bytes
        if actual_bytes != expected_now:
            label = "expected original bytes" if mode in ("dry-run", "apply") else "expected patched bytes (for rollback)"
            raise PatchGuardError(
                f"{e.patch_id}: {label} mismatch at {e.target}+0x{e.file_offset:X}!\n"
                f"  expected: {expected_now.hex().upper()}\n"
                f"  actual:   {actual_bytes.hex().upper()}"
            )

    return buffers, hashes


def atomic_write_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=str(path.parent))
    os.close(fd)
    tmp_path = Path(tmp)
    try:
        tmp_path.write_bytes(data)
        os.replace(tmp_path, path)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise


def write_outputs(
    entries: Sequence[PatchEntry],
    buffers: Dict[str, bytes],
    before_hashes: Dict[str, str],
    target_paths: Dict[str, Optional[Path]],
    out_dir: Path,
    mode: str,
) -> Dict[str, Any]:
    out_dir = out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    protected = [p for p in target_paths.values() if p is not None]
    outputs: Dict[str, Dict[str, Any]] = {}

    by_target: Dict[str, List[PatchEntry]] = {}
    for e in entries:
        by_target.setdefault(e.target, []).append(e)

    for tgt, group in sorted(by_target.items()):
        out_name = tgt if mode == "apply" else f"rollback_{tgt}"
        out_path = out_dir / out_name
        check_not_immutable_path(out_path, protected)

        mutable = bytearray(buffers[tgt])
        for e in group:
            repl = e.patch_bytes if mode == "apply" else e.orig_bytes
            mutable[e.file_offset : e.end_offset] = repl
        result_bytes = bytes(mutable)
        after_sha = hashlib.sha256(result_bytes).hexdigest().upper()

        if mode == "rollback" and after_sha != PINNED_HASHES[tgt]:
            raise PatchGuardError(
                f"ROLLBACK INTEGRITY FAILURE for {tgt}: restored SHA-256 ({after_sha}) "
                f"does not match pinned original SHA-256 ({PINNED_HASHES[tgt]}). Refusing to write."
            )

        atomic_write_bytes(out_path, result_bytes)
        outputs[tgt] = {
            "output_path": str(out_path),
            "bytes": len(result_bytes),
            "before_sha256": before_hashes[tgt],
            "after_sha256": after_sha,
            "pinned_original_sha256": PINNED_HASHES[tgt],
            "patch_count": len(group),
            "restored_to_original": after_sha == PINNED_HASHES[tgt],
        }

    manifest = {
        "schema": "cfapk-patch-receipt-v1",
        "mode": mode,
        "outputs": outputs,
        "patches": [e.to_manifest_dict() for e in entries],
    }

    if mode == "apply":
        atomic_write_bytes(out_dir / "apply_receipt.json", json.dumps(manifest, indent=2).encode("utf-8"))
        atomic_write_bytes(out_dir / "rollback_manifest.json", json.dumps(manifest, indent=2).encode("utf-8"))
    else:
        atomic_write_bytes(out_dir / "rollback_receipt.json", json.dumps(manifest, indent=2).encode("utf-8"))

    return manifest


def load_rollback_manifest(manifest_path: Path) -> Tuple[List[PatchEntry], Dict[str, Optional[Path]]]:
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or "patches" not in data:
        raise PatchGuardError(f"Invalid rollback manifest: {manifest_path}")
    entries: List[PatchEntry] = []
    for i, item in enumerate(data["patches"]):
        entries.append(_parse_entry_obj(item, manifest_path, "libil2cpp.so", None, i))
    inferred_targets: Dict[str, Optional[Path]] = {"libil2cpp.so": None, "global-metadata.dat": None}
    outputs = data.get("outputs") or {}
    for tgt, meta in outputs.items():
        if tgt in inferred_targets and isinstance(meta, dict) and meta.get("output_path"):
            inferred_targets[tgt] = Path(meta["output_path"])
    return entries, inferred_targets


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Master guarded patch runner for libil2cpp.so and global-metadata.dat (fail-closed)."
    )
    p.add_argument(
        "--patches",
        nargs="+",
        type=Path,
        default=[],
        help="Patch spec JSON file(s) or directory/directories containing JSON specs.",
    )
    mode_grp = p.add_mutually_exclusive_group()
    mode_grp.add_argument("--dry-run", action="store_true", help="Validate only (default mode).")
    mode_grp.add_argument("--apply", action="store_true", help="Apply validated patches to copies in --out-dir.")
    mode_grp.add_argument("--rollback", action="store_true", help="Revert patched copies back to original bytes in --out-dir.")
    p.add_argument(
        "--rollback-manifest",
        type=Path,
        default=None,
        help="Optional rollback_manifest.json created by --apply (used with --rollback).",
    )
    p.add_argument(
        "--target-lib",
        type=Path,
        default=WORKSPACE_ROOT / "lib" / "armeabi-v7a" / "libil2cpp.so",
        help="Source libil2cpp.so path (never modified).",
    )
    p.add_argument(
        "--target-metadata",
        type=Path,
        default=WORKSPACE_ROOT / "assets" / "bin" / "Data" / "Managed" / "Metadata" / "global-metadata.dat",
        help="Source global-metadata.dat path (never modified).",
    )
    p.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="Output directory for patched/rolled-back copies and receipts (required for --apply / --rollback).",
    )
    p.add_argument(
        "--include-disabled",
        action="store_true",
        help="Include entries with enabled=false.",
    )
    p.add_argument(
        "--allow-empty",
        action="store_true",
        help="Exit 0 even when zero active patches are loaded (useful for smoke tests).",
    )
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    mode = "apply" if args.apply else ("rollback" if args.rollback else "dry-run")

    if mode in ("apply", "rollback") and args.out_dir is None:
        print(f"ERROR: --out-dir is required for --{mode}.", file=sys.stderr)
        return 1

    target_paths: Dict[str, Optional[Path]] = {
        "libil2cpp.so": args.target_lib.resolve() if args.target_lib else None,
        "global-metadata.dat": args.target_metadata.resolve() if args.target_metadata else None,
    }

    try:
        if mode == "rollback" and args.rollback_manifest is not None:
            entries, inferred = load_rollback_manifest(args.rollback_manifest.resolve())
            for tgt, p in inferred.items():
                # Prefer explicit CLI flag only if user changed it from default? If inferred file exists, use it unless missing.
                if p is not None and p.is_file():
                    if (
                        (tgt == "libil2cpp.so" and args.target_lib == WORKSPACE_ROOT / "lib" / "armeabi-v7a" / "libil2cpp.so")
                        or (tgt == "global-metadata.dat" and args.target_metadata == WORKSPACE_ROOT / "assets" / "bin" / "Data" / "Managed" / "Metadata" / "global-metadata.dat")
                    ):
                        target_paths[tgt] = p.resolve()
        else:
            if not args.patches:
                if args.allow_empty:
                    print(f"[{mode.upper()}] 0 patch specs supplied (--allow-empty). Verifying pinned targets...")
                    for tgt, p in target_paths.items():
                        if p and p.is_file():
                            actual = sha256_file(p)
                            ok = actual == PINNED_HASHES[tgt]
                            print(f"  {tgt}: {actual} ({'OK' if ok else 'MISMATCH'})")
                            if not ok:
                                raise PatchGuardError(f"Pinned SHA-256 mismatch for {tgt}")
                    return 0
                raise PatchGuardError("No --patches provided (and no --rollback-manifest).")

            spec_files = collect_spec_files(args.patches)
            if not spec_files:
                if args.allow_empty:
                    print(f"[{mode.upper()}] 0 patch JSON files found (--allow-empty).")
                    return 0
                raise PatchGuardError("No patch JSON files found under --patches.")
            all_entries: List[PatchEntry] = []
            for sf in spec_files:
                all_entries.extend(load_spec_file(sf))
            entries = all_entries if args.include_disabled else [e for e in all_entries if e.enabled]
            disabled_count = len(all_entries) - len(entries)
            if disabled_count:
                print(f"[INFO] Skipped {disabled_count} disabled patch entries (enabled=false).")

        if not entries:
            if args.allow_empty:
                print(f"[{mode.upper()}] 0 active patch entries (--allow-empty).")
                return 0
            raise PatchGuardError("0 active patch entries found.")

        buffers, before_hashes = validate_entries(entries, target_paths, mode)
        print(f"[{mode.upper()}] All {len(entries)} patch entries passed guard checks:")
        for tgt, h in sorted(before_hashes.items()):
            print(f"  target {tgt}: SHA-256={h}")
        for e in entries:
            rva_str = f" (RVA 0x{e.rva:X})" if e.rva is not None else ""
            noop = " [NO-OP]" if e.orig_bytes == e.patch_bytes else ""
            print(
                f"  - {e.patch_id}: {e.target} @ 0x{e.file_offset:X}{rva_str} "
                f"len={len(e.orig_bytes)}{noop}"
            )

        if mode == "dry-run":
            print("[DRY-RUN] Validation PASSED. No files written.")
            return 0

        manifest = write_outputs(entries, buffers, before_hashes, target_paths, args.out_dir, mode)
        for tgt, info in manifest["outputs"].items():
            print(
                f"[{mode.upper()} OK] {tgt} -> {info['output_path']}\n"
                f"    before: {info['before_sha256']}\n"
                f"    after:  {info['after_sha256']}\n"
                f"    patches: {info['patch_count']} | restored_to_original: {info['restored_to_original']}"
            )
        return 0

    except PatchGuardError as exc:
        print(f"[GUARD FAILED] {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
