#!/usr/bin/env python3
"""Guarded, fail-closed ARM32 patcher for Bug 2: Bot AI behavior improvements.

Reads guarded patch specifications from patch-work/bots-ai/patches/bug2_bots_behavior.json,
validates binary SHA-256, RX segment residency, and per-site original bytes, and either
runs --dry-run verification or writes a patched copy to an explicit --out/--out-dir path.
Never modifies original APK/native/metadata files.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
import patch_bots_damage as core  # noqa: E402

DEFAULT_SPEC = SCRIPT_DIR / "patches" / "bug2_bots_behavior.json"


def main() -> int:
    ap = argparse.ArgumentParser(description="Guarded patcher for CF Mobile Bug 2 (bot AI behavior tuning).")
    ap.add_argument("--input", type=Path, default=core.DEFAULT_LIB, help="Input libil2cpp.so (read-only)")
    ap.add_argument("--spec", type=Path, default=DEFAULT_SPEC, help="Behavior JSON patch manifest")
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

    return core.apply_and_verify(args.input, [args.spec], "all", args.dry_run, out_path)


if __name__ == "__main__":
    raise SystemExit(main())
