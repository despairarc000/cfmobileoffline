"""Static ARM32 original-byte gate for E4; no native/APK mutation."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODULE = ROOT / "knowledge-system/evidence/diagnostics/audit_fdis_e4_seams.py"
EXCERPT = ROOT / "knowledge-system/evidence/extracts/TEAM_PERCEPTION_LIFECYCLE_ARM.txt"
spec = importlib.util.spec_from_file_location("audit_fdis_e4_seams", MODULE)
audit_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit_module)


class TestFdisE4Seams(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = EXCERPT.read_text(encoding="utf-8")

    def test_exact_original_excerpt_and_three_exits(self):
        report = audit_module.audit(self.original)
        self.assertEqual([item["event"] for item in report["completed_scan_exits"]],
                         ["no_acceptance", "bot_accepted", "player_accepted"])
        self.assertEqual(report["empty_array_gate"]["skipped_flag_clear_rva"], "0x9fda10")

    def test_tampered_original_byte_rejected(self):
        self.assertIn("009fda68 bc01c4e1", self.original)
        bad = self.original.replace("009fda68 bc01c4e1", "009fda68 0000a0e1", 1)
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            audit_module.audit(bad)

    def test_missing_instruction_rejected(self):
        bad = "\n".join(line for line in self.original.splitlines()
                        if not line.startswith("009fda70 "))
        with self.assertRaisesRegex(ValueError, "noncontiguous"):
            audit_module.audit(bad)

    def test_duplicate_instruction_rejected(self):
        line = next(x for x in self.original.splitlines() if x.startswith("009fda70 "))
        bad = self.original.replace(line, line + "\n" + line, 1)
        with self.assertRaisesRegex(ValueError, "duplicate instruction"):
            audit_module.audit(bad)

    def test_branch_decoder_forward_backward(self):
        self.assertEqual(audit_module._branch_target(0x9FD914, bytes.fromhex("3e0000ea")), 0x9FDA14)
        self.assertEqual(audit_module._branch_target(0x9FDA30, bytes.fromhex("b8ffffba")), 0x9FD918)
        with self.assertRaisesRegex(ValueError, "not an ARM B/BL"):
            audit_module._branch_target(0x9FDA30, bytes.fromhex("f08bbde8"))

    def test_wrong_declared_identity_rejected(self):
        bad = self.original.replace(audit_module.ORIGINAL_NATIVE_SHA256, "0" * 64, 1)
        with self.assertRaisesRegex(ValueError, "native identity"):
            audit_module.audit(bad)


if __name__ == "__main__":
    unittest.main()
