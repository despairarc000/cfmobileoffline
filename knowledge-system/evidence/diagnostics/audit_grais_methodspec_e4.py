#!/usr/bin/env python3
"""Read-only, exact-build IL2CPP v27 MethodRef -> MethodSpec candidate audit.

This does not identify a managed method or Unity component. Metadata registration
is located heuristically in ELF32 data, and all candidates remain unconfirmed
until the registration call site and metadata definitions are corroborated.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from audit_grais_got_reloc_e4 import (
    ORIGINAL_SHA, AuditError, load_segments, read_rva, need,
)

SOURCE_INDICES = (0x3B4C, 0x3B7D, 0x3B84)
REG_FIELDS = ('genericClasses', 'genericInsts', 'genericMethodTable', 'types',
              'methodSpecs', 'fieldOffsets', 'typeDefinitionsSizes', 'metadataUsages')
REG_BYTES = len(REG_FIELDS) * 8
SPEC_BYTES = 12
MAX_REGISTRATIONS = 64
MAX_SPEC_COUNT = 250_000  # conservative candidate ceiling; not a proven build count


def u32(data, offset):
    return struct.unpack_from('<I', data, offset)[0]


def file_bytes(data, segments, rva, size):
    raw, storage = read_rva(data, segments, rva, size)
    need(storage == 'file', 'required evidence not file-backed')
    return raw


def inspect_registration(data, segments, rva, indices=SOURCE_INDICES):
    """Return one structurally plausible registration or None (no claims)."""
    try:
        raw = file_bytes(data, segments, rva, REG_BYTES)
        words = struct.unpack('<' + 'I' * (REG_BYTES // 4), raw)
        fields = {name: {'count': words[i * 2], 'pointer_rva': words[i * 2 + 1]}
                  for i, name in enumerate(REG_FIELDS)}
        max_index = max(indices)
        specs = fields['methodSpecs']
        insts = fields['genericInsts']
        if not (max_index < specs['count'] <= MAX_SPEC_COUNT):
            return None
        if not (0 < insts['count'] <= MAX_SPEC_COUNT):
            return None
        # metadataUsages may be absent (count=0, pointer=NULL) in generated IL2CPP.
        if not all(0 < fields[k]['count'] <= 20_000_000
                   for k in REG_FIELDS if k != 'metadataUsages'):
            return None
        if fields['metadataUsages']['count'] > 20_000_000:
            return None
        # Reject obvious address-like words misread as registration counts.
        if not all(fields[k]['count'] <= MAX_SPEC_COUNT for k in
                   ('genericClasses', 'genericInsts', 'genericMethodTable', 'types', 'methodSpecs')):
            return None
        if not all(fields[k]['pointer_rva'] % 4 == 0 for k in REG_FIELDS):
            return None
        # Never dereference NULL for an empty metadataUsages table.
        # All other pointers must be non-NULL and file-backed.
        for k in REG_FIELDS:
            entry = fields[k]
            if k == 'metadataUsages' and entry['count'] == 0 and entry['pointer_rva'] == 0:
                continue
            if entry['pointer_rva'] == 0:
                return None
            file_bytes(data, segments, entry['pointer_rva'], 4)
        # Verify table is large enough to hold the final watched entry.
        need(specs['pointer_rva'] + specs['count'] * SPEC_BYTES <= 0x100000000,
             'MethodSpec table RVA overflow')
        file_bytes(data, segments, specs['pointer_rva'] +
                   max_index * SPEC_BYTES, SPEC_BYTES)
        rows = []
        for index in indices:
            row = file_bytes(data, segments, specs['pointer_rva'] +
                             index * SPEC_BYTES, SPEC_BYTES)
            definition, klass, method = struct.unpack('<iii', row)
            if not (0 <= definition < 5_000_000 and
                    (klass == -1 or 0 <= klass < insts['count']) and
                    (method == -1 or 0 <= method < insts['count'])):
                return None
            rows.append({'methodref_source_index': hex(index),
                         'methodspec_rva': hex(specs['pointer_rva'] + index * SPEC_BYTES),
                         'method_definition_index': definition,
                         'class_inst_index': klass,
                         'method_inst_index': method})
        if not any(r['class_inst_index'] >= 0 or r['method_inst_index'] >= 0 for r in rows):
            return None
        return {
            'registration_candidate_rva': hex(rva),
            'method_specs_count': specs['count'],
            'method_specs_table_rva': hex(specs['pointer_rva']),
            'generic_insts_count': insts['count'],
            'generic_insts_table_rva': hex(insts['pointer_rva']),
            'registration_counts': {k: fields[k]['count'] for k in REG_FIELDS},
            'metadata_usages_empty': fields['metadataUsages']['count'] == 0,
            'method_specs': rows,
            'all_three_share_method_definition': len({r['method_definition_index'] for r in rows}) == 1,
            'all_three_distinct_method_inst_index': len({r['method_inst_index'] for r in rows}) == 3,
        }
    except (AuditError, struct.error, OverflowError):
        return None


def find_registrations(data, segments, indices=SOURCE_INDICES, limit=MAX_REGISTRATIONS):
    """Scan aligned file-backed PT_LOAD bytes, bounded by candidate limit."""
    need(len(indices) == 3 and len(set(indices)) == 3 and all(x >= 0 for x in indices),
         'invalid MethodRef source indices')
    need(limit > 0, 'invalid candidate limit')
    results = []
    seen = set()
    # A candidate's methodSpecsCount is the fifth count/pointer pair (offset 32).
    # Filter on that count before parsing the full registration.
    for vstart, file_end, _mem_end, fileoff in segments:
        last = file_end - REG_BYTES
        if last < vstart:
            continue
        first = vstart + (-vstart % 4)
        for rva in range(first, last + 1, 4):
            offset = fileoff + rva - vstart
            count = u32(data, offset + 32)
            if count <= max(indices) or count > MAX_SPEC_COUNT:
                continue
            if rva in seen:
                continue
            seen.add(rva)
            result = inspect_registration(data, segments, rva, indices)
            if result is not None:
                results.append(result)
                if len(results) >= limit:
                    return results, True
    return results, False


def audit(data, limit=MAX_REGISTRATIONS):
    need(hashlib.sha256(data).hexdigest() == ORIGINAL_SHA,
         'unknown native SHA-256: refuse MethodSpec analysis')
    segments = load_segments(data)
    candidates, truncated = find_registrations(data, segments, limit=limit)
    return {
        'original_native_sha256': ORIGINAL_SHA,
        'methodref_source_indices': [hex(i) for i in SOURCE_INDICES],
        'metadata_registration_candidates': candidates,
        'candidate_count': len(candidates),
        'scan_truncated': truncated,
        'registration_identity_confirmed': False,
        'generic_method_identity_confirmed': False,
        'component_type_identity_confirmed': False,
        'runtime_component_pointer_confirmed': False,
        'android_gameplay_verified': False,
        'native_or_apk_modified': False,
        'evidence': 'exact-original ELF, read-only structural candidate scan; no registration-callsite proof',
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('original', type=Path)
    parser.add_argument('--output', type=Path, help='exclusive-create JSON, existing output refused')
    parser.add_argument('--limit', type=int, default=MAX_REGISTRATIONS)
    args = parser.parse_args()
    result = audit(args.original.read_bytes(), args.limit)
    if args.output:
        with args.output.open('x', encoding='utf-8') as out:
            json.dump(result, out, indent=2)
            out.write('\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
