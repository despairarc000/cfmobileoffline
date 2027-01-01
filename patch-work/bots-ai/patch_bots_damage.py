#!/usr/bin/env python3
"""Guarded, fail-closed ARM32 patcher for Bug 1: "bots cant damage each other".

Reads guarded patch specifications from patch-work/bots-ai/patches/bug1_bots_damage.json
(and optionally patches/side_branch_ports.json), checks full-binary SHA-256 and per-site
original bytes, verifies RX PT_LOAD[1] segment residency, and either reports dry-run checks
or writes a patched copy to an explicit output file/directory. Never modifies originals.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import struct
import sys
from pathlib import Path
from typing import Any

PINNED_LIB_SHA256 = "ED5B510562D576B4607790A5D8741920C3C08A256EFB223D95AC045C3455408E"
SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent.parent
DEFAULT_LIB = REPO_ROOT / "lib" / "armeabi-v7a" / "libil2cpp.so"
DEFAULT_SPEC = SCRIPT_DIR / "patches" / "bug1_bots_damage.json"
SIDE_PORTS_SPEC = SCRIPT_DIR / "patches" / "side_branch_ports.json"

FORBIDDEN_TARGETS = {
    (REPO_ROOT / "lib" / "armeabi-v7a" / "libil2cpp.so").resolve(),
    (REPO_ROOT / "assets" / "bin" / "Data" / "Managed" / "Metadata" / "global-metadata.dat").resolve(),
    (REPO_ROOT / "assets" / "bin" / "Data" / "data.unity3d").resolve(),
    (REPO_ROOT.parent / "cf.apk").resolve(),
    (REPO_ROOT.parent / "Original.xapk").resolve(),
}


def parse_int(val: Any) -> int:
    if isinstance(val, int):
        return val
    if isinstance(val, str):
        return int(val, 16) if val.lower().startswith("0x") else int(val, 10)
    raise ValueError(f"Expected int or hex string, got {val!r}")


def parse_exec_segments(data: bytes) -> list[tuple[int, int, int, int]]:
    """Return list of (offset, vaddr, filesz, flags) for PT_LOAD executable segments."""
    if data[:4] != b"\x7fELF" or data[4] != 1 or data[5] != 1:
        raise ValueError("Input is not ELF32 little-endian")
    e_phoff = struct.unpack_from("<I", data, 28)[0]
    e_phentsize, e_phnum = struct.unpack_from("<HH", data, 42)
    segs: list[tuple[int, int, int, int]] = []
    for i in range(e_phnum):
        p_type, p_off, p_va, _p_pa, p_fsz, _p_msz, p_flg, _p_aln = struct.unpack_from(
            "<8I", data, e_phoff + i * e_phentsize
        )
        if p_type == 1 and (p_flg & 0x1):  # PT_LOAD + PF_X
            segs.append((p_off, p_va, p_fsz, p_flg))
    return segs


def in_exec_segment(segs: list[tuple[int, int, int, int]], off: int, rva: int | None, length: int) -> bool:
    for p_off, p_va, p_fsz, _ in segs:
        if p_off <= off and off + length <= p_off + p_fsz:
            if rva is not None and rva != p_va + (off - p_off):
                return False
            return True
    return False


def load_entries(spec_paths: list[Path], mode_filter: str) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    for sp in spec_paths:
        raw = json.loads(sp.read_text(encoding="utf-8"))
        manifest_sha = raw.get("expected_sha256") or raw.get("lib_sha256")
        if manifest_sha and manifest_sha.upper() != PINNED_LIB_SHA256:
            raise ValueError(f"{sp}: expected_sha256 mismatch: {manifest_sha}")
        for p in raw.get("patches", []):
            if not p.get("enabled", True):
                continue
            bug_tag = str(p.get("bug", "")).lower()
            if mode_filter != "all":
                # Keep only entries matching requested bug/mode prefix
                pid = p["id"].lower()
                if not (pid.startswith(mode_filter + "_") or mode_filter in bug_tag):
                    continue
            entries.append(p)
    return entries


def apply_and_verify(
    input_path: Path,
    spec_paths: list[Path],
    mode_filter: str,
    dry_run: bool,
    out_path: Path | None,
) -> int:
    data = bytearray(input_path.read_bytes())
    actual_sha = hashlib.sha256(data).hexdigest().upper()
    if actual_sha != PINNED_LIB_SHA256:
        print(
            f"[FAIL-CLOSED] Input SHA-256 mismatch:\n"
            f"  actual:   {actual_sha}\n  expected: {PINNED_LIB_SHA256}",
            file=sys.stderr,
        )
        return 2

    exec_segs = parse_exec_segments(data)
    entries = load_entries(spec_paths, mode_filter)
    if not entries:
        print(f"[FAIL-CLOSED] No enabled patch entries matched mode={mode_filter!r}", file=sys.stderr)
        return 2

    seen_ranges: list[tuple[int, int, str]] = []
    for p in entries:
        pid = p["id"]
        off = parse_int(p["file_offset"])
        rva = parse_int(p["rva"]) if "rva" in p else None
        orig = bytes.fromhex("".join(p["orig_hex"].split()))
        patch = bytes.fromhex("".join(p["patch_hex"].split()))
        if len(orig) != len(patch):
            raise ValueError(f"{pid}: orig/patch length mismatch ({len(orig)} vs {len(patch)})")
        if p.get("expected_sha256") and p["expected_sha256"].upper() != PINNED_LIB_SHA256:
            raise ValueError(f"{pid}: entry expected_sha256 mismatch")
        if p.get("require_exec_segment", False) and not in_exec_segment(exec_segs, off, rva, len(orig)):
            raise ValueError(f"{pid}: range 0x{off:08x}+{len(orig)} not in RX PT_LOAD or RVA mismatch")
        end = off + len(orig)
        for s_off, s_end, s_id in seen_ranges:
            if not (end <= s_off or off >= s_end):
                raise ValueError(f"{pid} (0x{off:x}..0x{end:x}) overlaps {s_id} (0x{s_off:x}..0x{s_end:x})")
        seen_ranges.append((off, end, pid))

        actual_slice = bytes(data[off:end])
        if actual_slice != orig:
            print(
                f"[FAIL-CLOSED] {pid} original bytes mismatch at 0x{off:08x}:\n"
                f"  actual:   {actual_slice.hex()}\n  expected: {orig.hex()}",
                file=sys.stderr,
            )
            return 3

    for p in entries:
        off = parse_int(p["file_offset"])
        patch = bytes.fromhex("".join(p["patch_hex"].split()))
        data[off : off + len(patch)] = patch
        print(f"[OK] {p['id']:38s} off=0x{off:08x} len={len(patch):4d}B cave={str(bool(p.get('is_code_cave', False))):5s}")

    patched_sha = hashlib.sha256(data).hexdigest().upper()
    print(f"Summary: {len(entries)} patches verified | mode={mode_filter} | dry_run={dry_run}")
    print(f"Input  SHA-256: {actual_sha}")
    print(f"Output SHA-256: {patched_sha}")

    if dry_run:
        return 0

    if out_path is None:
        print("[FAIL-CLOSED] --apply requires --out <path> or --out-dir <dir>", file=sys.stderr)
        return 2
    resolved_out = out_path.resolve()
    if resolved_out in FORBIDDEN_TARGETS or resolved_out == input_path.resolve():
        print(f"[FAIL-CLOSED] Refusing to overwrite protected/input target: {resolved_out}", file=sys.stderr)
        return 2
    resolved_out.parent.mkdir(parents=True, exist_ok=True)
    resolved_out.write_bytes(data)
    print(f"Wrote patched binary: {resolved_out}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Guarded patcher for CF Mobile Bug 1 (bot-vs-bot damage).")
    ap.add_argument("--input", type=Path, default=DEFAULT_LIB, help="Input libil2cpp.so (read-only)")
    ap.add_argument("--spec", type=Path, default=DEFAULT_SPEC, help="Primary JSON patch manifest")
    ap.add_argument("--include-side-ports", action="store_true", help="Also include side_branch_ports.json")
    ap.add_argument("--mode", choices=["all", "tdm", "ffa", "melee"], default="all", help="Filter mode patches")
    ap.add_argument("--dry-run", action="store_true", help="Validate only; write no files")
    ap.add_argument("--apply", action="store_true", help="Write patched binary to --out / --out-dir")
    ap.add_argument("--out", type=Path, default=None, help="Output file path")
    ap.add_argument("--out-dir", type=Path, default=None, help="Output directory (writes libil2cpp.so inside)")
    args = ap.parse_args()

    if not args.dry_run and not args.apply:
        ap.error("Specify --dry-run or --apply")
    if args.dry_run and args.apply:
        ap.error("Choose --dry-run OR --apply, not both")

    out_path = args.out
    if out_path is None and args.out_dir is not None:
        out_path = args.out_dir / "libil2cpp.so"

    specs = [args.spec]
    if args.include_side_ports:
        specs.append(SIDE_PORTS_SPEC)

    return apply_and_verify(args.input, specs, args.mode, args.dry_run, out_path)


if __name__ == "__main__":
    raise SystemExit(main())
