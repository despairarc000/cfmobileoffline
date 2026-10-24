"""Synthetic ELF32 relocation/refusal checks; no original ELF or device needed."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'knowledge-system/evidence/diagnostics'))
from audit_grais_got_reloc_e4 import (AuditError, audit, check_elf, load_segments,
                                      read_rva, parse_relocations, trace_slots, decode_metadata_usage_v27)


def synthetic(reltype=23, sym=0, duplicate=False, rela=False):
    data = bytearray(0x800)
    data[:7] = b'\x7fELF\x01\x01\x01'
    struct.pack_into('<H', data, 18, 40)
    struct.pack_into('<I', data, 20, 1)
    struct.pack_into('<I', data, 28, 0x34)
    struct.pack_into('<I', data, 32, 0x300)
    struct.pack_into('<HH', data, 42, 32, 1)
    struct.pack_into('<HH', data, 46, 40, 2)
    # PT_LOAD at RVA 0x1000; file-backed 0x200 bytes; remaining 0x100 BSS.
    struct.pack_into('<IIIIII', data, 0x34, 1, 0x100, 0x1000, 0, 0x200, 0x300)
    for i in range(3):
        struct.pack_into('<I', data, 0x100 + 0x40 + i*4, 0x1200 + i*4)
    entry = 12 if rela else 8
    count = 4 if duplicate else 3
    struct.pack_into('<IIIIII', data, 0x300 + 40 + 4, 4 if rela else 9, 0, 0,
                     0x220, entry*count, 0)
    struct.pack_into('<I', data, 0x300 + 40 + 36, entry)
    for i in range(count):
        target = 0x1040 + (i if i < 3 else 0)*4
        struct.pack_into('<II', data, 0x220 + i*entry, target, (sym<<8) | reltype)
        if rela:
            struct.pack_into('<i', data, 0x220 + i*entry + 8, 0x1200+i*4)
    return bytes(data)


WATCH = (0x1040, 0x1044, 0x1048)


class TestGraisGotRelocE4(unittest.TestCase):
    def test_v27_unresolved_methodref_token_decoding(self):
        for word, expected in ((0xc0007699, 0x3b4c),
                               (0xc00076fb, 0x3b7d),
                               (0xc0007709, 0x3b84)):
            r = decode_metadata_usage_v27(word)
            self.assertEqual(r['usage_kind'], 'MethodRef')
            self.assertEqual(r['source_index'], expected)
            self.assertTrue(r['unresolved_token_low_bit_set'])

    def test_v27_typeinfo_not_misclassified_as_methodref(self):
        r = decode_metadata_usage_v27(0x20000003)
        self.assertEqual(r['usage_kind'], 'TypeInfo')
        self.assertEqual(r['source_index'], 1)
        self.assertTrue(r['unresolved_token_low_bit_set'])
        self.assertFalse(decode_metadata_usage_v27(0xc0007698)['unresolved_token_low_bit_set'])

    def test_relocation_table_and_relative_pointer_cells(self):
        data = synthetic()
        segments = load_segments(data)
        relocs = parse_relocations(data, WATCH)
        self.assertEqual({r['type'] for r in relocs.values()}, {23})
        records, distinct = trace_slots(data, segments, relocs, WATCH)
        self.assertTrue(distinct)
        self.assertEqual([r['target_cell_storage'] for r in records], ['zero-fill']*3)
        self.assertEqual([r['target_cell_initial_word'] for r in records], ['0x0']*3)

    def test_unrelated_relocation_ignored(self):
        data = bytearray(synthetic())
        struct.pack_into('<I', data, 0x220, 0x1080)
        self.assertEqual(set(parse_relocations(bytes(data), WATCH)), {0x1044, 0x1048})

    def test_reject_duplicate_watched_slot(self):
        with self.assertRaisesRegex(AuditError, 'duplicate relocation'):
            parse_relocations(synthetic(duplicate=True), WATCH)

    def test_unknown_relocation_type_is_not_a_proven_pointer(self):
        data = synthetic(reltype=21)
        records, distinct = trace_slots(data, load_segments(data), parse_relocations(data, WATCH), WATCH)
        self.assertFalse(distinct)
        self.assertFalse(any(r['direct_relative_pointer'] for r in records))

    def test_symbol_relocation_is_not_direct_relative(self):
        data = synthetic(sym=2)
        records, distinct = trace_slots(data, load_segments(data), parse_relocations(data, WATCH), WATCH)
        self.assertFalse(distinct)
        self.assertFalse(any(r['direct_relative_pointer'] for r in records))

    def test_rela_not_treated_as_rel_addend(self):
        data = synthetic(rela=True)
        records, distinct = trace_slots(data, load_segments(data), parse_relocations(data, WATCH), WATCH)
        self.assertFalse(distinct)
        self.assertTrue(all(r['relocation']['format'] == 'RELA' for r in records))

    def test_reject_invalid_section_entry_size(self):
        data = bytearray(synthetic())
        struct.pack_into('<I', data, 0x300 + 40 + 36, 4)
        with self.assertRaisesRegex(AuditError, 'relocation table'):
            parse_relocations(bytes(data), WATCH)

    def test_reject_section_bounds(self):
        data = bytearray(synthetic())
        struct.pack_into('<I', data, 0x300 + 40 + 16, 0x7ff)
        with self.assertRaisesRegex(AuditError, 'relocation table'):
            parse_relocations(bytes(data), WATCH)

    def test_reject_unknown_arch(self):
        data = bytearray(synthetic())
        struct.pack_into('<H', data, 18, 62)
        with self.assertRaisesRegex(AuditError, 'ARM ELF'):
            check_elf(bytes(data))

    def test_reject_unknown_original_hash(self):
        with self.assertRaisesRegex(AuditError, 'unknown native SHA'):
            audit(synthetic())

    def test_file_and_zero_fill_boundaries(self):
        data = synthetic()
        segments = load_segments(data)
        self.assertEqual(read_rva(data, segments, 0x1200), (b'\x00'*4,'zero-fill'))
        with self.assertRaisesRegex(AuditError, 'crosses'):
            read_rva(data, segments, 0x11fe)
        with self.assertRaisesRegex(AuditError, 'not uniquely mapped'):
            read_rva(data, segments, 0x1400)

    def test_reject_invalid_program_header_bounds(self):
        data = bytearray(synthetic())
        struct.pack_into('<I', data, 0x34 + 16, 0x800)
        with self.assertRaisesRegex(AuditError, 'PT_LOAD bounds'):
            load_segments(bytes(data))

    def test_reject_aliasing_pointer_cells(self):
        data = bytearray(synthetic())
        struct.pack_into('<I', data, 0x100+0x44, 0x1200)
        records, distinct = trace_slots(bytes(data), load_segments(bytes(data)),
                                        parse_relocations(bytes(data), WATCH), WATCH)
        self.assertFalse(distinct)
        self.assertEqual(records[0]['target_cell_rva'], records[1]['target_cell_rva'])

    def test_reject_bad_slot_list(self):
        data = synthetic()
        with self.assertRaisesRegex(AuditError, 'invalid GOT slot list'):
            trace_slots(data, load_segments(data), {}, (0x1040, 0x1040, 0x1048))


if __name__ == '__main__':
    unittest.main()
