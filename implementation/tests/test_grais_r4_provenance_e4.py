"""Synthetic regression tests for read-only E4 GRais.Start r4 provenance audit.

These fixtures are NOT original ARM execution or proof of live GRais identity.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "knowledge-system/evidence/diagnostics"))
from probe_grais_start_e4 import ProbeError, START
from audit_grais_r4_provenance_e4 import (
    ENTRY_BYTES, LAST_STORE_END, MOV_R4_R0, possible_r4_write,
    inspect_linear_provenance, summarize_words,
)


class TestGraisR4ProvenanceE4(unittest.TestCase):
    def fixture(self):
        words = [0xE1A00000] * ((LAST_STORE_END - START) // 4)
        words[2] = MOV_R4_R0
        words[10] = 0xEB000000
        return words

    def test_bounded_seed_before_first_bl(self):
        r = inspect_linear_provenance(self.fixture())
        self.assertEqual(r["entry_mov_r4_r0_candidates"], [hex(START + 8)])
        self.assertEqual(r["first_direct_bl_rva"], hex(START + 40))
        self.assertTrue(r["seed_precedes_first_direct_bl"])
        self.assertTrue(r["linear_r4_from_entry_r0_candidate"])
        self.assertFalse(r["full_cfg_proven"])
        self.assertFalse(r["runtime_this_pointer_verified"])

    def test_no_seed_fails_closed(self):
        w = self.fixture()
        w[2] = 0xE1A05000
        r = inspect_linear_provenance(w)
        self.assertFalse(r["linear_r4_from_entry_r0_candidate"])
        self.assertEqual(r["entry_mov_r4_r0_candidates"], [])

    def test_multiple_seeds_fails_closed(self):
        w = self.fixture()
        w[3] = MOV_R4_R0
        r = inspect_linear_provenance(w)
        self.assertFalse(r["linear_r4_from_entry_r0_candidate"])
        self.assertEqual(len(r["entry_mov_r4_r0_candidates"]), 2)

    def test_first_bl_before_seed_fails_closed(self):
        w = self.fixture()
        w[1] = 0xEB000000
        self.assertFalse(inspect_linear_provenance(w)["linear_r4_from_entry_r0_candidate"])

    def test_r4_writer_after_seed_fails_closed(self):
        w = self.fixture()
        w[15] = 0xE1A04001
        r = inspect_linear_provenance(w)
        self.assertFalse(r["linear_r4_from_entry_r0_candidate"])
        self.assertEqual(r["possible_r4_writes_after_seed_count"], 1)

    def test_r4_ldr_destination_detected(self):
        self.assertEqual(possible_r4_write(0xE5904000), "load_destination_r4")

    def test_r4_store_without_writeback_not_writer(self):
        self.assertIsNone(possible_r4_write(0xE584004C))

    def test_r4_base_writeback_detected(self):
        self.assertEqual(possible_r4_write(0xE5A40004), "base_writeback_r4")

    def test_r4_ldm_detected(self):
        self.assertEqual(possible_r4_write(0xE8BD0010), "block_load_r4")

    def test_bl_does_not_write_r4(self):
        self.assertIsNone(possible_r4_write(0xEBE62D97))

    def test_unknown_instruction_refuses_proof(self):
        self.assertEqual(possible_r4_write(0xEE000010), "unclassified_coprocessor")

    def test_bad_prefix_length_refused(self):
        with self.assertRaisesRegex(ProbeError, "incomplete"):
            inspect_linear_provenance(self.fixture()[:-1])

    def test_unaligned_bytes_refused(self):
        with self.assertRaisesRegex(ProbeError, "unaligned"):
            summarize_words(b"abc", START)

    def test_entry_window_does_not_claim_cfg(self):
        w = self.fixture()
        r = inspect_linear_provenance(w)
        self.assertFalse(r["full_cfg_proven"])
        self.assertFalse(r["runtime_this_pointer_verified"])
        self.assertEqual(ENTRY_BYTES, 0x90)


if __name__ == "__main__":
    unittest.main()
