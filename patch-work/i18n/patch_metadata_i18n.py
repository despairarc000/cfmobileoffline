#!/usr/bin/env python3
"""Guarded IL2CPP global-metadata.dat v27 localization patcher (stdlib-only).

Supports Windows and Termux Python 3. Never modifies the original file in place.
Fails closed on SHA-256 mismatch, metadata structure mismatch, or original-byte mismatch.

Strategy for variable-length UTF-8 replacements:
  - Entries with len(en_utf8) <= orig_len are written in-place (trailing slot bytes zeroed).
  - Entries with len(en_utf8) >  orig_len are appended to the end of stringLiteralData
    (old slot bytes zeroed), and their (length, dataIndex) entry in stringLiteral is updated.
  - stringLiteralData is padded to preserve 4-byte alignment (delta % 4 == 0).
  - All 29 sections following stringLiteralData have their header offsets shifted by +delta,
    preserving exact contiguous layout, canonical section order, and 4-byte alignment.
    (In IL2CPP v27, all intra-section references are indices or section-relative offsets,
    never absolute file offsets.)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import struct
import sys
from pathlib import Path

EXPECTED_SHA256 = "CFC2B0DEBD688F23FF5731039808C17BCE6462F725314CAA823724136E4D6C36"
DEFAULT_METADATA = Path(r"d:\AI WORKSPACE\cfstuff\cfapk\assets\bin\Data\Managed\Metadata\global-metadata.dat")
DEFAULT_MAP = Path(__file__).resolve().parent / "translations_map.json"

HEADER_SECTIONS_V27 = [
    "stringLiteral",
    "stringLiteralData",
    "string",
    "events",
    "properties",
    "methods",
    "parameterDefaultValues",
    "fieldDefaultValues",
    "fieldAndParameterDefaultValueData",
    "fieldMarshaledSizes",
    "parameters",
    "fields",
    "genericParameters",
    "genericParameterConstraints",
    "genericContainers",
    "nestedTypes",
    "interfaces",
    "vtableMethods",
    "interfaceOffsets",
    "typeDefinitions",
    "images",
    "assemblies",
    "fieldRefs",
    "referencedAssemblies",
    "attributesInfo",
    "attributeTypes",
    "unresolvedVirtualCallParameterTypes",
    "unresolvedVirtualCallParameterRanges",
    "windowsRuntimeTypeNames",
    "windowsRuntimeStrings",
    "exportedTypeDefinitions",
]

SANITY_V27 = 0xFAB11BAF
HEADER_SIZE = 8 + len(HEADER_SECTIONS_V27) * 8  # 256 bytes


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def parse_header(data: bytes) -> tuple[int, int, dict[str, dict[str, int]]]:
    if len(data) < HEADER_SIZE:
        raise ValueError(f"Metadata too small: {len(data)} < {HEADER_SIZE}")
    sanity, version = struct.unpack_from("<II", data, 0)
    if sanity != SANITY_V27:
        raise ValueError(f"Unexpected sanity 0x{sanity:08X} (expected 0x{SANITY_V27:08X})")
    if version != 27:
        raise ValueError(f"Unexpected metadata version {version} (expected 27)")
    sections: dict[str, dict[str, int]] = {}
    for i, name in enumerate(HEADER_SECTIONS_V27):
        off, sz = struct.unpack_from("<II", data, 8 + i * 8)
        sections[name] = {"idx": i, "offset": off, "size": sz, "end": off + sz}
    return sanity, version, sections


def check_layout_integrity(data: bytes, sections: dict[str, dict[str, int]], allow_internal_sld_gaps: bool = False) -> int:
    ordered = sorted(sections.items(), key=lambda kv: (kv[1]["offset"], kv[1]["size"], kv[1]["idx"]))
    prev_end = HEADER_SIZE
    for name, info in ordered:
        if info["offset"] < prev_end:
            raise ValueError(f"Section overlap: {name} starts at 0x{info['offset']:X} < prev_end 0x{prev_end:X}")
        if info["offset"] > prev_end:
            raise ValueError(f"Unexpected gap before {name}: 0x{prev_end:X}..0x{info['offset']:X}")
        if info["offset"] % 4 != 0:
            raise ValueError(f"Section {name} offset 0x{info['offset']:X} is not 4-byte aligned")
        prev_end = info["end"]
    if prev_end != len(data):
        raise ValueError(f"File size mismatch: max_section_end={prev_end} != file_size={len(data)}")

    sl = sections["stringLiteral"]
    sld = sections["stringLiteralData"]
    if sl["size"] % 8 != 0:
        raise ValueError(f"stringLiteral size {sl['size']} not divisible by 8")
    count = sl["size"] // 8
    ranges = []
    for i in range(count):
        length, data_idx = struct.unpack_from("<II", data, sl["offset"] + i * 8)
        if data_idx + length > sld["size"]:
            raise ValueError(f"literal[{i}] out of bounds: idx={data_idx} len={length} > sld_size={sld['size']}")
        raw = data[sld["offset"] + data_idx : sld["offset"] + data_idx + length]
        raw.decode("utf-8")  # raises UnicodeDecodeError if corrupt
        ranges.append((data_idx, data_idx + length, i))
    ranges.sort()
    for a, b in zip(ranges, ranges[1:]):
        if a[1] > b[0]:
            raise ValueError(f"stringLiteralData overlap: lit[{a[2]}]={a[0]}..{a[1]} vs lit[{b[2]}]={b[0]}..{b[1]}")
        if not allow_internal_sld_gaps and b[0] > a[1]:
            raise ValueError(f"Unexpected original gap in stringLiteralData: {a[1]}..{b[0]}")
    return count


def read_literals(data: bytes, sections: dict[str, dict[str, int]]) -> list[tuple[int, int, bytes]]:
    sl = sections["stringLiteral"]
    sld = sections["stringLiteralData"]
    count = sl["size"] // 8
    out = []
    for i in range(count):
        length, data_idx = struct.unpack_from("<II", data, sl["offset"] + i * 8)
        raw = data[sld["offset"] + data_idx : sld["offset"] + data_idx + length]
        out.append((length, data_idx, raw))
    return out


def load_and_validate_map(map_path: Path, expected_orig_sha: str, include_debug: bool = False) -> tuple[dict, list[dict]]:
    tmap = json.loads(map_path.read_text(encoding="utf-8"))
    if tmap.get("metadata_sha256", "").upper() != expected_orig_sha.upper():
        raise ValueError(
            f"translations_map.json metadata_sha256 mismatch: {tmap.get('metadata_sha256')} != {expected_orig_sha}"
        )
    allowed = {"SAFE"}
    if include_debug:
        allowed.add("SAFE_DEBUG")
    entries = tmap.get("entries", [])
    selected = []
    seen_idx = set()
    for e in entries:
        idx = e["index"]
        if idx in seen_idx:
            raise ValueError(f"Duplicate literal index {idx} in translations_map.json")
        seen_idx.add(idx)
        cls = e.get("classification")
        if cls not in ("SAFE", "SAFE_DEBUG", "UNSAFE", "SKIP"):
            raise ValueError(f"Invalid classification {cls!r} for index {idx}")
        if cls in allowed:
            en = e.get("english")
            if not isinstance(en, str):
                raise ValueError(f"Missing english translation for {cls} index {idx}")
            if en == "" and not e.get("allow_empty", False):
                raise ValueError(f"Empty english translation for {cls} index {idx} (set allow_empty=true if intentional)")
            if "\x00" in en and "\x00" not in e["original"]:
                raise ValueError(f"Unexpected NUL byte in translation for index {idx}")
            en.encode("utf-8")
            selected.append(e)
    return tmap, selected


def apply_patch(orig_data: bytes, sections: dict[str, dict[str, int]], selected: list[dict]) -> tuple[bytes, dict]:
    sl = sections["stringLiteral"]
    sld = sections["stringLiteralData"]
    count = sl["size"] // 8
    orig_lits = read_literals(orig_data, sections)

    new_sl = bytearray(orig_data[sl["offset"] : sl["end"]])
    new_sld = bytearray(orig_data[sld["offset"] : sld["end"]])

    in_place = 0
    appended = 0
    unchanged_same_bytes = 0
    patch_details = []

    for e in selected:
        idx = e["index"]
        if not (0 <= idx < count):
            raise ValueError(f"Literal index {idx} out of range [0, {count})")
        cur_len, cur_off, cur_raw = orig_lits[idx]
        if e["offset"] != cur_off:
            raise ValueError(f"Literal[{idx}] offset mismatch: map={e['offset']} != file={cur_off}")
        if e["length"] != cur_len:
            raise ValueError(f"Literal[{idx}] length mismatch: map={e['length']} != file={cur_len}")
        expected_raw = e["original"].encode("utf-8")
        if cur_raw != expected_raw:
            raise ValueError(
                f"Literal[{idx}] original bytes mismatch!\n  map:  {expected_raw!r}\n  file: {cur_raw!r}"
            )
        new_raw = e["english"].encode("utf-8")
        if new_raw == cur_raw:
            unchanged_same_bytes += 1
            continue

        if len(new_raw) <= cur_len:
            # Write in-place; zero trailing bytes of the original slot
            new_sld[cur_off : cur_off + len(new_raw)] = new_raw
            if len(new_raw) < cur_len:
                new_sld[cur_off + len(new_raw) : cur_off + cur_len] = b"\x00" * (cur_len - len(new_raw))
            struct.pack_into("<II", new_sl, idx * 8, len(new_raw), cur_off)
            mode = "in-place"
            new_off = cur_off
            in_place += 1
        else:
            # Zero original slot and append to end of stringLiteralData
            new_sld[cur_off : cur_off + cur_len] = b"\x00" * cur_len
            new_off = len(new_sld)
            new_sld.extend(new_raw)
            struct.pack_into("<II", new_sl, idx * 8, len(new_raw), new_off)
            mode = "appended"
            appended += 1

        patch_details.append({
            "index": idx,
            "mode": mode,
            "old_off": cur_off,
            "old_len": cur_len,
            "new_off": new_off,
            "new_len": len(new_raw),
            "original": e["original"],
            "english": e["english"],
        })

    # Pad stringLiteralData so delta is a multiple of 4 (keeps all shifted sections 4-byte aligned)
    old_sld_size = sld["size"]
    pad = (4 - ((len(new_sld) - old_sld_size) % 4)) % 4
    if pad:
        new_sld.extend(b"\x00" * pad)
    delta = len(new_sld) - old_sld_size
    assert delta % 4 == 0 and delta >= 0

    # Rebuild header with updated stringLiteralData size and shifted offsets for all later sections
    new_hdr = bytearray(orig_data[:HEADER_SIZE])
    for name, info in sections.items():
        i = info["idx"]
        off = info["offset"]
        sz = info["size"]
        if name == "stringLiteralData":
            sz = len(new_sld)
        elif off >= sld["end"]:
            off += delta
        struct.pack_into("<II", new_hdr, 8 + i * 8, off, sz)

    # Assemble output file
    out_bytes = (
        bytes(new_hdr)
        + bytes(new_sl)
        + bytes(new_sld)
        + orig_data[sld["end"] :]
    )

    stats = {
        "total_literals": count,
        "selected_count": len(selected),
        "patched_count": in_place + appended,
        "in_place_count": in_place,
        "appended_count": appended,
        "unchanged_same_bytes": unchanged_same_bytes,
        "old_sld_size": old_sld_size,
        "new_sld_size": len(new_sld),
        "alignment_pad": pad,
        "delta_bytes": delta,
        "old_file_size": len(orig_data),
        "new_file_size": len(out_bytes),
        "new_sha256": sha256_hex(out_bytes),
        "shifted_sections": sum(1 for info in sections.values() if info["offset"] >= sld["end"]),
        "details": patch_details,
    }
    return out_bytes, stats


def verify_patched(orig_data: bytes, patched_data: bytes, map_path: Path, include_debug: bool = False) -> None:
    orig_sha = sha256_hex(orig_data)
    if orig_sha != EXPECTED_SHA256:
        raise ValueError(f"Original SHA-256 mismatch: {orig_sha} != {EXPECTED_SHA256}")

    _, _, orig_sec = parse_header(orig_data)
    orig_count = check_layout_integrity(orig_data, orig_sec, allow_internal_sld_gaps=False)

    _, _, new_sec = parse_header(patched_data)
    new_count = check_layout_integrity(patched_data, new_sec, allow_internal_sld_gaps=True)

    if orig_count != new_count:
        raise ValueError(f"Literal count changed: {orig_count} -> {new_count}")

    delta = new_sec["stringLiteralData"]["size"] - orig_sec["stringLiteralData"]["size"]
    if delta < 0 or delta % 4 != 0:
        raise ValueError(f"Invalid stringLiteralData size delta: {delta}")

    # Verify every section after stringLiteralData is byte-for-byte identical (just shifted by +delta)
    for name in HEADER_SECTIONS_V27:
        os_info = orig_sec[name]
        ns_info = new_sec[name]
        if name == "stringLiteralData":
            if ns_info["offset"] != os_info["offset"]:
                raise ValueError("stringLiteralData offset changed unexpectedly")
            continue
        if name == "stringLiteral":
            if ns_info["offset"] != os_info["offset"] or ns_info["size"] != os_info["size"]:
                raise ValueError("stringLiteral header changed unexpectedly")
            continue
        if ns_info["size"] != os_info["size"]:
            raise ValueError(f"Section {name} size changed: {os_info['size']} -> {ns_info['size']}")
        if ns_info["offset"] != os_info["offset"] + delta:
            raise ValueError(f"Section {name} offset mismatch: expected 0x{os_info['offset']+delta:X}, got 0x{ns_info['offset']:X}")
        ob = orig_data[os_info["offset"] : os_info["end"]]
        nb = patched_data[ns_info["offset"] : ns_info["end"]]
        if ob != nb:
            raise ValueError(f"Section {name} bytes corrupted after relocation!")

    # Verify every single literal
    _, selected = load_and_validate_map(map_path, orig_sha, include_debug=include_debug)
    expected_map = {e["index"]: e for e in selected}
    orig_lits = read_literals(orig_data, orig_sec)
    new_lits = read_literals(patched_data, new_sec)

    changed = 0
    for i in range(orig_count):
        ol, oo, ob = orig_lits[i]
        nl, no, nb = new_lits[i]
        nb.decode("utf-8")
        if i in expected_map:
            exp = expected_map[i]
            if ob != exp["original"].encode("utf-8"):
                raise ValueError(f"Map original mismatch at [{i}]")
            if nb != exp["english"].encode("utf-8"):
                raise ValueError(f"Patched literal[{i}] mismatch: got {nb!r}, expected {exp['english'].encode('utf-8')!r}")
            if nb != ob:
                changed += 1
        else:
            if nb != ob or nl != ol or no != oo:
                raise ValueError(f"NON-SAFE literal[{i}] was modified! orig=({ol},{oo},{ob!r}) new=({nl},{no},{nb!r})")

    print(f"[VERIFY OK] Original SHA-256: {orig_sha}")
    print(f"[VERIFY OK] Patched  SHA-256: {sha256_hex(patched_data)}")
    print(f"[VERIFY OK] Size: {len(orig_data)} -> {len(patched_data)} (delta=+{delta}, 4-byte aligned)")
    print(f"[VERIFY OK] All 31 sections intact (29 downstream sections byte-identical after +{delta} shift)")
    print(f"[VERIFY OK] All {new_count} string literals valid UTF-8, zero overlaps, trailing_bytes=0")
    print(f"[VERIFY OK] Changed literals: {changed} (strictly SAFE subset); {new_count - changed} untouched & identical")


def main() -> int:
    ap = argparse.ArgumentParser(description="Guarded IL2CPP global-metadata.dat v27 i18n patcher")
    ap.add_argument("--input", type=Path, default=DEFAULT_METADATA, help="Path to original global-metadata.dat")
    ap.add_argument("--map", type=Path, default=DEFAULT_MAP, help="Path to translations_map.json")
    ap.add_argument("--dry-run", action="store_true", help="Validate and report changes without writing output")
    ap.add_argument("--out", type=Path, default=None, help="Output path for patched global-metadata.dat")
    ap.add_argument("--verify", type=Path, default=None, help="Verify an already-patched metadata file against --input")
    ap.add_argument("--include-debug", action="store_true", help="Also patch SAFE_DEBUG developer log strings (off by default)")
    args = ap.parse_args()

    if not args.input.is_file():
        print(f"ERROR: input file not found: {args.input}", file=sys.stderr)
        return 2
    if not args.map.is_file():
        print(f"ERROR: map file not found: {args.map}", file=sys.stderr)
        return 2

    try:
        orig_data = args.input.read_bytes()
        orig_sha = sha256_hex(orig_data)
        if orig_sha != EXPECTED_SHA256:
            print(f"ERROR: SHA-256 mismatch on {args.input}!\n  got:      {orig_sha}\n  expected: {EXPECTED_SHA256}", file=sys.stderr)
            return 3

        if args.verify is not None:
            if not args.verify.is_file():
                print(f"ERROR: --verify file not found: {args.verify}", file=sys.stderr)
                return 2
            patched_data = args.verify.read_bytes()
            verify_patched(orig_data, patched_data, args.map, include_debug=args.include_debug)
            return 0

        if not args.dry_run and args.out is None:
            ap.error("Specify --dry-run, --out <path>, or --verify <path>")

        if args.out is not None and os.path.realpath(args.out) == os.path.realpath(args.input):
            print("ERROR: Refusing to overwrite original input file in place!", file=sys.stderr)
            return 4

        _, _, sections = parse_header(orig_data)
        check_layout_integrity(orig_data, sections, allow_internal_sld_gaps=False)
        _, selected = load_and_validate_map(args.map, orig_sha, include_debug=args.include_debug)
        out_bytes, stats = apply_patch(orig_data, sections, selected)

        mode = "DRY-RUN" if args.dry_run else "PATCH"
        print(f"[{mode}] Original SHA-256 verified: {orig_sha}")
        print(f"[{mode}] Total literals: {stats['total_literals']}")
        print(f"[{mode}] Selected translations: {stats['selected_count']} (include_debug={args.include_debug})")
        print(f"[{mode}] Applied: {stats['patched_count']} (in-place={stats['in_place_count']}, appended={stats['appended_count']}, unchanged={stats['unchanged_same_bytes']})")
        print(f"[{mode}] stringLiteralData: {stats['old_sld_size']} -> {stats['new_sld_size']} bytes (pad={stats['alignment_pad']}, delta=+{stats['delta_bytes']})")
        print(f"[{mode}] Downstream sections shifted by +{stats['delta_bytes']}: {stats['shifted_sections']}")
        print(f"[{mode}] File size: {stats['old_file_size']} -> {stats['new_file_size']} bytes")
        print(f"[{mode}] Result SHA-256: {stats['new_sha256']}")

        if not args.dry_run:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_bytes(out_bytes)
            print(f"[WRITE] Wrote {args.out}")
            # Self-verify written file immediately
            verify_patched(orig_data, args.out.read_bytes(), args.map, include_debug=args.include_debug)
        return 0
    except Exception as e:
        print(f"ERROR (fail-closed): {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
