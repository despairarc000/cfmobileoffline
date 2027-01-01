#!/usr/bin/env python3
"""
rebuild_apk.py — Local guarded APK copy/replace/CRC-repair/sign-command builder.

Follows cfmobileoffline/knowledge-system/vault/TERMUX_APK_UPDATE_WORKFLOW.md:
- Stdlib-only Python (runs identically on Windows and Termux/Android).
- Operates on a copy into a new output APK path; never modifies the input APK.
- Verifies original libil2cpp.so / global-metadata.dat SHA-256 inside the input
  APK before replacing (fail closed on unexpected build).
- Strips only old signature files from META-INF/ (MANIFEST.MF, *.SF, *.RSA,
  *.DSA, *.EC, SIG-*), preserving unrelated META-INF metadata.
- Detects stale ZIP CRC-32 metadata; with --repair-crc, repairs CRC metadata
  without altering uncompressed payload bytes and records every repair.
- Emits or interactively runs Termux `jarsigner` or Android `zipalign` +
  `apksigner`. NEVER accepts, logs, or stores keystore passwords.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import posixpath
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile
import zlib
from pathlib import Path
from typing import Dict, List, Optional, Tuple

PINNED_LIB_PATH = "lib/armeabi-v7a/libil2cpp.so"
PINNED_LIB_SHA256 = "ED5B510562D576B4607790A5D8741920C3C08A256EFB223D95AC045C3455408E"

PINNED_METADATA_PATH = "assets/bin/Data/Managed/Metadata/global-metadata.dat"
PINNED_METADATA_SHA256 = "CFC2B0DEBD688F23FF5731039808C17BCE6462F725314CAA823724136E4D6C36"

DEFAULT_KEYSTORE = "~/cfmobileoffline-test.keystore"
DEFAULT_ALIAS = "cfmobileoffline"

CHUNK_SIZE = 1024 * 1024  # 1 MiB


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            buf = f.read(CHUNK_SIZE)
            if not buf:
                break
            h.update(buf)
    return h.hexdigest().upper()


def is_signature_entry(name: str) -> bool:
    """Return True only for APK v1 signature files inside top-level META-INF/."""
    norm = name.replace("\\", "/")
    if not norm.upper().startswith("META-INF/"):
        return False
    rest = norm[len("META-INF/") :]
    # Only top-level files in META-INF/ (do not touch META-INF/services/, etc.)
    if "/" in rest or not rest:
        return False
    upper = rest.upper()
    if upper == "MANIFEST.MF":
        return True
    if upper.startswith("SIG-"):
        return True
    return upper.endswith((".SF", ".RSA", ".DSA", ".EC"))


def clone_zipinfo(src: zipfile.ZipInfo) -> zipfile.ZipInfo:
    dst = zipfile.ZipInfo(filename=src.filename, date_time=src.date_time)
    dst.compress_type = src.compress_type
    dst.comment = src.comment
    dst.extra = src.extra
    dst.create_system = src.create_system
    dst.create_version = src.create_version
    dst.extract_version = src.extract_version
    dst.flag_bits = src.flag_bits & ~0x08  # clear data-descriptor flag on rewrite
    dst.volume = src.volume
    dst.internal_attr = src.internal_attr
    dst.external_attr = src.external_attr
    return dst


def read_raw_entry_payload(zf: zipfile.ZipFile, info: zipfile.ZipInfo) -> Tuple[bytes, int]:
    """
    Read an entry's raw compressed stream directly from the local file header
    without enforcing ZipFile's CRC check, then decompress (without altering
    uncompressed bytes) and return (uncompressed_bytes, computed_crc32).
    Supports ZIP_STORED (0) and ZIP_DEFLATED (8).
    """
    fp = zf.fp
    if fp is None:
        raise RuntimeError("ZipFile stream is closed")
    saved_pos = fp.tell()
    try:
        fp.seek(info.header_offset)
        lfh = fp.read(30)
        if len(lfh) != 30:
            raise zipfile.BadZipFile(f"Truncated local file header for {info.filename}")
        sig, _ver, _flags, method, _mt, _md, _crc, _csz, _usz, fn_len, extra_len = struct.unpack(
            "<IHHHHHIIIHH", lfh
        )
        if sig != 0x04034B50:
            raise zipfile.BadZipFile(f"Invalid local file header signature for {info.filename}")
        fp.seek(info.header_offset + 30 + fn_len + extra_len)
        comp_data = fp.read(info.compress_size)
        if len(comp_data) != info.compress_size:
            raise zipfile.BadZipFile(f"Truncated compressed stream for {info.filename}")
    finally:
        fp.seek(saved_pos)

    if method == zipfile.ZIP_STORED:
        raw = comp_data
    elif method == zipfile.ZIP_DEFLATED:
        raw = zlib.decompress(comp_data, -zlib.MAX_WBITS)
    else:
        raise zipfile.BadZipFile(
            f"Unsupported compression method {method} while repairing {info.filename}"
        )

    if len(raw) != info.file_size:
        raise zipfile.BadZipFile(
            f"Uncompressed size mismatch for {info.filename}: got {len(raw)}, expected {info.file_size}"
        )
    computed_crc = zlib.crc32(raw) & 0xFFFFFFFF
    return raw, computed_crc


def copy_entry_stream(
    src_zf: zipfile.ZipFile,
    dst_zf: zipfile.ZipFile,
    info: zipfile.ZipInfo,
    repair_crc: bool,
) -> Optional[Dict[str, object]]:
    """
    Copy a single ZIP entry preserving metadata and uncompressed bytes.
    Returns a repair record dict if a stale CRC-32 was repaired.
    Raises zipfile.BadZipFile on CRC mismatch when repair_crc is False.
    """
    new_info = clone_zipinfo(info)
    try:
        with src_zf.open(info, "r") as reader, dst_zf.open(new_info, "w", force_zip64=True) as writer:
            while True:
                buf = reader.read(CHUNK_SIZE)
                if not buf:
                    break
                writer.write(buf)
        return None
    except zipfile.BadZipFile as exc:
        msg = str(exc)
        if "Bad CRC-32" not in msg:
            raise
        if not repair_crc:
            raise zipfile.BadZipFile(
                f"{msg}. Re-run with --repair-crc to cautiously repair stale ZIP CRC metadata "
                f"without modifying uncompressed bytes."
            ) from exc

        # Cautiously decompress raw payload and verify size before writing with corrected CRC.
        raw, computed_crc = read_raw_entry_payload(src_zf, info)
        repaired_info = clone_zipinfo(info)
        repaired_info.CRC = computed_crc
        dst_zf.writestr(repaired_info, raw, compress_type=info.compress_type)
        return {
            "entry": info.filename,
            "old_crc32": f"0x{info.CRC:08X}",
            "new_crc32": f"0x{computed_crc:08X}",
            "uncompressed_bytes": len(raw),
            "compress_type": info.compress_type,
        }


def write_replacement_file(
    dst_zf: zipfile.ZipFile,
    archive_name: str,
    local_path: Path,
    template_info: Optional[zipfile.ZipInfo],
    compress_override: Optional[int] = None,
) -> Tuple[str, int, int]:
    """Write replacement file into dst_zf and return (sha256, size, compress_type)."""
    compress_type = (
        compress_override
        if compress_override is not None
        else (template_info.compress_type if template_info is not None else zipfile.ZIP_STORED)
    )
    if template_info is not None:
        info = clone_zipinfo(template_info)
        info.filename = archive_name
        info.compress_type = compress_type
    else:
        info = zipfile.ZipInfo(filename=archive_name)
        info.compress_type = compress_type
        info.external_attr = 0o644 << 16

    h = hashlib.sha256()
    total = 0
    with local_path.open("rb") as reader, dst_zf.open(info, "w", force_zip64=True) as writer:
        while True:
            buf = reader.read(CHUNK_SIZE)
            if not buf:
                break
            h.update(buf)
            writer.write(buf)
            total += len(buf)
    return h.hexdigest().upper(), total, compress_type


def hash_zip_entry(zf: zipfile.ZipFile, info: zipfile.ZipInfo, repair_crc: bool) -> Tuple[str, int]:
    try:
        h = hashlib.sha256()
        total = 0
        with zf.open(info, "r") as reader:
            while True:
                buf = reader.read(CHUNK_SIZE)
                if not buf:
                    break
                h.update(buf)
                total += len(buf)
        return h.hexdigest().upper(), total
    except zipfile.BadZipFile as exc:
        if repair_crc and "Bad CRC-32" in str(exc):
            raw, _ = read_raw_entry_payload(zf, info)
            return hashlib.sha256(raw).hexdigest().upper(), len(raw)
        raise


def build_signing_commands(
    unsigned_apk: Path,
    signed_apk: Optional[Path],
    keystore: str,
    alias: str,
    page_align: bool,
) -> Dict[str, List[str]]:
    aligned_apk = unsigned_apk.with_name(unsigned_apk.stem + "-aligned.apk")
    final_apk = signed_apk or unsigned_apk.with_name(unsigned_apk.stem + "-signed.apk")
    align_arg = "4096" if page_align else "4"
    return {
        "termux_jarsigner_sign": [
            "jarsigner",
            "-verbose",
            "-sigalg",
            "SHA256withRSA",
            "-digestalg",
            "SHA-256",
            "-keystore",
            keystore,
            str(unsigned_apk),
            alias,
        ],
        "termux_jarsigner_verify": [
            "jarsigner",
            "-verify",
            "-verbose",
            "-certs",
            str(unsigned_apk),
        ],
        "android_zipalign": [
            "zipalign",
            "-f",
            "-p",
            align_arg,
            str(unsigned_apk),
            str(aligned_apk),
        ],
        "android_apksigner_sign": [
            "apksigner",
            "sign",
            "--ks",
            keystore,
            "--ks-key-alias",
            alias,
            "--v1-signing-enabled",
            "true",
            "--v2-signing-enabled",
            "true",
            "--out",
            str(final_apk),
            str(aligned_apk),
        ],
        "android_apksigner_verify": [
            "apksigner",
            "verify",
            "--verbose",
            "--print-certs",
            str(final_apk),
        ],
    }


def fmt_cmd(parts: List[str]) -> str:
    quoted = []
    for p in parts:
        if any(c in p for c in (" ", "\t", "(", ")")):
            quoted.append(f'"{p}"')
        else:
            quoted.append(p)
    return " ".join(quoted)


def parse_replace_arg(spec: str) -> Tuple[str, Path]:
    if "=" not in spec:
        raise argparse.ArgumentTypeError(
            f"Invalid --replace '{spec}'; expected archive_path=local_path"
        )
    arc, loc = spec.split("=", 1)
    arc = posixpath.normpath(arc.replace("\\", "/")).lstrip("/")
    if not arc or arc.startswith(".."):
        raise argparse.ArgumentTypeError(f"Invalid archive path in --replace: '{spec}'")
    return arc, Path(loc)


def run_inspect_crc(apk_path: Path) -> int:
    print(f"Inspecting CRC-32 metadata for: {apk_path}")
    bad = []
    total = 0
    with zipfile.ZipFile(apk_path, "r") as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            total += 1
            try:
                with zf.open(info, "r") as r:
                    while r.read(CHUNK_SIZE):
                        pass
            except zipfile.BadZipFile as exc:
                if "Bad CRC-32" in str(exc):
                    raw, computed = read_raw_entry_payload(zf, info)
                    bad.append(
                        {
                            "entry": info.filename,
                            "stored_crc32": f"0x{info.CRC:08X}",
                            "computed_crc32": f"0x{computed:08X}",
                            "uncompressed_bytes": len(raw),
                        }
                    )
                else:
                    raise
    print(f"Scanned {total} file entries; stale CRC-32 mismatches: {len(bad)}")
    for item in bad:
        print(
            f"  [STALE CRC] {item['entry']}: stored={item['stored_crc32']} "
            f"computed={item['computed_crc32']} ({item['uncompressed_bytes']} bytes)"
        )
    return 0 if not bad else 2


def run_interactive_signing(
    sign_mode: str,
    cmds: Dict[str, List[str]],
    output_apk: Path,
    signed_apk: Optional[Path],
) -> int:
    if sign_mode == "jarsigner":
        if shutil.which("jarsigner") is None:
            print("ERROR: `jarsigner` not found in PATH.", file=sys.stderr)
            return 1
        print(
            "Running interactive `jarsigner` (enter keystore password directly at prompt; "
            "nothing is stored or logged)."
        )
        print("NOTE: jarsigner produces JAR/v1 signatures only; Android 11+ may require v2/v3.")
        rc = subprocess.call(cmds["termux_jarsigner_sign"])
        if rc != 0:
            return rc
        return subprocess.call(cmds["termux_jarsigner_verify"])

    if sign_mode == "apksigner":
        for tool in ("zipalign", "apksigner"):
            if shutil.which(tool) is None:
                print(f"ERROR: `{tool}` not found in PATH.", file=sys.stderr)
                return 1
        print(
            "Running `zipalign` then interactive `apksigner` "
            "(enter keystore password directly at prompt; nothing is stored or logged)."
        )
        rc = subprocess.call(cmds["android_zipalign"])
        if rc != 0:
            return rc
        rc = subprocess.call(cmds["android_apksigner_sign"])
        if rc != 0:
            return rc
        return subprocess.call(cmds["android_apksigner_verify"])

    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Local guarded APK copy/replace/CRC-repair/sign-command builder."
    )
    p.add_argument("--input-apk", type=Path, required=True, help="Original immutable APK path.")
    p.add_argument("--output-apk", type=Path, help="New output APK path (must differ from input).")
    p.add_argument("--lib", type=Path, help=f"Replacement file for {PINNED_LIB_PATH}.")
    p.add_argument("--metadata", type=Path, help=f"Replacement file for {PINNED_METADATA_PATH}.")
    p.add_argument(
        "--replace",
        action="append",
        default=[],
        help="Additional replacement as archive_path=local_path (repeatable).",
    )
    p.add_argument(
        "--inspect-crc",
        action="store_true",
        help="Read-only CRC-32 scan of all entries in --input-apk and exit.",
    )
    p.add_argument(
        "--repair-crc",
        action="store_true",
        help="Cautiously repair stale ZIP CRC-32 metadata without altering uncompressed bytes.",
    )
    p.add_argument(
        "--keep-meta-inf",
        action="store_true",
        help="Do not strip old META-INF/ signature files (default: strip signature files).",
    )
    p.add_argument(
        "--skip-original-hash-check",
        action="store_true",
        help="Bypass pinned SHA-256 verification of original entries inside --input-apk.",
    )
    p.add_argument(
        "--expected-apk-sha256",
        type=str,
        default=None,
        help="Optional expected SHA-256 of --input-apk (fail closed on mismatch).",
    )
    p.add_argument(
        "--expected-lib-sha256",
        type=str,
        default=PINNED_LIB_SHA256,
        help="Expected SHA-256 of original libil2cpp.so inside --input-apk.",
    )
    p.add_argument(
        "--expected-metadata-sha256",
        type=str,
        default=PINNED_METADATA_SHA256,
        help="Expected SHA-256 of original global-metadata.dat inside --input-apk.",
    )
    p.add_argument(
        "--sign-mode",
        choices=("print", "none", "jarsigner", "apksigner"),
        default="print",
        help="Emit signing commands ('print'), skip ('none'), or invoke interactively.",
    )
    p.add_argument("--ks", default=DEFAULT_KEYSTORE, help=f"Keystore path (default: {DEFAULT_KEYSTORE}).")
    p.add_argument("--ks-alias", default=DEFAULT_ALIAS, help=f"Keystore alias (default: {DEFAULT_ALIAS}).")
    p.add_argument("--signed-apk", type=Path, help="Output path for apksigner-signed APK.")
    p.add_argument(
        "--align-4096",
        action="store_true",
        help="Use `zipalign -p 4096` in emitted/run zipalign command.",
    )
    p.add_argument(
        "--receipt",
        type=Path,
        default=None,
        help="Optional path to write JSON build receipt (contains no passwords).",
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate inputs, original hashes, and planned actions without writing output APK.",
    )
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    input_apk = args.input_apk.resolve()
    if not input_apk.is_file():
        print(f"ERROR: input APK not found: {input_apk}", file=sys.stderr)
        return 1

    if args.inspect_crc:
        return run_inspect_crc(input_apk)

    if not args.dry_run and args.output_apk is None:
        print("ERROR: --output-apk is required unless --inspect-crc or --dry-run is set.", file=sys.stderr)
        return 1

    output_apk: Optional[Path] = args.output_apk.resolve() if args.output_apk else None
    if output_apk is not None and output_apk == input_apk:
        print("ERROR: Refusing to overwrite --input-apk in place. Choose a new --output-apk.", file=sys.stderr)
        return 1

    replacements: Dict[str, Path] = {}
    if args.lib:
        p = args.lib.resolve()
        if not p.is_file():
            print(f"ERROR: --lib file not found: {p}", file=sys.stderr)
            return 1
        replacements[PINNED_LIB_PATH] = p
    if args.metadata:
        p = args.metadata.resolve()
        if not p.is_file():
            print(f"ERROR: --metadata file not found: {p}", file=sys.stderr)
            return 1
        replacements[PINNED_METADATA_PATH] = p
    for item in args.replace:
        arc, loc = parse_replace_arg(item)
        loc = loc.resolve()
        if not loc.is_file():
            print(f"ERROR: --replace local file not found: {loc}", file=sys.stderr)
            return 1
        if arc in replacements:
            print(f"ERROR: Duplicate replacement target: {arc}", file=sys.stderr)
            return 1
        replacements[arc] = loc

    if args.expected_apk_sha256:
        actual_apk_sha = sha256_file(input_apk)
        expected_apk_sha = args.expected_apk_sha256.strip().upper()
        if actual_apk_sha != expected_apk_sha:
            print(
                f"ERROR: Input APK SHA-256 mismatch!\n"
                f"  expected: {expected_apk_sha}\n"
                f"  actual:   {actual_apk_sha}",
                file=sys.stderr,
            )
            return 1

    expected_orig_hashes: Dict[str, str] = {
        PINNED_LIB_PATH: args.expected_lib_sha256.strip().upper(),
        PINNED_METADATA_PATH: args.expected_metadata_sha256.strip().upper(),
    }

    stripped_entries: List[str] = []
    replaced_records: List[Dict[str, object]] = []
    repaired_crcs: List[Dict[str, object]] = []
    copied_count = 0

    with zipfile.ZipFile(input_apk, "r") as src_zf:
        infos = src_zf.infolist()
        name_map = {info.filename: info for info in infos}

        # Verify original hashes of targeted pinned entries before modifying anything.
        original_entry_hashes: Dict[str, str] = {}
        if not args.skip_original_hash_check:
            for arc, exp_sha in expected_orig_hashes.items():
                if arc in replacements or (arc == PINNED_LIB_PATH and arc in name_map):
                    if arc not in name_map:
                        if arc in replacements:
                            print(f"ERROR: Target entry '{arc}' not found in input APK.", file=sys.stderr)
                            return 1
                        continue
                    actual_sha, actual_size = hash_zip_entry(src_zf, name_map[arc], args.repair_crc)
                    original_entry_hashes[arc] = actual_sha
                    if actual_sha != exp_sha:
                        print(
                            f"ERROR: Original entry SHA-256 mismatch for '{arc}'!\n"
                            f"  expected: {exp_sha}\n"
                            f"  actual:   {actual_sha} ({actual_size} bytes)",
                            file=sys.stderr,
                        )
                        return 1
                    print(f"[OK] Verified original {arc}: {actual_sha}")

        # Plan replacements and stripped signature entries.
        planned_strip = [
            info.filename for info in infos if (not args.keep_meta_inf and is_signature_entry(info.filename))
        ]
        print(f"Input APK entries: {len(infos)}")
        print(f"Replacements: {len(replacements)}")
        for arc, loc in replacements.items():
            print(f"  - {arc} <- {loc}")
        print(f"META-INF signature entries to strip: {len(planned_strip)}")

        if args.dry_run:
            target_out = output_apk or input_apk.with_name(input_apk.stem + "-patched-unsigned.apk")
            cmds = build_signing_commands(
                target_out, args.signed_apk, args.ks, args.ks_alias, args.align_4096
            )
            print("[DRY-RUN] Validation passed. No APK written.")
            if args.sign_mode == "print":
                print("\n--- Suggested signing commands (password prompted interactively) ---")
                for label, cmd in cmds.items():
                    print(f"[{label}]\n  {fmt_cmd(cmd)}")
            return 0

        assert output_apk is not None
        output_apk.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(prefix=output_apk.name + ".", suffix=".tmp", dir=str(output_apk.parent))
        os.close(fd)
        tmp_path = Path(tmp_name)
        seen_replacements = set()

        try:
            with zipfile.ZipFile(tmp_path, "w", allowZip64=True) as dst_zf:
                for info in infos:
                    if not args.keep_meta_inf and is_signature_entry(info.filename):
                        stripped_entries.append(info.filename)
                        continue
                    if info.filename in replacements:
                        local_path = replacements[info.filename]
                        new_sha, new_size, ctype = write_replacement_file(
                            dst_zf, info.filename, local_path, info
                        )
                        replaced_records.append(
                            {
                                "entry": info.filename,
                                "source_file": str(local_path),
                                "original_sha256": original_entry_hashes.get(info.filename),
                                "new_sha256": new_sha,
                                "new_bytes": new_size,
                                "compress_type": ctype,
                                "action": "replaced",
                            }
                        )
                        seen_replacements.add(info.filename)
                        continue
                    repair = copy_entry_stream(src_zf, dst_zf, info, args.repair_crc)
                    if repair is not None:
                        repaired_crcs.append(repair)
                    copied_count += 1

                # Add any replacement entries that were not already present in the input APK.
                for arc, local_path in replacements.items():
                    if arc in seen_replacements:
                        continue
                    new_sha, new_size, ctype = write_replacement_file(
                        dst_zf, arc, local_path, None
                    )
                    replaced_records.append(
                        {
                            "entry": arc,
                            "source_file": str(local_path),
                            "original_sha256": None,
                            "new_sha256": new_sha,
                            "new_bytes": new_size,
                            "compress_type": ctype,
                            "action": "added",
                        }
                    )

            os.replace(tmp_path, output_apk)
        except Exception:
            if tmp_path.exists():
                tmp_path.unlink(missing_ok=True)
            raise

    out_sha = sha256_file(output_apk)
    out_size = output_apk.stat().st_size
    print(f"[OK] Wrote unsigned rebuilt APK: {output_apk}")
    print(f"     Size: {out_size:,} bytes | SHA-256: {out_sha}")
    print(f"     Copied: {copied_count} | Replaced/Added: {len(replaced_records)} | Stripped META-INF: {len(stripped_entries)} | Repaired CRCs: {len(repaired_crcs)}")

    cmds = build_signing_commands(
        output_apk, args.signed_apk, args.ks, args.ks_alias, args.align_4096
    )

    if args.receipt:
        receipt = {
            "schema": "cfapk-rebuild-receipt-v1",
            "input_apk": str(input_apk),
            "output_apk": str(output_apk),
            "output_apk_bytes": out_size,
            "output_apk_sha256": out_sha,
            "copied_entries": copied_count,
            "stripped_meta_inf": stripped_entries,
            "replaced_entries": replaced_records,
            "repaired_crcs": repaired_crcs,
            "original_entry_hashes": original_entry_hashes,
            "signing_mode": args.sign_mode,
            "signing_commands": {k: fmt_cmd(v) for k, v in cmds.items()},
            "notes": [
                "No keystore passwords are stored in this receipt.",
                "jarsigner produces JAR/v1 signing only; Android 11+ (targetSdkVersion >= 30) may require zipalign + apksigner v2/v3 signing.",
                "Do not claim installability or gameplay fix until verified on the target device.",
            ],
        }
        args.receipt.parent.mkdir(parents=True, exist_ok=True)
        args.receipt.write_text(json.dumps(receipt, indent=2), encoding="utf-8")
        print(f"[OK] Wrote receipt: {args.receipt}")

    if args.sign_mode == "print":
        print("\n--- Suggested signing commands (password prompted interactively) ---")
        for label, cmd in cmds.items():
            print(f"[{label}]\n  {fmt_cmd(cmd)}")
        print(
            "\nNOTE: jarsigner creates JAR/v1 signatures only. On Android 11+ with "
            "targetSdkVersion >= 30, use zipalign + apksigner (v2/v3). Always keep the "
            "original APK untouched and verify before replacing an installed app."
        )
        return 0

    if args.sign_mode in ("jarsigner", "apksigner"):
        return run_interactive_signing(args.sign_mode, cmds, output_apk, args.signed_apk)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
