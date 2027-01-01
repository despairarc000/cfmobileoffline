#!/usr/bin/env python3
"""Guarded binary patcher for Bug 1 (spawn floor) and Bug 2 (death cue, scope clear, respawn fire fix)."""
import argparse
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DEFAULT_TARGET = ROOT / "lib" / "armeabi-v7a" / "libil2cpp.so"
PATCHES_DIR = pathlib.Path(__file__).resolve().parent / "patches"

SPEC_MAP = {
    "bug1": PATCHES_DIR / "bug1_spawn_floor.json",
    "bug2": PATCHES_DIR / "bug2_death_cue_scope_respawn.json",
}


def load_specs(bug_filter: str) -> list[dict]:
    keys = ["bug1", "bug2"] if bug_filter == "all" else [bug_filter]
    specs = []
    for k in keys:
        p = SPEC_MAP.get(k)
        if not p or not p.exists():
            raise FileNotFoundError(f"Missing patch spec for {k}: {p}")
        specs.append(json.loads(p.read_text(encoding="utf-8")))
    return specs


def verify_and_apply(data: bytearray, specs: list[dict], apply_changes: bool) -> int:
    actual_sha = hashlib.sha256(data).hexdigest().upper()
    total = 0
    for spec in specs:
        exp_sha = spec["expected_sha256"].upper()
        if actual_sha != exp_sha:
            print(f"[FAIL] SHA-256 mismatch for {spec['id']}: got {actual_sha}, expected {exp_sha}", file=sys.stderr)
            return 2
        for p in spec["patches"]:
            total += 1
            off = int(p["file_offset"], 16)
            orig = bytes.fromhex(p["orig_hex"])
            patch = bytes.fromhex(p["patch_hex"])
            if len(orig) != len(patch):
                print(f"[FAIL] Length mismatch in {p['id']}", file=sys.stderr)
                return 3
            cur = bytes(data[off:off + len(orig)])
            if cur != orig:
                print(f"[FAIL] orig_hex mismatch at 0x{off:08X} ({p['id']}): got {cur.hex().upper()[:32]}..., expected {p['orig_hex'][:32]}...", file=sys.stderr)
                return 4
            if apply_changes:
                data[off:off + len(patch)] = patch
            print(f"[OK] {p['id']} @ 0x{off:08X} ({len(patch)}B): {p['description']}")
    print(f"Verified {total} patch entries (apply={apply_changes}).")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", type=pathlib.Path, default=DEFAULT_TARGET, help="Input libil2cpp.so (read-only)")
    ap.add_argument("--bug", choices=["bug1", "bug2", "all"], default="all", help="Select bug spec(s)")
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
    specs = load_specs(args.bug)
    rc = verify_and_apply(data, specs, apply_changes=args.apply)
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
