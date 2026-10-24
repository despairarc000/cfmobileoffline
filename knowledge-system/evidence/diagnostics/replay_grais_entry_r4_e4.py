#!/usr/bin/env python3
"""Execute exact original GRais.Start entry through MOV r4,r0 (not full Start).

The ELF is hash-pinned and never modified. No Unity method is called; this
replays only the first five A32 instructions and verifies argument transfer.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from probe_grais_start_e4 import ORIGINAL_NATIVE, START, elf_rva_region, require
from replay_grais_start_cache_e4 import validate_original, LOAD_BIASES
from audit_grais_r4_provenance_e4 import (MOV_R4_R0, LAST_STORE_END,
                                         summarize_words, inspect_linear_provenance)

SEED_RVA = 0xD17F98
END_RVA = SEED_RVA + 4
STACK_BASE = 0x2300000
STACK_SIZE = 0x4000
STACK_POINTER = STACK_BASE + 0x2000
THIS_VALUES = (0x2200100, 0x2200800, 0x2200A00)


def validate_entry(data):
    validate_original(data)  # whole exact native hash and three call/store sites
    _, prefix = elf_rva_region(data, START, LAST_STORE_END)
    provenance = inspect_linear_provenance(summarize_words(prefix, START))
    require(provenance["entry_mov_r4_r0_candidates"] == [hex(SEED_RVA)],
            "GRais.Start entry r4 seed moved or became ambiguous")
    require(provenance["seed_precedes_first_direct_bl"],
            "r4 seed no longer precedes first direct call")
    _, entry = elf_rva_region(data, START, END_RVA)
    require(len(entry) == 20 and struct.unpack_from("<I", entry, 16)[0] == MOV_R4_R0,
            "unexpected original GRais.Start entry/seed words")
    return entry, provenance


def replay_entry(data, entry, load_bias, this_value):
    from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
    from unicorn import arm_const as ar

    require(load_bias in LOAD_BIASES, "unsupported load bias")
    require(this_value in THIS_VALUES, "unsupported this fixture")
    page = START & ~0xFFF
    _, code = elf_rva_region(data, page, page + 0x2000)
    u = Uc(UC_ARCH_ARM, UC_MODE_ARM)
    u.mem_map(load_bias + page, 0x2000)
    u.mem_write(load_bias + page, code)
    u.mem_map(STACK_BASE, STACK_SIZE)
    u.mem_map(0x2200000, 0x2000)
    u.mem_write(0x2200000, bytes([0x5A]) * 0x2000)
    for i in range(1, 13):
        u.reg_write(getattr(ar, f"UC_ARM_REG_R{i}"), 0x12000000 + i)
    u.reg_write(ar.UC_ARM_REG_R0, this_value)
    u.reg_write(ar.UC_ARM_REG_R4, 0xBAD04004)
    u.reg_write(ar.UC_ARM_REG_SP, STACK_POINTER)
    u.reg_write(ar.UC_ARM_REG_LR, 0xFEE1DEAD)
    trace, writes = [], []

    def on_code(_uc, address, size, _):
        trace.append(address)
        assert size == 4 and address in [load_bias + START + 4*i for i in range(5)], (
            "unexpected original prologue control flow")

    def on_write(_uc, _access, address, size, value, _):
        writes.append((address, size))
        assert STACK_BASE <= address and address + size <= STACK_BASE + STACK_SIZE, (
            "prologue unexpectedly wrote outside stack")

    u.hook_add(UC_HOOK_CODE, on_code)
    u.hook_add(UC_HOOK_MEM_WRITE, on_write)
    u.emu_start(load_bias + START, load_bias + END_RVA, count=12)
    assert trace == [load_bias + START + 4*i for i in range(5)], trace
    assert u.reg_read(ar.UC_ARM_REG_R4) == this_value, "r4 did not receive entry r0"
    assert u.reg_read(ar.UC_ARM_REG_PC) == load_bias + END_RVA, "wrong resume PC"
    assert u.reg_read(ar.UC_ARM_REG_R0) == this_value, "r0 changed before seed"
    assert STACK_BASE < u.reg_read(ar.UC_ARM_REG_SP) <= STACK_POINTER, "stack out of bounds"
    assert writes, "expected original prologue stack save did not execute"
    assert bytes(u.mem_read(0x2200000, 0x2000)) == bytes([0x5A]) * 0x2000, (
        "fixture object memory modified")
    return {"load_bias": hex(load_bias), "entry_r0": hex(this_value),
            "r4_equals_entry_r0": True, "original_instructions_executed": 5,
            "stack_writes_only": True}


def execute(data):
    entry, provenance = validate_entry(data)
    cases = [replay_entry(data, entry, bias, value)
             for bias in LOAD_BIASES for value in THIS_VALUES]
    require(len(cases) == 6, "missing original-entry scenario")
    return {"source_native_sha256": ORIGINAL_NATIVE,
            "original_entry_sha256": hashlib.sha256(entry).hexdigest(),
            "seed_rva": hex(SEED_RVA), "case_count": len(cases), "cases": cases,
            "all_passed": True, "linear_candidate": provenance["linear_r4_from_entry_r0_candidate"],
            "full_start_replayed": False, "component_lookup_executed": False,
            "live_grAIS_this_verified": False, "android_gameplay_verified": False,
            "native_or_apk_modified": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("original", type=Path)
    p.add_argument("--output", type=Path, help="exclusive-create JSON")
    args = p.parse_args()
    report = execute(args.original.read_bytes())
    if args.output:
        with args.output.open("x", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
            f.write("\n")
    print(json.dumps({k: report[k] for k in ("source_native_sha256", "seed_rva",
          "case_count", "all_passed", "linear_candidate", "full_start_replayed",
          "live_grAIS_this_verified", "android_gameplay_verified")}, indent=2))


if __name__ == "__main__":
    main()
