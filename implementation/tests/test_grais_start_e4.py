"""A32 GRais.Start field-write probe tests; synthetic bytes, not native gameplay."""
import copy
import importlib.util
import struct
import unittest
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[2] / 'knowledge-system/evidence/diagnostics/probe_grais_start_e4.py'
spec = importlib.util.spec_from_file_location('probe_grais_start_e4', SOURCE)
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)


def synthetic_elf(words, *, start=0x1000, elf_class=1, machine=40):
    code = struct.pack('<' + 'I' * len(words), *words)
    data = bytearray(0x100 + len(code))
    data[:7] = b'\x7fELF' + bytes([elf_class, 1, 1])
    struct.pack_into('<H', data, 18, machine)
    struct.pack_into('<I', data, 28, 52)
    struct.pack_into('<HH', data, 42, 32, 1)
    struct.pack_into('<IIIIII', data, 52, 1, 0x100, start, 0, len(code), len(code))
    data[0x100:] = code
    return bytes(data)


class TestGraisStartE4(unittest.TestCase):
    def test_decodes_fdis_str_positive_immediate(self):
        self.assertEqual(probe.decode_store_immediate(0xe584004c),
                         {'base_reg': 4, 'value_reg': 0, 'offset': 0x4c})

    def test_decodes_neighbor_field_stores(self):
        s = probe.scan_a32_region(struct.pack('<III', 0xe5841048, 0xe584004c, 0xe5852050), 0x1000)
        self.assertEqual([x['candidate_field'] for x in s],
                         ['GRais.cess', 'GRais.fdis', 'GRais.AIHP'])
        self.assertEqual(s[1]['rva'], '0x1004')

    def test_rejects_load_and_byte_store(self):
        self.assertIsNone(probe.decode_store_immediate(0xe594004c))
        self.assertIsNone(probe.decode_store_immediate(0xe5c4004c))

    def test_rejects_register_offset_postindex_negative_and_writeback(self):
        for word in (0xe7840000, 0xe484004c, 0xe504004c, 0xe5a4004c):
            self.assertIsNone(probe.decode_store_immediate(word))

    def test_rejects_unconditional_reserved_encoding(self):
        self.assertIsNone(probe.decode_store_immediate(0xf584004c))

    def test_bl_positive_and_negative_displacement(self):
        self.assertEqual(probe.decode_bl(0xeb000000, 0x1000), 0x1008)
        self.assertEqual(probe.decode_bl(0xebfffffe, 0x1000), 0x1000)
        self.assertIsNone(probe.decode_bl(0xea000000, 0x1000))

    def test_context_finds_nearest_prior_bl(self):
        b = struct.pack('<III', 0xeb000000, 0xe1a00000, 0xe584004c)
        result = probe.scan_a32_region(b, 0x1000)
        self.assertEqual(result[0]['nearest_prior_bl_in_window'],
                         {'rva': '0x1000', 'target': '0x1008'})

    def test_exact_elf_rva_mapping(self):
        elf = synthetic_elf([0xe584004c, 0xe1a00000])
        offset, region = probe.elf_rva_region(elf, 0x1000, 0x1008)
        self.assertEqual(offset, 0x100)
        self.assertEqual(region, struct.pack('<II', 0xe584004c, 0xe1a00000))

    def test_elf_refuses_wrong_architecture_and_outside_segment(self):
        for args in ({'machine': 62}, {'elf_class': 2}):
            with self.assertRaises(probe.ProbeError):
                probe.elf_rva_region(synthetic_elf([0xe584004c], **args), 0x1000, 0x1004)
        with self.assertRaisesRegex(probe.ProbeError, 'not in exactly one'):
            probe.elf_rva_region(synthetic_elf([0xe584004c]), 0x1000, 0x1008)

    def test_bad_program_header_bounds_refused(self):
        elf = bytearray(synthetic_elf([0xe584004c]))
        struct.pack_into('<I', elf, 52 + 4, 0xfffffff0)
        with self.assertRaisesRegex(probe.ProbeError, 'file bounds'):
            probe.elf_rva_region(bytes(elf), 0x1000, 0x1004)

    def test_recovered_catalog_layout_gate(self):
        catalog = {'source_native_sha256': probe.ORIGINAL_NATIVE,
                   'source_metadata_sha256': probe.ORIGINAL_METADATA,
                   'classes': [{'class': 'GRais', 'fields_generated_metadata': [
                       'private cess cess; // 0x48', 'private fdis fdis; // 0x4C',
                       'private AIHP AIHP; // 0x50'],
                       'methods': [{'rva': hex(probe.START),
                                    'declaration': 'private void Start() { }'}]}]}
        probe.verify_catalog(catalog)
        changed = copy.deepcopy(catalog)
        changed['classes'][0]['fields_generated_metadata'].pop()
        with self.assertRaisesRegex(probe.ProbeError, 'layout changed'):
            probe.verify_catalog(changed)
        changed = copy.deepcopy(catalog)
        changed['classes'][0]['methods'][0]['rva'] = '0xdead'
        with self.assertRaisesRegex(probe.ProbeError, 'RVA changed'):
            probe.verify_catalog(changed)
        changed = copy.deepcopy(catalog)
        changed['source_native_sha256'] = '0' * 64
        with self.assertRaisesRegex(probe.ProbeError, 'native SHA mismatch'):
            probe.verify_catalog(changed)

    def test_unknown_elf_refused_before_any_scan(self):
        catalog = {'source_native_sha256': probe.ORIGINAL_NATIVE,
                   'source_metadata_sha256': probe.ORIGINAL_METADATA,
                   'classes': [{'class': 'GRais', 'fields_generated_metadata': [
                       'private cess cess; // 0x48', 'private fdis fdis; // 0x4C',
                       'private AIHP AIHP; // 0x50'],
                       'methods': [{'rva': hex(probe.START),
                                    'declaration': 'private void Start() { }'}]}]}
        with self.assertRaisesRegex(probe.ProbeError, 'original native SHA mismatch'):
            probe.analyze(synthetic_elf([0xe584004c]), catalog)


if __name__ == '__main__':
    unittest.main()
