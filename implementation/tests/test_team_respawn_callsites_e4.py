"""Synthetic instruction/refusal checks; no original ELF or Android execution."""
import importlib.util
import hashlib
import struct
import sys
import unittest
from pathlib import Path

SCRIPT = (Path(__file__).resolve().parents[2] / 'knowledge-system' / 'evidence'
          / 'diagnostics' / 'audit_team_respawn_callsites_e4.py')
sys.path.insert(0, str(SCRIPT.parent))
spec = importlib.util.spec_from_file_location('team_respawn_callsites_e4', SCRIPT)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def bl(site, target, cond=14):
    delta = target - (site + 8)
    assert delta % 4 == 0 and -(1 << 25) <= delta < (1 << 25)
    return (cond << 28) | 0x0b000000 | ((delta >> 2) & 0xffffff)


def fixture(site=0x104, target=0x120, word=None):
    data = bytearray(0x1000)
    struct.pack_into('<I', data, site, bl(site, target) if word is None else word)
    return bytes(data), [(0, 0x1000, 0, True)], [('AIHP', '0x100', hex(site), hex(target))]


class DirectCallsites(unittest.TestCase):
    def test_forward_bl(self):
        d, loads, edges = fixture()
        report = m.verify_sites(d, loads, edges)
        self.assertEqual(report[0]['decoded_target_rva'], '0x120')
        self.assertFalse(report[0]['conditional'])

    def test_backward_bl(self):
        d, loads, edges = fixture(0x200, 0x100)
        self.assertEqual(m.verify_sites(d, loads, edges)[0]['decoded_target_rva'], '0x100')

    def test_conditional_bl_is_not_unconditional_execution(self):
        d, loads, edges = fixture(word=bl(0x104, 0x120, 1))
        self.assertTrue(m.verify_sites(d, loads, edges)[0]['conditional'])

    def test_blx_decoder_recognizes_thumb_but_arm_catalog_refuses(self):
        # BLX immediate with H=1 branches from 0x104 to 0x122.
        decoded = m.decode_a32_call(0xfb000005, 0x104)
        self.assertEqual(decoded['target_mode'], 'Thumb')
        self.assertEqual(decoded['target_rva'], 0x122)
        d, loads, edges = fixture(target=0x122, word=0xfb000005)
        with self.assertRaisesRegex(ValueError, 'Thumb mode'):
            m.verify_sites(d, loads, edges)

    def test_branch_without_link_rejected(self):
        d, loads, edges = fixture(word=0xea000005)
        with self.assertRaisesRegex(ValueError, 'not direct A32'): m.verify_sites(d, loads, edges)

    def test_wrong_target_rejected(self):
        d, loads, edges = fixture(target=0x124, word=bl(0x104, 0x120))
        with self.assertRaisesRegex(ValueError, 'differs from catalog'): m.verify_sites(d, loads, edges)

    def test_non_executable_rejected(self):
        d, loads, edges = fixture()
        with self.assertRaisesRegex(ValueError, 'not uniquely file-backed'):
            m.verify_sites(d, [(0, 0x1000, 0, False)], edges)

    def test_non_executable_target_rejected(self):
        d, loads, edges = fixture()
        with self.assertRaisesRegex(ValueError, 'target not in file-backed executable'):
            m.verify_sites(d, [(0, 0x110, 0, True), (0x110, 0x1000, 0x110, False)], edges)

    def test_target_mapping_is_unique_and_records_file_offset(self):
        d, _, edges = fixture()
        loads = [(0x100, 0x110, 0x100, True),
                 (0x120, 0x130, 0x220, True)]
        report = m.verify_sites(d, loads, edges)
        self.assertEqual(report[0]['decoded_target_file_offset'], '0x220')

    def test_duplicate_executable_target_mapping_rejected(self):
        d, _, edges = fixture()
        loads = [(0x100, 0x110, 0x100, True),
                 (0x120, 0x130, 0x120, True),
                 (0x120, 0x130, 0x220, True)]
        with self.assertRaisesRegex(ValueError, 'target ambiguously mapped'):
            m.verify_sites(d, loads, edges)

    def test_target_file_offset_out_of_bounds_rejected(self):
        d, _, edges = fixture()
        loads = [(0x100, 0x110, 0x100, True),
                 (0x120, 0x130, len(d), True)]
        with self.assertRaisesRegex(ValueError, 'target not in file-backed executable'):
            m.verify_sites(d, loads, edges)

    def test_unaligned_site_rejected(self):
        d, loads, edges = fixture()
        with self.assertRaisesRegex(ValueError, 'alignment'): m.verify_sites(d, loads, [('AIHP','0x100','0x105','0x120')])

    def test_source_method_outside_executable_mapping_rejected(self):
        d, loads, edges = fixture()
        with self.assertRaisesRegex(ValueError, 'source method and callsite'):
            m.verify_sites(d, [(0x104, 0x1000, 0x104, True)], edges)

    def test_method_and_site_split_across_segments_rejected(self):
        d, loads, edges = fixture()
        with self.assertRaisesRegex(ValueError, 'source method and callsite'):
            m.verify_sites(d, [(0x100, 0x104, 0x100, True),
                                (0x104, 0x1000, 0x104, True)], edges)

    def test_duplicate_executable_mapping_rejected(self):
        d, loads, edges = fixture()
        with self.assertRaisesRegex(ValueError, 'not uniquely'):
            m.verify_sites(d, loads + loads, edges)

    def test_segment_file_offset_out_of_bounds_rejected(self):
        d, loads, edges = fixture()
        with self.assertRaisesRegex(ValueError, 'source method and callsite'):
            m.verify_sites(d, [(0, 0x1000, len(d), True)], edges)

    def test_pre_call_window_is_bounded_to_method_entry(self):
        d, loads, edges = fixture()
        result = m.verify_sites(d, loads, edges)[0]
        self.assertEqual(result['pre_call_context_start_rva'], '0x100')
        self.assertEqual([w['rva'] for w in result['pre_call_words']], ['0x100'])
        self.assertTrue(result['pre_call_context_is_linear_not_cfg'])
        self.assertEqual(result['pre_call_context_sha256_including_call'],
                         hashlib.sha256(d[0x100:0x108]).hexdigest())

    def test_pre_call_window_caps_at_twelve_instructions(self):
        d, loads, edges = fixture(site=0x180, target=0x200)
        result = m.verify_sites(d, loads, edges)[0]
        self.assertEqual(result['pre_call_context_start_rva'], '0x150')
        self.assertEqual(len(result['pre_call_words']), 12)
        self.assertEqual(result['pre_call_words'][0]['rva'], '0x150')
        self.assertEqual(result['pre_call_words'][-1]['rva'], '0x17c')
        self.assertEqual(result['pre_call_context_sha256_including_call'],
                         hashlib.sha256(d[0x150:0x184]).hexdigest())

    def test_pre_call_context_matches_actual_little_endian_words(self):
        d, loads, edges = fixture(site=0x180, target=0x200)
        data = bytearray(d)
        struct.pack_into('<I', data, 0x17c, 0xe1a01002)
        result = m.verify_sites(bytes(data), loads, edges)[0]
        self.assertEqual(result['pre_call_words'][-1],
                         {'rva': '0x17c', 'instruction_word_le': 'e1a01002'})
        self.assertEqual(result['pre_call_context_sha256_including_call'],
                         hashlib.sha256(data[0x150:0x184]).hexdigest())

    def test_hash_guard_rejects_synthetic_elf(self):
        with self.assertRaisesRegex(ValueError, 'SHA-256'): m.audit(b'not an original ELF', {})


if __name__ == '__main__': unittest.main()
