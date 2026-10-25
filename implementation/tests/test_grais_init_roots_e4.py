"""Synthetic ELF32 ARM PT_DYNAMIC and init-array inventory/refusal tests."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'knowledge-system/evidence/diagnostics'))
from audit_grais_init_roots_e4 import AuditError, audit, inventory


def fixture(tags=None, entries=(0x1020, 0x1041), relocs=True):
    data = bytearray(0x900)
    data[:7] = b'\x7fELF\x01\x01\x01'
    struct.pack_into('<H', data, 18, 40)
    struct.pack_into('<I', data, 20, 1)
    struct.pack_into('<II', data, 28, 0x34, 0x600)
    struct.pack_into('<HH', data, 42, 32, 3)
    struct.pack_into('<HH', data, 46, 40, 2)
    struct.pack_into('<IIIIIIII', data, 0x34, 1, 0x200, 0x1000, 0, 0x100, 0x100, 5, 4)
    struct.pack_into('<IIIIIIII', data, 0x54, 1, 0x400, 0x3000, 0, 0x100, 0x100, 6, 4)
    struct.pack_into('<IIIIIIII', data, 0x74, 2, 0x400, 0x3000, 0, 0x40, 0x40, 6, 4)
    if tags is None:
        tags = [(12, 0x1000), (25, 0x3080), (27, len(entries) * 4), (0, 0)]
    for i, (tag, value) in enumerate(tags):
        struct.pack_into('<II', data, 0x400 + i * 8, tag, value)
    for i, value in enumerate(entries):
        struct.pack_into('<I', data, 0x480 + i * 4, value)
    if relocs:
        struct.pack_into('<IIIIIIIIII', data, 0x600 + 40,
                         0, 9, 0, 0, 0x700, len(entries) * 8, 0, 0, 4, 8)
        for i in range(len(entries)):
            struct.pack_into('<II', data, 0x700 + i * 8, 0x3080 + i * 4, 23)
    return bytes(data)


class TestInitRoots(unittest.TestCase):
    def test_init_and_arm_thumb_roots(self):
        r = inventory(fixture())
        self.assertEqual(r['dt_init_rva'], '0x1000')
        self.assertEqual(r['root_count'], 3)
        self.assertEqual([e['mode_hint'] for e in r['init_array_entries']], ['ARM', 'Thumb'])
        self.assertTrue(all(e['loader_relative_pointer'] for e in r['init_array_entries']))
        self.assertTrue(all(e['file_backed_executable_target'] for e in r['init_array_entries']))
        self.assertFalse(r['registration_callsite_confirmed'])

    def test_no_init_array_is_valid(self):
        r = inventory(fixture(tags=[(12, 0x1000), (0, 0)], relocs=False))
        self.assertEqual(r['root_count'], 1)
        self.assertEqual(r['init_array_entries'], [])

    def test_empty_array_valid(self):
        r = inventory(fixture(tags=[(25, 0x3080), (27, 0), (0, 0)], entries=(), relocs=False))
        self.assertEqual(r['root_count'], 0)

    def test_nonexec_entry_is_reported_not_assumed(self):
        r = inventory(fixture(entries=(0x3000,)))
        self.assertFalse(r['init_array_entries'][0]['file_backed_executable_target'])

    def test_null_entry_not_a_function(self):
        r = inventory(fixture(entries=(0,)))
        self.assertIsNone(r['init_array_entries'][0]['function_rva'])

    def test_missing_relocation_is_not_assumed(self):
        r = inventory(fixture(relocs=False))
        self.assertFalse(r['init_array_entries'][0]['loader_relative_pointer'])

    def test_unexpected_relocation_not_assumed(self):
        data = bytearray(fixture())
        struct.pack_into('<I', data, 0x704, 2)
        self.assertFalse(inventory(bytes(data))['init_array_entries'][0]['loader_relative_pointer'])

    def test_duplicate_relocation_refused(self):
        data = bytearray(fixture())
        struct.pack_into('<I', data, 0x708, 0x3080)
        with self.assertRaisesRegex(AuditError, 'duplicate init-array relocation'):
            inventory(bytes(data))

    def test_unterminated_dynamic_refused(self):
        with self.assertRaisesRegex(AuditError, 'unterminated'):
            inventory(fixture(tags=[(99, 0x1000)] * 8))

    def test_duplicate_tag_refused(self):
        with self.assertRaisesRegex(AuditError, 'duplicate watched'):
            inventory(fixture(tags=[(12, 0x1000), (12, 0x1004), (0, 0)]))

    def test_missing_array_size_refused(self):
        with self.assertRaisesRegex(AuditError, 'incomplete'):
            inventory(fixture(tags=[(25, 0x3080), (0, 0)]))

    def test_bad_array_size_refused(self):
        with self.assertRaisesRegex(AuditError, 'invalid init-array byte size'):
            inventory(fixture(tags=[(25, 0x3080), (27, 3), (0, 0)]))

    def test_nonfilebacked_array_refused(self):
        with self.assertRaisesRegex(AuditError, 'not uniquely file-backed'):
            inventory(fixture(tags=[(25, 0x3200), (27, 4), (0, 0)]))

    def test_invalid_program_header_refused(self):
        data = bytearray(fixture())
        struct.pack_into('<I', data, 0x54 + 16, 0x1000)
        with self.assertRaisesRegex(AuditError, 'invalid segment bounds'):
            inventory(bytes(data))

    def test_wrong_native_hash_refused(self):
        with self.assertRaisesRegex(AuditError, 'unknown original native SHA'):
            audit(fixture())


if __name__ == '__main__':
    unittest.main()
