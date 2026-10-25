"""Synthetic report-consistency/refusal tests; no original ELF or Android."""
import copy
import hashlib
import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DIAGNOSTICS = ROOT / 'knowledge-system' / 'evidence' / 'diagnostics'
sys.path.insert(0, str(DIAGNOSTICS))
spec = importlib.util.spec_from_file_location('validate_team_respawn_report_e4',
                                               DIAGNOSTICS / 'validate_team_respawn_report_e4.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def fixture():
    sites = []
    for cls, method, site, target in m.EDGES:
        pc, dest = int(site, 16), int(target, 16)
        delta = dest - (pc + 8)
        assert delta % 4 == 0 and -(1 << 25) <= delta < (1 << 25)
        instruction = 0xeb000000 | ((delta >> 2) & 0xffffff)
        decoded = m.decode_a32_call(instruction, pc)
        pre = b'\x00\x00\xa0\xe1'
        raw = pre + instruction.to_bytes(4, 'little')
        sites.append(dict(source_class=cls, catalog_method_rva=method,
                          callsite_rva=site, instruction_word_le=f'{instruction:08x}',
                          catalog_target_rva=target, decoded_target_rva=target,
                          decoded_target_file_offset='0x100',
                          pre_call_context_start_rva=hex(pc - 4),
                          pre_call_words=[{'rva': hex(pc - 4), 'instruction_word_le': 'e1a00000'}],
                          pre_call_context_sha256_including_call=hashlib.sha256(raw).hexdigest(),
                          pre_call_context_is_linear_not_cfg=True, **decoded))
    return dict(source_native_sha256=m.ORIGINAL_SHA,
                source_metadata_sha256=m.METADATA_SHA256,
                catalog_edges_checked=6, a32_direct_call_encodings_checked=6,
                callsites=sites, evidence_level='exact-original-A32-callsite-encoding-only',
                **{key: False for key in ('method_entry_and_full_cfg_verified',
                    'jm_false_branch_taken_verified', 'id_argument_provenance_verified',
                    'destroy_and_respawn_order_verified', 'stable_target_identity_verified',
                    'android_gameplay_verified', 'native_or_apk_modified')} )


class ReportValidation(unittest.TestCase):
    def setUp(self):
        self.r = fixture()

    def rejects(self, phrase):
        with self.assertRaisesRegex(ValueError, phrase):
            m.validate(self.r)

    def test_synthetic_six_sites(self):
        self.assertEqual(m.validate(self.r)['validated_callsites'], 6)

    def test_wrong_original_identity(self):
        self.r['source_native_sha256'] = '0' * 64
        self.rejects('native identity')

    def test_wrong_metadata_identity(self):
        self.r['source_metadata_sha256'] = '0' * 64
        self.rejects('metadata identity')

    def test_duplicate_site(self):
        self.r['callsites'][1] = copy.deepcopy(self.r['callsites'][0])
        self.rejects('duplicated callsite')

    def test_wrong_target(self):
        self.r['callsites'][0]['decoded_target_rva'] = '0x1'
        self.rejects('destination mismatch')

    def test_wrong_encoded_call(self):
        self.r['callsites'][0]['instruction_word_le'] = 'ea000000'
        self.rejects('does not encode expected')

    def test_wrong_opcode_label(self):
        self.r['callsites'][0]['opcode'] = 'BLX_imm'
        self.rejects('decoded call field mismatch')

    def test_context_digest_tamper(self):
        self.r['callsites'][0]['pre_call_words'][0]['instruction_word_le'] = 'e1a01001'
        self.rejects('SHA-256 mismatch')

    def test_context_order_tamper(self):
        self.r['callsites'][0]['pre_call_words'][0]['rva'] = '0x4'
        self.rejects('instruction RVA mismatch')

    def test_context_outside_method(self):
        self.r['callsites'][0]['pre_call_context_start_rva'] = '0x77df20'
        self.rejects('outside method')

    def test_unverified_claim_must_remain_false(self):
        self.r['stable_target_identity_verified'] = True
        self.rejects('unsupported proof claim')

    def test_noncanonical_hex_rejected(self):
        self.r['callsites'][0]['instruction_word_le'] = '0xeb000000'
        self.rejects('invalid call instruction word')

    def test_unaligned_target_offset(self):
        self.r['callsites'][0]['decoded_target_file_offset'] = '0x101'
        self.rejects('unaligned target file offset')

    def test_empty_pre_call_context_allowed(self):
        s = self.r['callsites'][0]
        s['pre_call_context_start_rva'] = s['callsite_rva']
        s['pre_call_words'] = []
        s['pre_call_context_sha256_including_call'] = hashlib.sha256(
            int(s['instruction_word_le'], 16).to_bytes(4, 'little')).hexdigest()
        self.assertEqual(m.validate(self.r)['validated_callsites'], 6)


if __name__ == '__main__':
    unittest.main()
