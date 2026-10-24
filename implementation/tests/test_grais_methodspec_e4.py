"""Synthetic, read-only registration/MethodSpec candidate and refusal tests."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'knowledge-system/evidence/diagnostics'))
from audit_grais_got_reloc_e4 import AuditError, load_segments
from audit_grais_methodspec_e4 import (SOURCE_INDICES, REG_BYTES,
                                        inspect_registration, find_registrations, audit)

REG = 0x1200
SPECS = 0x2000
INSTS = 0x3F000


def fixture():
    data = bytearray(0x50000)
    data[:7] = b'\x7fELF\x01\x01\x01'
    struct.pack_into('<H', data, 18, 40)
    struct.pack_into('<I', data, 20, 1)
    struct.pack_into('<I', data, 28, 0x34)
    struct.pack_into('<HH', data, 42, 32, 1)
    struct.pack_into('<IIIIII', data, 0x34, 1, 0x100, 0x1000, 0, 0x4FF00, 0x4FF00)
    entries = ((200, 0x38000), (400, INSTS), (500, 0x39000),
               (600, 0x3A000), (0x4000, SPECS), (700, 0x3B000),
               (800, 0x3C000), (900, 0x3D000))
    for i, (count, pointer) in enumerate(entries):
        struct.pack_into('<II', data, 0x100 + REG - 0x1000 + i*8, count, pointer)
    for i, idx in enumerate(SOURCE_INDICES):
        struct.pack_into('<iii', data, 0x100 + SPECS - 0x1000 + idx*12,
                         42, -1, 100+i)
    return data


class TestGraisMethodSpecE4(unittest.TestCase):
    def test_structural_candidate_and_methodspec_rows(self):
        data = bytes(fixture())
        result = inspect_registration(data, load_segments(data), REG)
        self.assertEqual(result['method_specs_count'], 0x4000)
        self.assertEqual([r['method_definition_index'] for r in result['method_specs']], [42]*3)
        self.assertEqual([r['method_inst_index'] for r in result['method_specs']], [100, 101, 102])
        self.assertTrue(result['all_three_share_method_definition'])
        self.assertTrue(result['all_three_distinct_method_inst_index'])

    def test_find_exact_candidate(self):
        data = bytes(fixture())
        candidates, truncated = find_registrations(data, load_segments(data))
        self.assertFalse(truncated)
        self.assertEqual([r['registration_candidate_rva'] for r in candidates], ['0x1200'])

    def test_missing_methodspec_table_rejected(self):
        data = fixture()
        struct.pack_into('<I', data, 0x100 + REG - 0x1000 + 36, 0x900000)
        self.assertIsNone(inspect_registration(bytes(data), load_segments(data), REG))

    def test_insufficient_methodspec_count_rejected(self):
        data = fixture()
        struct.pack_into('<I', data, 0x100 + REG - 0x1000 + 32, max(SOURCE_INDICES))
        self.assertIsNone(inspect_registration(bytes(data), load_segments(data), REG))

    def test_out_of_range_generic_instance_rejected(self):
        data = fixture()
        off = 0x100 + SPECS - 0x1000 + SOURCE_INDICES[0]*12 + 8
        struct.pack_into('<i', data, off, 400)
        self.assertIsNone(inspect_registration(bytes(data), load_segments(data), REG))

    def test_negative_method_definition_rejected(self):
        data = fixture()
        off = 0x100 + SPECS - 0x1000 + SOURCE_INDICES[1]*12
        struct.pack_into('<i', data, off, -1)
        self.assertIsNone(inspect_registration(bytes(data), load_segments(data), REG))

    def test_all_non_generic_spec_rows_rejected(self):
        data = fixture()
        for idx in SOURCE_INDICES:
            off = 0x100 + SPECS - 0x1000 + idx*12 + 8
            struct.pack_into('<i', data, off, -1)
        self.assertIsNone(inspect_registration(bytes(data), load_segments(data), REG))

    def test_no_method_definition_equality_assumption(self):
        data = fixture()
        off = 0x100 + SPECS - 0x1000 + SOURCE_INDICES[1]*12
        struct.pack_into('<i', data, off, 99)
        result = inspect_registration(bytes(data), load_segments(data), REG)
        self.assertIsNotNone(result)
        self.assertFalse(result['all_three_share_method_definition'])

    def test_address_like_counts_rejected(self):
        data = fixture()
        # Prior original-ELF heuristic produced false candidates whose counts
        # were actually address-like words around 1.4-1.9 million.
        struct.pack_into('<I', data, 0x100 + REG - 0x1000 + 32, 1486256)
        self.assertIsNone(inspect_registration(bytes(data), load_segments(data), REG))

    def test_bad_count_rejected(self):
        data = fixture()
        struct.pack_into('<I', data, 0x100 + REG - 0x1000 + 8, 0)
        self.assertIsNone(inspect_registration(bytes(data), load_segments(data), REG))

    def test_invalid_indices_refused(self):
        data = bytes(fixture())
        with self.assertRaisesRegex(AuditError, 'invalid MethodRef'):
            find_registrations(data, load_segments(data), (1, 1, 2))
        with self.assertRaisesRegex(AuditError, 'candidate limit'):
            find_registrations(data, load_segments(data), limit=0)

    def test_candidate_limit_reports_truncation(self):
        data = fixture()
        src = 0x100 + REG - 0x1000
        dst = 0x100 + 0x1300 - 0x1000
        data[dst:dst+REG_BYTES] = data[src:src+REG_BYTES]
        results, truncated = find_registrations(bytes(data), load_segments(data), limit=1)
        self.assertTrue(truncated)
        self.assertEqual(len(results), 1)

    def test_exact_original_hash_gate(self):
        with self.assertRaisesRegex(AuditError, 'unknown native SHA'):
            audit(bytes(fixture()))

    def test_unaligned_registration_pointer_rejected(self):
        data = fixture()
        struct.pack_into('<I', data, 0x100 + REG - 0x1000 + 3*8 + 4, 0x3A001)
        self.assertIsNone(inspect_registration(bytes(data), load_segments(data), REG))

    def test_unmapped_metadata_usages_rejected(self):
        data = fixture()
        struct.pack_into('<I', data, 0x100 + REG - 0x1000 + 7*8 + 4, 0x900000)
        self.assertIsNone(inspect_registration(bytes(data), load_segments(data), REG))


    def test_zero_metadata_usages_null_pointer_is_valid(self):
        data = fixture()
        struct.pack_into('<II', data, 0x100 + REG - 0x1000 + 7*8, 0, 0)
        result = inspect_registration(bytes(data), load_segments(data), REG)
        self.assertIsNotNone(result)
        self.assertTrue(result['metadata_usages_empty'])

    def test_zero_metadata_usages_null_pointer_is_discoverable(self):
        data = fixture()
        struct.pack_into('<II', data, 0x100 + REG - 0x1000 + 7*8, 0, 0)
        results, truncated = find_registrations(bytes(data), load_segments(data))
        self.assertFalse(truncated)
        self.assertEqual([r['registration_candidate_rva'] for r in results], ['0x1200'])

    def test_nonempty_metadata_usages_null_pointer_rejected(self):
        data = fixture()
        struct.pack_into('<II', data, 0x100 + REG - 0x1000 + 7*8, 10, 0)
        self.assertIsNone(inspect_registration(bytes(data), load_segments(data), REG))

    def test_zero_metadata_usages_unmapped_nonnull_pointer_rejected(self):
        data = fixture()
        struct.pack_into('<II', data, 0x100 + REG - 0x1000 + 7*8, 0, 0x900000)
        self.assertIsNone(inspect_registration(bytes(data), load_segments(data), REG))

    def test_zero_metadata_usages_mapped_nonnull_pointer_is_valid(self):
        data = fixture()
        struct.pack_into('<II', data, 0x100 + REG - 0x1000 + 7*8, 0, 0x3D000)
        result = inspect_registration(bytes(data), load_segments(data), REG)
        self.assertIsNotNone(result)
        self.assertTrue(result['metadata_usages_empty'])

    def test_non_genuine_elf_rejected(self):
        data = fixture()
        data[0] = 0
        with self.assertRaisesRegex(AuditError, 'expected ELF32'):
            load_segments(bytes(data))


if __name__ == '__main__':
    unittest.main()
