"""Synthetic E4 argument-sequence refusal tests, not Android/Unity runtime proof."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'knowledge-system/evidence/diagnostics'))
from probe_grais_start_e4 import ProbeError
from replay_grais_cache_args_e4 import (BEGIN, END, WORDS, SITES, TYPE_FIXTURES,
                                        RESULT_FIXTURES, validate_sequence,
                                        literal_slot_rvas, validate_original)


class TestGraisCacheArgsE4(unittest.TestCase):
    def region(self, words=None):
        return struct.pack('<18I', *(WORDS if words is None else words))

    def test_original_a32_sequence_shape(self):
        self.assertTrue(validate_sequence(self.region()))
        self.assertEqual(END - BEGIN, 72)
        self.assertEqual(len(SITES), 3)

    def test_reject_tampered_literal_load(self):
        words = list(WORDS); words[0] ^= 4
        with self.assertRaisesRegex(ProbeError, 'words changed'):
            validate_sequence(self.region(words))

    def test_reject_tampered_pc_relative_load(self):
        words = list(WORDS); words[7] ^= 0x1000
        with self.assertRaises(ProbeError):
            validate_sequence(self.region(words))

    def test_reject_tampered_type_deref(self):
        words = list(WORDS); words[14] ^= 0x1000
        with self.assertRaises(ProbeError):
            validate_sequence(self.region(words))

    def test_reject_wrong_receiver(self):
        words = list(WORDS); words[15] ^= 1
        with self.assertRaises(ProbeError):
            validate_sequence(self.region(words))

    def test_reject_wrong_bl(self):
        words = list(WORDS); words[16] ^= 1
        with self.assertRaises(ProbeError):
            validate_sequence(self.region(words))

    def test_reject_wrong_store(self):
        words = list(WORDS); words[17] ^= 4
        with self.assertRaises(ProbeError):
            validate_sequence(self.region(words))

    def test_reject_truncation_and_extra(self):
        for region in (self.region()[:-4], self.region() + b'\0\0\0\0'):
            with self.assertRaises(ProbeError):
                validate_sequence(region)

    def test_pc_relative_got_slot_calculation(self):
        literals = {0xD185E4: 0x100, 0xD185E8: 0x200, 0xD185EC: 0x300}
        result = literal_slot_rvas(self.region(), lambda r: literals[r])
        self.assertEqual(result, [(0xD185E4, 0xD184C4 + 0x100),
                                  (0xD185E8, 0xD184DC + 0x200),
                                  (0xD185EC, 0xD184F4 + 0x300)])

    def test_negative_got_offsets_supported(self):
        literals = {0xD185E4: 0xFFFFF000, 0xD185E8: 0xFFFFF100,
                    0xD185EC: 0xFFFFF200}
        result = literal_slot_rvas(self.region(), lambda r: literals[r])
        self.assertEqual(result[0][1], 0xD174C4)

    def test_reject_aliased_got_slots(self):
        offsets = {0xD185E4: 0x100, 0xD185E8: 0xE8, 0xD185EC: 0xD0}
        with self.assertRaisesRegex(ProbeError, 'alias'):
            literal_slot_rvas(self.region(), lambda r: offsets[r])

    def test_reject_unaligned_got_slot(self):
        offsets = {0xD185E4: 0x101, 0xD185E8: 0x200, 0xD185EC: 0x300}
        with self.assertRaisesRegex(ProbeError, 'outside'):
            literal_slot_rvas(self.region(), lambda r: offsets[r])

    def test_reject_unknown_native(self):
        with self.assertRaisesRegex(ProbeError, 'unknown original native'):
            validate_original(self.region())

    def test_fixture_matrix_is_bounded(self):
        self.assertEqual(len(TYPE_FIXTURES), len(set(TYPE_FIXTURES)))
        self.assertEqual(len(RESULT_FIXTURES), 3)
        self.assertEqual(RESULT_FIXTURES[0], (0, 0, 0))


if __name__ == '__main__':
    unittest.main()
