"""Synthetic refusal tests for original GRais.Start entry Unicorn replay."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "knowledge-system/evidence/diagnostics"))
from probe_grais_start_e4 import ProbeError, START
from audit_grais_r4_provenance_e4 import MOV_R4_R0
from replay_grais_entry_r4_e4 import (
    SEED_RVA, END_RVA, THIS_VALUES, STACK_BASE, STACK_SIZE, STACK_POINTER,
    validate_entry, replay_entry,
)


class TestGraisEntryR4E4(unittest.TestCase):
    def test_expected_original_seed_encoding(self):
        self.assertEqual(SEED_RVA, START + 16)
        self.assertEqual(END_RVA, START + 20)
        self.assertEqual(MOV_R4_R0, 0xE1A04000)

    def test_refuse_unknown_original_native(self):
        with self.assertRaisesRegex(ProbeError, "unknown original native SHA"):
            validate_entry(b"not an ELF")

    def test_reject_unsupported_load_bias_without_unicorn(self):
        with self.assertRaisesRegex(ProbeError, "unsupported load bias"):
            replay_entry(b"", b"", 0x20000000, THIS_VALUES[0])

    def test_reject_unsupported_object_without_unicorn(self):
        with self.assertRaisesRegex(ProbeError, "unsupported this fixture"):
            replay_entry(b"", b"", 0, 0xDEADBEEF)

    def test_stack_fixture_is_bounded(self):
        self.assertTrue(STACK_BASE < STACK_POINTER < STACK_BASE + STACK_SIZE)
        self.assertEqual(len(THIS_VALUES), 3)
        self.assertEqual(len(set(THIS_VALUES)), 3)


if __name__ == "__main__":
    unittest.main()
