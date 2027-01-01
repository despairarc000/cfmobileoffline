#!/usr/bin/env python3
"""Minimal pure-Python ARM32 (A32) disassembler + ELF32 PHDR mapper for read-only analysis."""
from __future__ import annotations

import hashlib
import struct
from pathlib import Path

EXPECTED_LIBIL2CPP_SHA256 = "ED5B510562D576B4607790A5D8741920C3C08A256EFB223D95AC045C3455408E"
EXPECTED_METADATA_SHA256 = "CFC2B0DEBD688F23FF5731039808C17BCE6462F725314CAA823724136E4D6C36"

COND = [
    "eq", "ne", "cs", "cc", "mi", "pl", "vs", "vc",
    "hi", "ls", "ge", "lt", "gt", "le", "", "nv",
]
DP_OPS = [
    "and", "eor", "sub", "rsb", "add", "adc", "sbc", "rsc",
    "tst", "teq", "cmp", "cmn", "orr", "mov", "bic", "mvn",
]
SHIFTS = ["lsl", "lsr", "asr", "ror"]


def _reg(n: int) -> str:
    return {11: "fp", 12: "ip", 13: "sp", 14: "lr", 15: "pc"}.get(n, f"r{n}")


def _ror32(val: int, rot: int) -> int:
    rot &= 31
    if rot == 0:
        return val & 0xFFFFFFFF
    return ((val >> rot) | (val << (32 - rot))) & 0xFFFFFFFF


def _sign_ext(val: int, bits: int) -> int:
    sign = 1 << (bits - 1)
    return (val ^ sign) - sign


def disasm_arm32(word: int, pc_addr: int) -> str:
    """Decode one 32-bit A32 instruction at virtual address pc_addr."""
    cond_n = (word >> 28) & 0xF
    cond = COND[cond_n]

    if cond_n == 0xF:
        # Unconditional encodings (BLX imm, VFP, etc.)
        if (word & 0x0E000000) == 0x0A000000:
            imm24 = _sign_ext(word & 0xFFFFFF, 24)
            h = (word >> 24) & 1
            target = (pc_addr + 8 + (imm24 << 2) + (h << 1)) & 0xFFFFFFFF
            return f"blx 0x{target:08x}"
        return f".word 0x{word:08x}  ; uncond"

    top3 = (word >> 25) & 0x7

    # Branch / Branch with link
    if (word & 0x0E000000) == 0x0A000000:
        link = "l" if (word & 0x01000000) else ""
        imm24 = _sign_ext(word & 0xFFFFFF, 24)
        target = (pc_addr + 8 + (imm24 << 2)) & 0xFFFFFFFF
        return f"b{link}{cond} 0x{target:08x}"

    # BX / BLX reg
    if (word & 0x0FFFFFF0) == 0x012FFF10:
        return f"bx{cond} {_reg(word & 0xF)}"
    if (word & 0x0FFFFFF0) == 0x012FFF30:
        return f"blx{cond} {_reg(word & 0xF)}"

    # MOVW / MOVT (ARMv7)
    if (word & 0x0FB00000) == 0x03000000:
        imm = ((word >> 4) & 0xF000) | (word & 0xFFF)
        rd = (word >> 12) & 0xF
        return f"movw{cond} {_reg(rd)}, #0x{imm:x}"
    if (word & 0x0FB00000) == 0x03400000:
        imm = ((word >> 4) & 0xF000) | (word & 0xFFF)
        rd = (word >> 12) & 0xF
        return f"movt{cond} {_reg(rd)}, #0x{imm:x}"

    # NOP
    if word == 0xE320F000:
        return "nop"

    # Multiply
    if (word & 0x0FC000F0) == 0x00000090:
        a = (word >> 21) & 1
        s = "s" if (word & (1 << 20)) else ""
        rd = (word >> 16) & 0xF
        ra = (word >> 12) & 0xF
        rm = (word >> 8) & 0xF
        rn = word & 0xF
        if a:
            return f"mla{cond}{s} {_reg(rd)}, {_reg(rn)}, {_reg(rm)}, {_reg(ra)}"
        return f"mul{cond}{s} {_reg(rd)}, {_reg(rn)}, {_reg(rm)}"

    # Extra load/store halfword / signed byte (LDRH/STRH/LDRSB/LDRSH/LDRD/STRD)
    if (word & 0x0E000090) == 0x00000090 and (word & 0x00000060) != 0:
        p = (word >> 24) & 1
        u = (word >> 23) & 1
        i = (word >> 22) & 1
        w = (word >> 21) & 1
        l = (word >> 20) & 1
        rn = (word >> 16) & 0xF
        rt = (word >> 12) & 0xF
        sh = (word >> 5) & 3
        if not l and sh == 2:
            mnem = "ldrd"
        elif not l and sh == 3:
            mnem = "strd"
        elif l and sh == 1:
            mnem = "ldrh"
        elif l and sh == 2:
            mnem = "ldrsb"
        elif l and sh == 3:
            mnem = "ldrsh"
        elif not l and sh == 1:
            mnem = "strh"
        else:
            return f".word 0x{word:08x}  ; extra ls"
        if i:
            imm8 = ((word >> 4) & 0xF0) | (word & 0xF)
            off = f"#{'-' if not u else ''}0x{imm8:x}"
        else:
            off = f"{'-' if not u else ''}{_reg(word & 0xF)}"
        if p:
            wb = "!" if w else ""
            return f"{mnem}{cond} {_reg(rt)}, [{_reg(rn)}, {off}]{wb}"
        return f"{mnem}{cond} {_reg(rt)}, [{_reg(rn)}], {off}"

    # Data processing (immediate & register)
    if top3 in (0, 1):
        op = (word >> 21) & 0xF
        s = (word >> 20) & 1
        rn = (word >> 16) & 0xF
        rd = (word >> 12) & 0xF
        mnem = DP_OPS[op]
        if top3 == 1:
            rot = ((word >> 8) & 0xF) * 2
            imm = _ror32(word & 0xFF, rot)
            rhs = f"#0x{imm:x}"
        else:
            rm = word & 0xF
            stype = (word >> 5) & 3
            if (word & 0x10) == 0:
                shamt = (word >> 7) & 0x1F
                if stype == 0 and shamt == 0:
                    rhs = _reg(rm)
                else:
                    rhs = f"{_reg(rm)}, {SHIFTS[stype]} #{shamt}"
            else:
                rs = (word >> 8) & 0xF
                rhs = f"{_reg(rm)}, {SHIFTS[stype]} {_reg(rs)}"
        s_ch = "s" if s and op not in (8, 9, 10, 11) else ""
        if op in (8, 9, 10, 11):
            return f"{mnem}{cond} {_reg(rn)}, {rhs}"
        if op in (13, 15):
            return f"{mnem}{cond}{s_ch} {_reg(rd)}, {rhs}"
        return f"{mnem}{cond}{s_ch} {_reg(rd)}, {_reg(rn)}, {rhs}"

    # Load / Store word/byte
    if top3 in (2, 3):
        if top3 == 3 and (word & 0x10):
            return f".word 0x{word:08x}  ; media"
        p = (word >> 24) & 1
        u = (word >> 23) & 1
        b = (word >> 22) & 1
        w = (word >> 21) & 1
        l = (word >> 20) & 1
        rn = (word >> 16) & 0xF
        rt = (word >> 12) & 0xF
        mnem = ("ldr" if l else "str") + ("b" if b else "")
        sign = "" if u else "-"
        if top3 == 2:
            imm12 = word & 0xFFF
            off = f"#{sign}0x{imm12:x}"
            note = ""
            if l and not b and rn == 15 and p:
                lit_va = (pc_addr + 8 + (imm12 if u else -imm12)) & 0xFFFFFFFF
                note = f"  ; [0x{lit_va:08x}]"
        else:
            rm = word & 0xF
            stype = (word >> 5) & 3
            shamt = (word >> 7) & 0x1F
            if stype == 0 and shamt == 0:
                off = f"{sign}{_reg(rm)}"
            else:
                off = f"{sign}{_reg(rm)}, {SHIFTS[stype]} #{shamt}"
            note = ""
        if p:
            wb = "!" if w else ""
            return f"{mnem}{cond} {_reg(rt)}, [{_reg(rn)}, {off}]{wb}{note}"
        return f"{mnem}{cond} {_reg(rt)}, [{_reg(rn)}], {off}{note}"

    # LDM / STM (including PUSH / POP)
    if top3 == 4:
        p = (word >> 24) & 1
        u = (word >> 23) & 1
        w = (word >> 21) & 1
        l = (word >> 20) & 1
        rn = (word >> 16) & 0xF
        rlist = word & 0xFFFF
        regs = ", ".join(_reg(i) for i in range(16) if (rlist >> i) & 1)
        if not l and rn == 13 and p and not u and w:
            return f"push{cond} {{{regs}}}"
        if l and rn == 13 and not p and u and w:
            return f"pop{cond} {{{regs}}}"
        mode = ("i" if u else "d") + ("b" if p else "a")
        wb = "!" if w else ""
        return f"{'ldm' if l else 'stm'}{mode}{cond} {_reg(rn)}{wb}, {{{regs}}}"

    # VFP subset (VLDR/VSTR/VMOV/VPUSH/VPOP/VCMP/VMRS/VCVT)
    if (word & 0x0F000E00) == 0x0E000A00 and (word & 0x00000010) == 0:
        is_dbl = (word >> 8) & 1
        ch = "d" if is_dbl else "s"
        d = (word >> 22) & 1
        n = (word >> 16) & 0xF
        m = word & 0xF
        vd_s = ((word >> 12) & 0xF) << 1 | d
        vn_s = (n << 1) | ((word >> 7) & 1)
        vm_s = (m << 1) | ((word >> 5) & 1)
        vd = (d << 4) | ((word >> 12) & 0xF) if is_dbl else vd_s
        vn = (((word >> 7) & 1) << 4) | n if is_dbl else vn_s
        vm = (((word >> 5) & 1) << 4) | m if is_dbl else vm_s
        opc1 = (word >> 20) & 0xF
        opc2 = (word >> 16) & 0xF
        opc3 = (word >> 6) & 0x3
        # VMRS APSR_nzcv, fpscr
        if (word & 0x0FF00FFF) == 0x0EF10A10:
            rt = (word >> 12) & 0xF
            return f"vmrs{cond} {'APSR_nzcv' if rt == 15 else _reg(rt)}, fpscr"
        if (opc1 & 0b1011) == 0b1011:  # misc (vmov, vcmp, vcvt, etc.)
            if opc2 == 0 and opc3 in (1, 3):
                return f"vmov{cond}.{'f64' if is_dbl else 'f32'} {ch}{vd}, {ch}{vm}"
            if opc2 == 4 and opc3 in (1, 3):
                e = "e" if (word >> 7) & 1 else ""
                return f"vcmp{e}{cond}.{'f64' if is_dbl else 'f32'} {ch}{vd}, {ch}{vm}"
            if opc2 == 5 and opc3 in (1, 3):
                e = "e" if (word >> 7) & 1 else ""
                return f"vcmp{e}{cond}.{'f64' if is_dbl else 'f32'} {ch}{vd}, #0.0"
            if opc2 in (8, 12, 13):
                op_map = {8: ("f32", "s32"), 12: ("s32", "f32"), 13: ("u32", "f32")}
                dt, st = op_map[opc2]
                return f"vcvt{cond}.{dt}.{st} s{vd_s}, s{vm_s}"
        if (opc1 & 0b1011) == 0b0011 and (word & 0x40) == 0:
            return f"vadd{cond}.{'f64' if is_dbl else 'f32'} {ch}{vd}, {ch}{vn}, {ch}{vm}"
        if (opc1 & 0b1011) == 0b0011 and (word & 0x40) != 0:
            return f"vsub{cond}.{'f64' if is_dbl else 'f32'} {ch}{vd}, {ch}{vn}, {ch}{vm}"
        if (opc1 & 0b1011) == 0b0010 and (word & 0x40) == 0:
            return f"vmul{cond}.{'f64' if is_dbl else 'f32'} {ch}{vd}, {ch}{vn}, {ch}{vm}"
        if (opc1 & 0b1011) == 0b1000 and (word & 0x40) == 0:
            return f"vdiv{cond}.{'f64' if is_dbl else 'f32'} {ch}{vd}, {ch}{vn}, {ch}{vm}"
        if (opc1 & 0b1011) == 0b1011 and (word & 0x80) == 0x80 and opc2 == 0 and opc3 in (0, 2):
            pass
    if (word & 0x0FF00E00) == 0x0E000A00 and (word & 0x00000010) == 0x00000010:
        pass
    # VMOV Rt <-> Sn
    if (word & 0x0FE00F7F) == 0x0E000A10:
        l = (word >> 20) & 1
        rt = (word >> 12) & 0xF
        sn = ((word >> 16) & 0xF) << 1 | ((word >> 7) & 1)
        return f"vmov{cond} {_reg(rt)}, s{sn}" if l else f"vmov{cond} s{sn}, {_reg(rt)}"
    if (word & 0x0E000E00) == 0x0C000A00:
        is_dbl = (word >> 8) & 1
        reg_ch = "d" if is_dbl else "s"
        p = (word >> 24) & 1
        u = (word >> 23) & 1
        d = (word >> 22) & 1
        w = (word >> 21) & 1
        l = (word >> 20) & 1
        rn = (word >> 16) & 0xF
        vd = ((word >> 12) & 0xF) if is_dbl else (((word >> 12) & 0xF) << 1 | d)
        if is_dbl:
            vd |= d << 4
        imm8 = word & 0xFF
        if p and not w:
            off = imm8 * 4
            sign = "" if u else "-"
            mnem = "vldr" if l else "vstr"
            note = ""
            if l and rn == 15:
                lit_va = (pc_addr + 8 + (off if u else -off)) & 0xFFFFFFFF
                note = f"  ; [0x{lit_va:08x}]"
            return f"{mnem}{cond} {reg_ch}{vd}, [{_reg(rn)}, #{sign}0x{off:x}]{note}"
        if not p and u and w and l and rn == 13:
            cnt = imm8 // 2 if is_dbl else imm8
            return f"vpop{cond} {{{reg_ch}{vd}..{reg_ch}{vd + cnt - 1}}}"
        if p and not u and w and not l and rn == 13:
            cnt = imm8 // 2 if is_dbl else imm8
            return f"vpush{cond} {{{reg_ch}{vd}..{reg_ch}{vd + cnt - 1}}}"

    return f".word 0x{word:08x}"


class Elf32:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.data = self.path.read_bytes()
        self.sha256 = hashlib.sha256(self.data).hexdigest().upper()
        self.e_phoff = struct.unpack_from("<I", self.data, 28)[0]
        self.e_phentsize, self.e_phnum = struct.unpack_from("<HH", self.data, 42)
        self.phdrs = []
        for i in range(self.e_phnum):
            p_type, p_off, p_va, p_pa, p_fsz, p_msz, p_flg, p_aln = struct.unpack_from(
                "<8I", self.data, self.e_phoff + i * self.e_phentsize
            )
            self.phdrs.append(
                {
                    "idx": i, "type": p_type, "offset": p_off, "vaddr": p_va,
                    "paddr": p_pa, "filesz": p_fsz, "memsz": p_msz,
                    "flags": p_flg, "align": p_aln,
                }
            )

    def vaddr_to_offset(self, va: int) -> int:
        for p in self.phdrs:
            if p["type"] == 1 and p["vaddr"] <= va < p["vaddr"] + p["filesz"]:
                return p["offset"] + (va - p["vaddr"])
        raise ValueError(f"vaddr 0x{va:x} not in any PT_LOAD file range")

    def read_word(self, va: int) -> int:
        off = self.vaddr_to_offset(va)
        return struct.unpack_from("<I", self.data, off)[0]

    def read_bytes(self, va: int, n: int) -> bytes:
        off = self.vaddr_to_offset(va)
        return self.data[off : off + n]

    def dump_func(self, start_va: int, end_va: int, title: str = "") -> str:
        lines = []
        if title:
            lines.append(f"=== {title} [0x{start_va:08x}..0x{end_va:08x}) ===")
        for va in range(start_va, end_va, 4):
            off = self.vaddr_to_offset(va)
            w = struct.unpack_from("<I", self.data, off)[0]
            asm = disasm_arm32(w, va)
            if "  ; [0x" in asm:
                lit_hex = asm.split("[0x")[1].split("]")[0]
                lit_va = int(lit_hex, 16)
                try:
                    lit_val = self.read_word(lit_va)
                    asm += f" = 0x{lit_val:08x}"
                except ValueError:
                    pass
            lines.append(f"  0x{va:08x} (off 0x{off:08x}): {w:08x}  {asm}")
        return "\n".join(lines)


def encode_b_bl(src_va: int, dst_va: int, link: bool = False, cond: int = 0xE) -> int:
    diff = dst_va - (src_va + 8)
    if diff % 4 != 0:
        raise ValueError(f"Unaligned branch diff: {diff}")
    imm24 = diff >> 2
    if not (-0x800000 <= imm24 <= 0x7FFFFF):
        raise ValueError(f"Branch out of range: 0x{src_va:x} -> 0x{dst_va:x}")
    return (cond << 28) | (0b1011 if link else 0b1010) << 24 | (imm24 & 0xFFFFFF)


if __name__ == "__main__":
    import sys
    elf = Elf32(sys.argv[1])
    print(f"SHA256={elf.sha256} LEN={len(elf.data)}")
    for p in elf.phdrs:
        if p["type"] == 1:
            print(f"LOAD off=0x{p['offset']:x} va=0x{p['vaddr']:x} fsz=0x{p['filesz']:x} msz=0x{p['memsz']:x} flg=0x{p['flags']:x}")
