#!/usr/bin/env python3
"""Local packaging control for exactly the user-confirmed offline APK.
No gameplay change, download, install, or distribution. Requires local input.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile
import zlib

APK_SHA = "96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209"
APK_SIZE = 1062994494
BUNDLE = "assets/bin/Data/data.unity3d"
BUNDLE_SHA = "3b6c075214542e7f7b2cd80beaf6f044bccd13d97f749ea30265bbec2a079530"
OLD_CRC = 0xbdcc3e03
ACTUAL_CRC = 0x57863c9a
CHUNK = 1024 * 1024

def digest(stream):
    h = hashlib.sha256()
    while data := stream.read(CHUNK):
        h.update(data)
    return h.hexdigest()

def signature(name):
    # JAR-signing records only; do not exclude unrelated META-INF payloads.
    bits = name.upper().split("/")
    return (len(bits) == 2 and bits[0] == "META-INF"
            and (bits[1] == "MANIFEST.MF" or bits[1].endswith((".SF",".RSA",".DSA",".EC"))
                 or bits[1].startswith("SIG-")))

def entries(z):
    rows = z.infolist()
    names = [i.filename for i in rows]
    if len(names) != len(set(names)):
        raise ValueError("Duplicate ZIP entry")
    if any(i.flag_bits & 1 for i in rows):
        raise ValueError("Encrypted ZIP entry")
    return [i for i in rows if not signature(i.filename)]

def raw_stored(z, info):
    """Read only the known ZIP_STORED entry's literal bytes (stale CRC in input)."""
    z.fp.seek(info.header_offset)
    header = z.fp.read(30)
    if len(header) != 30 or header[:4] != b"PK\x03\x04":
        raise ValueError("Invalid local header")
    flags, method = struct.unpack_from("<HH", header, 6)
    crc, compressed, size, nl, el = struct.unpack_from("<IIIHH", header, 14)
    if (flags & 9 or method != zipfile.ZIP_STORED or info.compress_type != method
            or crc != info.CRC or compressed != info.compress_size
            or size != info.file_size or compressed != size):
        raise ValueError("Unexpected stored-entry metadata")
    if z.fp.read(nl) != info.filename.encode("ascii"):
        raise ValueError("Local header name mismatch")
    data_offset = info.header_offset + 30 + nl + el
    if data_offset + size > z.start_dir:
        raise ValueError("Stored entry exceeds archive payload")
    z.fp.seek(data_offset)
    remaining = size
    while remaining:
        chunk = z.fp.read(min(remaining, CHUNK))
        if not chunk:
            raise ValueError("Truncated stored entry")
        remaining -= len(chunk)
        yield chunk

def chunks(z, info, recovery=None):
    if recovery is not None and info.filename == recovery[0] and info.CRC == recovery[1]:
        if recovery[1] == recovery[2]:
            raise ValueError("Invalid recovery identity")
        h = hashlib.sha256()
        crc = 0
        for b in raw_stored(z, info):
            h.update(b)
            crc = zlib.crc32(b, crc)
            yield b
        if crc != recovery[2] or h.hexdigest() != recovery[3]:
            raise ValueError("Known stale entry did not match actual payload identity")
    else:
        with z.open(info) as inp:
            while b := inp.read(CHUNK):
                yield b

def record(z, info, recovery=None, out=None):
    h = hashlib.sha256()
    n = 0
    for b in chunks(z, info, recovery):
        h.update(b)
        n += len(b)
        if out is not None:
            out.write(b)
    if n != info.file_size:
        raise ValueError("Payload size mismatch: " + info.filename)
    return {"bytes": n, "sha256": h.hexdigest()}

def snapshot(z, recovery=None):
    return {i.filename: record(z, i, recovery) for i in entries(z)}

def rebuild(src, dst, recovery):
    # Fresh ZIP: no old signing block or unreferenced signature records retained.
    # New packaging metadata is expected; every non-signature payload is compared.
    with zipfile.ZipFile(src, "r") as zi, zipfile.ZipFile(dst, "w") as zo:
        rows = entries(zi)
        if recovery is not None:
            b = zi.getinfo(recovery[0])
            if b.CRC != recovery[1] or b.compress_type != zipfile.ZIP_STORED:
                raise ValueError("Exact stale bundle metadata required")
        expected = {}
        for old in rows:
            new = zipfile.ZipInfo(old.filename, old.date_time)
            new.compress_type = old.compress_type
            new.external_attr = old.external_attr
            new.internal_attr = old.internal_attr
            new.create_system = old.create_system
            new.file_size = old.file_size
            if new.compress_type == zipfile.ZIP_STORED:
                # Preserve ordinary 4-byte alignment for stored entries [native
                # page alignment and target Android install are separate gates].
                encoding = "ascii" if new.filename.isascii() else "utf-8"
                off = zo.fp.tell() + 30 + len(new.filename.encode(encoding))
                pad = (-off - 4) % 4
                new.extra = struct.pack("<HH", 0xd935, pad) + b"\0" * pad
            with zo.open(new, "w") as dst_entry:
                expected[old.filename] = record(zi, old, recovery, dst_entry)
    if recovery is not None and expected[recovery[0]]["sha256"] != recovery[3]:
        raise ValueError("Bundle hash mismatch")
    return expected

def verify(src_manifest, output):
    with zipfile.ZipFile(output, "r") as z:
        actual = snapshot(z)
    if actual != src_manifest:
        raise ValueError("Non-signature payload manifest mismatch")
    return len(actual)

def checked_original(path):
    if not path.is_file() or path.stat().st_size != APK_SIZE:
        raise ValueError("Original APK missing or incorrect size")
    with path.open("rb") as f:
        if digest(f) != APK_SHA:
            raise ValueError("Unsupported original APK SHA-256")
    return (BUNDLE, OLD_CRC, ACTUAL_CRC, BUNDLE_SHA)

def sign_existing_key(path, keystore, alias):
    if not shutil.which("jarsigner") or not keystore.is_file():
        raise ValueError("Existing local key and jarsigner required")
    # Ordinary local signing; password is entered interactively, never captured.
    subprocess.run(["jarsigner", "-sigalg", "SHA256withRSA", "-digestalg",
                    "SHA-256", "-keystore", str(keystore), str(path), alias], check=True)
    result = subprocess.run(["jarsigner", "-J-Duser.language=en", "-J-Duser.country=US",
                             "-verify", str(path)], check=True, capture_output=True, text=True)
    if "jar verified." not in result.stdout.lower():
        raise ValueError("JAR signature verification did not confirm success")

def run(original, output, keystore, alias):
    original, output = original.resolve(), output.absolute()
    receipt = output.with_suffix(output.suffix + ".json")
    if original == output.resolve() or os.path.lexists(output) or os.path.lexists(receipt):
        raise ValueError("Output and receipt must be new, distinct paths")
    if not output.parent.is_dir():
        raise ValueError("Output directory does not exist")
    recovery = checked_original(original)
    if shutil.disk_usage(output.parent).free < 2 * APK_SIZE + 256 * 1024**2:
        raise ValueError("Require at least 2.4 GB extra free space beside original")
    if keystore is not None and (not keystore.is_file() or not shutil.which("jarsigner")):
        raise ValueError("Existing local key and jarsigner required")
    owned = []
    try:
        with tempfile.TemporaryDirectory(prefix=".cf-control-", dir=output.parent) as t:
            temp = Path(t) / "control.apk"
            manifest = rebuild(original, temp, recovery)
            count = verify(manifest, temp)
            if keystore is not None:
                sign_existing_key(temp, keystore, alias)
                verify(manifest, temp)  # required *after* signing, too
            checked_original(original)
            with temp.open("rb") as f:
                result_hash = digest(f)
            with output.open("xb") as f:
                st = os.fstat(f.fileno())
                owned.append((output, st.st_dev, st.st_ino))
                with temp.open("rb") as r:
                    shutil.copyfileobj(r, f, CHUNK)
                f.flush()
                os.fsync(f.fileno())
            with output.open("rb") as f:
                if digest(f) != result_hash:
                    raise ValueError("Output readback hash mismatch")
            note = {"experiment":"same-gameplay packaging control",
                    "input_apk_sha256":APK_SHA, "output_apk_sha256":result_hash,
                    "non_signature_entries_verified":count, "all_non_signature_payloads_match":True,
                    "bundle_sha256":BUNDLE_SHA, "known_stale_crc_normalized":True,
                    "jar_v1_signature_verified":keystore is not None,
                    "android_install_verified":False, "android_alignment_verified":False,
                    "actual_gameplay_verified":False, "install_action":"none"}
            with receipt.open("x") as f:
                st = os.fstat(f.fileno())
                owned.append((receipt, st.st_dev, st.st_ino))
                json.dump(note, f, indent=2)
                f.write("\n")
            return note
    except BaseException:
        # Clean only files whose identity still matches ones created here.
        for path, dev, ino in reversed(owned):
            try:
                st = path.lstat()
                if (st.st_dev, st.st_ino) == (dev, ino):
                    path.unlink()
            except FileNotFoundError:
                pass
        raise

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("original", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--keystore", type=Path, help="Existing user-owned local signing key, optional")
    p.add_argument("--alias", default="cfmobileoffline")
    a = p.parse_args()
    print(json.dumps(run(a.original, a.output, a.keystore, a.alias), indent=2))

if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, zipfile.BadZipFile, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
