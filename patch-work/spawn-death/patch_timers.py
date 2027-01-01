#!/usr/bin/env python3
"""Guarded binary patcher for Bug 3 (tztims.Update deltaTime timer fix)."""
import argparse
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DEFAULT_TARGET = ROOT / "lib" / "armeabi-v7a" / "libil2cpp.so"
SPEC_PATH = pathlib.Path(__file__).resolve().parent / "patches" / "bug3_timer_fixes.json"


def verify_and_apply(data: bytearray, spec: dict, apply_changes: bool) -> int:
    actual_sha = hashlib.sha256(data).hexdigest().upper()
    exp_sha = spec["expected_sha256"].upper()
    if actual_sha != exp_sha:
        print(f"[FAIL] SHA-256 mismatch: got {actual_sha}, expected {exp_sha}", file=sys.stderr)
        return 2
    for p in spec["patches"]:
        off = int(p["file_offset"], 16)
        orig = bytes.fromhex(p["orig_hex"])
        patch = bytes.fromhex(p["patch_hex"])
        if len(orig) != len(patch):
            print(f"[FAIL] Length mismatch in {p['id']}", file=sys.stderr)
            return 3
        cur = bytes(data[off:off + len(orig)])
        if cur != orig:
            print(f"[FAIL] orig_hex mismatch at 0x{off:08X} ({p['id']})", file=sys.stderr)
            return 4
        if apply_changes:
            data[off:off + len(patch)] = patch
        print(f"[OK] {p['id']} @ 0x{off:08X} ({len(patch)}B): {p['description']}")
    print(f"Verified {len(spec['patches'])} patch entries (apply={apply_changes}).")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", type=pathlib.Path, default=DEFAULT_TARGET, help="Input libil2cpp.so (read-only)")
    ap.add_argument("--bug", choices=["bug3", "all"], default="all", help="Select bug spec")
    ap.add_argument("--dry-run", action="store_true", help="Verify SHA-256 and orig_hex without writing output")
    ap.add_argument("--apply", action="store_true", help="Apply patches to --out path")
    ap.add_argument("--out", type=pathlib.Path, help="Output path for patched binary (required with --apply)")
    args = ap.parse_args()

    if not args.dry_run and not args.apply:
        ap.error("Specify --dry-run or --apply --out <path>")
    if args.apply and not args.out:
        ap.error("--apply requires --out <path>")
    if args.apply and args.out.resolve() == args.input.resolve():
        ap.error("Refusing to overwrite original input binary")

    data = bytearray(args.input.read_bytes())
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    rc = verify_and_apply(data, spec, apply_changes=args.apply)
    if rc != 0:
        return rc
    if args.apply:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_bytes(data)
        out_sha = hashlib.sha256(data).hexdigest().upper()
        print(f"Wrote patched binary to {args.out} (SHA-256: {out_sha})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
