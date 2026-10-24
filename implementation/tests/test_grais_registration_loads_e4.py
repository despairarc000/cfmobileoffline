"""Synthetic A32 xref/refusal tests; no IL2CPP runtime claims."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'knowledge-system/evidence/diagnostics'))
from audit_grais_got_reloc_e4 import AuditError, load_segments
from audit_grais_registration_loads_e4 import (
    decode_pc_literal, decode_pc_indexed, executable_ranges,
    scan_adjacent_a32, decode_pic_add, decode_pic_load, scan_pic_a32,
    audit, SLOT_RVA,
)
from test_grais_methodspec_e4 import fixture

CODE = 0x4000
LITERAL = 0x4100


def build(offset=0, second=0xe79f0000, first=None, executable=True):
    data = fixture()
    struct.pack_into('<I', data, 0x34 + 24, 5 if executable else 4)
    w1 = 0xe59f00f8 if first is None else first
    off = 0x100 + CODE - 0x1000
    struct.pack_into('<II', data, off, w1, second)
    struct.pack_into('<I', data, 0x100 + LITERAL - 0x1000,
                     (SLOT_RVA - (CODE + 12) + offset) & 0xffffffff)
    return bytes(data)


class TestRegistrationLoads(unittest.TestCase):
    def scan(self, data, slot=SLOT_RVA):
        return scan_adjacent_a32(
            data, load_segments(data), executable_ranges(data), slot)

    def test_exact_adjacent_pc_literal_indexed_load(self):
        r = self.scan(build())
        self.assertEqual(r['candidate_count'], 1)
        self.assertEqual(r['reported'][0]['first_instruction_rva'], hex(CODE))
        self.assertEqual(r['reported'][0]['literal_rva'], hex(LITERAL))

    def test_other_slot_is_not_claimed(self):
        self.assertEqual(self.scan(build(offset=4))['candidate_count'], 0)

    def test_no_executable_segment_refused(self):
        with self.assertRaisesRegex(AuditError, 'no executable'):
            self.scan(build(executable=False))

    def test_unaligned_executable_segment_refused(self):
        data = bytearray(build())
        struct.pack_into('<I', data, 0x34 + 8, 0x1001)
        with self.assertRaisesRegex(AuditError, 'unaligned'):
            self.scan(bytes(data))

    def test_indexed_register_mismatch_not_claimed(self):
        self.assertEqual(self.scan(build(second=0xe79f0001))['candidate_count'], 0)

    def test_indexed_shift_not_claimed(self):
        self.assertEqual(self.scan(build(second=0xe79f0080))['candidate_count'], 0)

    def test_first_instruction_not_load(self):
        self.assertEqual(self.scan(build(first=0xe58f00f8))['candidate_count'], 0)

    def test_second_instruction_not_load(self):
        self.assertEqual(self.scan(build(second=0xe78f0000))['candidate_count'], 0)

    def test_different_conditions_not_claimed(self):
        self.assertEqual(self.scan(build(second=0x179f0000))['candidate_count'], 0)

    def test_negative_pc_literal(self):
        self.assertEqual(decode_pc_literal(0xe51f000c, CODE), (14, 0, CODE - 4))

    def test_negative_indexed_offset(self):
        self.assertEqual(decode_pc_indexed(0xe71f0000, 14, 0), (0, -1))

    def test_unaligned_slot_refused(self):
        with self.assertRaisesRegex(AuditError, 'invalid reporting'):
            self.scan(build(), SLOT_RVA + 1)

    def test_zero_limit_refused(self):
        data = build()
        with self.assertRaisesRegex(AuditError, 'invalid reporting'):
            scan_adjacent_a32(
                data, load_segments(data), executable_ranges(data), SLOT_RVA, 0)

    def test_original_hash_gate(self):
        with self.assertRaisesRegex(AuditError, 'unknown native SHA'):
            audit(build())



    def pic(self, add=0xe08f0000, load=0xe5901000, literal_delta=0):
        data = bytearray(build(second=add, offset=literal_delta))
        struct.pack_into('<I', data, 0x100 + CODE - 0x1000 + 8, load)
        return bytes(data)

    def pic_scan(self, data, slot=SLOT_RVA, limit=64):
        return scan_pic_a32(data, load_segments(data), executable_ranges(data), slot, limit)

    def test_pic_literal_add_base_load_positive(self):
        r = self.pic_scan(self.pic())
        self.assertEqual(r['candidate_count'], 1)
        self.assertEqual(r['reported'][0]['slot_rva'], hex(SLOT_RVA))
        self.assertEqual(r['reported'][0]['add_instruction_rva'], hex(CODE + 4))
        self.assertEqual(r['reported'][0]['load_instruction_rva'], hex(CODE + 8))

    def test_pic_separate_base_register(self):
        self.assertEqual(self.pic_scan(self.pic(add=0xe08f1000, load=0xe5912000))['candidate_count'], 1)

    def test_pic_positive_load_displacement(self):
        self.assertEqual(self.pic_scan(self.pic(load=0xe5901004, literal_delta=-4))['candidate_count'], 1)

    def test_pic_negative_load_displacement(self):
        self.assertEqual(self.pic_scan(self.pic(load=0xe5101004, literal_delta=4))['candidate_count'], 1)

    def test_pic_wrong_slot_rejected(self):
        self.assertEqual(self.pic_scan(self.pic(literal_delta=4))['candidate_count'], 0)

    def test_pic_wrong_add_register_rejected(self):
        self.assertIsNone(decode_pic_add(0xe08f0001, 14, 0))
        self.assertEqual(self.pic_scan(self.pic(add=0xe08f0001))['candidate_count'], 0)

    def test_pic_shifted_add_rejected(self):
        self.assertEqual(self.pic_scan(self.pic(add=0xe08f0080))['candidate_count'], 0)

    def test_pic_add_immediate_rejected(self):
        self.assertEqual(self.pic_scan(self.pic(add=0xe28f0000))['candidate_count'], 0)

    def test_pic_condition_mismatch_rejected(self):
        self.assertEqual(self.pic_scan(self.pic(add=0x108f0000))['candidate_count'], 0)
        self.assertEqual(self.pic_scan(self.pic(load=0x15901000))['candidate_count'], 0)

    def test_pic_writeback_or_postindex_rejected(self):
        self.assertEqual(self.pic_scan(self.pic(load=0xe5b01000))['candidate_count'], 0)
        self.assertEqual(self.pic_scan(self.pic(load=0xe4901000))['candidate_count'], 0)

    def test_pic_byte_load_and_pc_destination_rejected(self):
        self.assertEqual(self.pic_scan(self.pic(load=0xe5d01000))['candidate_count'], 0)
        self.assertEqual(self.pic_scan(self.pic(load=0xe590f000))['candidate_count'], 0)

    def test_pic_limit_and_slot_alignment_refused(self):
        with self.assertRaisesRegex(AuditError, 'invalid reporting'):
            self.pic_scan(self.pic(), limit=0)
        with self.assertRaisesRegex(AuditError, 'invalid reporting'):
            self.pic_scan(self.pic(), slot=SLOT_RVA + 1)

    def test_pic_nonexecutable_rejected(self):
        with self.assertRaisesRegex(AuditError, 'no executable'):
            self.pic_scan(self.pic()[:0] + build(executable=False))

    def test_pic_first_word_must_be_literal_load(self):
        data = bytearray(self.pic())
        struct.pack_into('<I', data, 0x100 + CODE - 0x1000, 0xe58f00f8)
        self.assertEqual(self.pic_scan(bytes(data))['candidate_count'], 0)


if __name__ == '__main__':
    unittest.main()
