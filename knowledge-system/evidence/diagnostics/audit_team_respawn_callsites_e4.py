#!/usr/bin/env python3
"""Read-only, exact-build A32 direct-callsite encoding audit for TD/AIHP E4.

This verifies six recovered catalog edges against original instruction words.
A syntactically valid BL/BLX is NOT evidence that the callsite is reached, that
its enclosing method is identified by a full CFG, or that respawn happens live.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

ORIGINAL_SHA = 'ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sign_extend(value, bits):
    sign = 1 << (bits - 1)
    return (value ^ sign) - sign


def decode_a32_call(word, site):
    """Return direct ARM BL or ARM-to-Thumb BLX-immediate; reject B/indirect."""
    if not isinstance(word, int) or not 0 <= word <= 0xffffffff or site % 4:
        return None
    if (word >> 25) & 7 != 0b101:
        return None
    cond = word >> 28
    imm24 = word & 0xffffff
    if cond == 15:  # BLX immediate: bit 24 is the H bit, not the link bit.
        delta = sign_extend((imm24 << 2) | (((word >> 24) & 1) << 1), 26)
        target = (site + 8 + delta) & 0xffffffff
        return {'opcode': 'BLX_imm', 'target_rva': target, 'target_mode': 'Thumb',
                'condition_code': None, 'conditional': False}
    if not word & (1 << 24):
        return None  # B, not BL.
    delta = sign_extend(imm24 << 2, 26)
    target = (site + 8 + delta) & 0xffffffff
    return {'opcode': 'BL', 'target_rva': target, 'target_mode': 'ARM',
            'condition_code': cond, 'conditional': cond != 14}


def verify_sites(data, loads, edges):
    """Check catalogued sites within file-backed executable PT_LOAD segments."""
    reports = []
    for cls, method_rva, site_hex, target_hex in edges:
        method, site, expected = (int(x, 16) for x in (method_rva, site_hex, target_hex))
        require(method % 4 == 0 and site % 4 == 0 and method <= site,
                'invalid A32 source/callsite alignment or ordering')
        # A matching word cannot prove source attribution unless the method
        # entry and callsite share one unique file-backed executable mapping.
        locations = [off + site - begin for begin, end, off, executable in loads
                     if executable and begin <= method <= site and site + 4 <= end
                     and 0 <= off and off + site - begin + 4 <= len(data)]
        require(len(locations) == 1,
                'source method and callsite are not uniquely file-backed in one executable PT_LOAD')
        word = struct.unpack_from('<I', data, locations[0])[0]
        # Capture a bounded, un-interpreted A32 pre-call window for subsequent
        # argument-provenance research. Never read before the catalogued method
        # entry or outside the uniquely mapped executable segment. These words
        # are NOT a decoded CFG, register trace, or proof of runtime execution.
        context_start = max(method, site - 12 * 4)
        context_offset = locations[0] - (site - context_start)
        require(0 <= context_offset <= locations[0] and
                locations[0] + 4 <= len(data), 'pre-call context outside file-backed method')
        context_bytes = data[context_offset:locations[0] + 4]
        require(len(context_bytes) == site - context_start + 4,
                'incomplete pre-call context')
        pre_call_words = [
            {'rva': hex(rva), 'instruction_word_le': f'{struct.unpack_from("<I", data, context_offset + rva - context_start)[0]:08x}'}
            for rva in range(context_start, site, 4)
        ]
        call = decode_a32_call(word, site)
        require(call is not None, 'catalog callsite is not direct A32 BL/BLX: ' + site_hex)
        require(call['target_rva'] == expected,
                'A32 encoded target differs from catalog: ' + site_hex)
        # These six destinations are catalogued as A32 method entries.
        # BLX-immediate into Thumb is not the same control-flow edge.
        require(call['target_mode'] == 'ARM',
                'catalogued A32 target cannot be reached in Thumb mode: ' + site_hex)
        target = call['target_rva']
        # A destination in overlapping executable PT_LOAD mappings is not
        # uniquely attributable to original bytes. Fail closed rather than
        # silently accepting whichever mapping happens to appear first.
        target_locations = [off + target - begin for begin, end, off, executable in loads
                            if executable and begin <= target and target + 4 <= end
                            and 0 <= off and off + target - begin + 4 <= len(data)]
        require(bool(target_locations), 'call target not in file-backed executable PT_LOAD')
        require(len(target_locations) == 1,
                'call target ambiguously mapped by executable PT_LOADs')
        reports.append({'source_class': cls, 'catalog_method_rva': method_rva,
                        'callsite_rva': site_hex, 'instruction_word_le': f'{word:08x}',
                        'catalog_target_rva': target_hex,
                        'decoded_target_rva': hex(target),
                        'decoded_target_file_offset': hex(target_locations[0]),
                        'pre_call_context_start_rva': hex(context_start),
                        'pre_call_words': pre_call_words,
                        'pre_call_context_sha256_including_call': hashlib.sha256(context_bytes).hexdigest(),
                        'pre_call_context_is_linear_not_cfg': True, **call})
    return reports


def audit(native, catalog):
    require(hashlib.sha256(native).hexdigest() == ORIGINAL_SHA,
            'unknown original native SHA-256; refusing callsite audit')
    from audit_grais_init_roots_e4 import headers
    from audit_team_respawn_owner_e4 import EDGES, audit as audit_catalog
    catalog_result = audit_catalog(catalog)  # exact native/metadata identities and six catalog edges
    loads, _ = headers(native)  # ELF32 ARM bounds and PT_LOAD/ PT_DYNAMIC checks
    sites = verify_sites(native, loads, EDGES)
    return {'source_native_sha256': ORIGINAL_SHA,
            'source_metadata_sha256': catalog_result['source_metadata_sha256'],
            'catalog_edges_checked': catalog_result['edge_count'],
            'a32_direct_call_encodings_checked': len(sites), 'callsites': sites,
            'evidence_level': 'exact-original-A32-callsite-encoding-only',
            'method_entry_and_full_cfg_verified': False,
            'jm_false_branch_taken_verified': False,
            'id_argument_provenance_verified': False,
            'destroy_and_respawn_order_verified': False,
            'stable_target_identity_verified': False,
            'android_gameplay_verified': False,
            'native_or_apk_modified': False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('original_native', type=Path)
    p.add_argument('catalog', type=Path)
    p.add_argument('--output', type=Path, help='exclusive-create JSON report')
    args = p.parse_args()
    report = audit(args.original_native.read_bytes(),
                   json.loads(args.catalog.read_text(encoding='utf-8')))
    rendered = json.dumps(report, indent=2) + '\n'
    if args.output:
        with args.output.open('x', encoding='utf-8') as out:
            out.write(rendered)
    else:
        print(rendered, end='')


if __name__ == '__main__':
    main()
