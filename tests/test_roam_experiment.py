"""Synthetic offline tests: no private APK, keystore, runtime or Android tools used."""
from __future__ import annotations

import hashlib
import importlib.util
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "roam_experiment", ROOT / "termux" / "roam_experiment.py"
)
roam = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(roam)


def fake_native():
    data = bytearray(roam.RADIUS_OFFSET + 4)
    data[roam.FIRE_OFFSET:roam.FIRE_OFFSET + 4] = roam.FIRE_015
    data[roam.RADIUS_OFFSET:roam.RADIUS_OFFSET + 4] = roam.RADIUS_12_A32
    return bytes(data)


class RoamingVariantTests(unittest.TestCase):
    def test_instruction_bytes_are_exact_existing_known_variants(self):
        self.assertEqual(roam.RADIUS_12_A32.hex(), "080ab2ee")
        self.assertEqual(roam.RADIUS_30_A32.hex(), "0e0ab3ee")
        self.assertEqual(roam.RADIUS_OFFSET, 0xCC9D64)

    def test_mutates_one_instruction_and_leaves_fire_byte_unchanged(self):
        original = fake_native()
        with tempfile.TemporaryDirectory() as td:
            native = Path(td) / "native.so"
            native.write_bytes(original)
            manifest = roam.change_radius_only(
                native, expected_sha=hashlib.sha256(original).hexdigest())
            result = native.read_bytes()
            self.assertEqual(len(original), len(result))
            self.assertEqual(result[roam.RADIUS_OFFSET:roam.RADIUS_OFFSET + 4],
                             roam.RADIUS_30_A32)
            self.assertEqual(result[roam.FIRE_OFFSET:roam.FIRE_OFFSET + 4],
                             roam.FIRE_015)
            changed = [
                idx for idx, (a, b) in enumerate(zip(original, result)) if a != b
            ]
            self.assertEqual(changed, [roam.RADIUS_OFFSET, roam.RADIUS_OFFSET + 2])
            self.assertNotEqual(manifest["before_sha256"], manifest["after_sha256"])

    def test_rejects_mismatch_before_modification(self):
        original = fake_native()
        with tempfile.TemporaryDirectory() as td:
            native = Path(td) / "native.so"
            native.write_bytes(original)
            with self.assertRaisesRegex(roam.RoamError, "SHA mismatch"):
                roam.change_radius_only(native, expected_sha="incorrect sha")
            self.assertEqual(native.read_bytes(), original)

    def test_unknown_opcodes_refused_without_native_change(self):
        original = bytearray(fake_native())
        original[roam.RADIUS_OFFSET] ^= 0x11
        with tempfile.TemporaryDirectory() as td:
            native = Path(td) / "native.so"
            native.write_bytes(original)
            with self.assertRaisesRegex(roam.RoamError, "Unexpected radius opcode"):
                roam.change_radius_only(
                    native, expected_sha=hashlib.sha256(original).hexdigest())
            self.assertEqual(native.read_bytes(), original)

    def test_fire_timing_guard_fails_before_change(self):
        original = bytearray(fake_native())
        original[roam.FIRE_OFFSET] ^= 0x10
        with tempfile.TemporaryDirectory() as td:
            native = Path(td) / "native.so"
            native.write_bytes(original)
            with self.assertRaisesRegex(roam.RoamError, "fire-timer"):
                roam.change_radius_only(
                    native, expected_sha=hashlib.sha256(original).hexdigest())
            self.assertEqual(native.read_bytes(), original)

    def write_fixture(self, td):
        apk = Path(td) / "cf_botpatch.apk"
        native = fake_native()
        with zipfile.ZipFile(apk, "w") as z:
            z.writestr("assets/safe.asset", b"KEEP_THIS")
            z.writestr(roam.LIBRARY, native, compress_type=zipfile.ZIP_DEFLATED)
        return apk, native

    def test_check_identifies_input_and_no_original_apk_write(self):
        with tempfile.TemporaryDirectory() as td:
            source, native = self.write_fixture(td)
            target = Path(td) / "wide.apk"
            untouched = source.read_bytes()
            with mock.patch.object(roam, "BASIC_PATCH_SHA256",
                                   hashlib.sha256(native).hexdigest()):
                plan = roam.preflight(source, target)
            self.assertEqual(plan["radius_before"], 12)
            self.assertEqual(plan["radius_after"], 30)
            self.assertEqual(plan["source_state"], "basic_patch")
            self.assertFalse(plan["automatic_install"])
            self.assertEqual(source.read_bytes(), untouched)
            self.assertFalse(target.exists())

    def test_rejects_unrecognized_native_and_duplicate_library(self):
        with tempfile.TemporaryDirectory() as td:
            source, native = self.write_fixture(td)
            with self.assertRaisesRegex(roam.RoamError, "exact known"):
                roam.preflight(source, Path(td) / "wide.apk")
            with zipfile.ZipFile(source, "a") as z:
                z.writestr(roam.LIBRARY, native)
            with self.assertRaisesRegex(roam.RoamError, "exactly one"):
                roam.native_info(source)

    def test_rejects_overwrite_of_existing_test_or_source(self):
        with tempfile.TemporaryDirectory() as td:
            source, native = self.write_fixture(td)
            with self.assertRaisesRegex(roam.RoamError, "overwrite"):
                roam.preflight(source, source)
            target = Path(td) / "already.apk"
            target.write_bytes(b"test")
            with self.assertRaisesRegex(roam.RoamError, "already exists"):
                roam.preflight(source, target)

    def test_weak_signing_password_refused(self):
        with self.assertRaisesRegex(roam.RoamError, "at least 6"):
            roam.require_signing_env("weak")

    def test_packaging_changes_only_native_payload_without_install(self):
        with tempfile.TemporaryDirectory() as td:
            source, native = self.write_fixture(td)
            target = Path(td) / "wide.apk"
            key = Path(td) / "test-key"
            key.write_bytes(b"synthetic fake certificate for mocked signer")
            original_apk = source.read_bytes()
            original_sha = hashlib.sha256(native).hexdigest()
            commands = []
            real_subprocess = subprocess.run

            def fake_run(argv, cwd=None, env=None, accept=(0,)):
                commands.append(argv[0])
                if argv[0] == "zipalign":
                    if "-c" not in argv:
                        shutil.copy2(argv[-2], argv[-1])
                elif argv[0] == "apksigner":
                    pass  # does NOT sign: this is not a real installable APK
                else:
                    result = real_subprocess(
                        argv, cwd=cwd, env=env, capture_output=True, text=True)
                    if result.returncode not in accept:
                        raise roam.RoamError("mock tool failed")

            with mock.patch.object(roam, "BASIC_PATCH_SHA256", original_sha), \
                 mock.patch.object(roam, "run_local", fake_run), \
                 mock.patch.object(roam.shutil, "which", return_value="/mock/tool"):
                outcome = roam.build(source, target, key, "fixture-only-password")
            self.assertEqual(source.read_bytes(), original_apk)
            self.assertTrue(target.is_file())
            self.assertEqual(commands.count("apksigner"), 2)
            with zipfile.ZipFile(target) as z:
                self.assertEqual(z.read("assets/safe.asset"), b"KEEP_THIS")
                self.assertEqual(z.namelist().count(roam.LIBRARY), 1)
                output_lib = z.read(roam.LIBRARY)
            self.assertEqual(
                output_lib[roam.RADIUS_OFFSET:roam.RADIUS_OFFSET + 4],
                roam.RADIUS_30_A32)
            self.assertEqual(
                output_lib[roam.FIRE_OFFSET:roam.FIRE_OFFSET + 4], roam.FIRE_015)
            self.assertEqual(outcome["radius_after"], 30)
            self.assertFalse(outcome["automatically_installed"])


if __name__ == "__main__":
    unittest.main()
