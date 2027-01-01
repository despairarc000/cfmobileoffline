#!/usr/bin/env python3
"""Read-only ELF32 ARM32 inspector and targeted disassembler (stdlib only)."""

from __future__ import annotations

import hashlib
import struct
import sys
from pathlib import Path

EXPECTED_LIB_SHA256 = "ED5B510562D576B4607790A5D8741920C3C08A256EFB223D95AC045C3455408E"
EXPECTED_META_SHA256 = "CFC2B0DEBD688F23FF5731039808C17BCE6462F725314CAA823724136E4D6C36"

COND_NAMES = [
    "eq", "ne", "cs", "cc", "mi", "pl", "vs", "vc",
    "hi", "ls", "ge", "lt", "gt", "le", "", "nv",
]
DP_OPS = [
    "and", "eor", "sub", "rsb", "add", "adc", "sbc", "rsc",
    "tst", "teq", "cmp", "cmn", "orr", "mov", "bic", "mvn",
]
SHIFT_NAMES = ["lsl", "lsr", "asr", "ror"]


def reg_name(r: int) -> str:
    if r == 13:
        return "sp"
    if r == 14:
        return "lr"
    if r == 15:
        return "pc"
    return f"r{r}"


def ror32(val: int, rot: int) -> int:
    rot &= 31
    if rot == 0:
        return val & 0xFFFFFFFF
    return ((val >> rot) | (val << (32 - rot))) & 0xFFFFFFFF


def decode_arm_imm12(imm12: int) -> int:
    rot = ((imm12 >> 8) & 0xF) * 2
    val = imm12 & 0xFF
    return ror32(val, rot)


def sign_extend(val: int, bits: int) -> int:
    sign = 1 << (bits - 1)
    return (val & (sign - 1)) - (val & sign)


def parse_reglist(mask: int) -> str:
    regs = [reg_name(i) for i in range(16) if (mask >> i) & 1]
    return "{" + ", ".join(regs) + "}"


def sreg_name(idx: int) -> str:
    return f"s{idx}"


def dreg_name(idx: int) -> str:
    return f"d{idx}"


def decode_vfp_imm_f32(imm8: int) -> float:
    sign = (imm8 >> 7) & 1
    exp_bits = (imm8 >> 4) & 7
    frac = imm8 & 0xF
    e = ((exp_bits ^ 4) - 4)
    # 2^e * (1 + frac/16)
    val = (1.0 + frac / 16.0) * (2.0 ** e)
    return -val if sign else val


def decode_arm32(insn: int, pc: int) -> str:
    cond_idx = (insn >> 28) & 0xF
    cond = COND_NAMES[cond_idx]

    # Unconditional instructions (0xF)
    if cond_idx == 0xF:
        if (insn & 0x0E000000) == 0x0A000000:
            h = (insn >> 24) & 1
            imm24 = sign_extend(insn & 0xFFFFFF, 24)
            target = (pc + 8 + (imm24 << 2) + (h << 1)) & 0xFFFFFFFF
            return f"blx 0x{target:08x}"
        return f".word 0x{insn:08x} ; uncond"

    # Branch / Branch with link
    if (insn & 0x0E000000) == 0x0A000000:
        link = (insn >> 24) & 1
        imm24 = sign_extend(insn & 0xFFFFFF, 24)
        target = (pc + 8 + (imm24 << 2)) & 0xFFFFFFFF
        mn = "bl" if link else "b"
        return f"{mn}{cond} 0x{target:08x}"

    # BX / BLX register
    if (insn & 0x0FFFFFF0) == 0x012FFF10:
        rm = insn & 0xF
        return f"bx{cond} {reg_name(rm)}"
    if (insn & 0x0FFFFFF0) == 0x012FFF30:
        rm = insn & 0xF
        return f"blx{cond} {reg_name(rm)}"

    # MOVW / MOVT (ARMv6T2/v7)
    if (insn & 0x0FB00000) == 0x03000000:
        imm16 = (((insn >> 16) & 0xF) << 12) | (insn & 0xFFF)
        rd = (insn >> 12) & 0xF
        mn = "movt" if ((insn >> 22) & 1) else "movw"
        return f"{mn}{cond} {reg_name(rd)}, #0x{imm16:x}"

    # NOP
    if (insn & 0x0FFFFFFF) == 0x0320F000:
        return f"nop{cond}"

    # VFP / NEON coprocessor 10/11
    cp = (insn >> 8) & 0xF
    if (insn & 0x0E000000) == 0x0C000000 and cp in (10, 11):
        is_double = (cp == 11)
        # VLDR / VSTR
        if (insn & 0x0F300000) == 0x0D100000 or (insn & 0x0F300000) == 0x0D000000:
            is_load = bool((insn >> 20) & 1)
            u = (insn >> 23) & 1
            d_bit = (insn >> 22) & 1
            rn = (insn >> 16) & 0xF
            vd = (insn >> 12) & 0xF
            imm8 = (insn & 0xFF) << 2
            off = imm8 if u else -imm8
            if is_double:
                reg = dreg_name((d_bit << 4) | vd)
            else:
                reg = sreg_name((vd << 1) | d_bit)
            mn = "vldr" if is_load else "vstr"
            extra = ""
            if rn == 15:
                extra = f" ; addr=0x{(pc + 8 + off) & 0xFFFFFFFF:x}"
            return f"{mn}{cond} {reg}, [{reg_name(rn)}, #{off}]{extra}"

        # VLDM / VSTM / VPUSH / VPOP
        if (insn & 0x0E000000) == 0x0C000000 and not ((insn >> 24) & 1):
            p = (insn >> 24) & 1
            u = (insn >> 23) & 1
            d_bit = (insn >> 22) & 1
            w = (insn >> 21) & 1
            l = (insn >> 20) & 1
            rn = (insn >> 16) & 0xF
            vd = (insn >> 12) & 0xF
            imm8 = insn & 0xFF
            if is_double:
                start = (d_bit << 4) | vd
                cnt = imm8 // 2
                regs = [dreg_name(start + i) for i in range(cnt)]
            else:
                start = (vd << 1) | d_bit
                cnt = imm8
                regs = [sreg_name(start + i) for i in range(cnt)]
            if rn == 13 and w and l and u and not p:
                return f"vpop{cond} {{{', '.join(regs)}}}"
            if rn == 13 and w and not l and not u and p:
                return f"vpush{cond} {{{', '.join(regs)}}}"
            mn = ("vldm" if l else "vstm") + ("ia" if u else "db")
            wb = "!" if w else ""
            return f"{mn}{cond} {reg_name(rn)}{wb}, {{{', '.join(regs)}}}"

    # VPUSH (note p=1, u=0, w=1, l=0, rn=13)
    if (insn & 0x0FBF0E00) == 0x0D2D0A00:
        is_double = ((insn >> 8) & 1) == 1
        d_bit = (insn >> 22) & 1
        vd = (insn >> 12) & 0xF
        imm8 = insn & 0xFF
        if is_double:
            start = (d_bit << 4) | vd
            regs = [dreg_name(start + i) for i in range(imm8 // 2)]
        else:
            start = (vd << 1) | d_bit
            regs = [sreg_name(start + i) for i in range(imm8)]
        return f"vpush{cond} {{{', '.join(regs)}}}"

    # VMOV single <-> ARM core reg
    if (insn & 0x0FE00F7F) == 0x0E000A10:
        op = (insn >> 20) & 1
        vn = (insn >> 16) & 0xF
        n_bit = (insn >> 7) & 1
        rt = (insn >> 12) & 0xF
        sn = (vn << 1) | n_bit
        if op == 1:
            return f"vmov{cond} {reg_name(rt)}, {sreg_name(sn)}"
        return f"vmov{cond} {sreg_name(sn)}, {reg_name(rt)}"

    # VFP data processing (cp10/11)
    if (insn & 0x0F000E10) == 0x0E000A00:
        sz = (insn >> 8) & 1  # 0=f32, 1=f64
        suf = ".f64" if sz else ".f32"
        d_bit = (insn >> 22) & 1
        vd = (insn >> 12) & 0xF
        n_bit = (insn >> 7) & 1
        vn = (insn >> 16) & 0xF
        m_bit = (insn >> 5) & 1
        vm = insn & 0xF
        def vr(v: int, b: int) -> str:
            return dreg_name((b << 4) | v) if sz else sreg_name((v << 1) | b)
        opc1 = (insn >> 20) & 0xF
        opc2 = (insn >> 16) & 0xF
        opc3 = (insn >> 6) & 3
        if (opc1 & 0xB) == 0x0:  # VMLA / VMLS
            mn = "vmls" if (opc3 & 1) else "vmla"
            return f"{mn}{cond}{suf} {vr(vd, d_bit)}, {vr(vn, n_bit)}, {vr(vm, m_bit)}"
        if (opc1 & 0xB) == 0x2:  # VMUL / VNMUL
            mn = "vnmul" if (opc3 & 1) else "vmul"
            return f"{mn}{cond}{suf} {vr(vd, d_bit)}, {vr(vn, n_bit)}, {vr(vm, m_bit)}"
        if (opc1 & 0xB) == 0x3:  # VADD / VSUB
            mn = "vsub" if (opc3 & 1) else "vadd"
            return f"{mn}{cond}{suf} {vr(vd, d_bit)}, {vr(vn, n_bit)}, {vr(vm, m_bit)}"
        if (opc1 & 0xB) == 0x8:  # VDIV
            return f"vdiv{cond}{suf} {vr(vd, d_bit)}, {vr(vn, n_bit)}, {vr(vm, m_bit)}"
        if (opc1 & 0xB) == 0xB:
            if opc3 == 1 and opc2 == 0:
                return f"vmov{cond}{suf} {vr(vd, d_bit)}, {vr(vm, m_bit)}"
            if opc3 == 3 and opc2 == 0:
                return f"vabs{cond}{suf} {vr(vd, d_bit)}, {vr(vm, m_bit)}"
            if opc3 == 1 and opc2 == 1:
                return f"vneg{cond}{suf} {vr(vd, d_bit)}, {vr(vm, m_bit)}"
            if opc3 == 3 and opc2 == 1:
                return f"vsqrt{cond}{suf} {vr(vd, d_bit)}, {vr(vm, m_bit)}"
            if opc2 in (4, 5):
                mn = "vcmpe" if (opc3 & 2) else "vcmp"
                if opc2 == 5:
                    return f"{mn}{cond}{suf} {vr(vd, d_bit)}, #0.0"
                return f"{mn}{cond}{suf} {vr(vd, d_bit)}, {vr(vm, m_bit)}"
            if opc2 == 7 and opc3 == 3:
                return f"vcvt.{'f32.f64' if sz else 'f64.f32'}{cond} {dreg_name((d_bit<<4)|vd) if not sz else sreg_name((vd<<1)|d_bit)}, {vr(vm, m_bit)}"
            if opc2 in (0xC, 0xD) and opc3 in (1, 3):
                return f"vcvt{cond}.{'s32' if opc2 == 0xD else 'u32'}{suf} {sreg_name((vd<<1)|d_bit)}, {vr(vm, m_bit)}"
            if opc2 == 8 and (opc3 & 1):
                src_t = "s32" if (insn & (1 << 7)) else "u32"
                return f"vcvt{cond}{suf}.{src_t} {vr(vd, d_bit)}, {sreg_name((vm<<1)|m_bit)}"
            if not (opc3 & 1):  # VMOV imm
                imm8 = ((insn >> 16) & 0xF) << 4 | (insn & 0xF)
                if not sz:
                    return f"vmov{cond}.f32 {sreg_name((vd<<1)|d_bit)}, #{decode_vfp_imm_f32(imm8):g}"
        return f"vfp{cond} 0x{insn:08x}"

    # VMRS APSR_nzcv, FPSCR
    if (insn & 0x0FFFFFFF) == 0x0EF1FA10:
        return f"vmrs{cond} apsr_nzcv, fpscr"
    if (insn & 0x0FFF0FFF) == 0x0EF10A10:
        rt = (insn >> 12) & 0xF
        return f"vmrs{cond} {reg_name(rt)}, fpscr"

    # LDM / STM / PUSH / POP
    if (insn & 0x0E000000) == 0x08000000:
        p = (insn >> 24) & 1
        u = (insn >> 23) & 1
        w = (insn >> 21) & 1
        l = (insn >> 20) & 1
        rn = (insn >> 16) & 0xF
        rlist = insn & 0xFFFF
        if rn == 13 and w:
            if not l and p and not u:
                return f"push{cond} {parse_reglist(rlist)}"
            if l and not p and u:
                return f"pop{cond} {parse_reglist(rlist)}"
        mode = ("i" if u else "d") + ("b" if p else "a")
        mn = ("ldm" if l else "stm") + mode
        wb = "!" if w else ""
        return f"{mn}{cond} {reg_name(rn)}{wb}, {parse_reglist(rlist)}"

    # LDRH / STRH / LDRSB / LDRSH / LDRD / STRD
    if (insn & 0x0E000090) == 0x00000090 and ((insn >> 5) & 3) != 0:
        p = (insn >> 24) & 1
        u = (insn >> 23) & 1
        i = (insn >> 22) & 1
        w = (insn >> 21) & 1
        l = (insn >> 20) & 1
        rn = (insn >> 16) & 0xF
        rt = (insn >> 12) & 0xF
        op = (insn >> 5) & 3
        if l == 0 and op == 2:
            mn = "ldrd"
        elif l == 0 and op == 3:
            mn = "strd"
        elif l == 1 and op == 1:
            mn = "ldrh"
        elif l == 0 and op == 1:
            mn = "strh"
        elif l == 1 and op == 2:
            mn = "ldrsb"
        elif l == 1 and op == 3:
            mn = "ldrsh"
        else:
            mn = "ldst_ext"
        if i:
            imm = (((insn >> 8) & 0xF) << 4) | (insn & 0xF)
            off = f"#{'-' if not u else ''}{imm}"
        else:
            rm = insn & 0xF
            off = f"{'' if u else '-'}{reg_name(rm)}"
        if p:
            wb = "!" if w else ""
            return f"{mn}{cond} {reg_name(rt)}, [{reg_name(rn)}, {off}]{wb}"
        return f"{mn}{cond} {reg_name(rt)}, [{reg_name(rn)}], {off}"

    # LDR / STR / LDRB / STRB
    if (insn & 0x0C000000) == 0x04000000:
        i = (insn >> 25) & 1
        p = (insn >> 24) & 1
        u = (insn >> 23) & 1
        b = (insn >> 22) & 1
        w = (insn >> 21) & 1
        l = (insn >> 20) & 1
        rn = (insn >> 16) & 0xF
        rt = (insn >> 12) & 0xF
        mn = ("ldr" if l else "str") + ("b" if b else "")
        if not i:
            imm = insn & 0xFFF
            off_val = imm if u else -imm
            if imm == 0:
                addr_s = f"[{reg_name(rn)}]"
            else:
                addr_s = f"[{reg_name(rn)}, #{off_val}]" if p else f"[{reg_name(rn)}], #{off_val}"
            if p and w:
                addr_s += "!"
            extra = ""
            if l and not b and rn == 15 and p:
                extra = f" ; lit_addr=0x{(pc + 8 + off_val) & 0xFFFFFFFF:x}"
            return f"{mn}{cond} {reg_name(rt)}, {addr_s}{extra}"
        else:
            rm = insn & 0xF
            stype = SHIFT_NAMES[(insn >> 5) & 3]
            sh = (insn >> 7) & 0x1F
            sign = "" if u else "-"
            sh_s = f", {stype} #{sh}" if sh else ""
            wb = "!" if (p and w) else ""
            return f"{mn}{cond} {reg_name(rt)}, [{reg_name(rn)}, {sign}{reg_name(rm)}{sh_s}]{wb}"

    # Data processing (immediate & register)
    if (insn & 0x0C000000) == 0x00000000:
        i = (insn >> 25) & 1
        op = (insn >> 21) & 0xF
        s = (insn >> 20) & 1
        rn = (insn >> 16) & 0xF
        rd = (insn >> 12) & 0xF
        mn = DP_OPS[op]
        suf = "s" if (s and op not in (8, 9, 10, 11)) else ""
        if i:
            imm = decode_arm_imm12(insn & 0xFFF)
            op2 = f"#0x{imm:x}" if imm >= 16 else f"#{imm}"
        else:
            rm = insn & 0xF
            stype = SHIFT_NAMES[(insn >> 5) & 3]
            if (insn & 0x10) == 0:
                sh = (insn >> 7) & 0x1F
                op2 = f"{reg_name(rm)}, {stype} #{sh}" if sh else reg_name(rm)
            else:
                rs = (insn >> 8) & 0xF
                op2 = f"{reg_name(rm)}, {stype} {reg_name(rs)}"
        if op in (13, 15):  # mov/mvn
            return f"{mn}{suf}{cond} {reg_name(rd)}, {op2}"
        if op in (8, 9, 10, 11):  # tst/teq/cmp/cmn
            return f"{mn}{cond} {reg_name(rn)}, {op2}"
        return f"{mn}{suf}{cond} {reg_name(rd)}, {reg_name(rn)}, {op2}"

    return f".word 0x{insn:08x}"


class ELF32:
    def __init__(self, path: str | Path, verify_sha: bool = True):
        self.path = Path(path)
        self.data = self.path.read_bytes()
        self.sha256 = hashlib.sha256(self.data).hexdigest().upper()
        if verify_sha and self.sha256 != EXPECTED_LIB_SHA256:
            raise ValueError(f"SHA256 mismatch: {self.sha256} != {EXPECTED_LIB_SHA256}")
        if self.data[:4] != b"\x7fELF" or self.data[4] != 1 or self.data[5] != 1:
            raise ValueError("Not ELF32 little-endian")
        (
            e_type, e_machine, e_version, e_entry, e_phoff, e_shoff,
            e_flags, e_ehsize, e_phentsize, e_phnum, e_shentsize, e_shnum, e_shstrndx
        ) = struct.unpack_from("<HHIIIIIHHHHHH", self.data, 16)
        self.e_machine = e_machine
        self.phdrs = []
        for i in range(e_phnum):
            off = e_phoff + i * e_phentsize
            p_type, p_offset, p_vaddr, p_paddr, p_filesz, p_memsz, p_flags, p_align = struct.unpack_from(
                "<IIIIIIII", self.data, off
            )
            self.phdrs.append({
                "index": i, "type": p_type, "offset": p_offset, "vaddr": p_vaddr,
                "paddr": p_paddr, "filesz": p_filesz, "memsz": p_memsz,
                "flags": p_flags, "align": p_align,
            })

    def vaddr_to_offset(self, va: int) -> int:
        for p in self.phdrs:
            if p["type"] == 1:  # PT_LOAD
                if p["vaddr"] <= va < p["vaddr"] + p["filesz"]:
                    return p["offset"] + (va - p["vaddr"])
        raise KeyError(f"VA 0x{va:x} not mapped in PT_LOAD filesz")

    def read_u32(self, va: int) -> int:
        off = self.vaddr_to_offset(va)
        return struct.unpack_from("<I", self.data, off)[0]

    def read_f32(self, va: int) -> float:
        off = self.vaddr_to_offset(va)
        return struct.unpack_from("<f", self.data, off)[0]

    def read_bytes(self, va: int, size: int) -> bytes:
        off = self.vaddr_to_offset(va)
        return self.data[off:off + size]

    def disasm(self, start_va: int, end_va: int) -> str:
        lines = []
        va = start_va
        while va < end_va:
            off = self.vaddr_to_offset(va)
            insn = struct.unpack_from("<I", self.data, off)[0]
            text = decode_arm32(insn, va)
            extra = ""
            if " ; lit_addr=0x" in text:
                lit_s = text.split(" ; lit_addr=0x")[1].split()[0]
                lit_va = int(lit_s, 16)
                try:
                    lit_u = self.read_u32(lit_va)
                    extra = f" [0x{lit_u:08x}]"
                except Exception:
                    pass
            elif "vldr" in text and " ; addr=0x" in text:
                lit_s = text.split(" ; addr=0x")[1].split()[0]
                lit_va = int(lit_s, 16)
                try:
                    if " d" in text:
                        lit_d = struct.unpack_from("<d", self.data, self.vaddr_to_offset(lit_va))[0]
                        extra = f" [{lit_d!r}]"
                    else:
                        lit_f = self.read_f32(lit_va)
                        lit_u = self.read_u32(lit_va)
                        extra = f" [{lit_f!r} / 0x{lit_u:08x}]"
                except Exception:
                    pass
            lines.append(f"0x{va:08x} (off 0x{off:08x}): {insn:08x}  {text}{extra}")
            va += 4
        return "\n".join(lines)

    def find_exec_caves(self, min_bytes: int = 64) -> list[tuple[int, int, int]]:
        """Return (va, file_off, length) of zero-filled runs in PF_X PT_LOAD segments."""
        caves = []
        for p in self.phdrs:
            if p["type"] == 1 and (p["flags"] & 1):  # PT_LOAD & PF_X
                seg = self.data[p["offset"]:p["offset"] + p["filesz"]]
                run_start = None
                for i, b in enumerate(seg):
                    if b == 0:
                        if run_start is None:
                            run_start = i
                    else:
                        if run_start is not None:
                            run_len = i - run_start
                            # Align start up to 4
                            a_start = (run_start + 3) & ~3
                            a_end = i & ~3
                            if a_end - a_start >= min_bytes:
                                caves.append((p["vaddr"] + a_start, p["offset"] + a_start, a_end - a_start))
                            run_start = None
                if run_start is not None:
                    a_start = (run_start + 3) & ~3
                    a_end = len(seg) & ~3
                    if a_end - a_start >= min_bytes:
                        caves.append((p["vaddr"] + a_start, p["offset"] + a_start, a_end - a_start))
        return caves


def main() -> int:
    lib_path = Path(r"d:\AI WORKSPACE\cfstuff\cfapk\lib\armeabi-v7a\libil2cpp.so")
    elf = ELF32(lib_path, verify_sha=True)
    if len(sys.argv) < 2:
        print(f"SHA256 OK: {elf.sha256}")
        for p in elf.phdrs:
            if p["type"] == 1:
                print(
                    f"PT_LOAD[{p['index']}]: off=0x{p['offset']:x} va=0x{p['vaddr']:x} "
                    f"filesz=0x{p['filesz']:x} memsz=0x{p['memsz']:x} flags=0x{p['flags']:x}"
                )
        caves = elf.find_exec_caves(64)
        print(f"Found {len(caves)} PF_X zero caves >= 64 bytes (top 10 by size):")
        for va, off, ln in sorted(caves, key=lambda x: -x[2])[:10]:
            print(f"  va=0x{va:08x} off=0x{off:08x} len={ln} (0x{ln:x})")
        return 0
    if sys.argv[1] == "dis":
        start = int(sys.argv[2], 16)
        end = int(sys.argv[3], 16)
        print(elf.disasm(start, end))
        return 0
    if sys.argv[1] == "caves":
        min_b = int(sys.argv[2]) if len(sys.argv) > 2 else 64
        caves = elf.find_exec_caves(min_b)
        for va, off, ln in sorted(caves, key=lambda x: -x[2])[:30]:
            print(f"va=0x{va:08x} off=0x{off:08x} len={ln} (0x{ln:x})")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
