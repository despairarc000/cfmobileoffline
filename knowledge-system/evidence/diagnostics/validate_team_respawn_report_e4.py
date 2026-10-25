#!/usr/bin/env python3
"""Validate the bounded TD/AIHP callsite report before publishing evidence.

This is a *report-consistency* check. It does not authenticate original ELF
bytes: the producing auditor must separately enforce the exact original SHA,
ELF mapping and recovered-catalog gates. It does not prove CFG or gameplay.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

from audit_team_respawn_callsites_e4 import ORIGINAL_SHA, decode_a32_call
from audit_team_respawn_owner_e4 import EDGES, METADATA_SHA256

HEX = re.compile(r'0x(?:0|[1-9a-f][0-9a-f]*)\Z')
WORD = re.compile(r'[0-9a-f]{8}\Z')
DIGEST = re.compile(r'[0-9a-f]{64}\Z')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def address(value, name):
    require(isinstance(value, str) and HEX.fullmatch(value), 'invalid ' + name)
    return int(value, 16)


def word_bytes(value, name):
    require(isinstance(value, str) and WORD.fullmatch(value), 'invalid ' + name)
    return bytes.fromhex(value)[::-1]


def validate(report):
    require(isinstance(report, dict), 'report must be an object')
    require(report.get('source_native_sha256') == ORIGINAL_SHA, 'original native identity mismatch')
    require(report.get('source_metadata_sha256') == METADATA_SHA256, 'original metadata identity mismatch')
    require(report.get('catalog_edges_checked') == len(EDGES) and
            report.get('a32_direct_call_encodings_checked') == len(EDGES),
            'six-edge count mismatch')
    require(report.get('evidence_level') == 'exact-original-A32-callsite-encoding-only',
            'unsupported evidence level')
    for flag in ('method_entry_and_full_cfg_verified', 'jm_false_branch_taken_verified',
                 'id_argument_provenance_verified', 'destroy_and_respawn_order_verified',
                 'stable_target_identity_verified', 'android_gameplay_verified',
                 'native_or_apk_modified'):
        require(report.get(flag) is False, 'unsupported proof claim: ' + flag)
    sites = report.get('callsites')
    require(isinstance(sites, list) and len(sites) == len(EDGES),
            'expected exactly six callsites')
    expected = {site: (cls, method, target) for cls, method, site, target in EDGES}
    require(len(expected) == len(EDGES), 'duplicate pinned catalog callsite')
    seen = set()
    for s in sites:
        require(isinstance(s, dict), 'callsite entry must be an object')
        site = s.get('callsite_rva')
        address(site, 'callsite RVA')
        require(site in expected and site not in seen, 'unknown or duplicated callsite')
        seen.add(site)
        cls, method, target = expected[site]
        require(s.get('source_class') == cls and s.get('catalog_method_rva') == method,
                'source method mismatch: ' + site)
        require(s.get('catalog_target_rva') == target and
                s.get('decoded_target_rva') == target,
                'destination mismatch: ' + site)
        target_offset = address(s.get('decoded_target_file_offset'), 'target file offset')
        require(target_offset % 4 == 0, 'unaligned target file offset')
        call_word = word_bytes(s.get('instruction_word_le'), 'call instruction word')
        decoded = decode_a32_call(int.from_bytes(call_word, 'little'), int(site, 16))
        require(decoded is not None and decoded['target_mode'] == 'ARM' and
                decoded['target_rva'] == int(target, 16),
                'instruction does not encode expected ARM call')
        for field in ('opcode', 'target_mode', 'condition_code', 'conditional'):
            require(s.get(field) == decoded[field], 'decoded call field mismatch: ' + field)
        require(s.get('target_rva') == decoded['target_rva'], 'numeric decoded target mismatch')
        start = address(s.get('pre_call_context_start_rva'), 'pre-call start')
        site_num, method_num = int(site, 16), int(method, 16)
        words = s.get('pre_call_words')
        require(isinstance(words, list) and len(words) <= 12,
                'pre-call context exceeds bound')
        require(method_num <= start <= site_num and start % 4 == 0 and
                site_num - start == len(words) * 4,
                'pre-call context outside method or noncontiguous')
        require(s.get('pre_call_context_is_linear_not_cfg') is True,
                'pre-call window must be marked non-CFG')
        raw = bytearray()
        for index, entry in enumerate(words):
            require(isinstance(entry, dict) and
                    address(entry.get('rva'), 'pre-call word RVA') == start + index * 4,
                    'pre-call instruction RVA mismatch')
            raw.extend(word_bytes(entry.get('instruction_word_le'), 'pre-call word'))
        raw.extend(call_word)
        digest = s.get('pre_call_context_sha256_including_call')
        require(isinstance(digest, str) and DIGEST.fullmatch(digest) and
                hashlib.sha256(raw).hexdigest() == digest,
                'pre-call window SHA-256 mismatch')
    require(seen == set(expected), 'missing pinned callsite')
    return {'validated_callsites': len(seen),
            'source_native_sha256': ORIGINAL_SHA,
            'report_consistency_only': True,
            'original_elf_independently_authenticated': False,
            'runtime_or_android_verified': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('report', type=Path)
    args = parser.parse_args()
    result = validate(json.loads(args.report.read_text(encoding='utf-8')))
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
