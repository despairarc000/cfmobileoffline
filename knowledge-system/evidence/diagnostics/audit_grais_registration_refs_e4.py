#!/usr/bin/env python3
"""Exact-build, read-only ELF32 ARM relocation references to a MethodSpec candidate.

A pointer relocation into a plausible registration is independent static
corroboration, NOT proof that IL2CPP initialization consumes the structure.
No original bytes are modified and no game behavior is executed.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from audit_grais_got_reloc_e4 import ORIGINAL_SHA, AuditError, load_segments, read_rva, need
from audit_grais_methodspec_e4 import inspect_registration

CANDIDATE_RVA = 0xF92FD4
EXPECTED_METHOD_DEFS = (20570, 20570, 20570)
EXPECTED_METHOD_INSTS = (1066, 1100, 1107)
R_ARM_RELATIVE = 23
MAX_REPORTED = 64


def read_file_word(data, segments, rva):
    raw, storage = read_rva(data, segments, rva, 4)
    need(storage == 'file', 'relocation target is not file-backed')
    return struct.unpack('<I', raw)[0]


def relocation_references(data, segments, target_rva):
    """Enumerate ELF section REL/RELA records with addend == target_rva.

    Only ARM R_ARM_RELATIVE with symbol index zero is a direct loader-relative
    pointer candidate. All other relocations are excluded from the direct set.
    """
    shoff = struct.unpack_from('<I', data, 32)[0]
    shentsize, shnum = struct.unpack_from('<HH', data, 46)
    need(shnum > 0 and shentsize >= 40 and
         shoff + shnum * shentsize <= len(data), 'invalid section header table')
    matches = []
    seen_targets = set()
    for section in range(shnum):
        off = shoff + section * shentsize
        kind = struct.unpack_from('<I', data, off + 4)[0]
        if kind not in (4, 9):  # SHT_RELA, SHT_REL
            continue
        table_off, table_size = struct.unpack_from('<II', data, off + 16)
        entry_size = struct.unpack_from('<I', data, off + 36)[0]
        minimum = 12 if kind == 4 else 8
        need(entry_size >= minimum and table_size % entry_size == 0 and
             table_off + table_size <= len(data), 'invalid relocation section')
        for n in range(table_size // entry_size):
            entry_off = table_off + n * entry_size
            site, info = struct.unpack_from('<II', data, entry_off)
            if (info & 255) != R_ARM_RELATIVE or (info >> 8) != 0:
                continue
            if kind == 4:
                addend = struct.unpack_from('<i', data, entry_off + 8)[0]
                if addend < 0:
                    continue
            else:
                # Ignore unrelated BSS/non-file-backed sites; they cannot
                # establish a pointer to this candidate from original bytes.
                try:
                    addend = read_file_word(data, segments, site)
                except AuditError:
                    continue
            if addend != target_rva:
                continue
            need(site % 4 == 0, 'unaligned registration pointer relocation')
            need(site not in seen_targets, 'duplicate registration pointer relocation')
            seen_targets.add(site)
            matches.append({'relocation_site_rva': hex(site),
                            'format': 'RELA' if kind == 4 else 'REL',
                            'section_index': section, 'addend_rva': hex(addend)})
    return sorted(matches, key=lambda x: int(x['relocation_site_rva'], 16))


def raw_pointer_words(data, segments, target_rva, limit=MAX_REPORTED):
    """Bounded raw word search; unrelocated matches are NOT pointer proof."""
    need(limit > 0, 'invalid raw pointer reporting limit')
    needle = struct.pack('<I', target_rva)
    seen = set()
    for vstart, file_end, _mem_end, fileoff in segments:
        buf = data[fileoff:fileoff + file_end - vstart]
        cursor = 0
        while True:
            index = buf.find(needle, cursor)
            if index < 0:
                break
            rva = vstart + index
            if rva % 4 == 0:
                seen.add(rva)
            cursor = index + 1
    sites = sorted(seen)
    return {'count': len(sites), 'reported_rvas': [hex(x) for x in sites[:limit]],
            'truncated': len(sites) > limit}


def audit(data):
    need(hashlib.sha256(data).hexdigest() == ORIGINAL_SHA,
         'unknown native SHA-256: refuse registration reference audit')
    segments = load_segments(data)
    candidate = inspect_registration(data, segments, CANDIDATE_RVA)
    need(candidate is not None, 'candidate registration layout no longer matches')
    rows = candidate['method_specs']
    need(tuple(r['method_definition_index'] for r in rows) == EXPECTED_METHOD_DEFS and
         tuple(r['method_inst_index'] for r in rows) == EXPECTED_METHOD_INSTS,
         'candidate MethodSpec rows no longer match exact-build evidence')
    references = relocation_references(data, segments, CANDIDATE_RVA)
    raw = raw_pointer_words(data, segments, CANDIDATE_RVA)
    reloc_sites = {int(r['relocation_site_rva'], 16) for r in references}
    return {
        'original_native_sha256': ORIGINAL_SHA,
        'candidate_registration_rva': hex(CANDIDATE_RVA),
        'candidate_methodspec_table_rva': candidate['method_specs_table_rva'],
        'candidate_methodspec_rows_match_prior_evidence': True,
        'relative_relocation_reference_count': len(references),
        'relative_relocation_references': references,
        'raw_word_matches': raw,
        'relocation_sites_also_present_as_raw_words':
            [hex(x) for x in sorted(reloc_sites & set(
                int(v, 16) for v in raw['reported_rvas']))],
        'registration_callsite_confirmed': False,
        'managed_method_identity_confirmed': False,
        'component_type_identity_confirmed': False,
        'android_gameplay_verified': False,
        'native_or_apk_modified': False,
        'evidence': 'hash-pinned original ELF static relocation/xref scan; callsite and runtime unverified',
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('original', type=Path)
    p.add_argument('--output', type=Path, help='exclusive-create report, existing file refused')
    args = p.parse_args()
    result = audit(args.original.read_bytes())
    if args.output:
        with args.output.open('x', encoding='utf-8') as stream:
            json.dump(result, stream, indent=2)
            stream.write('\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
