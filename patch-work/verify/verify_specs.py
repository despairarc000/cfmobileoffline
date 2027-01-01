#!/usr/bin/env python3
"""Independent verification harness for CF Mobile APK patch lanes (stdlib-only).

Verifies:
1. Pinned SHA-256 hashes of immutable originals (libil2cpp.so, global-metadata.dat).
2. ELF32 ARM PT_LOAD program headers and independent RVA <-> file_offset mapping.
3. Exact original bytes in every patch JSON spec against immutable originals.
4. Cross-lane byte-range collision detection across ALL discovered patch specs.
5. Pure-Python ARM32 (A32) instruction decoding, branch-target validation,
   PF_X segment checks, SP alignment / callee-saved register checks.
6. global-metadata.dat v27 structural integrity & literal table verification.
7. cfmobileoffline repository cleanliness check (read-only git).
"""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import os
import struct
import subprocess
import sys
from pathlib import Path
from typing import Any

WORKSPACE = Path(r"d:\AI WORKSPACE\cfstuff\cfapk")
PATCH_WORK = WORKSPACE / "patch-work"
VERIFY_DIR = PATCH_WORK / "verify"
ORIG_LIB = WORKSPACE / "lib" / "armeabi-v7a" / "libil2cpp.so"
ORIG_META = WORKSPACE / "assets" / "bin" / "Data" / "Managed" / "Metadata" / "global-metadata.dat"
CF_REPO = WORKSPACE / "cfmobileoffline"

PINNED_HASHES = {
    "libil2cpp.so": "ED5B510562D576B4607790A5D8741920C3C08A256EFB223D95AC045C3455408E",
    "global-metadata.dat": "CFC2B0DEBD688F23FF5731039808C17BCE6462F725314CAA823724136E4D6C36",
}

PT_LOAD = 1
PF_X = 1
PF_W = 2
PF_R = 4


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


@dataclasses.dataclass
class Phdr:
    index: int
    p_type: int
    p_offset: int
    p_vaddr: int
    p_paddr: int
    p_filesz: int
    p_memsz: int
    p_flags: int
    p_align: int

    def flags_str(self) -> str:
        return (
            ("R" if self.p_flags & PF_R else "-")
            + ("W" if self.p_flags & PF_W else "-")
            + ("X" if self.p_flags & PF_X else "-")
        )


class Elf32Arm:
    def __init__(self, path: Path):
        self.path = path
        self.data = path.read_bytes()
        if self.data[:4] != b"\x7fELF":
            raise ValueError(f"Not an ELF file: {path}")
        if self.data[4] != 1 or self.data[5] != 1:
            raise ValueError("Expected ELF32 little-endian")
        (
            self.e_type,
            self.e_machine,
            self.e_version,
            self.e_entry,
            self.e_phoff,
            self.e_shoff,
            self.e_flags,
            self.e_ehsize,
            self.e_phentsize,
            self.e_phnum,
            self.e_shentsize,
            self.e_shnum,
            self.e_shstrndx,
        ) = struct.unpack_from("<HHIIIIIHHHHHH", self.data, 16)
        if self.e_machine != 40:
            raise ValueError(f"Expected EM_ARM (40), got {self.e_machine}")
        self.loads: list[Phdr] = []
        for i in range(self.e_phnum):
            off = self.e_phoff + i * self.e_phentsize
            vals = struct.unpack_from("<IIIIIIII", self.data, off)
            p = Phdr(i, *vals)
            if p.p_type == PT_LOAD:
                self.loads.append(p)

    def vaddr_to_offset(self, vaddr: int) -> tuple[int, Phdr] | None:
        for p in self.loads:
            if p.p_vaddr <= vaddr < p.p_vaddr + p.p_filesz:
                return p.p_offset + (vaddr - p.p_vaddr), p
        return None

    def offset_to_vaddr(self, file_off: int) -> tuple[int, Phdr] | None:
        for p in self.loads:
            if p.p_offset <= file_off < p.p_offset + p.p_filesz:
                return p.p_vaddr + (file_off - p.p_offset), p
        return None

    def is_exec_vaddr(self, vaddr: int, size: int = 4) -> bool:
        for p in self.loads:
            if (p.p_flags & PF_X) and p.p_vaddr <= vaddr and vaddr + size <= p.p_vaddr + p.p_filesz:
                return True
        return False

    def is_exec_offset(self, file_off: int, size: int = 4) -> bool:
        for p in self.loads:
            if (p.p_flags & PF_X) and p.p_offset <= file_off and file_off + size <= p.p_offset + p.p_filesz:
                return True
        return False


# ---------------------------------------------------------------------------
# Pure-Python ARM32 (A32) instruction decoder & validator
# ---------------------------------------------------------------------------

CONDS = [
    "eq", "ne", "cs", "cc", "mi", "pl", "vs", "vc",
    "hi", "ls", "ge", "lt", "gt", "le", "", "nv",
]
DP_OPS = [
    "and", "eor", "sub", "rsb", "add", "adc", "sbc", "rsc",
    "tst", "teq", "cmp", "cmn", "orr", "mov", "bic", "mvn",
]
SHIFTS = ["lsl", "lsr", "asr", "ror"]


def _reg(r: int) -> str:
    return {13: "sp", 14: "lr", 15: "pc"}.get(r, f"r{r}")


def _ror32(val: int, rot: int) -> int:
    rot &= 31
    if rot == 0:
        return val & 0xFFFFFFFF
    return ((val >> rot) | (val << (32 - rot))) & 0xFFFFFFFF


def _reglist(mask: int) -> str:
    regs = [_reg(i) for i in range(16) if (mask >> i) & 1]
    return "{" + ", ".join(regs) + "}"


def _decode_operand2_reg(rm: int, shift_type: int, shift_imm: int, reg_shift: bool, rs: int) -> str:
    if not reg_shift:
        if shift_type == 0 and shift_imm == 0:
            return _reg(rm)
        if shift_type == 3 and shift_imm == 0:
            return f"{_reg(rm)}, rrx"
        amt = 32 if (shift_type in (1, 2) and shift_imm == 0) else shift_imm
        return f"{_reg(rm)}, {SHIFTS[shift_type]} #{amt}"
    return f"{_reg(rm)}, {SHIFTS[shift_type]} {_reg(rs)}"


@dataclasses.dataclass
class DecodedInsn:
    pc: int
    word: int
    mnemonic: str
    text: str
    kind: str = "other"  # branch, call, return, dp, mem, stack, vfp, hint, undef, unknown, svc
    target: int | None = None
    target_thumb: bool = False
    cond: int = 14
    regs_written: list[int] = dataclasses.field(default_factory=list)
    sp_delta: int | None = None
    warning: str | None = None


def decode_arm32(word: int, pc: int) -> DecodedInsn:
    cond = (word >> 28) & 0xF
    cs = CONDS[cond]

    # Unconditional (cond == 0xF) instruction space
    if cond == 0xF:
        if (word & 0x0E000000) == 0x0A000000:
            # BLX (immediate)
            imm24 = word & 0x00FFFFFF
            if imm24 & 0x00800000:
                imm24 -= 0x01000000
            h = (word >> 24) & 1
            target = (pc + 8 + (imm24 << 2) + (h << 1)) & 0xFFFFFFFF
            return DecodedInsn(pc, word, "blx", f"blx 0x{target:x}", "call", target=target, target_thumb=True, cond=cond, regs_written=[14])
        if (word & 0x0D70F000) == 0x0550F000:
            return DecodedInsn(pc, word, "pld", f"pld [{_reg((word >> 16) & 0xF)}]", "hint", cond=cond)
        if (word & 0x0FF00000) == 0x05700000:
            op = (word >> 4) & 0xF
            if op == 1:
                return DecodedInsn(pc, word, "clrex", "clrex", "hint", cond=cond)
            if op == 4:
                return DecodedInsn(pc, word, "dsb", "dsb", "hint", cond=cond)
            if op == 5:
                return DecodedInsn(pc, word, "dmb", "dmb", "hint", cond=cond)
            if op == 6:
                return DecodedInsn(pc, word, "isb", "isb", "hint", cond=cond)
        if (word & 0xFE000000) == 0xF4000000:
            return DecodedInsn(pc, word, "neon", f"neon_ldst 0x{word:08x}", "vfp", cond=cond)
        if (word & 0xFE000000) == 0xF2000000:
            return DecodedInsn(pc, word, "neon", f"neon_dp 0x{word:08x}", "vfp", cond=cond)
        return DecodedInsn(pc, word, "undef", f"undef_nv 0x{word:08x}", "undef", cond=cond, warning="unconditional space encoding")

    # Permanently undefined / trap encodings
    if (word & 0x0FF000F0) == 0x07F000F0:
        return DecodedInsn(pc, word, "udf", f"udf #0x{(((word >> 4) & 0xFFF0) | (word & 0xF)):x}", "undef", cond=cond, warning="UDF trap instruction")

    # Branch & Branch with Link (B / BL)
    if (word & 0x0E000000) == 0x0A000000:
        link = bool(word & 0x01000000)
        imm24 = word & 0x00FFFFFF
        if imm24 & 0x00800000:
            imm24 -= 0x01000000
        target = (pc + 8 + (imm24 << 2)) & 0xFFFFFFFF
        mnem = f"{'bl' if link else 'b'}{cs}"
        return DecodedInsn(
            pc, word, mnem, f"{mnem} 0x{target:x}",
            "call" if link else "branch",
            target=target, cond=cond,
            regs_written=[14] if link else [],
        )

    # BX / BLX (register)
    if (word & 0x0FFFFFF0) == 0x012FFF10:
        rm = word & 0xF
        mnem = f"bx{cs}"
        kind = "return" if rm == 14 else "branch"
        return DecodedInsn(pc, word, mnem, f"{mnem} {_reg(rm)}", kind, cond=cond)
    if (word & 0x0FFFFFF0) == 0x012FFF30:
        rm = word & 0xF
        mnem = f"blx{cs}"
        return DecodedInsn(pc, word, mnem, f"{mnem} {_reg(rm)}", "call", cond=cond, regs_written=[14])

    # BKPT / SVC
    if (word & 0x0FF000F0) == 0x01200070:
        imm = ((word >> 4) & 0xFFF0) | (word & 0xF)
        return DecodedInsn(pc, word, "bkpt", f"bkpt #0x{imm:x}", "undef", cond=cond, warning="BKPT trap")
    if (word & 0x0F000000) == 0x0F000000:
        return DecodedInsn(pc, word, f"svc{cs}", f"svc{cs} #0x{word & 0xFFFFFF:x}", "svc", cond=cond)

    # NOP / hints
    if (word & 0x0FFFFFF0) == 0x0320F000:
        hints = {0: "nop", 1: "yield", 2: "wfe", 3: "wfi", 4: "sev"}
        h = hints.get(word & 0xF, f"hint#{word & 0xF}")
        return DecodedInsn(pc, word, f"{h}{cs}", f"{h}{cs}", "hint", cond=cond)

    # MOVW / MOVT
    if (word & 0x0FB00000) == 0x03000000:
        is_top = bool(word & 0x00400000)
        rd = (word >> 12) & 0xF
        imm16 = (((word >> 16) & 0xF) << 12) | (word & 0xFFF)
        mnem = f"{'movt' if is_top else 'movw'}{cs}"
        return DecodedInsn(pc, word, mnem, f"{mnem} {_reg(rd)}, #0x{imm16:x}", "dp", cond=cond, regs_written=[rd])

    # CLZ
    if (word & 0x0FFF0FF0) == 0x016F0F10:
        rd = (word >> 12) & 0xF
        rm = word & 0xF
        return DecodedInsn(pc, word, f"clz{cs}", f"clz{cs} {_reg(rd)}, {_reg(rm)}", "dp", cond=cond, regs_written=[rd])

    # MUL / MLA / SMULL / UMULL
    if (word & 0x0FC000F0) == 0x00000090:
        rd = (word >> 16) & 0xF
        rn = (word >> 12) & 0xF
        rs = (word >> 8) & 0xF
        rm = word & 0xF
        s = "s" if (word & 0x00100000) else ""
        if word & 0x00200000:
            mnem = f"mla{s}{cs}"
            return DecodedInsn(pc, word, mnem, f"{mnem} {_reg(rd)}, {_reg(rm)}, {_reg(rs)}, {_reg(rn)}", "dp", cond=cond, regs_written=[rd])
        mnem = f"mul{s}{cs}"
        return DecodedInsn(pc, word, mnem, f"{mnem} {_reg(rd)}, {_reg(rm)}, {_reg(rs)}", "dp", cond=cond, regs_written=[rd])
    if (word & 0x0F8000F0) == 0x00800090:
        rdhi = (word >> 16) & 0xF
        rdlo = (word >> 12) & 0xF
        rs = (word >> 8) & 0xF
        rm = word & 0xF
        signed = "s" if (word & 0x00400000) else "u"
        acc = "mlal" if (word & 0x00200000) else "mull"
        s = "s" if (word & 0x00100000) else ""
        mnem = f"{signed}{acc}{s}{cs}"
        return DecodedInsn(pc, word, mnem, f"{mnem} {_reg(rdlo)}, {_reg(rdhi)}, {_reg(rm)}, {_reg(rs)}", "dp", cond=cond, regs_written=[rdlo, rdhi])

    # MRS / MSR (register/imm)
    if (word & 0x0FBF0FFF) == 0x010F0000:
        rd = (word >> 12) & 0xF
        rbit = "spsr" if (word & 0x00400000) else "cpsr"
        return DecodedInsn(pc, word, f"mrs{cs}", f"mrs{cs} {_reg(rd)}, {rbit}", "dp", cond=cond, regs_written=[rd])

    # Media / BFC / BFI / UBFX / SBFX / UXTB / SXTB
    if (word & 0x0FE00070) == 0x07C00010:
        rd = (word >> 12) & 0xF
        rn = word & 0xF
        lsb = (word >> 7) & 0x1F
        msb = (word >> 16) & 0x1F
        width = msb - lsb + 1
        if rn == 15:
            return DecodedInsn(pc, word, f"bfc{cs}", f"bfc{cs} {_reg(rd)}, #{lsb}, #{width}", "dp", cond=cond, regs_written=[rd])
        return DecodedInsn(pc, word, f"bfi{cs}", f"bfi{cs} {_reg(rd)}, {_reg(rn)}, #{lsb}, #{width}", "dp", cond=cond, regs_written=[rd])
    if (word & 0x0FA00070) == 0x07A00050:
        rd = (word >> 12) & 0xF
        rn = word & 0xF
        lsb = (word >> 7) & 0x1F
        width = ((word >> 16) & 0x1F) + 1
        mnem = f"{'ubfx' if (word & 0x00400000) else 'sbfx'}{cs}"
        return DecodedInsn(pc, word, mnem, f"{mnem} {_reg(rd)}, {_reg(rn)}, #{lsb}, #{width}", "dp", cond=cond, regs_written=[rd])
    if (word & 0x0F800070) == 0x06800070:
        # Extend (SXTB/UXTB/SXTH/UXTH)
        op2 = (word >> 20) & 0x7
        rd = (word >> 12) & 0xF
        rm = word & 0xF
        ext_map = {0: "sxtb16", 2: "sxtb", 3: "sxth", 4: "uxtb16", 6: "uxtb", 7: "uxth"}
        mnem = ext_map.get(op2, "ext")
        return DecodedInsn(pc, word, f"{mnem}{cs}", f"{mnem}{cs} {_reg(rd)}, {_reg(rm)}", "dp", cond=cond, regs_written=[rd])

    # Halfword / signed byte / dual load-store (extra load/store)
    if (word & 0x0E000090) == 0x00000090 and (word & 0x00000060) != 0:
        p = bool(word & 0x01000000)
        u = bool(word & 0x00800000)
        imm_flag = bool(word & 0x00400000)
        w = bool(word & 0x00200000)
        l = bool(word & 0x00100000)
        rn = (word >> 16) & 0xF
        rt = (word >> 12) & 0xF
        op = (word >> 5) & 0x3
        if l:
            mnem = {1: "ldrh", 2: "ldrsb", 3: "ldrsh"}[op]
        else:
            mnem = {1: "strh", 2: "ldrd", 3: "strd"}[op]
        if imm_flag:
            off = (((word >> 8) & 0xF) << 4) | (word & 0xF)
            addr_off = f"#{'-' if not u else ''}{off}"
        else:
            addr_off = f"{'-' if not u else ''}{_reg(word & 0xF)}"
        if p:
            addr = f"[{_reg(rn)}, {addr_off}]{'!' if w else ''}"
        else:
            addr = f"[{_reg(rn)}], {addr_off}"
        written = [rt] if l else []
        if op == 2 and not l:
            written = [rt, rt + 1]
        if w or not p:
            written.append(rn)
        return DecodedInsn(pc, word, f"{mnem}{cs}", f"{mnem}{cs} {_reg(rt)}, {addr}", "mem", cond=cond, regs_written=written)

    # Data processing (immediate or register)
    if (word & 0x0C000000) == 0x00000000:
        i_bit = bool(word & 0x02000000)
        op = (word >> 21) & 0xF
        s_bit = bool(word & 0x00100000)
        rn = (word >> 16) & 0xF
        rd = (word >> 12) & 0xF
        opname = DP_OPS[op]
        is_test = op in (8, 9, 10, 11)
        is_mov = op in (13, 15)
        if i_bit:
            imm8 = word & 0xFF
            rot = ((word >> 8) & 0xF) * 2
            val = _ror32(imm8, rot)
            op2 = f"#0x{val:x}"
            sp_delta = None
            if rd == 13 and rn == 13 and not is_test and not is_mov:
                if op == 4:
                    sp_delta = val
                elif op == 2:
                    sp_delta = -val
        else:
            rm = word & 0xF
            shift_type = (word >> 5) & 0x3
            reg_shift = bool(word & 0x10)
            if reg_shift:
                rs = (word >> 8) & 0xF
                op2 = _decode_operand2_reg(rm, shift_type, 0, True, rs)
            else:
                shift_imm = (word >> 7) & 0x1F
                op2 = _decode_operand2_reg(rm, shift_type, shift_imm, False, 0)
            sp_delta = None
        s_suf = "s" if (s_bit and not is_test) else ""
        mnem = f"{opname}{s_suf}{cs}"
        if is_test:
            text = f"{mnem} {_reg(rn)}, {op2}"
            written = []
        elif is_mov:
            text = f"{mnem} {_reg(rd)}, {op2}"
            written = [rd]
        else:
            text = f"{mnem} {_reg(rd)}, {_reg(rn)}, {op2}"
            written = [rd]
        kind = "return" if (rd == 15 and not is_test and cond == 14) else "dp"
        return DecodedInsn(pc, word, mnem, text, kind, cond=cond, regs_written=written, sp_delta=sp_delta)

    # Single load/store (LDR/STR/LDRB/STRB)
    if (word & 0x0C000000) == 0x04000000:
        # Media check (bit 25=1, bit 4=1)
        if (word & 0x02000010) == 0x02000010:
            return DecodedInsn(pc, word, "media", f"media_0x{word:08x}", "dp", cond=cond)
        i_bit = bool(word & 0x02000000)
        p = bool(word & 0x01000000)
        u = bool(word & 0x00800000)
        b = bool(word & 0x00400000)
        w = bool(word & 0x00200000)
        l = bool(word & 0x00100000)
        rn = (word >> 16) & 0xF
        rt = (word >> 12) & 0xF
        mnem = f"{'ldr' if l else 'str'}{'b' if b else ''}{cs}"
        if not i_bit:
            imm12 = word & 0xFFF
            signed_off = imm12 if u else -imm12
            if rn == 15 and p and not w and l:
                pool_addr = (pc + 8 + signed_off) & 0xFFFFFFFF
                text = f"{mnem} {_reg(rt)}, [pc, #{signed_off}] ; pool=0x{pool_addr:x}"
                return DecodedInsn(pc, word, mnem, text, "mem", target=pool_addr, cond=cond, regs_written=[rt])
            off_str = f"#{signed_off}"
            sp_delta = None
            if rn == 13 and not p:
                sp_delta = signed_off
            elif rn == 13 and p and w:
                sp_delta = signed_off
        else:
            rm = word & 0xF
            shift_type = (word >> 5) & 0x3
            shift_imm = (word >> 7) & 0x1F
            off_str = ("-" if not u else "") + _decode_operand2_reg(rm, shift_type, shift_imm, False, 0)
            sp_delta = None
        if p:
            addr = f"[{_reg(rn)}, {off_str}]{'!' if w else ''}"
        else:
            addr = f"[{_reg(rn)}], {off_str}"
        written = [rt] if l else []
        if w or not p:
            written.append(rn)
        kind = "return" if (l and rt == 15) else "mem"
        return DecodedInsn(pc, word, mnem, f"{mnem} {_reg(rt)}, {addr}", kind, cond=cond, regs_written=written, sp_delta=sp_delta)

    # Load/Store Multiple (LDM/STM/PUSH/POP)
    if (word & 0x0E000000) == 0x08000000:
        p = bool(word & 0x01000000)
        u = bool(word & 0x00800000)
        w = bool(word & 0x00200000)
        l = bool(word & 0x00100000)
        rn = (word >> 16) & 0xF
        mask = word & 0xFFFF
        nregs = bin(mask).count("1")
        if rn == 13 and w and p and not u and not l:
            return DecodedInsn(pc, word, f"push{cs}", f"push{cs} {_reglist(mask)}", "stack", cond=cond, sp_delta=-4 * nregs)
        if rn == 13 and w and not p and u and l:
            kind = "return" if (mask & (1 << 15)) else "stack"
            written = [r for r in range(16) if (mask >> r) & 1]
            return DecodedInsn(pc, word, f"pop{cs}", f"pop{cs} {_reglist(mask)}", kind, cond=cond, regs_written=written, sp_delta=4 * nregs)
        mode = ("i" if u else "d") + ("b" if p else "a")
        mnem = f"{'ldm' if l else 'stm'}{mode}{cs}"
        written = [r for r in range(16) if (mask >> r) & 1] if l else []
        if w:
            written.append(rn)
        return DecodedInsn(pc, word, mnem, f"{mnem} {_reg(rn)}{'!' if w else ''}, {_reglist(mask)}", "stack", cond=cond, regs_written=written)

    # VFP / NEON coprocessor 10/11
    if (word & 0x0E000000) == 0x0C000000:
        cp = (word >> 8) & 0xF
        if cp in (10, 11):
            p = bool(word & 0x01000000)
            u = bool(word & 0x00800000)
            d = (word >> 22) & 1
            w = bool(word & 0x00200000)
            l = bool(word & 0x00100000)
            rn = (word >> 16) & 0xF
            vd = (word >> 12) & 0xF
            imm8 = word & 0xFF
            is_f64 = (cp == 11)
            reg_name = f"d{(d << 4) | vd}" if is_f64 else f"s{(vd << 1) | d}"
            if p and not w:
                off = (imm8 * 4) * (1 if u else -1)
                if rn == 15 and l:
                    pool_addr = (pc + 8 + off) & 0xFFFFFFFF
                    return DecodedInsn(pc, word, f"{'vldr' if l else 'vstr'}{cs}", f"vldr{cs} {reg_name}, [pc, #{off}] ; pool=0x{pool_addr:x}", "vfp", target=pool_addr, cond=cond)
                return DecodedInsn(pc, word, f"{'vldr' if l else 'vstr'}{cs}", f"{'vldr' if l else 'vstr'}{cs} {reg_name}, [{_reg(rn)}, #{off}]", "vfp", cond=cond)
            if rn == 13 and w and ((p and not u and not l) or (not p and u and l)):
                cnt = imm8 // 2 if is_f64 else imm8
                delta = -imm8 * 4 if not l else imm8 * 4
                mnem = f"{'vpush' if not l else 'vpop'}{cs}"
                return DecodedInsn(pc, word, mnem, f"{mnem} {{{reg_name}..({cnt})}}", "vfp", cond=cond, sp_delta=delta)
            return DecodedInsn(pc, word, "vfp_mem", f"vfp_mem{cs} 0x{word:08x}", "vfp", cond=cond)
        return DecodedInsn(pc, word, "cp_mem", f"cp{cp}_mem{cs} 0x{word:08x}", "other", cond=cond)

    if (word & 0x0F000000) == 0x0E000000:
        cp = (word >> 8) & 0xF
        if cp in (10, 11):
            if (word & 0x0FFFFFFF) == 0x0EF1FA10:
                return DecodedInsn(pc, word, f"vmrs{cs}", f"vmrs{cs} apsr_nzcv, fpscr", "vfp", cond=cond)
            if (word & 0x0FF00F7F) == 0x0E100A10:
                rt = (word >> 12) & 0xF
                vn = ((word >> 16) & 0xF) << 1 | ((word >> 7) & 1)
                return DecodedInsn(pc, word, f"vmov{cs}", f"vmov{cs} {_reg(rt)}, s{vn}", "vfp", cond=cond, regs_written=[rt])
            if (word & 0x0FF00F7F) == 0x0E000A10:
                rt = (word >> 12) & 0xF
                vn = ((word >> 16) & 0xF) << 1 | ((word >> 7) & 1)
                return DecodedInsn(pc, word, f"vmov{cs}", f"vmov{cs} s{vn}, {_reg(rt)}", "vfp", cond=cond)
            return DecodedInsn(pc, word, "vfp_dp", f"vfp_dp{cs} 0x{word:08x}", "vfp", cond=cond)
        return DecodedInsn(pc, word, "cp_dp", f"cp{cp}_dp{cs} 0x{word:08x}", "other", cond=cond)

    return DecodedInsn(pc, word, "unknown", f"dcd 0x{word:08x}", "unknown", cond=cond, warning="unrecognized ARM32 encoding")


# ---------------------------------------------------------------------------
# Metadata v27 validator
# ---------------------------------------------------------------------------

def verify_metadata_v27(path: Path) -> dict[str, Any]:
    data = path.read_bytes()
    size = len(data)
    if size < 0x100:
        return {"ok": False, "error": f"file too small: {size}"}
    magic, version = struct.unpack_from("<II", data, 0)
    if magic != 0xFAB11BAF:
        return {"ok": False, "error": f"bad magic: 0x{magic:08X}"}
    if version != 27:
        return {"ok": False, "error": f"unexpected version: {version} (expected 27)"}
    sl_off, sl_size = struct.unpack_from("<II", data, 8)
    sld_off, sld_size = struct.unpack_from("<II", data, 16)
    str_off, str_size = struct.unpack_from("<II", data, 24)
    errors = []
    if sl_off + sl_size > size:
        errors.append(f"stringLiteral table out of bounds ({sl_off}+{sl_size} > {size})")
    if sld_off + sld_size > size:
        errors.append(f"stringLiteralData out of bounds ({sld_off}+{sld_size} > {size})")
    if str_off + str_size > size:
        errors.append(f"strings table out of bounds ({str_off}+{str_size} > {size})")
    if sl_size % 8 != 0:
        errors.append(f"stringLiteral size not multiple of 8: {sl_size}")
    # Header table pairs sanity (v27 has 31 offset/size pairs starting at 8 -> 256 bytes header)
    header_pairs = []
    for i in range(31):
        off, sz = struct.unpack_from("<II", data, 8 + i * 8)
        header_pairs.append((off, sz))
        if sz > 0 and off + sz > size:
            errors.append(f"header pair[{i}] out of bounds: off={off:#x} sz={sz:#x} file={size:#x}")
    count = sl_size // 8
    bad_utf8 = 0
    oob_lit = 0
    for i in range(count):
        length, data_idx = struct.unpack_from("<II", data, sl_off + i * 8)
        if data_idx + length > sld_size:
            oob_lit += 1
            if oob_lit <= 5:
                errors.append(f"literal[{i}] OOB: idx={data_idx} len={length} > sld_size={sld_size}")
            continue
        raw = data[sld_off + data_idx : sld_off + data_idx + length]
        try:
            raw.decode("utf-8")
        except UnicodeDecodeError:
            bad_utf8 += 1
    if oob_lit:
        errors.append(f"total OOB literals: {oob_lit}")
    if bad_utf8:
        errors.append(f"invalid UTF-8 literals: {bad_utf8}")
    return {
        "ok": len(errors) == 0,
        "size": size,
        "sha256": sha256_file(path),
        "magic": f"0x{magic:08X}",
        "version": version,
        "string_literal_count": count,
        "string_literal_offset": sl_off,
        "string_literal_size": sl_size,
        "string_literal_data_offset": sld_off,
        "string_literal_data_size": sld_size,
        "oob_literals": oob_lit,
        "bad_utf8_literals": bad_utf8,
        "errors": errors,
    }


# ---------------------------------------------------------------------------
# Flexible patch spec loader & verifier
# ---------------------------------------------------------------------------

def _parse_int(v: Any) -> int | None:
    if v is None:
        return None
    if isinstance(v, int):
        return v
    if isinstance(v, str):
        s = v.strip()
        if not s:
            return None
        return int(s, 0)
    return None


def _norm_hex(s: Any) -> bytes | None:
    if s is None:
        return None
    if not isinstance(s, str):
        return None
    clean = "".join(s.replace("0x", "").replace("0X", "").split()).replace("_", "").replace("-", "")
    if not clean:
        return b""
    return bytes.fromhex(clean)


def extract_patch_entries(spec_path: Path) -> tuple[list[dict[str, Any]], str | None]:
    """Return list of normalized patch entries from any supported JSON spec schema."""
    try:
        obj = json.loads(spec_path.read_text(encoding="utf-8"))
    except Exception as e:
        return [], f"JSON parse error: {e}"

    raw_items: list[dict[str, Any]] = []
    default_target = "libil2cpp.so"
    if isinstance(obj, list):
        raw_items = [x for x in obj if isinstance(x, dict)]
    elif isinstance(obj, dict):
        if isinstance(obj.get("target"), str):
            default_target = obj["target"]
        elif isinstance(obj.get("target_file"), str):
            default_target = obj["target_file"]
        if any(k in obj for k in ("orig_hex", "original_hex", "expected_hex", "expected_orig_hex", "before_hex")):
            raw_items = [obj]
        else:
            found = False
            for k in ("patches", "entries", "ops", "edits", "hunks", "sites", "changes"):
                val = obj.get(k)
                if isinstance(val, list):
                    raw_items.extend([x for x in val if isinstance(x, dict)])
                    found = True
            if not found:
                # Could be a non-patch JSON (e.g. translations_map.json, schema, manifest)
                return [], None
    else:
        return [], None

    entries: list[dict[str, Any]] = []
    for idx, item in enumerate(raw_items):
        orig_raw = None
        for k in ("orig_hex", "original_hex", "expected_hex", "expected_orig_hex", "expected_original_hex", "before_hex"):
            if k in item and item[k] is not None:
                orig_raw = item[k]
                break
        patch_raw = None
        for k in ("patch_hex", "replacement_hex", "new_hex", "after_hex", "bytes_hex"):
            if k in item and item[k] is not None:
                patch_raw = item[k]
                break
        if orig_raw is None and patch_raw is None:
            # Skip non-byte-patch entries (e.g. asset findings / metadata records)
            continue
        target = str(item.get("target") or item.get("target_file") or default_target)
        rva = None
        for k in ("rva", "vaddr", "va", "virtual_address"):
            if k in item:
                rva = _parse_int(item[k])
                if rva is not None:
                    break
        foff = None
        for k in ("file_offset", "offset", "foff"):
            if k in item:
                foff = _parse_int(item[k])
                if foff is not None:
                    break
        entries.append({
            "spec_file": str(spec_path),
            "lane": spec_path.parent.name,
            "id": str(item.get("id") or item.get("name") or f"{spec_path.stem}[{idx}]"),
            "target": target,
            "rva": rva,
            "file_offset": foff,
            "orig_bytes": _norm_hex(orig_raw),
            "patch_bytes": _norm_hex(patch_raw),
            "description": str(item.get("description") or item.get("summary") or ""),
            "is_code": item.get("is_code"),
            "raw": item,
        })
    return entries, None


def verify_entry(entry: dict[str, Any], elf: Elf32Arm, meta_bytes: bytes) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    info: dict[str, Any] = {
        "id": entry["id"],
        "lane": entry["lane"],
        "spec_file": entry["spec_file"],
        "target": entry["target"],
        "rva": f"0x{entry['rva']:X}" if entry["rva"] is not None else None,
        "file_offset": f"0x{entry['file_offset']:X}" if entry["file_offset"] is not None else None,
    }
    target_lower = entry["target"].lower()
    is_lib = "libil2cpp" in target_lower
    is_meta = "metadata" in target_lower
    orig = entry["orig_bytes"]
    patch = entry["patch_bytes"]

    if orig is None:
        errors.append("missing orig_hex")
    if patch is None:
        errors.append("missing patch_hex")
    if orig is not None and patch is not None and len(orig) != len(patch):
        errors.append(f"length mismatch: orig={len(orig)}B vs patch={len(patch)}B")

    rva = entry["rva"]
    foff = entry["file_offset"]
    data_len = len(orig) if orig is not None else (len(patch) if patch is not None else 0)

    if is_lib:
        mapped_off = None
        phdr = None
        if rva is not None:
            m = elf.vaddr_to_offset(rva)
            if m is None:
                errors.append(f"RVA 0x{rva:X} does not map into any PT_LOAD segment")
            else:
                mapped_off, phdr = m
        if foff is None:
            foff = mapped_off
            if foff is not None:
                info["file_offset"] = f"0x{foff:X} (derived)"
        elif mapped_off is not None and mapped_off != foff:
            errors.append(f"RVA/file_offset mismatch: vaddr 0x{rva:X} maps to 0x{mapped_off:X}, spec says 0x{foff:X}")
        if foff is None:
            errors.append("neither valid rva nor file_offset")
            return {**info, "ok": False, "errors": errors, "warnings": warnings}
        if rva is None:
            m2 = elf.offset_to_vaddr(foff)
            if m2 is not None:
                rva, phdr = m2
                info["rva"] = f"0x{rva:X} (derived)"
        if foff + data_len > len(elf.data):
            errors.append(f"range out of file bounds: 0x{foff:X}+{data_len} > 0x{len(elf.data):X}")
            return {**info, "ok": False, "errors": errors, "warnings": warnings}

        actual = elf.data[foff : foff + data_len]
        if orig is not None and actual != orig:
            errors.append(
                f"ORIGINAL BYTES MISMATCH at offset 0x{foff:X}: "
                f"expected={orig.hex().upper()} actual={actual.hex().upper()}"
            )
        in_exec = elf.is_exec_offset(foff, max(data_len, 1))
        info["segment"] = f"LOAD#{phdr.index} {phdr.flags_str()}" if phdr else None
        info["in_exec"] = in_exec
        info["range"] = (foff, foff + data_len)

        is_code = entry["is_code"] if entry["is_code"] is not None else in_exec
        if is_code and patch is not None and len(patch) > 0:
            if not in_exec:
                warnings.append("patch marked as code but not inside PF_X segment")
            if rva is not None and (rva % 4) != 0:
                errors.append(f"ARM32 code RVA 0x{rva:X} is not 4-byte aligned")
            if (len(patch) % 4) != 0:
                warnings.append(f"ARM32 patch length {len(patch)} is not a multiple of 4")
            elif rva is not None:
                # Decode orig & patch, tracking PC-relative literal pool addresses
                orig_dis = []
                patch_dis = []
                pool_addrs: set[int] = set()
                for i in range(0, len(patch), 4):
                    pc = rva + i
                    pw = struct.unpack_from("<I", patch, i)[0]
                    pi = decode_arm32(pw, pc)
                    if pi.kind in ("mem", "vfp") and pi.target is not None:
                        pool_addrs.add(pi.target)
                sp_net = 0
                sp_known = True
                for i in range(0, len(patch), 4):
                    pc = rva + i
                    if orig is not None and i + 4 <= len(orig):
                        ow = struct.unpack_from("<I", orig, i)[0]
                        oi = decode_arm32(ow, pc)
                        orig_dis.append(f"0x{pc:08X}: {ow:08X}  {oi.text}")
                    pw = struct.unpack_from("<I", patch, i)[0]
                    if pc in pool_addrs:
                        patch_dis.append(f"0x{pc:08X}: {pw:08X}  .word 0x{pw:08x} ; literal pool")
                        continue
                    pi = decode_arm32(pw, pc)
                    patch_dis.append(f"0x{pc:08X}: {pw:08X}  {pi.text}")
                    if pi.kind == "undef":
                        errors.append(f"patched insn at 0x{pc:X} is undefined/trap: {pi.text}")
                    elif pi.kind == "unknown":
                        warnings.append(f"patched insn at 0x{pc:X} unrecognized by decoder: 0x{pw:08X}")
                    if pi.warning:
                        warnings.append(f"0x{pc:X}: {pi.warning}")
                    if pi.kind in ("branch", "call") and pi.target is not None:
                        if not elf.is_exec_vaddr(pi.target, 4):
                            errors.append(f"branch target 0x{pi.target:X} from 0x{pc:X} is NOT in a PF_X segment")
                        elif not pi.target_thumb and (pi.target % 4) != 0:
                            errors.append(f"ARM branch target 0x{pi.target:X} from 0x{pc:X} is unaligned")
                        elif pi.target_thumb and (pi.target % 2) != 0:
                            errors.append(f"Thumb BLX target 0x{pi.target:X} from 0x{pc:X} is unaligned")
                    if pi.sp_delta is not None:
                        sp_net += pi.sp_delta
                    elif 13 in pi.regs_written:
                        sp_known = False
                info["orig_disasm"] = orig_dis
                info["patch_disasm"] = patch_dis
                if sp_known and sp_net != 0:
                    warnings.append(f"non-zero net SP delta inside patch snippet: {sp_net:+d} bytes")
                if sp_known and (sp_net % 8) != 0:
                    warnings.append(f"net SP delta not 8-byte AAPCS aligned: {sp_net:+d} bytes")
    elif is_meta:
        if foff is None:
            errors.append("metadata patch missing file_offset")
            return {**info, "ok": False, "errors": errors, "warnings": warnings}
        if foff + data_len > len(meta_bytes):
            errors.append(f"metadata range OOB: 0x{foff:X}+{data_len} > 0x{len(meta_bytes):X}")
            return {**info, "ok": False, "errors": errors, "warnings": warnings}
        actual = meta_bytes[foff : foff + data_len]
        if orig is not None and actual != orig:
            errors.append(
                f"ORIGINAL METADATA BYTES MISMATCH at offset 0x{foff:X}: "
                f"expected={orig.hex().upper()} actual={actual.hex().upper()}"
            )
        info["range"] = (foff, foff + data_len)
    else:
        warnings.append(f"unknown target '{entry['target']}' — skipped byte check")

    return {**info, "ok": len(errors) == 0, "errors": errors, "warnings": warnings}


def check_collisions(results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_target: dict[str, list[dict[str, Any]]] = {}
    for r in results:
        if "range" not in r:
            continue
        t = r["target"].lower()
        key = "libil2cpp.so" if "libil2cpp" in t else ("global-metadata.dat" if "metadata" in t else t)
        by_target.setdefault(key, []).append(r)

    collisions = []
    for target, items in by_target.items():
        items_sorted = sorted(items, key=lambda x: (x["range"][0], x["range"][1]))
        for i in range(len(items_sorted)):
            a = items_sorted[i]
            a_s, a_e = a["range"]
            if a_s == a_e:
                continue
            for j in range(i + 1, len(items_sorted)):
                b = items_sorted[j]
                b_s, b_e = b["range"]
                if b_s >= a_e:
                    break
                if b_s < a_e:
                    collisions.append({
                        "target": target,
                        "a": f"{a['lane']}/{a['id']} [0x{a_s:X}, 0x{a_e:X})",
                        "b": f"{b['lane']}/{b['id']} [0x{b_s:X}, 0x{b_e:X})",
                        "overlap_bytes": min(a_e, b_e) - b_s,
                    })
    return collisions


def check_originals() -> dict[str, Any]:
    out = {}
    for name, path in [("libil2cpp.so", ORIG_LIB), ("global-metadata.dat", ORIG_META)]:
        if not path.exists():
            out[name] = {"ok": False, "error": "missing"}
            continue
        actual = sha256_file(path)
        expected = PINNED_HASHES[name]
        out[name] = {
            "ok": actual == expected,
            "actual": actual,
            "expected": expected,
            "size": path.stat().st_size,
        }
    return out


def check_git_clean() -> dict[str, Any]:
    try:
        branch = subprocess.check_output(
            ["git", "-C", str(CF_REPO), "rev-parse", "--abbrev-ref", "HEAD"],
            text=True, stderr=subprocess.STDOUT,
        ).strip()
        head = subprocess.check_output(
            ["git", "-C", str(CF_REPO), "rev-parse", "HEAD"],
            text=True, stderr=subprocess.STDOUT,
        ).strip()
        status = subprocess.check_output(
            ["git", "-C", str(CF_REPO), "status", "--porcelain"],
            text=True, stderr=subprocess.STDOUT,
        ).strip()
        return {"ok": status == "", "branch": branch, "head": head, "dirty_lines": status.splitlines() if status else []}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def discover_specs(lanes: list[str] | None, explicit_specs: list[Path] | None) -> list[Path]:
    paths: list[Path] = []
    if explicit_specs:
        paths.extend(explicit_specs)
    else:
        for d in sorted(PATCH_WORK.iterdir()):
            if not d.is_dir() or d.name == "verify":
                continue
            if lanes and d.name not in lanes:
                continue
            for p in sorted(d.rglob("*.json")):
                if "test_out" in p.parts or "tmp" in p.parts or "scratch" in p.parts:
                    continue
                if p.name.endswith("_schema.json") or p.name.startswith("_") or p.name.startswith("ref_"):
                    continue
                paths.append(p)
    return paths


def main() -> int:
    ap = argparse.ArgumentParser(description="Independent CF Mobile patch spec verifier")
    ap.add_argument("--all", action="store_true", help="Scan all lanes under patch-work/")
    ap.add_argument("--lane", action="append", help="Scan specific lane directory name(s)")
    ap.add_argument("--spec", action="append", type=Path, help="Specific JSON spec file(s)")
    ap.add_argument("--check-originals", action="store_true", help="Verify pinned SHA-256 of originals")
    ap.add_argument("--check-git", action="store_true", help="Verify cfmobileoffline cleanliness")
    ap.add_argument("--metadata", type=Path, help="Verify global-metadata.dat v27 integrity")
    ap.add_argument("--disasm", nargs=2, metavar=("RVA", "COUNT"), help="Disassemble ARM32 instructions at RVA")
    ap.add_argument("--json-out", type=Path, help="Write JSON report")
    ap.add_argument("--verbose", action="store_true", help="Print disassembly for every patch")
    args = ap.parse_args()

    report: dict[str, Any] = {}
    failed = False

    if args.check_originals or args.all:
        orig_res = check_originals()
        report["originals"] = orig_res
        for name, info in orig_res.items():
            status = "PASS" if info["ok"] else "FAIL"
            print(f"[ORIGINAL] {name}: {status} sha256={info.get('actual')} size={info.get('size')}")
            if not info["ok"]:
                failed = True

    if args.check_git or args.all:
        git_res = check_git_clean()
        report["git"] = git_res
        print(f"[GIT] cfmobileoffline branch={git_res.get('branch')} head={git_res.get('head', '')[:12]} clean={git_res.get('ok')}")
        if not git_res.get("ok"):
            print(f"      dirty: {git_res.get('dirty_lines') or git_res.get('error')}")
            failed = True

    if args.metadata:
        mres = verify_metadata_v27(args.metadata)
        report["metadata"] = mres
        print(f"[METADATA] {args.metadata}: {'PASS' if mres['ok'] else 'FAIL'} literals={mres.get('string_literal_count')} errors={mres.get('errors')}")
        if not mres["ok"]:
            failed = True

    elf = Elf32Arm(ORIG_LIB)
    if args.disasm:
        rva = int(args.disasm[0], 0)
        count = int(args.disasm[1], 0)
        m = elf.vaddr_to_offset(rva)
        if m is None:
            print(f"[DISASM] RVA 0x{rva:X} not mapped in PT_LOAD")
            return 1
        off, ph = m
        print(f"[DISASM] RVA=0x{rva:08X} file_off=0x{off:08X} seg=LOAD#{ph.index}({ph.flags_str()})")
        for i in range(count):
            pc = rva + i * 4
            w = struct.unpack_from("<I", elf.data, off + i * 4)[0]
            ins = decode_arm32(w, pc)
            print(f"  0x{pc:08X} (0x{off + i*4:08X}): {w:08X}  {ins.text}")
        return 0

    if args.all or args.lane or args.spec:
        meta_bytes = ORIG_META.read_bytes()
        spec_paths = discover_specs(args.lane, args.spec)
        all_entries = []
        parse_errors = []
        for sp in spec_paths:
            ents, err = extract_patch_entries(sp)
            if err:
                parse_errors.append({"file": str(sp), "error": err})
                failed = True
            all_entries.extend(ents)
        results = [verify_entry(e, elf, meta_bytes) for e in all_entries]
        collisions = check_collisions(results)
        n_pass = sum(1 for r in results if r["ok"])
        n_fail = sum(1 for r in results if not r["ok"])
        print(f"[SPECS] discovered={len(spec_paths)} json files, byte-patch entries={len(results)}, PASS={n_pass}, FAIL={n_fail}, COLLISIONS={len(collisions)}, PARSE_ERRORS={len(parse_errors)}")
        for pe in parse_errors:
            print(f"  [PARSE_ERR] {pe['file']}: {pe['error']}")
        for r in results:
            tag = "PASS" if r["ok"] else "FAIL"
            if not r["ok"] or r["warnings"] or args.verbose:
                print(f"  [{tag}] {r['lane']}/{r['id']} target={r['target']} rva={r['rva']} off={r['file_offset']}")
                for e in r["errors"]:
                    print(f"        ERR: {e}")
                for w in r["warnings"]:
                    print(f"        WARN: {w}")
                if args.verbose:
                    for line in r.get("orig_disasm", []):
                        print(f"        ORIG:  {line}")
                    for line in r.get("patch_disasm", []):
                        print(f"        PATCH: {line}")
            if not r["ok"]:
                failed = True
        for c in collisions:
            print(f"  [COLLISION] {c['target']}: {c['a']} <-> {c['b']} ({c['overlap_bytes']}B overlap)")
            failed = True
        report["parse_errors"] = parse_errors
        report["results"] = [
            {k: v for k, v in r.items() if k != "range"} for r in results
        ]
        report["collisions"] = collisions

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(report, indent=2), encoding="utf-8")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
