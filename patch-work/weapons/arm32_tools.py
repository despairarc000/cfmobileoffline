"""Stdlib-only ELF32 + global-metadata v27 + ARM32/VFP disassembler & encoder."""
import struct
import hashlib

COND_NAMES = [
    "eq", "ne", "cs", "cc", "mi", "pl", "vs", "vc",
    "hi", "ls", "ge", "lt", "gt", "le", "", "nv"
]
REG_NAMES = [
    "r0", "r1", "r2", "r3", "r4", "r5", "r6", "r7",
    "r8", "r9", "r10", "r11", "r12", "sp", "lr", "pc"
]
DP_OPS = [
    "and", "eor", "sub", "rsb", "add", "adc", "sbc", "rsc",
    "tst", "teq", "cmp", "cmn", "orr", "mov", "bic", "mvn"
]
SHIFT_NAMES = ["lsl", "lsr", "asr", "ror"]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


class ELF32:
    def __init__(self, path):
        self.path = path
        with open(path, "rb") as f:
            self.data = f.read()
        e_ident = self.data[:16]
        if e_ident[:4] != b"\x7fELF" or e_ident[4] != 1 or e_ident[5] != 1:
            raise ValueError("Not ELF32 little-endian")
        (
            self.e_type, self.e_machine, self.e_version, self.e_entry,
            self.e_phoff, self.e_shoff, self.e_flags, self.e_ehsize,
            self.e_phentsize, self.e_phnum, self.e_shentsize, self.e_shnum,
            self.e_shstrndx
        ) = struct.unpack_from("<HHIIIIIHHHHHH", self.data, 16)
        self.phdrs = []
        for i in range(self.e_phnum):
            off = self.e_phoff + i * self.e_phentsize
            p_type, p_offset, p_vaddr, p_paddr, p_filesz, p_memsz, p_flags, p_align = struct.unpack_from("<IIIIIIII", self.data, off)
            self.phdrs.append({
                "index": i, "type": p_type, "offset": p_offset, "vaddr": p_vaddr,
                "paddr": p_paddr, "filesz": p_filesz, "memsz": p_memsz,
                "flags": p_flags, "align": p_align
            })
        self.loads = [p for p in self.phdrs if p["type"] == 1]

    def va_to_off(self, va):
        for p in self.loads:
            if p["vaddr"] <= va < p["vaddr"] + p["filesz"]:
                return p["offset"] + (va - p["vaddr"])
        raise ValueError(f"VA 0x{va:X} not in file-backed PT_LOAD")

    def off_to_va(self, off):
        for p in self.loads:
            if p["offset"] <= off < p["offset"] + p["filesz"]:
                return p["vaddr"] + (off - p["offset"])
        raise ValueError(f"File offset 0x{off:X} not in PT_LOAD")

    def read_va(self, va, size):
        off = self.va_to_off(va)
        return self.data[off:off + size]

    def read_u32(self, va):
        return struct.unpack_from("<I", self.data, self.va_to_off(va))[0]

    def read_i32(self, va):
        return struct.unpack_from("<i", self.data, self.va_to_off(va))[0]

    def read_f32(self, va):
        return struct.unpack_from("<f", self.data, self.va_to_off(va))[0]

    def is_exec(self, va):
        for p in self.loads:
            if p["vaddr"] <= va < p["vaddr"] + p["memsz"]:
                return bool(p["flags"] & 1)
        return False


class MetadataV27:
    def __init__(self, path):
        with open(path, "rb") as f:
            self.data = f.read()
        sanity, version = struct.unpack_from("<II", self.data, 0)
        assert sanity == 0xFAB11BAF and version == 27, f"Unexpected metadata sanity={sanity:#x} ver={version}"
        # v27 header: pairs of (offset, size)
        hdr = struct.unpack_from("<64I", self.data, 0)
        self.stringLiteralOffset, self.stringLiteralSize = hdr[2], hdr[3]
        self.stringLiteralDataOffset, self.stringLiteralDataSize = hdr[4], hdr[5]
        self.stringOffset, self.stringSize = hdr[6], hdr[7]
        self.fieldsOffset, self.fieldsSize = hdr[14], hdr[15]
        self.methodsOffset, self.methodsSize = hdr[12], hdr[13]
        self.typeDefsOffset, self.typeDefsSize = hdr[40], hdr[41]
        self.literals = []
        nlit = self.stringLiteralSize // 8
        for i in range(nlit):
            length, data_idx = struct.unpack_from("<Ii", self.data, self.stringLiteralOffset + i * 8)
            s = self.data[self.stringLiteralDataOffset + data_idx:self.stringLiteralDataOffset + data_idx + length]
            self.literals.append(s.decode("utf-8", "replace"))

    def get_string(self, idx):
        start = self.stringOffset + idx
        end = self.data.index(b"\x00", start)
        return self.data[start:end].decode("utf-8", "replace")


def ror32(val, shift):
    shift &= 31
    if shift == 0:
        return val & 0xFFFFFFFF
    return ((val >> shift) | (val << (32 - shift))) & 0xFFFFFFFF


def decode_arm_imm(imm12):
    rot = (imm12 >> 8) & 0xF
    imm8 = imm12 & 0xFF
    return ror32(imm8, rot * 2)


def encode_arm_imm(val):
    val &= 0xFFFFFFFF
    for rot in range(16):
        r = ((val << (rot * 2)) | (val >> (32 - rot * 2))) & 0xFFFFFFFF if rot else val
        if r < 256:
            return (rot << 8) | r
    return None


def fmt_reg_list(mask):
    regs = []
    i = 0
    while i < 16:
        if mask & (1 << i):
            j = i
            while j + 1 < 16 and (mask & (1 << (j + 1))):
                j += 1
            if j > i:
                regs.append(f"{REG_NAMES[i]}-{REG_NAMES[j]}")
            else:
                regs.append(REG_NAMES[i])
            i = j + 1
        else:
            i += 1
    return "{" + ", ".join(regs) + "}"


def fmt_vreg_list(start, count, double=True):
    prefix = "d" if double else "s"
    if count == 0:
        return "{}"
    if count == 1:
        return f"{{{prefix}{start}}}"
    return f"{{{prefix}{start}-{prefix}{start + count - 1}}}"


def fmt_shift(stype, samount, is_reg=False, rs=0):
    if is_reg:
        return f", {SHIFT_NAMES[stype]} {REG_NAMES[rs]}"
    if stype == 0 and samount == 0:
        return ""
    if stype == 3 and samount == 0:
        return ", rrx"
    if samount == 0 and stype in (1, 2):
        samount = 32
    return f", {SHIFT_NAMES[stype]} #{samount}"


def sign_ext(val, bits):
    if val & (1 << (bits - 1)):
        return val - (1 << bits)
    return val


def disasm_arm(insn, addr, elf=None):
    cond = (insn >> 28) & 0xF
    c = COND_NAMES[cond]

    # Unconditional instructions (0xFxxxxxxx)
    if cond == 0xF:
        op_hi = (insn >> 25) & 7
        if op_hi == 0b101:
            h = (insn >> 24) & 1
            imm24 = sign_ext(insn & 0xFFFFFF, 24)
            target = (addr + 8 + (imm24 << 2) + (h << 1)) & 0xFFFFFFFF
            return f"blx 0x{target:x}", target
        if (insn & 0xFFFFF000) == 0xF57FF000:
            sub = (insn >> 4) & 0xF
            if sub == 4:
                return f"dsb #{insn & 0xF}", None
            if sub == 5:
                return f"dmb #{insn & 0xF}", None
            if sub == 6:
                return f"isb #{insn & 0xF}", None
        if (insn & 0xFE100000) == 0xF4100000:
            return f"pld [..]", None
        return f".word 0x{insn:08x}", None

    op1 = (insn >> 25) & 0x7

    # Branch & Branch with Link (101)
    if op1 == 0b101:
        link = (insn >> 24) & 1
        imm24 = sign_ext(insn & 0xFFFFFF, 24)
        target = (addr + 8 + (imm24 << 2)) & 0xFFFFFFFF
        mnem = "bl" if link else "b"
        return f"{mnem}{c} 0x{target:x}", target

    # Coprocessor / VFP / SIMD (110, 111)
    if op1 in (0b110, 0b111):
        cp = (insn >> 8) & 0xF
        if cp in (10, 11):
            double = (cp == 11)
            # VFP Load/Store (110)
            if op1 == 0b110:
                p = (insn >> 24) & 1
                u = (insn >> 23) & 1
                d = (insn >> 22) & 1
                w = (insn >> 21) & 1
                l = (insn >> 20) & 1
                rn = (insn >> 16) & 0xF
                vd_hi = (insn >> 12) & 0xF
                imm8 = insn & 0xFF
                vreg = ((d << 4) | vd_hi) if double else ((vd_hi << 1) | d)
                vname = f"{'d' if double else 's'}{vreg}"
                # VLDR / VSTR: P=1, W=0
                if p == 1 and w == 0:
                    off = imm8 << 2
                    soff = off if u else -off
                    mnem = "vldr" if l else "vstr"
                    extra = ""
                    if rn == 15 and l and elf is not None:
                        lit_va = (addr + 8 + soff) & 0xFFFFFFFF
                        try:
                            if double:
                                raw = struct.unpack_from("<Q", elf.data, elf.va_to_off(lit_va))[0]
                                fval = struct.unpack("<d", struct.pack("<Q", raw))[0]
                                extra = f" ; [0x{lit_va:x}] = {fval!r} (0x{raw:016x})"
                            else:
                                raw = elf.read_u32(lit_va)
                                fval = struct.unpack("<f", struct.pack("<I", raw))[0]
                                extra = f" ; [0x{lit_va:x}] = {fval!r} (0x{raw:08x})"
                        except Exception:
                            pass
                    sign = "" if u else "-"
                    if off == 0:
                        return f"{mnem}{c} {vname}, [{REG_NAMES[rn]}]{extra}", None
                    return f"{mnem}{c} {vname}, [{REG_NAMES[rn]}, #{sign}{off}]{extra}", None
                # VLDM / VSTM / VPUSH / VPOP
                count = (imm8 // 2) if double else imm8
                if p == 0 and u == 1 and w == 1 and l == 1 and rn == 13:
                    return f"vpop{c} {fmt_vreg_list(vreg, count, double)}", None
                if p == 1 and u == 0 and w == 1 and l == 0 and rn == 13:
                    return f"vpush{c} {fmt_vreg_list(vreg, count, double)}", None
                base = ("vldm" if l else "vstm") + ("ia" if u else "db")
                wb = "!" if w else ""
                return f"{base}{c} {REG_NAMES[rn]}{wb}, {fmt_vreg_list(vreg, count, double)}", None
            # VFP Data Processing / Transfer (1110)
            if (insn >> 24) & 1 == 0:
                bit4 = (insn >> 4) & 1
                if bit4 == 1:
                    # Register transfer between ARM and VFP
                    opc1 = (insn >> 21) & 7
                    l = (insn >> 20) & 1
                    vn = (insn >> 16) & 0xF
                    rt = (insn >> 12) & 0xF
                    n = (insn >> 7) & 1
                    opc2 = (insn >> 5) & 3
                    if opc1 == 7 and l == 1 and vn == 1 and n == 0 and opc2 == 0:
                        rd = "APSR_nzcv" if rt == 15 else REG_NAMES[rt]
                        return f"vmrs{c} {rd}, fpscr", None
                    if not double and opc1 == 0 and opc2 == 0:
                        sn = (vn << 1) | n
                        if l:
                            return f"vmov{c} {REG_NAMES[rt]}, s{sn}", None
                        return f"vmov{c} s{sn}, {REG_NAMES[rt]}", None
                    if double and (insn & 0x0FF00F70) == 0x0E000B10:
                        return f"vmov{c} d{vn|(n<<4)}[{opc1>>2}], {REG_NAMES[rt]}", None
                    if double and (insn & 0x0FF00F70) == 0x0E100B10:
                        return f"vmov{c} {REG_NAMES[rt]}, d{vn|(n<<4)}[{opc1>>2}]", None
                    return f"vfp_xfer{c} 0x{insn:08x}", None
                else:
                    # VFP data processing
                    opc1 = (insn >> 20) & 0xF
                    vn = (insn >> 16) & 0xF
                    vd = (insn >> 12) & 0xF
                    n = (insn >> 7) & 1
                    opc3 = (insn >> 6) & 1
                    m = (insn >> 5) & 1
                    vm = insn & 0xF
                    d = (opc1 >> 2) & 1
                    p = "f64" if double else "f32"
                    rn = f"{'d' if double else 's'}{(vn|(n<<4)) if double else ((vn<<1)|n)}"
                    rd = f"{'d' if double else 's'}{(vd|(d<<4)) if double else ((vd<<1)|d)}"
                    rm = f"{'d' if double else 's'}{(vm|(m<<4)) if double else ((vm<<1)|m)}"
                    opc1_nom = opc1 & 0xB
                    if opc1_nom == 0b0011:
                        return f"{'vmls' if opc3 else 'vmla'}{c}.{p} {rd}, {rn}, {rm}", None
                    if opc1_nom == 0b0000:
                        return f"{'vnmls' if opc3 else 'vmla'}{c}.{p} {rd}, {rn}, {rm}", None
                    if opc1_nom == 0b0010:
                        return f"{'vnmul' if opc3 else 'vmul'}{c}.{p} {rd}, {rn}, {rm}", None
                    if opc1_nom == 0b0011:
                        return f"{'vsub' if opc3 else 'vadd'}{c}.{p} {rd}, {rn}, {rm}", None
                    if opc1_nom == 0b0011:
                        pass
                    if opc1_nom == 0b1000:
                        return f"{'vdiv' if opc3==0 else 'vdiv?'}{c}.{p} {rd}, {rn}, {rm}", None
                    if opc1_nom == 0b1011:
                        if opc3 == 0:
                            # vmov imm
                            a = (insn >> 19) & 1
                            b = (insn >> 18) & 1
                            c_bit = (insn >> 17) & 1
                            d_bit = (insn >> 16) & 1
                            imm8 = (a<<7)|(b<<6)|(c_bit<<5)|(d_bit<<4)|(vm)
                            return f"vmov{c}.{p} {rd}, #imm(0x{imm8:02x})", None
                        # unary op based on vn/n
                        sub = (vn << 1) | n
                        if sub == 0:
                            return f"vmov{c}.{p} {rd}, {rm}", None
                        if sub == 1:
                            return f"vabs{c}.{p} {rd}, {rm}", None
                        if sub == 2:
                            return f"vneg{c}.{p} {rd}, {rm}", None
                        if sub == 3:
                            return f"vsqrt{c}.{p} {rd}, {rm}", None
                        if sub == 8:
                            return f"vcmp{c}.{p} {rd}, {rm}", None
                        if sub == 9:
                            return f"vcmpe{c}.{p} {rd}, {rm}", None
                        if sub == 10:
                            return f"vcmp{c}.{p} {rd}, #0.0", None
                        if sub == 11:
                            return f"vcmpe{c}.{p} {rd}, #0.0", None
                        if sub == 14:
                            return f"vcvt{c}.{'f32.f64' if double else 'f64.f32'} {'s'+str((vd<<1)|d) if double else 'd'+str(vd|(d<<4))}, {rm}", None
                        if sub == 16:
                            return f"vcvt{c}.{p}.u32 {rd}, s{(vm<<1)|m}", None
                        if sub == 17:
                            return f"vcvt{c}.{p}.s32 {rd}, s{(vm<<1)|m}", None
                        if sub == 24:
                            return f"vcvtr{c}.u32.{p} s{(vd<<1)|d}, {rm}", None
                        if sub == 25:
                            return f"vcvt{c}.u32.{p} s{(vd<<1)|d}, {rm}", None
                        if sub == 26:
                            return f"vcvtr{c}.s32.{p} s{(vd<<1)|d}, {rm}", None
                        if sub == 27:
                            return f"vcvt{c}.s32.{p} s{(vd<<1)|d}, {rm}", None
                    if opc1_nom == 0b0011:
                        return f"{'vsub' if opc3 else 'vadd'}{c}.{p} {rd}, {rn}, {rm}", None
                    # Correct mapping for opc1 & 0xB:
                    if opc1_nom == 0b0011:
                        pass
                    return f"vfp_dp{c} opc1={opc1_nom:04b} opc3={opc3} {rd}, {rn}, {rm} (0x{insn:08x})", None
        return f"coproc{c} 0x{insn:08x}", None

    # Correct VFP check: wait, let's fix vadd/vsub/vmul/vmla directly below by patching disasm_vfp_dp!

    # Load/Store Multiple (100)
    if op1 == 0b100:
        p = (insn >> 24) & 1
        u = (insn >> 23) & 1
        s = (insn >> 22) & 1
        w = (insn >> 21) & 1
        l = (insn >> 20) & 1
        rn = (insn >> 16) & 0xF
        reglist = insn & 0xFFFF
        if rn == 13 and w == 1:
            if l == 1 and p == 0 and u == 1:
                return f"pop{c} {fmt_reg_list(reglist)}", None
            if l == 0 and p == 1 and u == 0:
                return f"push{c} {fmt_reg_list(reglist)}", None
        mode = ("i" if u else "d") + ("b" if p else "a")
        mnem = ("ldm" if l else "stm") + mode
        wb = "!" if w else ""
        return f"{mnem}{c} {REG_NAMES[rn]}{wb}, {fmt_reg_list(reglist)}", None

    # Load/Store single word/byte (010, 011)
    if op1 in (0b010, 0b011):
        reg_off = (op1 == 0b011)
        if reg_off and ((insn >> 4) & 1) == 1:
            # Media instructions
            if (insn & 0x0FF00070) == 0x06A00070:
                return f"sxtb{c} {REG_NAMES[(insn>>12)&0xF]}, {REG_NAMES[insn&0xF]}", None
            if (insn & 0x0FF00070) == 0x06E00070:
                return f"uxtb{c} {REG_NAMES[(insn>>12)&0xF]}, {REG_NAMES[insn&0xF]}", None
            if (insn & 0x0FF00070) == 0x06B00070:
                return f"sxth{c} {REG_NAMES[(insn>>12)&0xF]}, {REG_NAMES[insn&0xF]}", None
            if (insn & 0x0FF00070) == 0x06F00070:
                return f"uxth{c} {REG_NAMES[(insn>>12)&0xF]}, {REG_NAMES[insn&0xF]}", None
            if (insn & 0x0FE00070) == 0x07C00010:
                rd = (insn >> 12) & 0xF
                rn = insn & 0xF
                lsb = (insn >> 7) & 0x1F
                msb = (insn >> 16) & 0x1F
                if rn == 15:
                    return f"bfc{c} {REG_NAMES[rd]}, #{lsb}, #{msb - lsb + 1}", None
                return f"bfi{c} {REG_NAMES[rd]}, {REG_NAMES[rn]}, #{lsb}, #{msb - lsb + 1}", None
            if (insn & 0x0FE00070) == 0x07E00050:
                rd = (insn >> 12) & 0xF
                rn = insn & 0xF
                lsb = (insn >> 7) & 0x1F
                wm1 = (insn >> 16) & 0x1F
                return f"ubfx{c} {REG_NAMES[rd]}, {REG_NAMES[rn]}, #{lsb}, #{wm1 + 1}", None
            if (insn & 0x0FE00070) == 0x07A00050:
                rd = (insn >> 12) & 0xF
                rn = insn & 0xF
                lsb = (insn >> 7) & 0x1F
                wm1 = (insn >> 16) & 0x1F
                return f"sbfx{c} {REG_NAMES[rd]}, {REG_NAMES[rn]}, #{lsb}, #{wm1 + 1}", None
            if (insn & 0x0FF0F0F0) == 0x0710F010:
                return f"sdiv{c} {REG_NAMES[(insn>>16)&0xF]}, {REG_NAMES[insn&0xF]}, {REG_NAMES[(insn>>8)&0xF]}", None
            if (insn & 0x0FF0F0F0) == 0x0730F010:
                return f"udiv{c} {REG_NAMES[(insn>>16)&0xF]}, {REG_NAMES[insn&0xF]}, {REG_NAMES[(insn>>8)&0xF]}", None
            return f"media{c} 0x{insn:08x}", None
        p = (insn >> 24) & 1
        u = (insn >> 23) & 1
        b = (insn >> 22) & 1
        w = (insn >> 21) & 1
        l = (insn >> 20) & 1
        rn = (insn >> 16) & 0xF
        rt = (insn >> 12) & 0xF
        mnem = ("ldr" if l else "str") + ("b" if b else "") + c
        extra = ""
        if not reg_off:
            imm12 = insn & 0xFFF
            sign = "" if u else "-"
            if p:
                addr_str = f"[{REG_NAMES[rn]}]" if imm12 == 0 else f"[{REG_NAMES[rn]}, #{sign}{imm12}]"
                if w:
                    addr_str += "!"
                if rn == 15 and l and elf is not None and not b:
                    lit_va = (addr + 8 + (imm12 if u else -imm12)) & 0xFFFFFFFF
                    try:
                        val = elf.read_u32(lit_va)
                        extra = f" ; [0x{lit_va:x}] = 0x{val:08x}"
                    except Exception:
                        pass
            else:
                addr_str = f"[{REG_NAMES[rn]}], #{sign}{imm12}"
        else:
            rm = insn & 0xF
            stype = (insn >> 5) & 3
            samount = (insn >> 7) & 0x1F
            sh = fmt_shift(stype, samount)
            sign = "" if u else "-"
            if p:
                addr_str = f"[{REG_NAMES[rn]}, {sign}{REG_NAMES[rm]}{sh}]" + ("!" if w else "")
            else:
                addr_str = f"[{REG_NAMES[rn]}], {sign}{REG_NAMES[rm]}{sh}"
        return f"{mnem} {REG_NAMES[rt]}, {addr_str}{extra}", None

    # Data processing / Misc / Multiply / Halfword load/store (000, 001)
    if op1 == 0b001:
        opc = (insn >> 21) & 0xF
        s = (insn >> 20) & 1
        rn = (insn >> 16) & 0xF
        rd = (insn >> 12) & 0xF
        imm12 = insn & 0xFFF
        # MOVW / MOVT
        if (insn & 0x0FF00000) == 0x03000000:
            imm16 = (rn << 12) | imm12
            return f"movw{c} {REG_NAMES[rd]}, #0x{imm16:x}", None
        if (insn & 0x0FF00000) == 0x03400000:
            imm16 = (rn << 12) | imm12
            return f"movt{c} {REG_NAMES[rd]}, #0x{imm16:x}", None
        # NOP / hints
        if (insn & 0x0FFFFFFF) == 0x0320F000:
            return f"nop{c}", None
        if (insn & 0x0FFFFFFF) == 0x0320F001:
            return f"yield{c}", None
        val = decode_arm_imm(imm12)
        mnem = DP_OPS[opc]
        if opc in (8, 9, 10, 11):
            return f"{mnem}{c} {REG_NAMES[rn]}, #0x{val:x}", None
        s_str = "s" if s else ""
        if opc in (13, 15):
            return f"{mnem}{s_str}{c} {REG_NAMES[rd]}, #0x{val:x}", None
        return f"{mnem}{s_str}{c} {REG_NAMES[rd]}, {REG_NAMES[rn]}, #0x{val:x}", None

    # op1 == 0b000
    bit4 = (insn >> 4) & 1
    bit7 = (insn >> 7) & 1
    if bit4 == 1 and bit7 == 1:
        op2 = (insn >> 5) & 3
        if op2 == 0:
            # Multiply
            if (insn & 0x0FE000F0) == 0x00000090:
                s = "s" if (insn >> 20) & 1 else ""
                return f"mul{s}{c} {REG_NAMES[(insn>>16)&0xF]}, {REG_NAMES[insn&0xF]}, {REG_NAMES[(insn>>8)&0xF]}", None
            if (insn & 0x0FE000F0) == 0x00200090:
                s = "s" if (insn >> 20) & 1 else ""
                return f"mla{s}{c} {REG_NAMES[(insn>>16)&0xF]}, {REG_NAMES[insn&0xF]}, {REG_NAMES[(insn>>8)&0xF]}, {REG_NAMES[(insn>>12)&0xF]}", None
            if (insn & 0x0FE000F0) == 0x00800090:
                s = "s" if (insn >> 20) & 1 else ""
                return f"umull{s}{c} {REG_NAMES[(insn>>12)&0xF]}, {REG_NAMES[(insn>>16)&0xF]}, {REG_NAMES[insn&0xF]}, {REG_NAMES[(insn>>8)&0xF]}", None
            if (insn & 0x0FE000F0) == 0x00C00090:
                s = "s" if (insn >> 20) & 1 else ""
                return f"smull{s}{c} {REG_NAMES[(insn>>12)&0xF]}, {REG_NAMES[(insn>>16)&0xF]}, {REG_NAMES[insn&0xF]}, {REG_NAMES[(insn>>8)&0xF]}", None
            return f"mul_ext{c} 0x{insn:08x}", None
        # Extra load/store (halfword, signed byte, doubleword)
        p = (insn >> 24) & 1
        u = (insn >> 23) & 1
        i = (insn >> 22) & 1
        w = (insn >> 21) & 1
        l = (insn >> 20) & 1
        rn = (insn >> 16) & 0xF
        rt = (insn >> 12) & 0xF
        if l == 0 and op2 == 2:
            mnem = "ldrd"
        elif l == 0 and op2 == 3:
            mnem = "strd"
        elif l == 1 and op2 == 1:
            mnem = "ldrh"
        elif l == 1 and op2 == 2:
            mnem = "ldrsb"
        elif l == 1 and op2 == 3:
            mnem = "ldrsh"
        elif l == 0 and op2 == 1:
            mnem = "strh"
        else:
            return f"ext_ls{c} 0x{insn:08x}", None
        sign = "" if u else "-"
        if i:
            imm8 = (((insn >> 8) & 0xF) << 4) | (insn & 0xF)
            if p:
                addr_str = f"[{REG_NAMES[rn]}]" if imm8 == 0 else f"[{REG_NAMES[rn]}, #{sign}{imm8}]"
                if w:
                    addr_str += "!"
            else:
                addr_str = f"[{REG_NAMES[rn]}], #{sign}{imm8}"
        else:
            rm = insn & 0xF
            if p:
                addr_str = f"[{REG_NAMES[rn]}, {sign}{REG_NAMES[rm]}]" + ("!" if w else "")
            else:
                addr_str = f"[{REG_NAMES[rn]}], {sign}{REG_NAMES[rm]}"
        return f"{mnem}{c} {REG_NAMES[rt]}, {addr_str}", None

    # BX / BLX reg / CLZ
    if (insn & 0x0FFFFFF0) == 0x012FFF10:
        return f"bx{c} {REG_NAMES[insn & 0xF]}", None
    if (insn & 0x0FFFFFF0) == 0x012FFF30:
        return f"blx{c} {REG_NAMES[insn & 0xF]}", None
    if (insn & 0x0FFF0FF0) == 0x016F0F10:
        return f"clz{c} {REG_NAMES[(insn>>12)&0xF]}, {REG_NAMES[insn&0xF]}", None
    if (insn & 0x0FFF0FFF) == 0x010F0000:
        return f"mrs{c} {REG_NAMES[(insn>>12)&0xF]}, cpsr", None

    # Data processing register
    opc = (insn >> 21) & 0xF
    s = (insn >> 20) & 1
    rn = (insn >> 16) & 0xF
    rd = (insn >> 12) & 0xF
    rm = insn & 0xF
    stype = (insn >> 5) & 3
    if bit4 == 0:
        samount = (insn >> 7) & 0x1F
        sh = fmt_shift(stype, samount)
    else:
        rs = (insn >> 8) & 0xF
        sh = fmt_shift(stype, 0, True, rs)
    mnem = DP_OPS[opc]
    if opc in (8, 9, 10, 11):
        return f"{mnem}{c} {REG_NAMES[rn]}, {REG_NAMES[rm]}{sh}", None
    s_str = "s" if s else ""
    if opc in (13, 15):
        return f"{mnem}{s_str}{c} {REG_NAMES[rd]}, {REG_NAMES[rm]}{sh}", None
    return f"{mnem}{s_str}{c} {REG_NAMES[rd]}, {REG_NAMES[rn]}, {REG_NAMES[rm]}{sh}", None


# Fix VFP data processing opcode table cleanly:
_orig_disasm_arm = disasm_arm

def disasm_arm(insn, addr, elf=None):
    cond = (insn >> 28) & 0xF
    if cond != 0xF and ((insn >> 24) & 0xF) == 0xE and ((insn >> 4) & 1) == 0 and ((insn >> 8) & 0xF) in (10, 11):
        c = COND_NAMES[cond]
        double = ((insn >> 8) & 0xF) == 11
        p = "f64" if double else "f32"
        opc1 = ((insn >> 20) & 0xB)
        vn = (insn >> 16) & 0xF
        vd = (insn >> 12) & 0xF
        d = (insn >> 22) & 1
        n = (insn >> 7) & 1
        op = (insn >> 6) & 1
        m = (insn >> 5) & 1
        vm = insn & 0xF
        rd = f"{'d' if double else 's'}{(vd | (d << 4)) if double else ((vd << 1) | d)}"
        rn = f"{'d' if double else 's'}{(vn | (n << 4)) if double else ((vn << 1) | n)}"
        rm = f"{'d' if double else 's'}{(vm | (m << 4)) if double else ((vm << 1) | m)}"
        # ARMv7 ARM DDI0406C Table A7-18 (VFP data processing):
        if opc1 == 0b0000:
            return f"{'vmls' if op else 'vmla'}{c}.{p} {rd}, {rn}, {rm}", None
        if opc1 == 0b0001:
            return f"{'vnmla' if op else 'vnmls'}{c}.{p} {rd}, {rn}, {rm}", None
        if opc1 == 0b0010:
            return f"{'vnmul' if op else 'vmul'}{c}.{p} {rd}, {rn}, {rm}", None
        if opc1 == 0b0011:
            return f"{'vsub' if op else 'vadd'}{c}.{p} {rd}, {rn}, {rm}", None
        if opc1 == 0b1000:
            return f"vdiv{c}.{p} {rd}, {rn}, {rm}", None
        if opc1 == 0b1011:
            if op == 0:
                imm8 = ((vn) << 4) | vm
                return f"vmov{c}.{p} {rd}, #imm(0x{imm8:02x})", None
            opc2 = vn
            if opc2 == 0 and n == 0:
                return f"vmov{c}.{p} {rd}, {rm}", None
            if opc2 == 0 and n == 1:
                return f"vabs{c}.{p} {rd}, {rm}", None
            if opc2 == 1 and n == 0:
                return f"vneg{c}.{p} {rd}, {rm}", None
            if opc2 == 1 and n == 1:
                return f"vsqrt{c}.{p} {rd}, {rm}", None
            if opc2 == 4:
                return f"{'vcmpe' if n else 'vcmp'}{c}.{p} {rd}, {rm}", None
            if opc2 == 5:
                return f"{'vcmpe' if n else 'vcmp'}{c}.{p} {rd}, #0.0", None
            if opc2 == 7 and n == 1:
                src = rm
                dst = f"s{(vd<<1)|d}" if double else f"d{vd|(d<<4)}"
                return f"vcvt{c}.{'f32.f64' if double else 'f64.f32'} {dst}, {src}", None
            if opc2 == 8:
                return f"vcvt{c}.{p}.{'s32' if n else 'u32'} {rd}, s{(vm<<1)|m}", None
            if opc2 == 12:
                return f"vcvt{'r' if not n else ''}{c}.u32.{p} s{(vd<<1)|d}, {rm}", None
            if opc2 == 13:
                return f"vcvt{'r' if not n else ''}{c}.s32.{p} s{(vd<<1)|d}, {rm}", None
    return _orig_disasm_arm(insn, addr, elf)


def disasm_range(elf, start_va, end_va, syms=None, max_insns=500):
    lines = []
    va = start_va
    count = 0
    while va < end_va and count < max_insns:
        insn = elf.read_u32(va)
        text, target = disasm_arm(insn, va, elf)
        if syms and target is not None and target in syms:
            text += f" ; <{syms[target]}>"
        lines.append(f"  {va:08x}: {insn:08x}  {text}")
        va += 4
        count += 1
    return "\n".join(lines)


# ---- ARM32 Encoders ----
COND_MAP = {
    "eq": 0, "ne": 1, "cs": 2, "hs": 2, "cc": 3, "lo": 3, "mi": 4, "pl": 5,
    "vs": 6, "vc": 7, "hi": 8, "ls": 9, "ge": 10, "lt": 11, "gt": 12, "le": 13,
    "al": 14, "": 14
}


def enc_nop(cond="al"):
    return (COND_MAP[cond] << 28) | 0x0320F000


def enc_b(from_va, to_va, cond="al", link=False):
    diff = to_va - (from_va + 8)
    assert diff % 4 == 0, f"Unaligned branch {from_va:#x} -> {to_va:#x}"
    imm24 = diff >> 2
    assert -(1 << 23) <= imm24 < (1 << 23), f"Branch out of range: {diff:#x}"
    return (COND_MAP[cond] << 28) | (0b101 << 25) | (int(link) << 24) | (imm24 & 0xFFFFFF)


def enc_bx(rm, cond="al"):
    return (COND_MAP[cond] << 28) | 0x012FFF10 | (rm & 0xF)


def enc_blx_reg(rm, cond="al"):
    return (COND_MAP[cond] << 28) | 0x012FFF30 | (rm & 0xF)


def enc_mov_imm(rd, imm, cond="al"):
    enc = encode_arm_imm(imm)
    assert enc is not None, f"Cannot encode imm 0x{imm:x}"
    return (COND_MAP[cond] << 28) | 0x03A00000 | ((rd & 0xF) << 12) | enc


def enc_mov_reg(rd, rm, cond="al"):
    return (COND_MAP[cond] << 28) | 0x01A00000 | ((rd & 0xF) << 12) | (rm & 0xF)


def enc_movw(rd, imm16, cond="al"):
    imm16 &= 0xFFFF
    return (COND_MAP[cond] << 28) | 0x03000000 | (((imm16 >> 12) & 0xF) << 16) | ((rd & 0xF) << 12) | (imm16 & 0xFFF)


def enc_movt(rd, imm16, cond="al"):
    imm16 &= 0xFFFF
    return (COND_MAP[cond] << 28) | 0x03400000 | (((imm16 >> 12) & 0xF) << 16) | ((rd & 0xF) << 12) | (imm16 & 0xFFF)


def enc_cmp_imm(rn, imm, cond="al"):
    enc = encode_arm_imm(imm)
    assert enc is not None, f"Cannot encode imm 0x{imm:x}"
    return (COND_MAP[cond] << 28) | 0x03500000 | ((rn & 0xF) << 16) | enc


def enc_cmp_reg(rn, rm, cond="al"):
    return (COND_MAP[cond] << 28) | 0x01500000 | ((rn & 0xF) << 16) | (rm & 0xF)


def enc_sub_imm(rd, rn, imm, cond="al", setflags=False):
    enc = encode_arm_imm(imm)
    assert enc is not None
    return (COND_MAP[cond] << 28) | 0x02400000 | (int(setflags) << 20) | ((rn & 0xF) << 16) | ((rd & 0xF) << 12) | enc


def enc_add_imm(rd, rn, imm, cond="al", setflags=False):
    enc = encode_arm_imm(imm)
    assert enc is not None
    return (COND_MAP[cond] << 28) | 0x02800000 | (int(setflags) << 20) | ((rn & 0xF) << 16) | ((rd & 0xF) << 12) | enc


def enc_ldr_imm(rt, rn, off=0, byte=False, cond="al"):
    u = 1 if off >= 0 else 0
    aoff = abs(off)
    assert aoff < 4096
    return (COND_MAP[cond] << 28) | 0x05100000 | (u << 23) | (int(byte) << 22) | ((rn & 0xF) << 16) | ((rt & 0xF) << 12) | aoff


def enc_str_imm(rt, rn, off=0, byte=False, cond="al"):
    u = 1 if off >= 0 else 0
    aoff = abs(off)
    assert aoff < 4096
    return (COND_MAP[cond] << 28) | 0x05000000 | (u << 23) | (int(byte) << 22) | ((rn & 0xF) << 16) | ((rt & 0xF) << 12) | aoff


def enc_push(regmask, cond="al"):
    return (COND_MAP[cond] << 28) | 0x092D0000 | (regmask & 0xFFFF)


def enc_pop(regmask, cond="al"):
    return (COND_MAP[cond] << 28) | 0x08BD0000 | (regmask & 0xFFFF)
