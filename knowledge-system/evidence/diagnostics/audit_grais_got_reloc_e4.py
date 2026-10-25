#!/usr/bin/env python3
"""Read-only exact-build GRais.Start GOT relocation and lookup-prefix audit.

This follows *native address references*, not managed type identities. It never
changes the original ELF, native code, Unity objects, or an APK.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

ORIGINAL_SHA = 'ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e'
SLOTS = (0xFFEE70, 0xFFEE74, 0xFFEE78)
NAMES = ('GRais.AIHP', 'GRais.cess', 'GRais.fdis')
LOOKUP_RVA = 0x6A3B5C
LOOKUP_PREFIX_SIZE = 0x80
R_ARM_RELATIVE = 23


class AuditError(ValueError):
    pass


def need(ok, message):
    if not ok:
        raise AuditError(message)


def check_elf(data):
    need(len(data) >= 52 and data[:7] == b'\x7fELF\x01\x01\x01', 'expected ELF32 LE')
    need(struct.unpack_from('<H', data, 18)[0] == 40, 'expected ARM ELF')
    need(struct.unpack_from('<I', data, 20)[0] == 1, 'expected ELF version 1')


def load_segments(data):
    check_elf(data)
    phoff = struct.unpack_from('<I', data, 28)[0]
    entsize, count = struct.unpack_from('<HH', data, 42)
    need(count > 0 and entsize >= 32 and phoff + count * entsize <= len(data),
         'invalid program header table')
    segments = []
    for i in range(count):
        off = phoff + i * entsize
        typ, fileoff, vaddr, _paddr, filesz, memsz = struct.unpack_from('<IIIIII', data, off)
        if typ != 1:
            continue
        need(filesz <= memsz and fileoff + filesz <= len(data), 'invalid PT_LOAD bounds')
        need(vaddr + memsz <= 0x100000000, 'PT_LOAD RVA overflow')
        segments.append((vaddr, vaddr + filesz, vaddr + memsz, fileoff))
    need(segments, 'no PT_LOAD')
    return segments


def read_rva(data, segments, rva, size=4):
    need(size > 0 and rva >= 0 and rva + size <= 0x100000000, 'invalid RVA')
    matches = [s for s in segments if s[0] <= rva and rva + size <= s[2]]
    need(len(matches) == 1, 'RVA not uniquely mapped by PT_LOAD')
    vstart, file_end, mem_end, fileoff = matches[0]
    if rva + size <= file_end:
        off = fileoff + rva - vstart
        return data[off:off + size], 'file'
    if rva >= file_end:
        return bytes(size), 'zero-fill'
    raise AuditError('RVA crosses file-backed/BSS boundary')


def parse_relocations(data, watched_slots=SLOTS):
    """Parse original ELF32 ARM SHT_REL/SHT_RELA without applying any relocations."""
    check_elf(data)
    shoff = struct.unpack_from('<I', data, 32)[0]
    entsize, count = struct.unpack_from('<HH', data, 46)
    need(count > 0 and entsize >= 40 and shoff + count * entsize <= len(data),
         'missing or invalid section headers')
    found = {}
    for section in range(count):
        off = shoff + section * entsize
        typ, _flags, _addr, table_off, table_size = struct.unpack_from('<IIIII', data, off + 4)
        if typ not in (4, 9):
            continue
        entry_size = struct.unpack_from('<I', data, off + 36)[0]
        minimum = 12 if typ == 4 else 8
        need(entry_size >= minimum and table_size % entry_size == 0 and
             table_off + table_size <= len(data), 'invalid relocation table bounds')
        for j in range(table_size // entry_size):
            entry_off = table_off + j * entry_size
            target, info = struct.unpack_from('<II', data, entry_off)
            if target not in watched_slots:
                continue
            need(target not in found, 'duplicate relocation at watched GOT slot')
            rec = {'format': 'RELA' if typ == 4 else 'REL',
                   'type': info & 255, 'symbol_index': info >> 8,
                   'section_index': section}
            if typ == 4:
                rec['explicit_addend'] = struct.unpack_from('<i', data, entry_off + 8)[0]
            found[target] = rec
    return found


def decode_metadata_usage_v27(word):
    """Classify an *unresolved* IL2CPP v27 metadata usage token, not a pointer.

    Top three bits select usage kind; low bit 1 marks a token not yet replaced
    with a runtime pointer. The middle 28 bits contain the source index.
    """
    kind = (word >> 29) & 7
    names = {1: 'TypeInfo', 2: 'Il2CppType', 3: 'MethodDef',
             4: 'FieldInfo', 5: 'StringLiteral', 6: 'MethodRef', 7: 'FieldRva'}
    return {'usage_kind': names.get(kind, 'Invalid'),
            'usage_tag': kind,
            'source_index': (word & 0x1FFFFFFE) >> 1,
            'unresolved_token_low_bit_set': bool(word & 1)}


def trace_slots(data, segments, relocations, slots=SLOTS):
    need(len(slots) == 3 and len(set(slots)) == 3, 'invalid GOT slot list')
    records = []
    for name, slot in zip(NAMES, slots):
        raw, source = read_rva(data, segments, slot)
        need(source == 'file', 'GOT slot must be file-backed')
        value = struct.unpack('<I', raw)[0]
        reloc = relocations.get(slot)
        relative = bool(reloc and reloc['format'] == 'REL' and
                        reloc['type'] == R_ARM_RELATIVE and reloc['symbol_index'] == 0)
        record = {'field_candidate': name, 'got_slot_rva': hex(slot),
                  'raw_slot_word': hex(value), 'relocation': reloc,
                  'direct_relative_pointer': relative,
                  'target_cell_rva': None, 'target_cell_storage': None,
                  'target_cell_initial_word': None, 'metadata_usage_v27': None}
        if relative and value % 4 == 0:
            try:
                cell, storage = read_rva(data, segments, value)
            except AuditError:
                pass
            else:
                record['target_cell_rva'] = hex(value)
                record['target_cell_storage'] = storage
                record['target_cell_initial_word'] = hex(struct.unpack('<I', cell)[0])
                if storage == 'file':
                    record['metadata_usage_v27'] = decode_metadata_usage_v27(struct.unpack('<I', cell)[0])
        records.append(record)
    target_rvas = [r['target_cell_rva'] for r in records]
    return records, (all(target_rvas) and len(set(target_rvas)) == 3)


def audit(data):
    need(hashlib.sha256(data).hexdigest() == ORIGINAL_SHA,
         'unknown native SHA-256: refuse analysis')
    segments = load_segments(data)
    relocs = parse_relocations(data)
    slots, distinct = trace_slots(data, segments, relocs)
    prefix, origin = read_rva(data, segments, LOOKUP_RVA, LOOKUP_PREFIX_SIZE)
    need(origin == 'file', 'shared lookup prefix not file-backed')
    words = struct.unpack('<' + 'I' * (LOOKUP_PREFIX_SIZE // 4), prefix)
    # A32 BL word-pattern candidates only: literal pools/indirect calls are unresolved.
    calls = []
    for i, word in enumerate(words):
        if word >> 28 != 15 and (word >> 24) & 15 == 11:
            imm = word & 0xFFFFFF
            if imm & 0x800000:
                imm -= 1 << 24
            calls.append({'site_rva': hex(LOOKUP_RVA + i * 4),
                          'target_rva': hex((LOOKUP_RVA + i * 4 + 8 + (imm << 2)) & 0xFFFFFFFF)})
    return {'original_native_sha256': ORIGINAL_SHA,
            'watched_slots': slots,
            'all_three_direct_relative_and_distinct': bool(distinct),
            'all_three_unresolved_methodrefs_distinct': bool(distinct and all(
                r['metadata_usage_v27'] and
                r['metadata_usage_v27']['usage_kind'] == 'MethodRef' and
                r['metadata_usage_v27']['unresolved_token_low_bit_set']
                for r in slots) and len({r['metadata_usage_v27']['source_index'] for r in slots}) == 3),
            'lookup_rva': hex(LOOKUP_RVA),
            'lookup_prefix_sha256': hashlib.sha256(prefix).hexdigest(),
            'lookup_first_12_a32_words': [f'{w:08x}' for w in words[:12]],
            'lookup_bl_word_pattern_candidates': calls,
            'actual_managed_type_identity_verified': False,
            'shared_callee_method_identity_verified': False,
            'live_component_lookup_verified': False,
            'android_gameplay_verified': False,
            'native_or_apk_modified': False,
            'evidence': 'exact original ELF static relocation/word audit; no managed type proof'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('original', type=Path)
    p.add_argument('--output', type=Path, help='exclusive-create JSON; existing files refused')
    args = p.parse_args()
    report = audit(args.original.read_bytes())
    if args.output:
        with args.output.open('x', encoding='utf-8') as stream:
            json.dump(report, stream, indent=2)
            stream.write('\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
