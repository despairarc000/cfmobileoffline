"""Synthetic ELF32 ARM relocation/xref tests; no gameplay claims."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'knowledge-system/evidence/diagnostics'))
from audit_grais_got_reloc_e4 import AuditError, load_segments
from audit_grais_registration_refs_e4 import (
    relocation_references, raw_pointer_words, audit,
)
from test_grais_methodspec_e4 import fixture, REG

SITE = 0x40000
FILE_SITE = 0x100 + SITE - 0x1000
SHOFF = 0x4F000
RELOFF = 0x4E000


def elf_with_relocations(entries, rela=False):
    data = fixture()
    struct.pack_into('<I', data, 32, SHOFF)
    struct.pack_into('<HH', data, 46, 40, 2)
    struct.pack_into('<I', data, SHOFF + 40 + 4, 4 if rela else 9)
    struct.pack_into('<II', data, SHOFF + 40 + 16, RELOFF,
                     len(entries) * (12 if rela else 8))
    struct.pack_into('<I', data, SHOFF + 40 + 36, 12 if rela else 8)
    for i, (site, info, addend) in enumerate(entries):
        off = RELOFF + i * (12 if rela else 8)
        struct.pack_into('<II', data, off, site, info)
        if rela:
            struct.pack_into('<i', data, off + 8, addend)
        else:
            struct.pack_into('<I', data, 0x100 + site - 0x1000, addend)
    return data


class TestGraisRegistrationRefsE4(unittest.TestCase):
    def test_direct_rel_relative_reference(self):
        data = bytes(elf_with_relocations([(SITE, 23, REG)]))
        matches = relocation_references(data, load_segments(data), REG)
        self.assertEqual([r['relocation_site_rva'] for r in matches], [hex(SITE)])
        self.assertEqual(matches[0]['format'], 'REL')

    def test_direct_rela_relative_reference(self):
        data = bytes(elf_with_relocations([(SITE, 23, REG)], rela=True))
        matches = relocation_references(data, load_segments(data), REG)
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0]['format'], 'RELA')

    def test_unrelated_relocation_kind_not_claimed(self):
        data = bytes(elf_with_relocations([(SITE, 2, REG)]))
        self.assertEqual(relocation_references(data, load_segments(data), REG), [])

    def test_symbolic_relative_not_claimed(self):
        data = bytes(elf_with_relocations([(SITE, (1 << 8) | 23, REG)]))
        self.assertEqual(relocation_references(data, load_segments(data), REG), [])

    def test_other_target_not_claimed(self):
        data = bytes(elf_with_relocations([(SITE, 23, REG + 4)]))
        self.assertEqual(relocation_references(data, load_segments(data), REG), [])

    def test_duplicate_pointer_relocation_refused(self):
        data = bytes(elf_with_relocations([(SITE, 23, REG), (SITE, 23, REG)]))
        with self.assertRaisesRegex(AuditError, 'duplicate'):
            relocation_references(data, load_segments(data), REG)

    def test_unaligned_pointer_relocation_refused(self):
        data = bytes(elf_with_relocations([(SITE + 1, 23, REG)]))
        with self.assertRaisesRegex(AuditError, 'unaligned'):
            relocation_references(data, load_segments(data), REG)

    def test_truncated_relocation_table_refused(self):
        data = elf_with_relocations([(SITE, 23, REG)])
        struct.pack_into('<I', data, SHOFF + 40 + 20, len(data) + 1)
        with self.assertRaisesRegex(AuditError, 'invalid relocation section'):
            relocation_references(bytes(data), load_segments(data), REG)

    def test_invalid_section_header_table_refused(self):
        data = elf_with_relocations([])
        struct.pack_into('<I', data, 32, len(data) - 10)
        with self.assertRaisesRegex(AuditError, 'invalid section header'):
            relocation_references(bytes(data), load_segments(data), REG)

    def test_raw_words_not_equated_to_relocations(self):
        data = bytes(elf_with_relocations([]))
        words = raw_pointer_words(data, load_segments(data), REG)
        self.assertGreaterEqual(words['count'], 0)
        self.assertFalse(words['truncated'])

    def test_raw_word_scan_reports_direct_site(self):
        data = bytes(elf_with_relocations([(SITE, 23, REG)]))
        words = raw_pointer_words(data, load_segments(data), REG)
        self.assertIn(hex(SITE), words['reported_rvas'])

    def test_raw_word_scan_refuses_zero_limit(self):
        data = bytes(elf_with_relocations([]))
        with self.assertRaisesRegex(AuditError, 'reporting limit'):
            raw_pointer_words(data, load_segments(data), REG, limit=0)

    def test_exact_native_sha_gate(self):
        with self.assertRaisesRegex(AuditError, 'unknown native SHA'):
            audit(bytes(elf_with_relocations([(SITE, 23, REG)])))


if __name__ == '__main__':
    unittest.main()
