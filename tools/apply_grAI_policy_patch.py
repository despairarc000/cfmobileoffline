#!/usr/bin/env python3
"""Apply the conservative grAI policy slice to an ARM32 libil2cpp.so copy.

This is intentionally not a generic binary patcher. Each edit requires the
exact expected original bytes, so it fails closed on a different build.
The input must be a private copy of libil2cpp.so extracted from the APK.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import struct
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class Patch:
    name: str
    offset: int
    expected: bytes
    replacement: bytes
    rationale: str


PATCHES = (
    Patch(
        name="grAI_fire_reengagement",
        offset=0xCC961C,
        expected=bytes.fromhex("3333b33e"),  # float32 0.35, little-endian
        replacement=bytes.fromhex("9a99193e"),  # float32 0.15, little-endian
        rationale="Shorten the fire-decision timer increment so a bot can re-engage sooner.",
    ),
    Patch(
        name="grAI_destination_radius",
        offset=0xCC9D64,
        expected=bytes.fromhex("0e0ab3ee"),  # vmov.f32 s0, #30.0, little-endian
        replacement=bytes.fromhex("080ab2ee"),  # vmov.f32 s0, #12.0, little-endian
        rationale="Reduce random destination radius to lower the chance of unreachable goals.",
    ),
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inspect(path: Path) -> list[dict[str, object]]:
    data = path.read_bytes()
    result = []
    for patch in PATCHES:
        actual = data[patch.offset : patch.offset + len(patch.expected)]
        if actual == patch.expected:
            state = "original"
        elif actual == patch.replacement:
            state = "patched"
        else:
            state = "unexpected"
        result.append({
            "name": patch.name,
            "offset": hex(patch.offset),
            "state": state,
            "actual": actual.hex(),
            "expected": patch.expected.hex(),
            "replacement": patch.replacement.hex(),
        })
    return result


def apply(source: Path, destination: Path) -> dict[str, object]:
    if source.resolve() == destination.resolve():
        raise ValueError("refusing to overwrite the source library")
    data = bytearray(source.read_bytes())
    changes = []
    for patch in PATCHES:
        actual = bytes(data[patch.offset : patch.offset + len(patch.expected)])
        if actual != patch.expected:
            raise ValueError(
                f"{patch.name}: expected {patch.expected.hex()} at "
                f"{patch.offset:#x}, found {actual.hex()}; refusing to patch"
            )
        data[patch.offset : patch.offset + len(patch.replacement)] = patch.replacement
        changes.append({
            "name": patch.name,
            "offset": hex(patch.offset),
            "before": patch.expected.hex(),
            "after": patch.replacement.hex(),
            "rationale": patch.rationale,
        })
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(data)
    return {
        "source": str(source),
        "destination": str(destination),
        "source_sha256": sha256(source),
        "destination_sha256": sha256(destination),
        "size": len(data),
        "changes": changes,
        "postcheck": inspect(destination),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p_inspect = sub.add_parser("inspect")
    p_inspect.add_argument("library", type=Path)
    p_apply = sub.add_parser("apply")
    p_apply.add_argument("source", type=Path)
    p_apply.add_argument("destination", type=Path)
    p_apply.add_argument("--manifest", type=Path)
    args = parser.parse_args()

    if args.command == "inspect":
        print(json.dumps({"sha256": sha256(args.library), "patches": inspect(args.library)}, indent=2))
        return 0

    manifest = apply(args.source, args.destination)
    if args.manifest:
        args.manifest.parent.mkdir(parents=True, exist_ok=True)
        args.manifest.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
