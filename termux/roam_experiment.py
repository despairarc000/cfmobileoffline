#!/usr/bin/env python3
"""Create a separate signed wider-roam TEST APK from the existing basic botpatch.

The existing experimental cf_botpatch.apk lowered grAI's random destination
radius from 30 to 12. This restores radius 30 while leaving the existing
0.15 fire-timing edit unchanged. It is NOT enemy pursuit, path recovery,
a new bot controller or verified gameplay improvement.

Usage:
  python3 roam_experiment.py check ~/storage/shared/cfmobileoffline/cf_botpatch.apk
  python3 roam_experiment.py build ~/storage/shared/cfmobileoffline/cf_botpatch.apk \
      ~/storage/shared/cfmobileoffline/cf_roam30.apk

Never writes the source APK, modifies an installed game, uploads native data,
or requests ADB/root/Frida. Build requires local zip/zipalign/apksigner/keytool,
a local test-signing password, and temporary storage.
"""
from __future__ import annotations

import argparse
import getpass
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
BASIC_PATCH_SHA256 = "fc459343673783a836536b1f03400d0f62a0bc2a16e3379407c7b2cb7b5eabcd"
ORIGINAL_SHA256 = "ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e"
RADIUS_OFFSET = 0xCC9D64
RADIUS_12_A32 = bytes.fromhex("080ab2ee")   # vmov.f32 s0,#12.0
RADIUS_30_A32 = bytes.fromhex("0e0ab3ee")   # vmov.f32 s0,#30.0 (original)
FIRE_OFFSET = 0xCC961C
FIRE_015 = bytes.fromhex("9a99193e")       # original experiment's 0.15 float
TOOLS = ("zip", "zipalign", "apksigner", "keytool")
DEFAULT_INPUT = Path.home() / "storage/shared/cfmobileoffline/cf_botpatch.apk"
DEFAULT_OUTPUT = Path.home() / "storage/shared/cfmobileoffline/cf_roam30.apk"
DEFAULT_KEYSTORE = Path.home() / "cfmobileoffline-test.keystore"
KEY_ALIAS = "cfmobileoffline"


class RoamError(RuntimeError):
    pass


def sha_stream(stream, sink=None) -> str:
    digest = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(chunk)
        if sink is not None:
            sink.write(chunk)
    return digest.hexdigest()


def sha_file(path: Path) -> str:
    with path.open("rb") as src:
        return sha_stream(src)


def native_info(apk: Path, destination: Path | None = None) -> dict:
    """Only extract/read the single native library, never process APK assets."""
    if not apk.is_file():
        raise RoamError(f"Input APK does not exist: {apk}")
    try:
        with zipfile.ZipFile(apk) as archive:
            records = [item for item in archive.infolist() if item.filename == LIBRARY]
            if len(records) != 1 or records[0].is_dir():
                raise RoamError(f"Expected exactly one {LIBRARY} in input ZIP")
            record = records[0]
            with archive.open(record) as source:
                if destination is None:
                    fingerprint = sha_stream(source)
                else:
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    with destination.open("wb") as sink:
                        fingerprint = sha_stream(source, sink)
            return {
                "native_sha256": fingerprint,
                "native_bytes": record.file_size,
                "source_state": (
                    "basic_patch" if fingerprint == BASIC_PATCH_SHA256 else
                    "original" if fingerprint == ORIGINAL_SHA256 else "unknown"
                ),
            }
    except (zipfile.BadZipFile, EOFError, RuntimeError, OSError) as exc:
        raise RoamError(f"APK native inspection failed: {exc}") from exc


def require_baseline(apk: Path, destination: Path | None = None) -> dict:
    result = native_info(apk, destination)
    if result["source_state"] != "basic_patch":
        raise RoamError(
            "This test only accepts the exact known cf_botpatch.apk native build. "
            f"Found: {result['source_state']}. The ORIGINAL build already has "
            "radius 30, so changing 12->30 would not help it. Do not bypass hashes."
        )
    return result


def change_radius_only(native_file: Path, *, expected_sha: str = BASIC_PATCH_SHA256,
                       offset: int = RADIUS_OFFSET, expected: bytes = RADIUS_12_A32,
                       replacement: bytes = RADIUS_30_A32,
                       fire_guard: bool = True) -> dict:
    """Change four *known* bytes in a local extracted private native library."""
    if len(expected) != 4 or len(replacement) != 4:
        raise RoamError("Patch requires a single 4-byte ARM32 instruction")
    before = sha_file(native_file)
    if before != expected_sha:
        raise RoamError("Native SHA mismatch before change; no patch made")
    with native_file.open("r+b") as stream:
        stream.seek(offset)
        found = stream.read(4)
        if found != expected:
            raise RoamError(
                f"Unexpected radius opcode at 0x{offset:X}; no patch made"
            )
        if fire_guard:
            stream.seek(FIRE_OFFSET)
            if stream.read(4) != FIRE_015:
                raise RoamError("Existing 0.15 fire-timer edit differs; no patch made")
        stream.seek(offset)
        stream.write(replacement)
    with native_file.open("rb") as stream:
        stream.seek(offset)
        if stream.read(4) != replacement:
            raise RoamError("Radius patch verification failed")
    return {
        "before_sha256": before,
        "after_sha256": sha_file(native_file),
        "offset": f"0x{offset:X}",
        "before_opcode": expected.hex(),
        "after_opcode": replacement.hex(),
        "change": "random destination radius 12 -> 30; existing fire timing unchanged",
    }


def run_local(argv: list[str], *, cwd: Path | None = None,
              env: dict[str, str] | None = None, accept: tuple[int, ...] = (0,)):
    p = subprocess.run(argv, cwd=cwd, env=env, check=False, capture_output=True, text=True)
    if p.returncode not in accept:
        # Don't print subprocess arguments or output, which may contain
        # keystore paths, passwords or implementation-dependent diagnostics.
        raise RoamError(f"Local {Path(argv[0]).name} operation failed (exit {p.returncode})")


def required_space(source_apk: Path, native_bytes: int) -> int:
    return 2 * source_apk.stat().st_size + 2 * native_bytes + 128 * (1024 ** 2)


def preflight(source_apk: Path, output_apk: Path) -> dict:
    source_apk = source_apk.expanduser().resolve()
    output_apk = output_apk.expanduser().resolve()
    if source_apk == output_apk:
        raise RoamError("Refusing to overwrite input APK")
    if output_apk.exists():
        raise RoamError(f"Output already exists; choose a new test filename: {output_apk}")
    if not output_apk.parent.is_dir():
        raise RoamError(f"Output directory does not exist: {output_apk.parent}")
    native = require_baseline(source_apk)
    missing = [tool for tool in TOOLS if shutil.which(tool) is None]
    free = shutil.disk_usage(output_apk.parent).free
    needed = required_space(source_apk, native["native_bytes"])
    return {
        "source": str(source_apk),
        "output": str(output_apk),
        "source_state": native["source_state"],
        "native_sha256": native["native_sha256"],
        "radius_before": 12,
        "radius_after": 30,
        "fire_timing_edit": "0.15, unchanged",
        "missing_build_tools": missing,
        "scratch_needed_mib": (needed + (1 << 20) - 1) // (1 << 20),
        "scratch_available_mib": free // (1 << 20),
        "ready_to_build": not missing and free >= needed,
        "original_apk_untouched": True,
        "automatic_install": False,
        "gameplay_effect": "Unverified: changes random roam candidate radius, not navigation frequency or pursuit",
    }


def require_signing_env(password: str) -> dict[str, str]:
    if len(password) < 6:
        raise RoamError("Local test signing password must have at least 6 characters")
    env = dict(os.environ)
    env["CFPATCH_KEY_PASS"] = password
    return env


def ensure_test_keystore(path: Path, env: dict[str, str]) -> None:
    if path.exists():
        if not path.is_file():
            raise RoamError("Test keystore path is not a regular file")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    run_local([
        "keytool", "-genkeypair", "-keystore", str(path),
        "-storepass:env", "CFPATCH_KEY_PASS", "-keypass:env", "CFPATCH_KEY_PASS",
        "-alias", KEY_ALIAS, "-keyalg", "RSA", "-keysize", "2048",
        "-validity", "10000", "-dname",
        "CN=CrossFire Mobile Offline Experimental Test,O=Private Local Test"
    ], env=env)
    path.chmod(0o600)


def build(source_apk: Path, output_apk: Path, keystore: Path, password: str) -> dict:
    plan = preflight(source_apk, output_apk)
    if not plan["ready_to_build"]:
        if plan["missing_build_tools"]:
            raise RoamError("Missing local build tools: " +
                            ", ".join(plan["missing_build_tools"]))
        raise RoamError("Insufficient local temporary storage for safe APK repacking")
    source_apk = source_apk.expanduser().resolve()
    output_apk = output_apk.expanduser().resolve()
    env = require_signing_env(password)
    # Creating a test key does not install anything; never overwrite an APK.
    ensure_test_keystore(keystore.expanduser(), env)
    with tempfile.TemporaryDirectory(prefix=".cfroam-", dir=output_apk.parent) as tmp:
        work = Path(tmp)
        native_file = work / LIBRARY
        again = require_baseline(source_apk, native_file)
        if again["native_sha256"] != plan["native_sha256"]:
            raise RoamError("Source APK native fingerprint changed during build")
        patch = change_radius_only(native_file, expected_sha=plan["native_sha256"])
        unsigned = work / "unsigned.apk"
        aligned = work / "aligned.apk"
        shutil.copyfile(source_apk, unsigned)
        run_local(["zip", "-q", "-0", str(unsigned), LIBRARY], cwd=work)
        run_local([
            "zip", "-q", "-d", str(unsigned),
            "META-INF/*.SF", "META-INF/*.RSA", "META-INF/*.DSA",
            "META-INF/*.EC", "META-INF/MANIFEST.MF",
        ], accept=(0, 12))
        unsigned_native = native_info(unsigned)
        if unsigned_native["native_sha256"] != patch["after_sha256"]:
            raise RoamError("Replacement native library differs inside staged APK")
        run_local(["zipalign", "-P", "16", "-f", "4", str(unsigned), str(aligned)])
        run_local(["zipalign", "-c", "-P", "16", "4", str(aligned)])
        run_local([
            "apksigner", "sign", "--ks", str(keystore.expanduser()),
            "--ks-key-alias", KEY_ALIAS,
            "--ks-pass", "env:CFPATCH_KEY_PASS",
            "--key-pass", "env:CFPATCH_KEY_PASS", str(aligned),
        ], env=env)
        run_local(["apksigner", "verify", "--verbose", str(aligned)])
        run_local(["zipalign", "-c", "-P", "16", "4", str(aligned)])
        signed_native = native_info(aligned)
        if signed_native["native_sha256"] != patch["after_sha256"]:
            raise RoamError("Signed APK's native library differs from expected test")
        if output_apk.exists():
            raise RoamError("Output appeared during build; refusing overwrite")
        aligned.rename(output_apk)
    return {
        "output_apk": str(output_apk),
        "apk_sha256": sha_file(output_apk),
        "native_sha256": patch["after_sha256"],
        "original_native_sha256": patch["before_sha256"],
        "changed_native_instruction": patch["offset"],
        "radius_before": 12,
        "radius_after": 30,
        "fire_timing_edit": "0.15, unchanged",
        "signed_test_apk": True,
        "automatically_installed": False,
        "warning": "New signed build may conflict with installed original/package signing or existing saves. Do not uninstall existing game to try it.",
        "limitations": "Wider random destinations only; no guaranteed area crossing, path recovery, enemy pursuit or better bot tactics.",
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    inspect_parser = sub.add_parser("check", help="Read-only APK eligibility/tools/storage check")
    inspect_parser.add_argument("source", nargs="?", type=Path, default=DEFAULT_INPUT)
    inspect_parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    build_parser = sub.add_parser("build", help="Make and sign distinct roaming-test APK")
    build_parser.add_argument("source", nargs="?", type=Path, default=DEFAULT_INPUT)
    build_parser.add_argument("output", nargs="?", type=Path, default=DEFAULT_OUTPUT)
    build_parser.add_argument("--keystore", type=Path, default=DEFAULT_KEYSTORE)
    args = parser.parse_args(argv)
    try:
        if args.command == "check":
            result = preflight(args.source, args.output)
        else:
            password = getpass.getpass("Private local test keystore password: ")
            result = build(args.source, args.output, args.keystore, password)
        print(json.dumps(result, indent=2))
        return 0
    except (RoamError, OSError, ValueError) as exc:
        print(f"Roaming experiment stopped: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
