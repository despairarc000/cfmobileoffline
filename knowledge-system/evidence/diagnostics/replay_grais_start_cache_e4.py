#!/usr/bin/env python3
"""Original-byte GRais.Start call/store *pair* replay, not full Start or gameplay.

Full original libil2cpp.so SHA-256 and exact A32 words are required before any
Unicorn execution. The three Unity/IL2CPP calls are mocked at their original
shared target; r4 is a fixture object, NOT an established runtime "this".
Never modifies or writes an APK, ELF, metadata, or vendor asset.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from probe_grais_start_e4 import ORIGINAL_NATIVE, decode_bl, elf_rva_region, require

# Original static probe, exact 2026-10-24 hash-pinned build.
# Field order is intentional: health, aim, sensor.
SITES = (
    ("GRais.AIHP", 0xD184C8, 0xD184CC, 0x50, 0xEBE62DA3, 0xE5840050),
    ("GRais.cess", 0xD184E0, 0xD184E4, 0x48, 0xEBE62D9D, 0xE5840048),
    ("GRais.fdis", 0xD184F8, 0xD184FC, 0x4C, 0xEBE62D97, 0xE584004C),
)
CALL_TARGET = 0x6A3B5C
OBJECT = 0x2200100
OBJECT_REGION = 0x2200000
STACK_REGION = 0x2300000
LOAD_BIASES = (0, 0x40000000)
RETURN_VALUES = (0, 0x2200800, 0x2200A00)


def check_pair_bytes(pair, site):
    """Pure A32 exact-byte/CFG guard. Synthetic tests exercise this separately."""
    name, call, store, field, expected_bl, expected_str = site
    require(len(pair) == 8, f"{name}: expected two original A32 words")
    bl, str_word = struct.unpack('<II', pair)
    require(bl == expected_bl and str_word == expected_str,
            f"{name}: original BL/STR bytes changed")
    require(store == call + 4 and decode_bl(bl, call) == CALL_TARGET,
            f"{name}: original BL target/return site changed")
    require(((str_word >> 28) & 15) == 14 and (str_word & 0x0FFFFFFF) == (expected_str & 0x0FFFFFFF),
            f"{name}: conditional or non-original STR")
    require(((str_word >> 16) & 15) == 4 and ((str_word >> 12) & 15) == 0
            and (str_word & 0xFFF) == field, f"{name}: field/base/value register changed")
    return {"field": name, "call_rva": hex(call), "store_rva": hex(store),
            "call_target_rva": hex(CALL_TARGET), "field_offset": hex(field),
            "original_pair_sha256": hashlib.sha256(pair).hexdigest()}


def validate_original(data):
    """Fail closed on the *whole* original ELF identity, then exact PT_LOAD bytes."""
    require(hashlib.sha256(data).hexdigest() == ORIGINAL_NATIVE,
            'unknown original native SHA-256; refusing execution')
    checked = []
    for site in SITES:
        _, call, store, _, _, _ = site
        _, pair = elf_rva_region(data, call, store + 4)
        checked.append((site, pair, check_pair_bytes(pair, site)))
    return checked


def replay_pair(site, pair, load_bias, returned):
    """Execute only the two authentic ARM words; mock the BL target.

    AAPCS permits caller-scratch and d0-d7 clobber. The pair must preserve r4-r11,
    SP and d8-d15, store exactly one returned r0 at the intended fixture field,
    and resume after STR. It does not establish r4 provenance or GetComponent type.
    """
    from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
    from unicorn import arm_const as ar

    name, call, store, field, _, _ = site
    check_pair_bytes(pair, site)
    require(load_bias in LOAD_BIASES, 'unsupported load bias fixture')
    require(returned in RETURN_VALUES, 'unsupported component pointer fixture')
    u = Uc(UC_ARCH_ARM, UC_MODE_ARM)
    code_page = call & ~0xFFF
    target_page = CALL_TARGET & ~0xFFF
    u.mem_map(load_bias + code_page, 0x1000)
    u.mem_map(load_bias + target_page, 0x1000)
    u.mem_map(OBJECT_REGION, 0x1000)
    u.mem_map(STACK_REGION, 0x2000)
    u.mem_write(load_bias + call, pair)
    # An unexpected failure to intercept the original BL cannot silently run
    # an arbitrary target body: only a stub is mapped, and trace is checked.
    u.mem_write(load_bias + CALL_TARGET, struct.pack('<I', 0xE12FFF1E))  # bx lr
    before = bytes([0xA5]) * 0x100
    u.mem_write(OBJECT, before)
    scratch = 0x13572468
    callee = {getattr(ar, f'UC_ARM_REG_R{i}'): 0x12000000 + i for i in range(4, 12)}
    for reg, val in callee.items():
        u.reg_write(reg, val)
    u.reg_write(ar.UC_ARM_REG_R4, OBJECT)
    callee[ar.UC_ARM_REG_R4] = OBJECT
    for i in (0, 1, 2, 3, 12):
        u.reg_write(getattr(ar, f'UC_ARM_REG_R{i}'), scratch + i)
    sp = STACK_REGION + 0x1000
    u.reg_write(ar.UC_ARM_REG_SP, sp)
    u.reg_write(ar.UC_ARM_REG_LR, 0xFEE1DEAD)
    u.reg_write(ar.UC_ARM_REG_C1_C0_2, 0xF << 20)
    u.reg_write(ar.UC_ARM_REG_FPEXC, 1 << 30)
    d_saved = {}
    for i in range(16):
        reg = getattr(ar, f'UC_ARM_REG_D{i}')
        val = 0x1F00000000000000 + i
        u.reg_write(reg, val)
        if i >= 8:
            d_saved[reg] = val
    executed = []
    writes = []
    seen_target = [0]

    def on_code(uc, address, size, _):
        executed.append(address)
        if address == load_bias + CALL_TARGET:
            seen_target[0] += 1
            assert uc.reg_read(ar.UC_ARM_REG_LR) == load_bias + store, 'BL LR return changed'
            assert uc.reg_read(ar.UC_ARM_REG_R4) == OBJECT, 'r4 lost before call'
            # Mock the external callee; do not execute its unknown Unity body.
            for i in (1, 2, 3, 12):
                uc.reg_write(getattr(ar, f'UC_ARM_REG_R{i}'), 0xDEADBEEF)
            for i in range(8):
                uc.reg_write(getattr(ar, f'UC_ARM_REG_D{i}'), 0x4000000000000000)
            uc.reg_write(ar.UC_ARM_REG_R0, returned)
            uc.reg_write(ar.UC_ARM_REG_PC, uc.reg_read(ar.UC_ARM_REG_LR))
        else:
            assert address in (load_bias + call, load_bias + store), 'unexpected original code executed'

    def on_write(_uc, _access, address, size, value, _):
        writes.append((address, size, value))

    u.hook_add(UC_HOOK_CODE, on_code)
    u.hook_add(UC_HOOK_MEM_WRITE, on_write)
    u.emu_start(load_bias + call, load_bias + store + 4, count=16)
    assert executed == [load_bias + call, load_bias + CALL_TARGET, load_bias + store], executed
    assert seen_target == [1], seen_target
    assert writes == [(OBJECT + field, 4, returned)], writes
    expected = bytearray(before)
    struct.pack_into('<I', expected, field, returned)
    assert bytes(u.mem_read(OBJECT, 0x100)) == bytes(expected), 'unexpected object mutation'
    assert u.reg_read(ar.UC_ARM_REG_PC) == load_bias + store + 4, 'wrong resume PC'
    assert u.reg_read(ar.UC_ARM_REG_SP) == sp, 'stack pointer changed'
    assert u.reg_read(ar.UC_ARM_REG_LR) == load_bias + store, 'LR changed after pair'
    for reg, val in callee.items():
        assert u.reg_read(reg) == val, 'callee-saved general register changed'
    for reg, val in d_saved.items():
        assert u.reg_read(reg) == val, 'callee-saved VFP register changed'
    return {"field": name, "load_bias": hex(load_bias),
            "returned_null": returned == 0, "component_pointer_stored": True,
            "only_expected_field_written": True, "callee_saved_preserved": True}


def execute(data):
    checked = validate_original(data)
    cases = [replay_pair(site, pair, bias, returned)
             for site, pair, _ in checked
             for bias in LOAD_BIASES
             for returned in RETURN_VALUES]
    require(len(cases) == len(SITES) * len(LOAD_BIASES) * len(RETURN_VALUES),
            'missing replay scenario')
    return {"source_native_sha256": ORIGINAL_NATIVE,
            "scope": "two original A32 instructions per case; mocked common call target",
            "sites": [info for _, _, info in checked],
            "case_count": len(cases), "cases": cases, "all_passed": True,
            "full_Grais_Start_replayed": False,
            "r4_is_runtime_this_verified": False,
            "GetComponent_identity_verified": False,
            "Android_gameplay_verified": False,
            "native_or_apk_modified": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('original', type=Path, help='immutable exact original libil2cpp.so')
    p.add_argument('--output', type=Path, help='new JSON path; refuse existing outputs')
    args = p.parse_args()
    report = execute(args.original.read_bytes())
    if args.output:
        with args.output.open('x', encoding='utf-8') as f:
            json.dump(report, f, indent=2)
            f.write('\n')
    print(json.dumps({"source_native_sha256": report['source_native_sha256'],
                      "case_count": report['case_count'],
                      "all_passed": report['all_passed'],
                      "scope": report['scope'],
                      "full_Grais_Start_replayed": report['full_Grais_Start_replayed'],
                      "r4_is_runtime_this_verified": report['r4_is_runtime_this_verified']}, indent=2))


if __name__ == '__main__':
    main()
