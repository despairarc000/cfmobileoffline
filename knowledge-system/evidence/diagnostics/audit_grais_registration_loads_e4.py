#!/usr/bin/env python3
"""Read-only, hash-pinned A32 literal/GOT xrefs of the candidate registration slot.

Two deliberately narrow executable A32 syntaxes are recognized: the original
adjacent literal/indexed pair, and a PIC literal -> ADD PC -> base LDR triple.
Zero candidates does NOT mean the pointer is unused: Thumb, noncontiguous
sequences, alternative PIC forms and CFG are not examined.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from audit_grais_got_reloc_e4 import ORIGINAL_SHA, AuditError, need, load_segments
from audit_grais_registration_refs_e4 import (
    CANDIDATE_RVA, relocation_references, read_file_word,
)

SLOT_RVA = 0xFFE588
MAX_REPORTED = 64


def executable_ranges(data):
    load_segments(data)
    phoff = struct.unpack_from('<I', data, 28)[0]
    entsize, count = struct.unpack_from('<HH', data, 42)
    result = []
    for i in range(count):
        off = phoff + i * entsize
        typ, fileoff, vaddr, _, filesz, _memsz, flags = struct.unpack_from(
            '<IIIIIII', data, off)
        if typ != 1 or not flags & 1:
            continue
        need(vaddr % 4 == 0 and filesz % 4 == 0 and fileoff % 4 == 0,
             'unaligned executable A32 scan range')
        result.append((vaddr, vaddr + filesz, fileoff))
    need(result, 'no executable file-backed PT_LOAD')
    ordered = sorted(result)
    need(all(a[1] <= b[0] for a, b in zip(ordered, ordered[1:])),
         'overlapping executable PT_LOAD ranges')
    return ordered


def decode_pc_literal(word, pc):
    cond = word >> 28
    if cond == 15 or ((word >> 26) & 3) != 1 or ((word >> 25) & 1):
        return None
    p, b, w, l = ((word >> bit) & 1 for bit in (24, 22, 21, 20))
    rn, rd = (word >> 16) & 15, (word >> 12) & 15
    if (p, b, w, l, rn) != (1, 0, 0, 1, 15) or rd == 15:
        return None
    imm = word & 0xfff
    address = pc + 8 + (imm if word & (1 << 23) else -imm)
    return (cond, rd, address) if 0 <= address <= 0xfffffffc and address % 4 == 0 else None


def decode_pc_indexed(word, expected_cond, offset_register):
    if word >> 28 != expected_cond or ((word >> 26) & 3) != 1 or not word & (1 << 25):
        return None
    p, b, w, l = ((word >> bit) & 1 for bit in (24, 22, 21, 20))
    rn, rd, rm = (word >> 16) & 15, (word >> 12) & 15, word & 15
    if ((p, b, w, l, rn) != (1, 0, 0, 1, 15) or rd == 15 or
            rm != offset_register or (word & 0xff0) != 0):
        return None
    return rd, 1 if word & (1 << 23) else -1


def scan_adjacent_a32(data, segments, executable, slot_rva, limit=MAX_REPORTED):
    need(limit > 0 and slot_rva % 4 == 0, 'invalid reporting limit or slot')
    matches = []
    count = 0
    for begin, end, fileoff in executable:
        for pc in range(begin, end - 7, 4):
            off = fileoff + pc - begin
            first, second = struct.unpack_from('<II', data, off)
            literal = decode_pc_literal(first, pc)
            if literal is None:
                continue
            cond, offset_reg, literal_rva = literal
            indexed = decode_pc_indexed(second, cond, offset_reg)
            if indexed is None:
                continue
            try:
                offset = read_file_word(data, segments, literal_rva)
            except AuditError:
                continue
            if offset & 0x80000000:
                offset -= 0x100000000
            destination, sign = indexed
            resolved = pc + 12 + sign * offset
            if resolved != slot_rva:
                continue
            count += 1
            if len(matches) < limit:
                matches.append({
                    'first_instruction_rva': hex(pc),
                    'second_instruction_rva': hex(pc + 4),
                    'first_word': f'{first:08x}',
                    'second_word': f'{second:08x}',
                    'literal_rva': hex(literal_rva),
                    'literal_signed_offset': offset,
                    'offset_register': offset_reg,
                    'destination_register': destination,
                    'slot_rva': hex(resolved),
                })
    return {
        'candidate_count': count, 'reported': matches,
        'truncated': count > limit,
        'scope': 'adjacent simple A32 PC-relative literal/indexed loads in executable PT_LOAD; not CFG',
    }



def decode_pic_add(word, expected_cond, offset_register):
    """ADD Rbase,PC,Roffset with unshifted register and no flag update."""
    if (word >> 28 != expected_cond or ((word >> 26) & 3) != 0 or
            ((word >> 25) & 1) != 0 or ((word >> 21) & 15) != 4 or
            ((word >> 20) & 1) != 0 or ((word >> 16) & 15) != 15 or
            (word & 0xff0) != 0 or (word & 15) != offset_register):
        return None
    base = (word >> 12) & 15
    return base if base != 15 else None


def decode_pic_load(word, expected_cond, base_register):
    """LDR Rd,[Rbase,+/-imm12], preindexed, no writeback, word-sized."""
    if (word >> 28 != expected_cond or ((word >> 26) & 3) != 1 or
            ((word >> 25) & 1) != 0):
        return None
    p, b, w, l = ((word >> bit) & 1 for bit in (24, 22, 21, 20))
    rn, rd = (word >> 16) & 15, (word >> 12) & 15
    if (p, b, w, l, rn) != (1, 0, 0, 1, base_register) or rd == 15:
        return None
    displacement = word & 0xfff
    if not word & (1 << 23):
        displacement = -displacement
    return rd, displacement


def scan_pic_a32(data, segments, executable, slot_rva, limit=MAX_REPORTED):
    """Syntactic A32 LDR literal; ADD base,PC,offset; LDR [base,#imm].

    The literal is a signed PC-relative displacement, not an absolute pointer.
    This scanner deliberately requires three contiguous A32 words and equal
    condition codes. It does NOT establish ARM instruction boundaries, CFG,
    relocation semantics of the literal, or registration argument flow.
    """
    need(limit > 0 and slot_rva % 4 == 0, 'invalid reporting limit or slot')
    matches = []
    count = 0
    for begin, end, fileoff in executable:
        for pc in range(begin, end - 11, 4):
            off = fileoff + pc - begin
            first, second, third = struct.unpack_from('<III', data, off)
            literal = decode_pc_literal(first, pc)
            if literal is None:
                continue
            cond, offset_register, literal_rva = literal
            base_register = decode_pic_add(second, cond, offset_register)
            if base_register is None:
                continue
            load = decode_pic_load(third, cond, base_register)
            if load is None:
                continue
            try:
                offset = read_file_word(data, segments, literal_rva)
            except AuditError:
                continue
            if offset & 0x80000000:
                offset -= 0x100000000
            destination, displacement = load
            base = (pc + 12 + offset) & 0xffffffff
            resolved = (base + displacement) & 0xffffffff
            if resolved != slot_rva:
                continue
            count += 1
            if len(matches) < limit:
                matches.append({
                    'first_instruction_rva': hex(pc),
                    'add_instruction_rva': hex(pc + 4),
                    'load_instruction_rva': hex(pc + 8),
                    'words': [f'{first:08x}', f'{second:08x}', f'{third:08x}'],
                    'literal_rva': hex(literal_rva),
                    'literal_signed_offset': offset,
                    'offset_register': offset_register,
                    'base_register': base_register,
                    'destination_register': destination,
                    'load_displacement': displacement,
                    'slot_rva': hex(resolved),
                })
    return {
        'candidate_count': count, 'reported': matches,
        'truncated': count > limit,
        'scope': 'contiguous 3-word A32 literal/ADD PC/base LDR PIC syntax; no CFG or Thumb',
    }


def audit(data):
    need(hashlib.sha256(data).hexdigest() == ORIGINAL_SHA,
         'unknown native SHA-256: refuse original load audit')
    segments = load_segments(data)
    relocs = relocation_references(data, segments, CANDIDATE_RVA)
    need(len(relocs) == 1 and int(relocs[0]['relocation_site_rva'], 16) == SLOT_RVA,
         'registration pointer relocation no longer matches prior original evidence')
    need(read_file_word(data, segments, SLOT_RVA) == CANDIDATE_RVA,
         'registration pointer original addend mismatch')
    return {
        'original_native_sha256': ORIGINAL_SHA,
        'candidate_registration_rva': hex(CANDIDATE_RVA),
        'verified_pointer_slot_rva': hex(SLOT_RVA),
        'adjacent_a32_candidates': scan_adjacent_a32(
            data, segments, executable_ranges(data), SLOT_RVA),
        'pic_a32_candidates': scan_pic_a32(
            data, segments, executable_ranges(data), SLOT_RVA),
        'registration_initialization_callsite_confirmed': False,
        'registration_argument_flow_confirmed': False,
        'managed_method_identity_confirmed': False,
        'android_gameplay_verified': False,
        'native_or_apk_modified': False,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('original', type=Path)
    p.add_argument('--output', type=Path, help='exclusive-create JSON; never overwrite')
    args = p.parse_args()
    result = audit(args.original.read_bytes())
    if args.output:
        with args.output.open('x', encoding='utf-8') as f:
            json.dump(result, f, indent=2)
            f.write('\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
