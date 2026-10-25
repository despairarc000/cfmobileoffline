"""Pure-Python event-recorder tests; not original-ELF or Android execution."""
import ast
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODULE = ROOT / "knowledge-system/evidence/diagnostics/fdis_e4_scan_trace.py"
AUDIT = ROOT / "knowledge-system/evidence/diagnostics/audit_fdis_e4_seams.py"
REPLAY = ROOT / "knowledge-system/evidence/diagnostics/replay_team_perception_lifecycle.py"
spec = importlib.util.spec_from_file_location("fdis_e4_scan_trace", MODULE)
trace = importlib.util.module_from_spec(spec)
spec.loader.exec_module(trace)


class TestFdisCompletedScanTrace(unittest.TestCase):
    def setUp(self):
        self.rec = trace.CompletedScanTrace()

    def test_exit_table_matches_original_byte_audit(self):
        spec = importlib.util.spec_from_file_location("audit_fdis_e4_seams", AUDIT)
        audit = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(audit)
        self.assertEqual(set(trace.SCAN_EXIT_KINDS), set(audit.RETURNS))
        self.assertEqual(set(trace.SCAN_EXIT_KINDS), {
            site for site in audit.GUARDS if audit.GUARDS[site] == "f08bbde8"
        })

    def test_no_acceptance_overrides_stale_bot_flags(self):
        self.assertTrue(self.rec.observe(0x9FDA34, [1, 0], 0x200F000))
        self.assertEqual(self.rec.finish()["event"], "no_acceptance")
        self.assertEqual(self.rec.finish()["cached_flags"], [1, 0])

    def test_no_acceptance_overrides_stale_player_flags(self):
        self.rec.observe(0x9FDA34, [0, 1], 0x200F000)
        self.assertEqual(self.rec.finish()["event"], "no_acceptance")

    def test_accepted_bot_and_player_are_distinct(self):
        self.rec.observe(0x9FDA70, [1, 0], 0x2002000)
        self.assertEqual(self.rec.finish()["event"], "bot_accepted")
        self.rec.reset()
        self.rec.observe(0x9FDA84, [0, 1], 0x2008000)
        self.assertEqual(self.rec.finish()["event"], "player_accepted")

    def test_duplicate_completion_rejected(self):
        self.rec.observe(0x9FDA70, [1, 0], 0x2002000)
        with self.assertRaisesRegex(AssertionError, "multiple"):
            self.rec.observe(0x9FDA84, [0, 1], 0x2008000)

    def test_missing_completion_rejected(self):
        with self.assertRaisesRegex(AssertionError, "without a recorded exit"):
            self.rec.finish()

    def test_unrelated_instruction_does_not_complete(self):
        self.assertFalse(self.rec.observe(0x9FDA6C, [1, 0], 0x2002000))
        self.assertEqual(self.rec.count, 0)

    def test_invalid_flag_shape_rejected(self):
        with self.assertRaisesRegex(ValueError, "two cached"):
            self.rec.observe(0x9FDA34, [1], 0)
        self.assertEqual(self.rec.count, 0)

    def test_reset_prevents_cross_scan_leakage(self):
        self.rec.observe(0x9FDA70, [1, 0], 0x2002000)
        self.rec.reset()
        self.assertEqual(self.rec.count, 0)
        self.rec.observe(0x9FDA34, [1, 0], 0x2002000)
        self.assertEqual(self.rec.finish()["event"], "no_acceptance")

    def test_replay_script_compiles_without_importing_unicorn(self):
        # Only syntax/structure; full ELF replay requires Unicorn and exact native.
        source = REPLAY.read_text(encoding="utf-8")
        ast.parse(source, filename=str(REPLAY))
        self.assertIn("self.scan_trace.observe(", source)
        self.assertIn("self.scan_trace.finish()", source)


if __name__ == "__main__":
    unittest.main()
