"""Build/run native E4 sensor-contract tests; no original APK/native is needed.

This verifies a standalone C policy component, NOT a Unity hook or game result.
"""
import shutil
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
NATIVE = HERE.parent / "native"
SOURCE = NATIVE / "team_sensor_freshness_e4.c"
HARNESS = HERE / "test_team_sensor_freshness_e4.c"


class TestTeamSensorFreshnessE4(unittest.TestCase):
    def test_native_host_contract(self):
        cc = shutil.which("cc")
        if not cc:
            self.skipTest("C compiler unavailable")
        with tempfile.TemporaryDirectory() as td:
            exe = Path(td) / "test-e4"
            subprocess.run(
                [cc, "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror",
                 "-pedantic", str(SOURCE), str(HARNESS), "-o", str(exe)],
                check=True, capture_output=True, text=True,
            )
            result = subprocess.run([str(exe)], check=True, capture_output=True, text=True)
            self.assertIn("PASS (host contract only)", result.stdout)

    def test_freestanding_arm32_compilation(self):
        clang = shutil.which("clang")
        if not clang:
            self.skipTest("Clang cross-compiler unavailable")
        with tempfile.TemporaryDirectory() as td:
            obj = Path(td) / "sensor.o"
            subprocess.run(
                [clang, "--target=armv7-none-eabi", "-march=armv7-a", "-marm",
                 "-mfloat-abi=softfp", "-ffreestanding", "-fno-builtin", "-O2",
                 "-Wall", "-Wextra", "-Werror", "-c", str(SOURCE), "-o", str(obj)],
                check=True, capture_output=True, text=True,
            )
            header = obj.read_bytes()[:20]
            self.assertEqual(header[:4], b"\x7fELF")
            self.assertEqual(header[4:6], b"\x01\x01")  # 32-bit little endian
            self.assertEqual(struct.unpack_from("<H", header, 18)[0], 40)  # EM_ARM


if __name__ == "__main__":
    unittest.main()
