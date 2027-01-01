#!/usr/bin/env python3
"""Standalone guarded ARM32 patcher for Bug 1 (multi-touch) and Bug 2 (look jump).

Reads isolated JSON patch specs (`patch_bug1_multitouch.json`,
`patch_bug2_look_jump.json`) and performs fail-closed validation against the
pinned `libil2cpp.so` SHA-256, ELF32 executable PT_LOAD (PF_X) segments, exact
`orig_hex` bytes, and non-overlapping byte ranges.

Safety guarantee: never modifies immutable original game files in place.
Applying or rolling back writes to an explicit `--output` file or `--out-dir`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import struct
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent.parent
DEFAULT_ORIG_LIB = REPO_ROOT / "lib" / "armeabi-v7a" / "libil2cpp.so"
DEFAULT_OUT_DIR = SCRIPT_DIR / "out"

EXPECTED_LIB_SHA256 = "ED5B510562D576B4607790A5D8741920C3C08A256EFB223D95AC045C3455408E"

BUG_SPECS = {
    "bug1": SCRIPT_DIR / "patch_bug1_multitouch.json",
    "bug2": SCRIPT_DIR / "patch_bug2_look_jump.json",
}

FORBIDDEN_WRITE_PATHS = {
    os.path.normcase(os.path.abspath(str(REPO_ROOT / "lib" / "armeabi-v7a" / "libil2cpp.so"))),
    os.path.normcase(os.path.abspath(str(REPO_ROOT / "assets" / "bin" / "Data" / "Managed" / "Metadata" / "global-metadata.dat"))),
    os.path.normcase(os.path.abspath(str(REPO_ROOT / "assets" / "bin" / "Data" / "data.unity3d"))),
    os.path.normcase(os.path.abspath(str(REPO_ROOT.parent / "cf.apk"))),
    os.path.normcase(os.path.abspath(str(REPO_ROOT.parent / "Original.xapk"))),
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def assert_safe_output_path(path: Path) -> None:
    norm = os.path.normcase(os.path.abspath(str(path)))
    if norm in FORBIDDEN_WRITE_PATHS:
        raise PermissionError(f"Refusing to overwrite immutable original file: {path}")
    cf_main = os.path.normcase(os.path.abspath(str(REPO_ROOT / "cfmobileoffline" / "main")))
    if norm == cf_main or norm.startswith(cf_main + os.sep):
        raise PermissionError(f"Refusing to write inside cfmobileoffline/main: {path}")


def parse_int(val: object) -> int:
    if isinstance(val, int):
        return val
    if isinstance(val, str):
        return int(val, 0)
    raise ValueError(f"Expected int or hex string, got {val!r}")


def parse_elf32_pt_load(data: bytes) -> List[Tuple[int, int, int, int]]:
    """Return list of (p_offset, p_vaddr, p_filesz, p_flags) for PT_LOAD segments."""
    if len(data) < 52 or data[:4] != b"\x7fELF":
        raise ValueError("Target binary is not a valid ELF file")
    ei_class = data[4]
    ei_data = data[5]
    e_machine = struct.unpack_from("<H", data, 18)[0]
    if ei_class != 1 or ei_data != 1 or e_machine != 40:
        raise ValueError(f"Expected ELF32 little-endian ARM (EM_ARM=40), got class={ei_class} data={ei_data} machine={e_machine}")
    e_phoff, = struct.unpack_from("<I", data, 28)
    e_phentsize, e_phnum = struct.unpack_from("<HH", data, 42)
    segments: List[Tuple[int, int, int, int]] = []
    for i in range(e_phnum):
        off = e_phoff + i * e_phentsize
        p_type, p_offset, p_vaddr, _p_paddr, p_filesz, _p_memsz, p_flags, _p_align = struct.unpack_from("<8I", data, off)
        if p_type == 1:  # PT_LOAD
            segments.append((p_offset, p_vaddr, p_filesz, p_flags))
    return segments


def find_segment(segments: List[Tuple[int, int, int, int]], file_offset: int, length: int) -> Optional[Tuple[int, int, int, int]]:
    for p_offset, p_vaddr, p_filesz, p_flags in segments:
        if p_offset <= file_offset and file_offset + length <= p_offset + p_filesz:
            return (p_offset, p_vaddr, p_filesz, p_flags)
    return None


def load_specs(bug_sel: str) -> List[Dict[str, object]]:
    keys = ["bug1", "bug2"] if bug_sel == "all" else [bug_sel]
    entries: List[Dict[str, object]] = []
    seen_ids = set()
    for key in keys:
        spec_path = BUG_SPECS[key]
        if not spec_path.is_file():
            raise FileNotFoundError(f"Missing patch spec file: {spec_path}")
        manifest = json.loads(spec_path.read_text(encoding="utf-8"))
        manifest_sha = str(manifest.get("expected_sha256", EXPECTED_LIB_SHA256)).upper()
        if manifest_sha != EXPECTED_LIB_SHA256:
            raise ValueError(f"{spec_path.name}: unexpected manifest SHA-256 {manifest_sha}")
        for entry in manifest["patches"]:
            if not entry.get("enabled", True):
                continue
            pid = entry["id"]
            if pid in seen_ids:
                raise ValueError(f"Duplicate patch id across manifests: {pid}")
            seen_ids.add(pid)
            entries.append(entry)
    return entries


def validate_entries(data: bytes, entries: List[Dict[str, object]], mode: str) -> List[Tuple[str, int, bytes, bytes]]:
    actual_sha = sha256_bytes(data)
    if mode in ("dry-run", "apply") and actual_sha != EXPECTED_LIB_SHA256:
        raise ValueError(f"SHA-256 mismatch on input libil2cpp.so: {actual_sha} != {EXPECTED_LIB_SHA256}")

    segments = parse_elf32_pt_load(data)
    plan: List[Tuple[str, int, bytes, bytes]] = []
    ranges: List[Tuple[int, int, str]] = []

    for entry in entries:
        pid = str(entry["id"])
        exp_sha = str(entry.get("expected_sha256", EXPECTED_LIB_SHA256)).upper()
        if exp_sha != EXPECTED_LIB_SHA256:
            raise ValueError(f"{pid}: expected_sha256 {exp_sha} != pinned {EXPECTED_LIB_SHA256}")
        off = parse_int(entry["file_offset"])
        orig_bytes = bytes.fromhex(str(entry["orig_hex"]))
        patch_bytes = bytes.fromhex(str(entry["patch_hex"]))
        if len(orig_bytes) == 0 or len(orig_bytes) != len(patch_bytes):
            raise ValueError(f"{pid}: invalid orig/patch byte length ({len(orig_bytes)} vs {len(patch_bytes)})")
        if off + len(orig_bytes) > len(data):
            raise ValueError(f"{pid}: offset 0x{off:X}+{len(orig_bytes)} exceeds file size {len(data)}")

        seg = find_segment(segments, off, len(orig_bytes))
        if seg is None:
            raise ValueError(f"{pid}: offset 0x{off:X} is not inside any PT_LOAD segment")
        p_offset, p_vaddr, _p_filesz, p_flags = seg
        if entry.get("require_exec_segment", True) and (p_flags & 1) == 0:
            raise ValueError(f"{pid}: segment at 0x{off:X} lacks PF_X (flags=0x{p_flags:X})")
        if "rva" in entry:
            rva = parse_int(entry["rva"])
            expected_rva = off + (p_vaddr - p_offset)
            if rva != expected_rva:
                raise ValueError(f"{pid}: rva 0x{rva:X} != segment VA 0x{expected_rva:X}")

        cur_bytes = data[off : off + len(orig_bytes)]
        if mode in ("dry-run", "apply"):
            if cur_bytes != orig_bytes:
                raise ValueError(
                    f"{pid} @ 0x{off:08X}: orig_hex mismatch (got {cur_bytes[:8].hex().upper()}..., expected {orig_bytes[:8].hex().upper()}...)"
                )
        elif mode == "rollback":
            if cur_bytes != patch_bytes and cur_bytes != orig_bytes:
                raise ValueError(
                    f"{pid} @ 0x{off:08X}: rollback mismatch (bytes match neither patch_hex nor orig_hex)"
                )

        ranges.append((off, off + len(orig_bytes), pid))
        plan.append((pid, off, orig_bytes, patch_bytes))

    ranges.sort()
    for i in range(1, len(ranges)):
        ps, pe, pid_prev = ranges[i - 1]
        cs, _ce, pid_cur = ranges[i]
        if pe > cs:
            raise ValueError(f"Overlapping patch ranges: {pid_prev} [0x{ps:X},0x{pe:X}) and {pid_cur} [0x{cs:X},...)")
    return plan


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Guarded ARM32 patcher for Bug 1 and Bug 2 in libil2cpp.so.")
    mode_grp = ap.add_mutually_exclusive_group()
    mode_grp.add_argument("--dry-run", action="store_true", help="Verify hashes, PF_X segments, and orig_hex without writing (default).")
    mode_grp.add_argument("--apply", action="store_true", help="Write patched libil2cpp.so and receipt to --output or --out-dir.")
    mode_grp.add_argument("--rollback", action="store_true", help="Restore original bytes in an already-patched copy (--output or --out-dir/libil2cpp.so).")
    ap.add_argument("--bug", choices=["bug1", "bug2", "all"], default="all", help="Which bug patch manifest(s) to operate on.")
    ap.add_argument("--target-lib", type=Path, default=DEFAULT_ORIG_LIB, help="Source libil2cpp.so path (read-only for --dry-run/--apply).")
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR, help="Output directory for patched binary and receipts.")
    ap.add_argument("--output", type=Path, default=None, help="Explicit output/rollback binary path.")
    args = ap.parse_args(argv)

    mode = "apply" if args.apply else ("rollback" if args.rollback else "dry-run")
    entries = load_specs(args.bug)

    if mode == "rollback":
        rb_path = args.output if args.output is not None else (args.out_dir / "libil2cpp.so")
        assert_safe_output_path(rb_path)
        if not rb_path.is_file():
            raise FileNotFoundError(f"Rollback target does not exist: {rb_path}")
        buf = bytearray(rb_path.read_bytes())
        plan = validate_entries(bytes(buf), entries, "rollback")
        for _pid, off, orig_bytes, _patch_bytes in plan:
            buf[off : off + len(orig_bytes)] = orig_bytes
        restored_sha = sha256_bytes(bytes(buf))
        if args.bug == "all" and restored_sha != EXPECTED_LIB_SHA256:
            raise ValueError(f"Rollback failed SHA-256 verification: {restored_sha} != {EXPECTED_LIB_SHA256}")
        rb_path.write_bytes(bytes(buf))
        print(f"[rollback] Restored {len(plan)} patches in {rb_path}")
        print(f"[rollback] SHA-256: {restored_sha}")
        return 0

    if not args.target_lib.is_file():
        raise FileNotFoundError(f"Input libil2cpp.so not found: {args.target_lib}")
    src_bytes = args.target_lib.read_bytes()
    plan = validate_entries(src_bytes, entries, mode)

    if mode == "dry-run":
        total_bytes = sum(len(p[3]) for p in plan)
        print(f"[dry-run] PASS ({args.bug}): {len(plan)} patches validated ({total_bytes} bytes total)")
        print(f"[dry-run] Source SHA-256: {sha256_bytes(src_bytes)} (matches pinned)")
        for pid, off, orig_b, patch_b in plan:
            print(f"  - {pid}: offset=0x{off:08X} len={len(patch_b)} orig={orig_b[:4].hex().upper()} -> patch={patch_b[:4].hex().upper()}")
        return 0

    # apply mode
    out_path = args.output if args.output is not None else (args.out_dir / "libil2cpp.so")
    assert_safe_output_path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    buf = bytearray(src_bytes)
    for _pid, off, _orig_bytes, patch_bytes in plan:
        buf[off : off + len(patch_bytes)] = patch_bytes
    patched_sha = sha256_bytes(bytes(buf))
    out_path.write_bytes(bytes(buf))

    receipt = {
        "bug": args.bug,
        "source_lib": str(args.target_lib),
        "source_sha256": EXPECTED_LIB_SHA256,
        "output_lib": str(out_path),
        "output_sha256": patched_sha,
        "patches_applied": [
            {"id": pid, "file_offset": f"0x{off:08X}", "length": len(patch_b)}
            for pid, off, _orig_b, patch_b in plan
        ],
    }
    receipt_path = out_path.with_suffix(".so.receipt.json")
    assert_safe_output_path(receipt_path)
    receipt_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(f"[apply] Wrote patched library ({len(plan)} patches) to {out_path}")
    print(f"[apply] Patched SHA-256: {patched_sha}")
    print(f"[apply] Receipt: {receipt_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
