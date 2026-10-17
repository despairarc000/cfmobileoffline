"""Phase 1 local-only native diagnostics using synthetic ARM ELF inside tiny APKs."""
from __future__ import annotations

import hashlib
import importlib.util
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import unittest
from unittest import mock
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "termux" / "phase1_probe.py"
TEMPLATE = ROOT / "termux" / "phase1_activity_template.js"
spec = importlib.util.spec_from_file_location("phase1_probe", PATH)
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)


def make_mock_elf() -> bytes:
    data = bytearray(0x650)
    data[:4] = b"\x7fELF"
    data[4:7] = bytes((1, 1, 1))
    struct.pack_into("<HHIIIIIHHHHHH", data, 16,
                     3, 40, 1, 0, 52, 0, 0, 52, 32, 1, 0, 0, 0)
    struct.pack_into("<IIIIIIII", data, 52,
                     1, 0x100, 0x1000, 0, 0x400, 0x400, 5, 0x1000)
    # ARM push return prologues; third one calls BP.AddAI from the Update window.
    for addr in (0x1010, 0x1090, 0x10B0, 0x10D0):
        struct.pack_into("<I", data, 0x100 + addr - 0x1000, 0xE92D4010)
    # 0x1014 BL to 0x1090: (0x1090 - (0x1014+8)) >> 2 = 29
    struct.pack_into("<I", data, 0x114, 0xEB00001D)
    return bytes(data)


def apk_fixture(folder: Path, data: bytes, duplicate: bool = False) -> Path:
    path = folder / "source.apk"
    with zipfile.ZipFile(path, "w") as out:
        out.writestr("AndroidManifest.xml", b"fixture")
        out.writestr(probe.LIBRARY, data)
        if duplicate:
            out.writestr(probe.LIBRARY, data)
    return path


class Phase1Tests(unittest.TestCase):
    def setUp(self):
        self.image = make_mock_elf()
        self.sha = hashlib.sha256(self.image).hexdigest()
        self.test_windows = {
            "grAI.Update": (0x1010, 0x40),
            "BP.AddAI": (0x1090, 0x20),
            "grAI.Start": (0x10B0, 0x20),
            "grAI.NewDestination": (0x10D0, 0x20),
        }

    def overrides(self):
        return (
            mock.patch.object(probe, "ORIGINAL_SHA", self.sha),
            mock.patch.object(probe, "WINDOWS", self.test_windows),
            mock.patch.object(probe, "RVA_NAMES",
                              {v[0]: k for k, v in self.test_windows.items()}),
        )

    def test_elf_segment_mapping_handles_nonidentical_file_and_va(self):
        load = probe.parse_elf32_arm(self.image)
        self.assertEqual(probe.map_virtual(self.image, load, 0x1010, 4),
                         bytes.fromhex("10402de9"))
        self.assertNotEqual(0x1010, 0x110)

    def test_arm_bl_target_is_computed_from_arm_pc_plus_8(self):
        region = probe.map_virtual(self.image, probe.parse_elf32_arm(self.image), 0x1010, 0x40)
        with mock.patch.object(probe, "RVA_NAMES", {0x1090: "BP.AddAI"}):
            calls = probe.arm_branch_links(region, 0x1010)
        self.assertEqual(calls, [{"site": "0x00001014", "target": "0x00001090",
                                  "known_target": "BP.AddAI"}])

    def test_known_full_library_hash_unlocks_only_fixture_offsets(self):
        with self.overrides()[0], self.overrides()[1], self.overrides()[2]:
            report, guards = probe.analyze_native(self.image, self.sha)
        self.assertEqual(report["status"], "original")
        self.assertEqual(report["elf"]["architecture"], "ARM")
        self.assertEqual(len(guards), 4)
        self.assertEqual(report["function_windows"][0]["calls_to_known_starts"][0]["known_target"],
                         "BP.AddAI")

    def test_unknown_build_does_not_map_addresses_or_create_guards(self):
        report, guards = probe.analyze_native(self.image, self.sha)
        self.assertEqual(report["status"], "unknown")
        self.assertFalse(report["safe_to_apply_saved_RVAs"])
        self.assertNotIn("function_windows", report)
        self.assertEqual(guards, [])

    def test_tiny_apk_is_streamed_without_touching_original(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            apk = apk_fixture(folder, self.image)
            original = apk.read_bytes()
            decoded, sha = probe.read_library(apk)
            self.assertEqual(sha, self.sha)
            self.assertEqual(decoded, self.image)
            self.assertEqual(apk.read_bytes(), original)

    def test_duplicate_native_entry_refused(self):
        with tempfile.TemporaryDirectory() as temp:
            apk = apk_fixture(Path(temp), self.image, duplicate=True)
            with self.assertRaises(probe.ProbeError):
                probe.read_library(apk)

    def test_unrecognized_native_refuses_guarded_js(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            apk = apk_fixture(folder, self.image)
            with self.assertRaises(probe.ProbeError):
                probe.check_apk(apk, folder / "out", render_script=True,
                                template_path=TEMPLATE)
            self.assertTrue((folder / "out" / "phase1_report.json").exists())
            self.assertFalse((folder / "out" / "phase1_activity.js").exists())

    def test_known_elf_generates_private_json_and_guarded_js(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            apk = apk_fixture(folder, self.image)
            patches = self.overrides()
            with patches[0], patches[1], patches[2]:
                result = probe.check_apk(apk, folder / "out", render_script=True,
                                         template_path=TEMPLATE)
            self.assertTrue(Path(result["report_saved_to"]).is_file())
            rendered = Path(result["guarded_script_saved_to"])
            source = rendered.read_text()
            self.assertIn("BP.AddAI", source)
            self.assertIn("grAI.Update", source)
            self.assertNotIn("const GUARDS = __GUARDS_PLACEHOLDER__;", source)
            self.assertEqual(rendered.stat().st_mode & 0o777, 0o600)
            if shutil.which("node"):
                check = subprocess.run(["node", "--check", str(rendered)],
                                       capture_output=True, text=True)
                self.assertEqual(check.returncode, 0, check.stderr)

    def test_non_arm_or_bad_program_headers_are_rejected(self):
        corrupted = bytearray(self.image)
        corrupted[18] = 0  # ARM e_machine is offset 18
        with self.assertRaises(probe.ProbeError):
            probe.parse_elf32_arm(bytes(corrupted))
        corrupted = bytearray(self.image)
        corrupted[4] = 2
        with self.assertRaises(probe.ProbeError):
            probe.parse_elf32_arm(bytes(corrupted))

    def test_does_not_map_unbacked_va(self):
        with self.assertRaises(probe.ProbeError):
            probe.map_virtual(self.image, probe.parse_elf32_arm(self.image), 0x5000, 16)

    def test_template_has_no_mutation_or_raw_pointer_logging(self):
        text = TEMPLATE.read_text()
        self.assertIn("Process.attachModuleObserver", text)
        self.assertIn("readByteArray", text)
        self.assertIn("Interceptor.attach", text)
        self.assertNotIn("Interceptor.replace", text)
        self.assertNotIn("Memory.write", text)
        self.assertNotIn("console.log(args[0])", text)


if __name__ == "__main__":
    unittest.main()
