#!/usr/bin/env python3
"""
Guarded, fail-closed ARM32 patcher for CF Mobile Offline Combat & FX bugs:
  - bug1: Ally/enemy hit triggers obstacle FX/sound/damage indicator (fire.tus, fire.kus, knif4.ttt)
  - bug2: Wallbang / penetration broken (fire.tus single-hit Raycast -> multi-wall ray-step loop)
  - bug3: Bullet tracer / projectile line (fire.tus LineRenderer tracer cave)

Never modifies immutable original files unless explicitly forced (refuses in-place overwrite by default).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

PINNED_LIB_SHA256 = "ED5B510562D576B4607790A5D8741920C3C08A256EFB223D95AC045C3455408E"
DEFAULT_LIB_PATH = Path(r"d:\AI WORKSPACE\cfstuff\cfapk\lib\armeabi-v7a\libil2cpp.so")
PATCHES_DIR = Path(__file__).resolve().parent / "patches"

BUG_FILES = {
    "bug1": PATCHES_DIR / "bug1_hit_fx_tags.json",
    "bug2": PATCHES_DIR / "bug2_wallbang.json",
    "bug3": PATCHES_DIR / "bug3_bullet_tracer.json",
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def parse_hex_bytes(s: str) -> bytes:
    cleaned = "".join(s.split())
    if len(cleaned) % 2 != 0:
        raise ValueError(f"Odd hex length: {len(cleaned)}")
    return bytes.fromhex(cleaned)


def parse_int(val) -> int:
    if isinstance(val, int):
        return val
    if isinstance(val, str):
        return int(val, 0)
    raise ValueError(f"Invalid int/hex: {val!r}")


def load_specs(bug_filter: str | None) -> list[dict]:
    if bug_filter:
        if bug_filter not in BUG_FILES:
            raise SystemExit(f"[ERROR] Unknown bug id {bug_filter!r}; expected one of {sorted(BUG_FILES)}")
        files = [BUG_FILES[bug_filter]]
    else:
        files = [BUG_FILES[k] for k in sorted(BUG_FILES)]

    entries: list[dict] = []
    for fp in files:
        if not fp.exists():
            raise SystemExit(f"[ERROR] Missing patch spec file: {fp}")
        doc = json.loads(fp.read_text(encoding="utf-8"))
        manifest_sha = doc.get("expected_sha256", "").upper()
        for p in doc.get("patches", []):
            if not p.get("enabled", True):
                continue
            p_sha = p.get("expected_sha256", manifest_sha).upper()
            if p_sha and p_sha != PINNED_LIB_SHA256:
                raise SystemExit(f"[ERROR] {p['id']}: spec expected_sha256 {p_sha} != pinned {PINNED_LIB_SHA256}")
            entries.append(p)
    return entries


def validate_and_apply(lib_bytes: bytearray, entries: list[dict], dry_run: bool) -> list[dict]:
    seen_ranges: list[tuple[int, int, str]] = []
    results = []

    for p in entries:
        pid = p["id"]
        off = parse_int(p["file_offset"])
        orig = parse_hex_bytes(p["orig_hex"])
        patch = parse_hex_bytes(p["patch_hex"])
        if len(orig) != len(patch):
            raise SystemExit(f"[ERROR] {pid}: orig_hex ({len(orig)}B) != patch_hex ({len(patch)}B)")
        end = off + len(orig)
        if end > len(lib_bytes):
            raise SystemExit(f"[ERROR] {pid}: range [0x{off:x}, 0x{end:x}) exceeds file size {len(lib_bytes)}")

        for s0, e0, id0 in seen_ranges:
            if not (end <= s0 or off >= e0):
                raise SystemExit(f"[ERROR] Byte-range overlap between {pid} [0x{off:x},0x{end:x}) and {id0} [0x{s0:x},0x{e0:x})")
        seen_ranges.append((off, end, pid))

        actual = bytes(lib_bytes[off:end])
        if actual != orig:
            raise SystemExit(
                f"[ERROR] {pid} @ 0x{off:08x}: orig_hex mismatch!\n"
                f"  expected: {orig.hex().upper()}\n"
                f"  actual:   {actual.hex().upper()}"
            )

        if not dry_run:
            lib_bytes[off:end] = patch
        results.append({"id": pid, "offset": f"0x{off:08x}", "size": len(patch)})
    return results


def main() -> int:
    ap = argparse.ArgumentParser(description="Guarded ARM32 patcher for combat-fx bugs (bug1, bug2, bug3).")
    ap.add_argument("--target-lib", type=Path, default=DEFAULT_LIB_PATH, help="Path to original libil2cpp.so")
    ap.add_argument("--bug", choices=sorted(BUG_FILES), default=None, help="Apply/check only one bug spec")
    ap.add_argument("--dry-run", action="store_true", help="Verify SHA-256, orig_hex, and non-overlap without writing")
    ap.add_argument("--apply", action="store_true", help="Write patched libil2cpp.so to --out")
    ap.add_argument("--out", type=Path, default=None, help="Output path for patched libil2cpp.so (must differ from --target-lib)")
    args = ap.parse_args()

    if not args.dry_run and not args.apply:
        ap.error("Specify --dry-run or --apply --out <path>")

    if not args.target_lib.exists():
        raise SystemExit(f"[ERROR] Target library not found: {args.target_lib}")

    raw = args.target_lib.read_bytes()
    actual_sha = sha256_bytes(raw)
    if actual_sha != PINNED_LIB_SHA256:
        raise SystemExit(
            f"[ERROR] SHA-256 mismatch for {args.target_lib}!\n"
            f"  expected: {PINNED_LIB_SHA256}\n"
            f"  actual:   {actual_sha}"
        )

    entries = load_specs(args.bug)
    buf = bytearray(raw)
    res = validate_and_apply(buf, entries, dry_run=args.dry_run)
    total_bytes = sum(r["size"] for r in res)

    if args.dry_run:
        print(f"[DRY-RUN PASS] SHA-256={actual_sha} | patches={len(res)} | bytes={total_bytes}")
        for r in res:
            print(f"  - {r['id']}: {r['offset']} ({r['size']}B)")
        return 0

    if args.out is None:
        raise SystemExit("[ERROR] --apply requires --out <output_path>")
    if args.out.resolve() == args.target_lib.resolve():
        raise SystemExit("[ERROR] Refusing to overwrite immutable original --target-lib")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(bytes(buf))
    out_sha = sha256_bytes(bytes(buf))
    print(f"[APPLY PASS] Wrote {args.out} ({len(buf)}B, SHA-256={out_sha}) | patches={len(res)} | bytes={total_bytes}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
