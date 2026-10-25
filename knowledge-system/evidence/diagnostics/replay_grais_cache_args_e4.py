#!/usr/bin/env python3
"""Read-only original GRais.Start typed-argument fixture replay.

Executes original A32 0xD184B8..0xD18500: PC-relative GOT loads, three
mocked common calls, and three stores. Only the emulator's type/GOT
contents are fixtures; no real IL2CPP type or live owner is established.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from probe_grais_start_e4 import ORIGINAL_NATIVE, elf_rva_region, require
from replay_grais_start_cache_e4 import SITES, CALL_TARGET, LOAD_BIASES

BEGIN, END = 0xD184B8, 0xD18500
LITERAL_LOADS = (0xE59F0124, 0xE59F0110, 0xE59F00FC)
BLOCKS = tuple((literal, 0xE79F0000, 0xE5901000, 0xE1A00004,
                site[4], site[5]) for literal, site in zip(LITERAL_LOADS, SITES))
WORDS = tuple(word for block in BLOCKS for word in block)
OBJECT, STACK = 0x2003000, 0x3008000
# Historical name only: exact-original cells are unresolved v27 MethodRef tokens,
# so these are synthetic stand-ins for the *r1 method argument* (possibly MethodInfo*),
# NOT proven Il2CppClass*/TypeInfo values. See TEAM_GRAIS_GOT_RELOC_E4_AUDIT.md.
TYPE_FIXTURES = (0x2013000, 0x2014000, 0x2015000)
RESULT_FIXTURES = ((0, 0, 0), (0x2016000, 0x2017000, 0x2018000),
                   (0x2016000, 0, 0x2018000))


def validate_sequence(region):
    require(len(region) == END - BEGIN == 72, 'original argument sequence length changed')
    require(struct.unpack('<18I', region) == WORDS,
            'original argument setup/call/store A32 words changed')
    for i, site in enumerate(SITES):
        start = BEGIN + i * 24
        require(start + 16 == site[1] and start + 20 == site[2],
                'call/store RVA order changed')
    return True


def literal_slot_rvas(region, read_word):
    """Original PC-relative GOT slot RVAs; offsets are signed 32-bit."""
    validate_sequence(region)
    slots = []
    for i in range(3):
        insn = BEGIN + i * 24
        literal = insn + 8 + (WORDS[i * 6] & 0xFFF)
        offset = read_word(literal)
        if offset & 0x80000000:
            offset -= 0x100000000
        slot = insn + 12 + offset  # second LDR's architectural PC is RVA + 8
        require(0 <= slot < 0x1100000 and slot % 4 == 0,
                'PC-relative GOT slot outside mapped original image')
        slots.append((literal, slot))
    require(len({slot for _, slot in slots}) == 3, 'component lookup GOT slots alias')
    return slots


def validate_original(data):
    require(hashlib.sha256(data).hexdigest() == ORIGINAL_NATIVE,
            'unknown original native SHA-256; refusing replay')
    _, region = elf_rva_region(data, BEGIN, END)
    validate_sequence(region)

    def read_word(rva):
        _, buf = elf_rva_region(data, rva, rva + 4)
        return struct.unpack('<I', buf)[0]

    return region, literal_slot_rvas(region, read_word)


def replay(data, slots, bias, returns):
    from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
    from unicorn import arm_const as ar
    from replay_team_perception_lifecycle import Replay, W

    require(bias in LOAD_BIASES, 'unsupported load bias')
    require(returns in RESULT_FIXTURES, 'unsupported result fixture')
    e = Replay(data, bias)  # genuine ELF PT_LOAD plus R_ARM_RELATIVE relocation
    u = e.u
    before = bytes([0xA5]) * 0x100
    u.mem_write(OBJECT, before)
    targets = []
    for _, slot in slots:
        target = e.get(bias + slot)
        require(target % 4 == 0 and bias <= target < bias + 0x1100000,
                'relocated GOT target not an aligned mapped original-image pointer')
        targets.append(target)
    require(len(set(targets)) == 3, 'component lookup target cells alias')
    # Modify ONLY emulator memory: original MethodRef usage cells get distinct r1 fixtures.
    for target, token in zip(targets, TYPE_FIXTURES):
        u.mem_write(target, W(token))
    saved = {}
    for i in range(4, 12):
        reg = getattr(ar, f'UC_ARM_REG_R{i}')
        saved[reg] = OBJECT if i == 4 else 0x12000000 + i
        u.reg_write(reg, saved[reg])
    for i in (0, 1, 2, 3, 12):
        u.reg_write(getattr(ar, f'UC_ARM_REG_R{i}'), 0xBAD00000 + i)
    u.reg_write(ar.UC_ARM_REG_SP, STACK)
    u.reg_write(ar.UC_ARM_REG_LR, 0xFEE1DEAD)
    d_saved = {}
    for i in range(16):
        reg = getattr(ar, f'UC_ARM_REG_D{i}')
        u.reg_write(reg, 0x1F00000000000000 + i)
        if i >= 8:
            d_saved[reg] = u.reg_read(reg)
    seen, trace, writes = [], [], []

    def on_code(uc, address, size, _):
        rva = address - bias
        trace.append(rva)
        if rva == CALL_TARGET:
            index = len(seen)
            assert index < 3, 'extra component lookup call'
            assert uc.reg_read(ar.UC_ARM_REG_R0) == OBJECT, 'wrong GRais receiver'
            assert uc.reg_read(ar.UC_ARM_REG_R1) == TYPE_FIXTURES[index], 'wrong type argument'
            assert uc.reg_read(ar.UC_ARM_REG_LR) == bias + SITES[index][2], 'wrong BL return'
            seen.append((rva, uc.reg_read(ar.UC_ARM_REG_R1)))
            for i in (1, 2, 3, 12):
                uc.reg_write(getattr(ar, f'UC_ARM_REG_R{i}'), 0xDEADBEEF)
            for i in range(8):
                uc.reg_write(getattr(ar, f'UC_ARM_REG_D{i}'), 0x4000000000000000)
            uc.reg_write(ar.UC_ARM_REG_R0, returns[index])
            uc.reg_write(ar.UC_ARM_REG_PC, uc.reg_read(ar.UC_ARM_REG_LR))
        else:
            assert BEGIN <= rva < END and (rva - BEGIN) % 4 == 0, 'unexpected execution'

    def on_write(_uc, _access, address, size, value, _):
        writes.append((address, size, value))

    u.hook_add(UC_HOOK_CODE, on_code)
    u.hook_add(UC_HOOK_MEM_WRITE, on_write)
    u.emu_start(bias + BEGIN, bias + END, count=64)
    expected_trace = []
    for i in range(3):
        expected_trace.extend(range(BEGIN + i * 24, BEGIN + i * 24 + 20, 4))
        expected_trace.extend((CALL_TARGET, BEGIN + i * 24 + 20))
    assert trace == expected_trace, (trace, expected_trace)
    assert seen == [(CALL_TARGET, token) for token in TYPE_FIXTURES], seen
    assert writes == [(OBJECT + site[3], 4, returns[i])
                      for i, site in enumerate(SITES)], writes
    expected = bytearray(before)
    for i, site in enumerate(SITES):
        struct.pack_into('<I', expected, site[3], returns[i])
    assert bytes(u.mem_read(OBJECT, 0x100)) == bytes(expected), 'unexpected object write'
    assert u.reg_read(ar.UC_ARM_REG_PC) == bias + END
    assert u.reg_read(ar.UC_ARM_REG_SP) == STACK
    assert u.reg_read(ar.UC_ARM_REG_LR) == bias + SITES[-1][2]
    for reg, value in saved.items():
        assert u.reg_read(reg) == value, 'callee-saved register changed'
    for reg, value in d_saved.items():
        assert u.reg_read(reg) == value, 'callee-saved VFP register changed'
    return {'load_bias': hex(bias), 'null_returns': sum(v == 0 for v in returns),
            'calls_observed': len(seen), 'original_instructions_executed': 18,
            'distinct_got_targets': True, 'only_expected_fields_written': True,
            'callee_saved_preserved': True}


def execute(data):
    region, slots = validate_original(data)
    cases = [replay(data, slots, bias, returns)
             for bias in LOAD_BIASES for returns in RESULT_FIXTURES]
    require(len(cases) == 6, 'incomplete replay matrix')
    return {'source_native_sha256': ORIGINAL_NATIVE,
            'argument_sequence_sha256': hashlib.sha256(region).hexdigest(),
            'literal_and_got_slot_rvas': [{'literal': hex(a), 'slot': hex(b)} for a, b in slots],
            'case_count': len(cases), 'cases': cases, 'all_passed': True,
            'scope': '18 original A32 instructions, mocked common calls, emulator type fixtures',
            'actual_type_identities_verified': False, 'lookup_method_identity_verified': False,
            'full_grais_start_replayed': False, 'runtime_ownership_verified': False,
            'android_gameplay_verified': False, 'native_or_apk_modified': False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('original', type=Path)
    p.add_argument('--output', type=Path, help='exclusive-create JSON')
    a = p.parse_args()
    report = execute(a.original.read_bytes())
    if a.output:
        with a.output.open('x', encoding='utf-8') as f:
            json.dump(report, f, indent=2)
            f.write('\n')
    print(json.dumps({k: report[k] for k in ('source_native_sha256', 'case_count',
                                            'all_passed', 'literal_and_got_slot_rvas',
                                            'actual_type_identities_verified')}, indent=2))


if __name__ == '__main__':
    main()
