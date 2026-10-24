#!/usr/bin/env python3
"""Read-only ELF32 ARM dynamic initialization roots, not a call-graph proof.

Enumerates DT_INIT and DT_INIT_ARRAY entries from PT_DYNAMIC and cross-checks
init-array slots against section REL/RELA relocations. Does not execute code,
assume a function is reachable, or alter original native/APK bytes.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

ORIGINAL_SHA = 'ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e'
DT_NULL, DT_INIT, DT_INIT_ARRAY, DT_INIT_ARRAYSZ = 0, 12, 25, 27
R_ARM_RELATIVE = 23
MAX_ARRAY_BYTES = 16384


class AuditError(ValueError):
    pass


def require(ok, reason):
    if not ok:
        raise AuditError(reason)


def headers(data):
    require(len(data) >= 52 and data[:7] == b'\x7fELF\x01\x01\x01', 'expected ELF32 little endian')
    require(struct.unpack_from('<H', data, 18)[0] == 40, 'expected ARM machine')
    require(struct.unpack_from('<I', data, 20)[0] == 1, 'expected ELF version 1')
    phoff = struct.unpack_from('<I', data, 28)[0]
    entsize, count = struct.unpack_from('<HH', data, 42)
    require(entsize >= 32 and count and phoff + entsize * count <= len(data), 'invalid program headers')
    loads, dynamics = [], []
    for i in range(count):
        off = phoff + i * entsize
        typ, fileoff, vaddr, _, filesz, memsz, flags, _ = struct.unpack_from('<IIIIIIII', data, off)
        if typ not in (1, 2):
            continue
        require(fileoff + filesz <= len(data) and filesz <= memsz and
                vaddr + memsz <= 0x100000000, 'invalid segment bounds')
        if typ == 1:
            loads.append((vaddr, vaddr + filesz, fileoff, bool(flags & 1)))
        else:
            require(filesz % 8 == 0 and filesz >= 8, 'invalid PT_DYNAMIC size')
            dynamics.append((fileoff, filesz))
    require(loads and len(dynamics) == 1, 'need PT_LOAD and unique PT_DYNAMIC')
    ordered = sorted(loads)
    require(all(a[1] <= b[0] for a, b in zip(ordered, ordered[1:])), 'overlapping file-backed loads')
    return loads, dynamics[0]


def file_word(data, loads, rva):
    matches = [fileoff + rva - begin for begin, end, fileoff, _ in loads
               if begin <= rva and rva + 4 <= end]
    require(len(matches) == 1, 'RVA not uniquely file-backed')
    return struct.unpack_from('<I', data, matches[0])[0]


def dynamic_tags(data, dynamic):
    offset, size = dynamic
    tags = {}
    terminated = False
    for off in range(offset, offset + size, 8):
        tag, value = struct.unpack_from('<II', data, off)
        if tag == DT_NULL:
            terminated = True
            break
        if tag in (DT_INIT, DT_INIT_ARRAY, DT_INIT_ARRAYSZ):
            require(tag not in tags, 'duplicate watched dynamic tag')
            tags[tag] = value
    require(terminated, 'unterminated PT_DYNAMIC')
    require((DT_INIT_ARRAY in tags) == (DT_INIT_ARRAYSZ in tags), 'incomplete init array tags')
    return tags


def relocation_slots(data, slots):
    """Return section relocation records for watched slots only."""
    shoff = struct.unpack_from('<I', data, 32)[0]
    entsize, count = struct.unpack_from('<HH', data, 46)
    require(count and entsize >= 40 and shoff + entsize * count <= len(data),
            'invalid section headers')
    found = {}
    for i in range(count):
        off = shoff + i * entsize
        typ = struct.unpack_from('<I', data, off + 4)[0]
        if typ not in (4, 9):
            continue
        tableoff, tablesize = struct.unpack_from('<II', data, off + 16)
        stride = struct.unpack_from('<I', data, off + 36)[0]
        require(stride >= (12 if typ == 4 else 8) and tablesize % stride == 0 and
                tableoff + tablesize <= len(data), 'invalid relocation section')
        for entryoff in range(tableoff, tableoff + tablesize, stride):
            slot, info = struct.unpack_from('<II', data, entryoff)
            if slot not in slots:
                continue
            require(slot not in found, 'duplicate init-array relocation')
            record = {'format': 'RELA' if typ == 4 else 'REL',
                      'type': info & 255, 'symbol_index': info >> 8}
            if typ == 4:
                record['explicit_addend'] = struct.unpack_from('<i', data, entryoff + 8)[0]
            found[slot] = record
    return found


def inventory(data):
    loads, dynamic = headers(data)
    tags = dynamic_tags(data, dynamic)
    array_rva = tags.get(DT_INIT_ARRAY)
    array_size = tags.get(DT_INIT_ARRAYSZ, 0)
    require(array_size % 4 == 0 and array_size <= MAX_ARRAY_BYTES, 'invalid init-array byte size')
    require(not array_size or (array_rva is not None and array_rva % 4 == 0),
            'invalid init-array RVA')
    slots = [array_rva + i for i in range(0, array_size, 4)] if array_size else []
    require(all(x + 4 <= 0x100000000 for x in slots), 'init-array address overflow')
    # Do not silently treat BSS as file-backed initializer pointers.
    values = [file_word(data, loads, slot) for slot in slots]
    relocs = relocation_slots(data, set(slots))

    def executable(rva):
        return any(begin <= rva < end and x for begin, end, _, x in loads)

    entries = []
    for slot, value in zip(slots, values):
        reloc = relocs.get(slot)
        relative = bool(reloc and reloc['type'] == R_ARM_RELATIVE and
                        reloc['symbol_index'] == 0 and
                        (reloc['format'] == 'REL' or
                         (reloc['explicit_addend'] & 0xffffffff) == value))
        entries.append({'slot_rva': hex(slot), 'raw_pointer': hex(value),
                        'function_rva': hex(value & ~1) if value else None,
                        'mode_hint': 'Thumb' if value & 1 else 'ARM',
                        'file_backed_executable_target': executable(value & ~1) if value else False,
                        'relocation': reloc, 'loader_relative_pointer': relative})
    init = tags.get(DT_INIT, 0)
    return {'dt_init_rva': hex(init) if init else None,
            'dt_init_executable_target': executable(init & ~1) if init else False,
            'init_array_rva': hex(array_rva) if array_rva is not None else None,
            'init_array_size_bytes': array_size, 'init_array_entries': entries,
            'root_count': len(entries) + bool(init),
            'registration_callsite_confirmed': False,
            'initialization_reachability_confirmed': False,
            'registration_argument_flow_confirmed': False,
            'native_or_apk_modified': False, 'android_gameplay_verified': False}


def audit(data):
    require(hashlib.sha256(data).hexdigest() == ORIGINAL_SHA,
            'unknown original native SHA-256: refusing initialization inventory')
    report = inventory(data)
    report['original_native_sha256'] = ORIGINAL_SHA
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('original', type=Path)
    parser.add_argument('--output', type=Path, help='exclusive-create report')
    args = parser.parse_args()
    result = audit(args.original.read_bytes())
    if args.output:
        with args.output.open('x', encoding='utf-8') as f:
            json.dump(result, f, indent=2)
            f.write('\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
