#!/usr/bin/env python3
"""Fail-closed, read-only A32 GRais.Start field-write probe on the exact original ELF.

This finds *candidate instructions*, not verified execution, GetComponent identity,
managed-object ownership, or Android behavior. No file or APK is patched.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

ORIGINAL_NATIVE = "ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e"
ORIGINAL_METADATA = "cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36"
START = 0xD17F88
END = 0xD185FC  # next recovered GRais method; scan window, not CFG proof
FIELDS = {0x48: "GRais.cess", 0x4C: "GRais.fdis", 0x50: "GRais.AIHP"}


class ProbeError(ValueError):
    pass


def require(ok, reason):
    if not ok:
        raise ProbeError(reason)


def decode_store_immediate(word):
    """Decode only A32 STR word, positive immediate, pre-index/no writeback.

    A32 data-transfer encoding: cond|01|I|P|U|B|W|L|Rn|Rd|imm12.
    Other stores (STRD/STM/register offset) deliberately are NOT decoded.
    """
    if (word >> 28) == 0xF or ((word >> 26) & 3) != 1:
        return None
    if ((word >> 20) & 0x3F) != 0b011000:  # I=0 P=1 U=1 B=0 W=0 L=0
        return None
    return {"base_reg": (word >> 16) & 15,
            "value_reg": (word >> 12) & 15,
            "offset": word & 0xFFF}


def decode_bl(word, rva):
    """Decode ordinary A32 BL immediate, not BLX or conditional reachability."""
    if (word >> 28) == 0xF or ((word >> 24) & 15) != 0xB:
        return None
    imm = word & 0xFFFFFF
    if imm & 0x800000:
        imm -= 1 << 24
    return (rva + 8 + (imm << 2)) & 0xFFFFFFFF


def elf_rva_region(data, start, end):
    """Translate RVA through an actual ELF32 little-endian ARM PT_LOAD file mapping."""
    require(len(data) >= 52 and data[:4] == b"\x7fELF", "ELF header absent")
    require(data[4:7] == b"\x01\x01\x01", "expected ELF32 little-endian v1")
    require(struct.unpack_from('<H', data, 18)[0] == 40, "expected EM_ARM")
    phoff = struct.unpack_from('<I', data, 28)[0]
    entsize, count = struct.unpack_from('<HH', data, 42)
    require(entsize >= 32 and count > 0 and phoff + count * entsize <= len(data),
            "invalid ELF program header bounds")
    candidates = []
    for i in range(count):
        off = phoff + i * entsize
        p_type, p_offset, p_vaddr, _, p_filesz, p_memsz = struct.unpack_from('<IIIIII', data, off)
        if p_type != 1:
            continue
        require(p_offset + p_filesz <= len(data) and p_filesz <= p_memsz,
                "invalid PT_LOAD file bounds")
        if p_vaddr <= start and end <= p_vaddr + p_filesz:
            file_start = p_offset + start - p_vaddr
            candidates.append((file_start, data[file_start:file_start + end - start]))
    require(len(candidates) == 1, "GRais.Start scan range not in exactly one file-backed PT_LOAD")
    return candidates[0]


def scan_a32_region(region, start=START, *, context=8):
    require(len(region) % 4 == 0 and context >= 0, "unaligned ARM scan region")
    words = list(struct.unpack('<' + 'I' * (len(region) // 4), region))
    found = []
    for i, word in enumerate(words):
        decoded = decode_store_immediate(word)
        if decoded is None or decoded['offset'] not in FIELDS:
            continue
        before = max(0, i - context)
        after = min(len(words), i + context + 1)
        nearest = next(({"rva": hex(start + j * 4),
                         "target": hex(decode_bl(words[j], start + j * 4))}
                        for j in range(i - 1, before - 1, -1)
                        if decode_bl(words[j], start + j * 4) is not None), None)
        found.append({
            "rva": hex(start + i * 4),
            "instruction_word": f"{word:08x}",
            "candidate_field": FIELDS[decoded['offset']],
            "field_offset": hex(decoded['offset']),
            "source_register": f"r{decoded['value_reg']}",
            "object_register": f"r{decoded['base_reg']}",
            "nearest_prior_bl_in_window": nearest,
            "a32_words_window": [{"rva": hex(start + j * 4),
                                   "word": f"{words[j]:08x}",
                                   "bl_target": (hex(decode_bl(words[j], start + j * 4))
                                                 if decode_bl(words[j], start + j * 4) is not None else None)}
                                  for j in range(before, after)],
        })
    return found


def verify_catalog(catalog):
    require(catalog.get('source_native_sha256') == ORIGINAL_NATIVE,
            'catalog native SHA mismatch')
    require(catalog.get('source_metadata_sha256') == ORIGINAL_METADATA,
            'catalog metadata SHA mismatch')
    matches = [x for x in catalog.get('classes', []) if x.get('class') == 'GRais']
    require(len(matches) == 1, 'expected one GRais catalog class')
    cls = matches[0]
    for declaration in ('private cess cess; // 0x48',
                        'private fdis fdis; // 0x4C',
                        'private AIHP AIHP; // 0x50'):
        require(declaration in cls.get('fields_generated_metadata', []),
                'GRais recovered field layout changed')
    require(any(m.get('rva') == hex(START) and m.get('declaration') == 'private void Start() { }'
                for m in cls.get('methods', [])), 'GRais.Start method RVA changed')


def analyze(data, catalog):
    verify_catalog(catalog)
    require(hashlib.sha256(data).hexdigest() == ORIGINAL_NATIVE,
            'original native SHA mismatch; refusing unknown ELF')
    file_offset, region = elf_rva_region(data, START, END)
    sites = scan_a32_region(region)
    require(any(s['candidate_field'] == 'GRais.fdis' for s in sites),
            'no direct A32 STR-immediate fdis field candidate; manual audit required')
    return {
        'source_native_sha256': ORIGINAL_NATIVE,
        'source_metadata_sha256': ORIGINAL_METADATA,
        'method': 'GRais.Start',
        'method_rva': hex(START),
        'scan_end_rva_exclusive': hex(END),
        'scan_file_offset': hex(file_offset),
        'scan_bytes_sha256': hashlib.sha256(region).hexdigest(),
        'sites': sites,
        'fdis_candidate_count': sum(s['candidate_field'] == 'GRais.fdis' for s in sites),
        'evidence': 'static ARM instruction-pattern candidates; no CFG or Unity runtime execution',
        'runtime_pointer_equality_verified': False,
        'native_or_apk_modified': False,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('original', type=Path, help='immutable original libil2cpp.so')
    p.add_argument('catalog', type=Path, help='exact original recovered method/field catalog')
    p.add_argument('--output', type=Path, help='new JSON output; existing file refused')
    args = p.parse_args()
    report = analyze(args.original.read_bytes(), json.loads(args.catalog.read_text()))
    if args.output:
        with args.output.open('x', encoding='utf-8') as f:
            json.dump(report, f, indent=2)
            f.write('\n')
    print(json.dumps({'method': report['method'],
                      'scan_bytes_sha256': report['scan_bytes_sha256'],
                      'fdis_candidate_count': report['fdis_candidate_count'],
                      'sites': [{k: v for k, v in site.items() if k != 'a32_words_window'}
                                for site in report['sites']]}, indent=2))


if __name__ == '__main__':
    main()
