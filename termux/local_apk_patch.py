#!/usr/bin/env python3
"""Inspect or patch an EXISTING local APK without downloading it again.

Only the known CrossFire Mobile Offline IL2CPP build is accepted. This utility
changes the two *existing* experimental constants; it does NOT implement the
new per-bot personality policy in native code. See integration documentation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

LIBRARY = "lib/armeabi-v7a/libil2cpp.so"
ORIGINAL_SHA256 = "ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e"
PATCHED_SHA256 = "fc459343673783a836536b1f03400d0f62a0bc2a16e3379407c7b2cb7b5eabcd"
PATCHES = (
    ("fire-timing increment", 0xCC961C, bytes.fromhex("3333b33e"), bytes.fromhex("9a99193e")),
    ("random destination radius", 0xCC9D64, bytes.fromhex("0e0ab3ee"), bytes.fromhex("080ab2ee")),
)


class PatchError(RuntimeError):
    pass


def sha256_stream(source, destination=None):
    digest = hashlib.sha256()
    while True:
        block = source.read(1 << 20)
        if not block:
            break
        digest.update(block)
        if destination is not None:
            destination.write(block)
    return digest.hexdigest()


def inspect_apk(path: Path, extracted_library: Path | None = None,
                known_original: str = ORIGINAL_SHA256,
                known_patched: str = PATCHED_SHA256) -> dict:
    """Examine ZIP directory and library SHA without unpacking any other files."""
    if not path.is_file():
        raise PatchError(f"APK not found: {path}")
    try:
        with zipfile.ZipFile(path) as archive:
            files = [x for x in archive.infolist() if x.filename == LIBRARY]
            if len(files) != 1:
                raise PatchError(f"Expected one {LIBRARY}, found {len(files)}. "
                                 "This may be a split APK or a different build.")
            info = files[0]
            if extracted_library is None:
                with archive.open(info) as stream:
                    fingerprint = sha256_stream(stream)
            else:
                extracted_library.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(info) as stream, extracted_library.open("wb") as dest:
                    fingerprint = sha256_stream(stream, dest)
    except (zipfile.BadZipFile, RuntimeError, EOFError, OSError) as exc:
        raise PatchError(f"Cannot inspect APK library: {exc}") from exc
    state = ("original" if fingerprint == known_original else
             "patched" if fingerprint == known_patched else "unknown")
    return {
        "apk": str(path), "library": LIBRARY, "library_bytes": info.file_size,
        "sha256": fingerprint, "state": state,
        "zip_stored": info.compress_type == zipfile.ZIP_STORED,
    }


def patch_extracted_library(path: Path) -> None:
    """Patch exact bytes, in place, only after SHA of original was checked."""
    with path.open("r+b") as library:
        for name, offset, old, new in PATCHES:
            library.seek(offset)
            actual = library.read(len(old))
            if actual != old:
                raise PatchError(f"{name}: expected {old.hex()} at 0x{offset:x}; "
                                 f"got {actual.hex()}. Wrong game build or prior edit.")
            library.seek(offset)
            library.write(new)


def run(argv, cwd=None, acceptable=(0,)):
    proc = subprocess.run(argv, cwd=cwd, check=False)
    if proc.returncode not in acceptable:
        raise PatchError(f"Command failed with exit {proc.returncode}: {argv[0]}")


def require_commands(names):
    absent = [name for name in names if shutil.which(name) is None]
    if absent:
        raise PatchError("Missing tools: " + ", ".join(absent) +
                         ". Add Android build-tools zipalign/apksigner to PATH.")


def build(apk: Path, output: Path, *, key_store: Path,
          key_alias: str = "cfmobileoffline",
          key_pass: str | None = None) -> dict:
    """Build independently signed APK; never modify source file or installed app."""
    apk, output = apk.expanduser().resolve(), output.expanduser().resolve()
    if apk == output:
        raise PatchError("Refusing to overwrite the original APK.")
    if output.exists():
        raise PatchError(f"Output already exists: {output}. Pick another filename.")
    require_commands(("zip", "zipalign", "apksigner", "keytool"))
    # Preflight is fast relative to a 1GB APK: only one library is streamed.
    preflight = inspect_apk(apk)
    if preflight["state"] == "patched":
        raise PatchError("APK already contains both experimental native edits. "
                         "No rebuild is needed; this is NOT the dynamic-personality patch.")
    if preflight["state"] != "original":
        raise PatchError("Unknown native SHA-256; refusing potentially unsafe offsets. "
                         "Do not bypass the build guard.")
    if not key_pass:
        raise PatchError("Set CFPATCH_KEY_PASS to a password for your local test keystore.")
    output.parent.mkdir(parents=True, exist_ok=True)
    # Copy of APK + zipalign output + library + signing overhead, on same filesystem.
    needed = 2 * apk.stat().st_size + 2 * preflight["library_bytes"] + 64 * (1 << 20)
    free = shutil.disk_usage(output.parent).free
    if free < needed:
        raise PatchError(f"Not enough free storage: need approx {needed // (1 << 20)} MiB "
                         f"of scratch space, have {free // (1 << 20)} MiB. "
                         "No new game download is needed, but local copies require space.")
    key_store = key_store.expanduser().resolve()
    if not key_store.exists():
        key_store.parent.mkdir(parents=True, exist_ok=True)
        run(["keytool", "-genkeypair", "-keystore", str(key_store),
             "-storepass", key_pass, "-keypass", key_pass, "-alias", key_alias,
             "-keyalg", "RSA", "-keysize", "2048", "-validity", "10000",
             "-dname", "CN=CrossFire Mobile Offline Local Test,O=Private Test"])
        try:
            key_store.chmod(0o600)
        except OSError:
            pass
    # Pass to apksigner through environment reference, not visible in its argv.
    os.environ["CFPATCH_KEY_PASS"] = key_pass
    with tempfile.TemporaryDirectory(prefix=".cfpatch-", dir=output.parent) as tmp:
        work = Path(tmp)
        native = work / LIBRARY
        again = inspect_apk(apk, native)
        if again["state"] != "original":
            raise PatchError("Original library changed since inspection; refusing patch.")
        patch_extracted_library(native)
        with native.open("rb") as stream:
            actual_patch_hash = sha256_stream(stream)
        if actual_patch_hash != PATCHED_SHA256:
            raise PatchError("Native patched SHA-256 differs from known tested bytes. "
                             "Refusing to build.")
        unsigned = work / "unsigned.apk"
        aligned = work / "aligned.apk"
        shutil.copy2(apk, unsigned)
        # Without -u: always replace entry, even if source timestamps differ.
        # -0 stores the .so uncompressed; zipalign will page-align it afterwards.
        run(["zip", "-q", "-0", str(unsigned), LIBRARY], cwd=work)
        # Older v1 entries must not survive resigning. Exit 12 means no matches.
        run(["zip", "-q", "-d", str(unsigned), "META-INF/*.SF",
             "META-INF/*.RSA", "META-INF/*.DSA", "META-INF/*.EC",
             "META-INF/MANIFEST.MF"], acceptable=(0, 12))
        rezip = inspect_apk(unsigned)
        if rezip["state"] != "patched":
            raise PatchError("Replacement APK does not contain expected modified native library.")
        # Android guidance: align first; sign afterwards. -P 16 aligns native .so
        # to 16 KiB page boundaries for both 4 KiB and 16 KiB systems.
        run(["zipalign", "-P", "16", "-f", "4", str(unsigned), str(aligned)])
        run(["zipalign", "-c", "-P", "16", "4", str(aligned)])
        run(["apksigner", "sign", "--ks", str(key_store),
             "--ks-key-alias", key_alias, "--ks-pass", "env:CFPATCH_KEY_PASS",
             "--key-pass", "env:CFPATCH_KEY_PASS", str(aligned)])
        run(["apksigner", "verify", "--verbose", str(aligned)])
        run(["zipalign", "-c", "-P", "16", "4", str(aligned)])
        signed = inspect_apk(aligned)
        if signed["state"] != "patched":
            raise PatchError("Native payload was changed during signing.")
        # Final output appears only after every check passes.
        aligned.replace(output)
    with output.open("rb") as stream:
        apk_sha256 = sha256_stream(stream)
    return {"input": str(apk), "output": str(output),
            "original_library_sha256": preflight["sha256"],
            "patched_library_sha256": signed["sha256"],
            "apk_sha256": apk_sha256,
            "limitations": "Only two original constants; no dynamic bot personalities installed."}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p_inspect = sub.add_parser("inspect", help="Read-only APK build fingerprint")
    p_inspect.add_argument("apk", type=Path)
    p_build = sub.add_parser("patch", help="Patch local APK copy and sign it")
    p_build.add_argument("apk", type=Path)
    p_build.add_argument("output", type=Path)
    p_build.add_argument("--keystore", type=Path,
                         default=Path.home() / "cfmobileoffline-test.keystore")
    p_build.add_argument("--key-alias", default="cfmobileoffline")
    args = parser.parse_args(argv)
    try:
        if args.command == "inspect":
            result = inspect_apk(args.apk.expanduser().resolve())
        else:
            result = build(args.apk, args.output, key_store=args.keystore,
                           key_alias=args.key_alias,
                           key_pass=os.environ.get("CFPATCH_KEY_PASS"))
        print(json.dumps(result, indent=2))
        return 0
    except (PatchError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
