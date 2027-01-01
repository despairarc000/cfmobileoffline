#!/usr/bin/env python3
"""Standalone guarded ARM32 patcher for CF Mobile Offline weapon/grenade bugs (1-5)."""

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATCHES_DIR = os.path.join(HERE, "patches")
DEFAULT_LIB = r"d:\AI WORKSPACE\cfstuff\cfapk\lib\armeabi-v7a\libil2cpp.so"
PINNED_LIB_SHA256 = "ED5B510562D576B4607790A5D8741920C3C08A256EFB223D95AC045C3455408E"

BUG_FILES = {
    "bug1": "bug1_auto_reload.json",
    "bug1_auto_reload": "bug1_auto_reload.json",
    "bug2": "bug2_ammo_deduct_guard.json",
    "bug2_ammo_deduct_guard": "bug2_ammo_deduct_guard.json",
    "bug3": "bug3_switch_cancel.json",
    "bug3_switch_cancel": "bug3_switch_cancel.json",
    "bug4": "bug4_sniper_dual_scope.json",
    "bug4_sniper_dual_scope": "bug4_sniper_dual_scope.json",
    "bug5": "bug5_grenade_infinite_ammo.json",
    "bug5_grenade_infinite_ammo": "bug5_grenade_infinite_ammo.json",
}

ALL_BUG_ORDER = [
    "bug1_auto_reload.json",
    "bug2_ammo_deduct_guard.json",
    "bug3_switch_cancel.json",
    "bug4_sniper_dual_scope.json",
    "bug5_grenade_infinite_ammo.json",
]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def load_manifests(selected_bugs):
    if not selected_bugs:
        files = ALL_BUG_ORDER
    else:
        files = []
        for b in selected_bugs:
            for part in b.split(","):
                key = part.strip()
                if key not in BUG_FILES:
                    raise SystemExit(f"ERROR: Unknown bug id '{key}'. Valid: {', '.join(sorted(BUG_FILES))}")
                fn = BUG_FILES[key]
                if fn not in files:
                    files.append(fn)
    manifests = []
    for fn in files:
        path = os.path.join(PATCHES_DIR, fn)
        with open(path, "r", encoding="utf-8") as f:
            manifests.append((fn, json.load(f)))
    return manifests


def main():
    ap = argparse.ArgumentParser(description="Apply or dry-run guarded ARM32 weapon patches (Bugs 1-5).")
    ap.add_argument("--lib", default=DEFAULT_LIB, help="Path to original unpatched libil2cpp.so")
    ap.add_argument("--bug", action="append", default=[], help="Bug ID to apply (e.g. bug1, bug2, ...). Default: all.")
    ap.add_argument("--dry-run", action="store_true", help="Validate hashes, orig_hex, and overlaps without writing.")
    ap.add_argument("--apply", action="store_true", help="Write patched output to --out.")
    ap.add_argument("--out", help="Output path for patched libil2cpp.so (required with --apply).")
    args = ap.parse_args()

    if not args.dry_run and not args.apply:
        args.dry_run = True

    if args.apply and not args.out:
        raise SystemExit("ERROR: --apply requires --out <path> (never modifies original libil2cpp.so in-place).")

    if args.apply and os.path.abspath(args.out) == os.path.abspath(DEFAULT_LIB):
        raise SystemExit("ERROR: Refusing to overwrite original libil2cpp.so.")

    with open(args.lib, "rb") as f:
        data = bytearray(f.read())

    actual_sha = sha256_bytes(data)
    if actual_sha != PINNED_LIB_SHA256:
        raise SystemExit(f"FAIL-CLOSED: SHA-256 mismatch!\n  expected: {PINNED_LIB_SHA256}\n  actual:   {actual_sha}")

    manifests = load_manifests(args.bug)
    seen_ranges = []
    total_patches = 0
    total_bytes = 0

    for fn, man in manifests:
        exp = man.get("expected_sha256", "").upper()
        if exp and exp != PINNED_LIB_SHA256:
            raise SystemExit(f"FAIL-CLOSED: Manifest {fn} expected_sha256 mismatch: {exp}")
        patches = man.get("patches", [])
        for p in patches:
            off = int(p["file_offset"], 16) if isinstance(p["file_offset"], str) else int(p["file_offset"])
            orig = bytes.fromhex(p["orig_hex"])
            patch = bytes.fromhex(p["patch_hex"])
            if len(orig) != len(patch):
                raise SystemExit(f"FAIL-CLOSED: Length mismatch in {p['id']}")
            if off + len(orig) > len(data):
                raise SystemExit(f"FAIL-CLOSED: Out-of-bounds offset in {p['id']} @ 0x{off:X}")
            cur = bytes(data[off:off + len(orig)])
            if cur != orig:
                raise SystemExit(
                    f"FAIL-CLOSED: orig_hex mismatch in {p['id']} @ 0x{off:X}\n"
                    f"  expected: {orig[:16].hex().upper()}\n"
                    f"  actual:   {cur[:16].hex().upper()}"
                )
            for s, e, prev_id in seen_ranges:
                if off < e and off + len(patch) > s:
                    raise SystemExit(f"FAIL-CLOSED: Overlap between {p['id']} (0x{off:X}..0x{off+len(patch):X}) and {prev_id}")
            seen_ranges.append((off, off + len(patch), p["id"]))
            if args.apply:
                data[off:off + len(patch)] = patch
            total_patches += 1
            total_bytes += len(patch)
        print(f"[OK] {fn}: {len(patches)} patches validated")

    if args.dry_run and not args.apply:
        print(f"DRY-RUN PASS: {total_patches} patches ({total_bytes} bytes) verified against SHA-256 {actual_sha}")
    elif args.apply:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "wb") as f:
            f.write(data)
        out_sha = sha256_bytes(data)
        print(f"APPLY PASS: {total_patches} patches ({total_bytes} bytes) written to {args.out} (SHA-256 {out_sha})")


if __name__ == "__main__":
    main()
