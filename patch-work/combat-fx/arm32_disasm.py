"""Minimal stdlib-only ELF32 + ARM32 disassembler + global-metadata.dat v27 parser."""
import struct
import hashlib
from pathlib import Path

COND = ['eq','ne','cs','cc','mi','pl','vs','vc','hi','ls','ge','lt','gt','le','','nv']
REGS = [f'r{i}' for i in range(11)] + ['fp', 'ip', 'sp', 'lr', 'pc']
DP_OPS = ['and','eor','sub','rsb','add','adc','sbc','rsc','tst','teq','cmp','cmn','orr','mov','bic','mvn']
SHIFT_OPS = ['lsl', 'lsr', 'asr', 'ror']

def ror32(v, n):
    n &= 31
    return ((v >> n) | (v << (32 - n))) & 0xFFFFFFFF

def decode_imm12(imm12):
    rot = ((imm12 >> 8) & 0xF) * 2
    val = imm12 & 0xFF
    return ror32(val, rot)

def sign_ext(v, bits):
    if v & (1 << (bits - 1)):
        return v - (1 << bits)
    return v

def fmt_shift(rm, stype, shift):
    if stype == 0 and shift == 0:
        return REGS[rm]
    if stype == 3 and shift == 0:
        return f"{REGS[rm]}, rrx"
    if shift == 0 and stype in (1, 2):
        shift = 32
    return f"{REGS[rm]}, {SHIFT_OPS[stype]} #{shift}"

def disasm_arm32(insn, addr, sym_map=None, read_u32=None, read_str_lit=None):
    cond = (insn >> 28) & 0xF
    cs = COND[cond]
    top = (insn >> 25) & 0x7

    # Unconditional space
    if cond == 0xF:
        if (insn & 0xFE000000) == 0xFA000000:
            h = (insn >> 24) & 1
            imm = sign_ext(insn & 0xFFFFFF, 24)
            target = (addr + 8 + (imm << 2) + (h << 1)) & 0xFFFFFFFF
            name = sym_map.get(target, '') if sym_map else ''
            return f"blx 0x{target:x}" + (f" ; {name}" if name else "")
        return f".word 0x{insn:08x} ; uncond"

    # Branch B / BL
    if top == 0x5:
        link = (insn >> 24) & 1
        imm = sign_ext(insn & 0xFFFFFF, 24)
        target = (addr + 8 + (imm << 2)) & 0xFFFFFFFF
        mnem = ('bl' if link else 'b') + cs
        name = sym_map.get(target, '') if sym_map else ''
        return f"{mnem} 0x{target:x}" + (f" ; {name}" if name else "")

    # BX / BLX reg
    if (insn & 0x0FFFFFF0) in (0x012FFF10, 0x012FFF30):
        link = (insn >> 5) & 1
        rm = insn & 0xF
        return f"{'blx' if link else 'bx'}{cs} {REGS[rm]}"

    # MOVW / MOVT
    if (insn & 0x0FB00000) == 0x03000000:
        is_t = (insn >> 22) & 1
        rd = (insn >> 12) & 0xF
        imm16 = ((insn >> 4) & 0xF000) | (insn & 0xFFF)
        return f"{'movt' if is_t else 'movw'}{cs} {REGS[rd]}, #0x{imm16:x}"

    # NOP
    if (insn & 0x0FFFFFFF) == 0x0320F000:
        return f"nop{cs}"

    # CLZ
    if (insn & 0x0FFF0FF0) == 0x016F0F10:
        rd = (insn >> 12) & 0xF
        rm = insn & 0xF
        return f"clz{cs} {REGS[rd]}, {REGS[rm]}"

    # VFP / NEON common instructions
    if (insn & 0x0E000E00) == 0x0C000A00:
        # VLDR / VSTR
        p = (insn >> 24) & 1
        u = (insn >> 23) & 1
        d = (insn >> 22) & 1
        w = (insn >> 21) & 1
        l = (insn >> 20) & 1
        rn = (insn >> 16) & 0xF
        vd = (insn >> 12) & 0xF
        is_dp = ((insn >> 8) & 0xF) == 11
        imm = (insn & 0xFF) << 2
        if p == 1 and w == 0:
            reg = f"d{(d << 4) | vd}" if is_dp else f"s{(vd << 1) | d}"
            mnem = ('vldr' if l else 'vstr') + cs
            sign = '' if u else '-'
            extra = ""
            if rn == 15 and read_u32 is not None and l:
                lit_addr = (addr + 8 + (imm if u else -imm)) & 0xFFFFFFFF
                if is_dp:
                    lo = read_u32(lit_addr)
                    hi = read_u32(lit_addr + 4)
                    if lo is not None and hi is not None:
                        val = struct.unpack('<d', struct.pack('<II', lo, hi))[0]
                        extra = f" ; [0x{lit_addr:x}] = {val!r}"
                else:
                    lo = read_u32(lit_addr)
                    if lo is not None:
                        val = struct.unpack('<f', struct.pack('<I', lo))[0]
                        extra = f" ; [0x{lit_addr:x}] = {val!r} (0x{lo:08x})"
            return f"{mnem} {reg}, [{REGS[rn]}, #{sign}0x{imm:x}]{extra}"
        # VPUSH / VPOP
        if rn == 13 and ((p == 0 and u == 1 and w == 1 and l == 1) or (p == 1 and u == 0 and w == 1 and l == 0)):
            cnt = (insn & 0xFF) >> (1 if is_dp else 0)
            start = (d << 4) | vd if is_dp else (vd << 1) | d
            pref = 'd' if is_dp else 's'
            mnem = ('vpop' if l else 'vpush') + cs
            return f"{mnem} {{{pref}{start}-{pref}{start+cnt-1}}}"

    # VFP data processing (cp10/cp11)
    if (insn & 0x0F000E10) == 0x0E000A00:
        is_dp = ((insn >> 8) & 0xF) == 11
        opc1 = ((insn >> 20) & 0xF) & ~0x4
        d = (insn >> 22) & 1
        vn = (insn >> 16) & 0xF
        vd = (insn >> 12) & 0xF
        n = (insn >> 7) & 1
        m = (insn >> 5) & 1
        vm = insn & 0xF
        def vf(r, b): return f"d{(b << 4) | r}" if is_dp else f"s{(r << 1) | b}"
        op6 = (insn >> 6) & 1
        if (insn & 0x0FB00E50) == 0x0E000A00:
            return f"vmla{cs}.{'f64' if is_dp else 'f32'} {vf(vd,d)}, {vf(vn,n)}, {vf(vm,m)}"
        if (insn & 0x0FB00E50) == 0x0E200A00:
            return f"vmul{cs}.{'f64' if is_dp else 'f32'} {vf(vd,d)}, {vf(vn,n)}, {vf(vm,m)}"
        if (insn & 0x0FB00E10) == 0x0E300A00:
            return f"{'vsub' if op6 else 'vadd'}{cs}.{'f64' if is_dp else 'f32'} {vf(vd,d)}, {vf(vn,n)}, {vf(vm,m)}"
        if (insn & 0x0FB00E50) == 0x0E800A00:
            return f"vdiv{cs}.{'f64' if is_dp else 'f32'} {vf(vd,d)}, {vf(vn,n)}, {vf(vm,m)}"
        if (insn & 0x0FBF0FD0) == 0x0EB00A40:
            return f"vmov{cs}.{'f64' if is_dp else 'f32'} {vf(vd,d)}, {vf(vm,m)}"
        if (insn & 0x0FBF0FD0) == 0x0EB00AC0:
            return f"vabs{cs}.{'f64' if is_dp else 'f32'} {vf(vd,d)}, {vf(vm,m)}"
        if (insn & 0x0FBF0FD0) == 0x0EB10A40:
            return f"vneg{cs}.{'f64' if is_dp else 'f32'} {vf(vd,d)}, {vf(vm,m)}"
        if (insn & 0x0FBF0ED0) == 0x0EB40A40:
            e = (insn >> 7) & 1
            return f"vcmp{'e' if e else ''}{cs}.{'f64' if is_dp else 'f32'} {vf(vd,d)}, {vf(vm,m)}"
        if (insn & 0x0FBF0ED0) == 0x0EB50A40:
            e = (insn >> 7) & 1
            return f"vcmp{'e' if e else ''}{cs}.{'f64' if is_dp else 'f32'} {vf(vd,d)}, #0.0"
        if (insn & 0x0FBF0ED0) == 0x0EB70AC0:
            src_t = 'f64' if is_dp else 'f32'
            dst_t = 'f32' if is_dp else 'f64'
            dr = f"s{(vd<<1)|d}" if is_dp else f"d{(d<<4)|vd}"
            return f"vcvt{cs}.{dst_t}.{src_t} {dr}, {vf(vm,m)}"
        if (insn & 0x0FBF0E50) == 0x0EBF0A40:
            return f"vcvt{cs}.s32.{'f64' if is_dp else 'f32'} s{(vd<<1)|d}, {vf(vm,m)}"
        if (insn & 0x0FBF0E50) == 0x0EB80AC0:
            return f"vcvt{cs}.{'f64' if is_dp else 'f32'}.s32 {vf(vd,d)}, s{(vm<<1)|m}"

    # VFP core <-> VFP regs
    if (insn & 0x0F000F10) == 0x0E000A10:
        l = (insn >> 20) & 1
        vn = (insn >> 16) & 0xF
        rt = (insn >> 12) & 0xF
        n = (insn >> 7) & 1
        sn = (vn << 1) | n
        if (insn & 0x0FFF0FFF) == 0x0EF1FA10:
            return f"vmrs{cs} apsr_nzcv, fpscr"
        if (insn & 0x0FE00F7F) == 0x0E000A10:
            return f"vmov{cs} {REGS[rt]}, s{sn}" if l else f"vmov{cs} s{sn}, {REGS[rt]}"

    # Block data transfer LDM / STM / PUSH / POP
    if top == 0x4:
        p = (insn >> 24) & 1
        u = (insn >> 23) & 1
        w = (insn >> 21) & 1
        l = (insn >> 20) & 1
        rn = (insn >> 16) & 0xF
        rlist = insn & 0xFFFF
        regs = [REGS[i] for i in range(16) if rlist & (1 << i)]
        rs = '{' + ', '.join(regs) + '}'
        if rn == 13 and w == 1:
            if l == 0 and p == 1 and u == 0:
                return f"push{cs} {rs}"
            if l == 1 and p == 0 and u == 1:
                return f"pop{cs} {rs}"
        mode = ('i' if u else 'd') + ('b' if p else 'a')
        mnem = ('ldm' if l else 'stm') + mode + cs
        return f"{mnem} {REGS[rn]}{'!' if w else ''}, {rs}"

    # Single data transfer LDR/STR imm / reg
    if top in (0x2, 0x3):
        is_reg = (top == 0x3)
        if is_reg and (insn & 0x10):
            return f".word 0x{insn:08x}"
        p = (insn >> 24) & 1
        u = (insn >> 23) & 1
        b = (insn >> 22) & 1
        w = (insn >> 21) & 1
        l = (insn >> 20) & 1
        rn = (insn >> 16) & 0xF
        rd = (insn >> 12) & 0xF
        mnem = ('ldr' if l else 'str') + ('b' if b else '') + cs
        sign = '' if u else '-'
        if not is_reg:
            imm = insn & 0xFFF
            extra = ""
            if rn == 15 and l and read_u32 is not None and p and not b:
                lit_addr = (addr + 8 + (imm if u else -imm)) & 0xFFFFFFFF
                val = read_u32(lit_addr)
                if val is not None:
                    extra = f" ; [0x{lit_addr:x}] = 0x{val:08x}"
                    if read_str_lit:
                        s = read_str_lit(val)
                        if s:
                            extra += f" {s}"
            if p:
                off = f", #{sign}0x{imm:x}" if imm else ""
                return f"{mnem} {REGS[rd]}, [{REGS[rn]}{off}]{'!' if w else ''}{extra}"
            return f"{mnem} {REGS[rd]}, [{REGS[rn]}], #{sign}0x{imm:x}"
        else:
            rm = insn & 0xF
            stype = (insn >> 5) & 3
            shift = (insn >> 7) & 0x1F
            sh = fmt_shift(rm, stype, shift)
            if p:
                return f"{mnem} {REGS[rd]}, [{REGS[rn]}, {sign}{sh}]{'!' if w else ''}"
            return f"{mnem} {REGS[rd]}, [{REGS[rn]}], {sign}{sh}"

    # Halfword / signed byte LDR/STR
    if top == 0x0 and (insn & 0x90) == 0x90 and ((insn >> 5) & 3) != 0:
        op = (insn >> 5) & 3
        p = (insn >> 24) & 1
        u = (insn >> 23) & 1
        i_bit = (insn >> 22) & 1
        w = (insn >> 21) & 1
        l = (insn >> 20) & 1
        rn = (insn >> 16) & 0xF
        rd = (insn >> 12) & 0xF
        if l == 0 and op == 1:
            mnem = 'strh'
        elif l == 1 and op == 1:
            mnem = 'ldrh'
        elif l == 1 and op == 2:
            mnem = 'ldrsb'
        elif l == 1 and op == 3:
            mnem = 'ldrsh'
        elif l == 0 and op == 2:
            mnem = 'ldrd'
        elif l == 0 and op == 3:
            mnem = 'strd'
        else:
            return f".word 0x{insn:08x}"
        sign = '' if u else '-'
        if i_bit:
            imm = (((insn >> 8) & 0xF) << 4) | (insn & 0xF)
            off = f", #{sign}0x{imm:x}" if imm else ""
            return f"{mnem}{cs} {REGS[rd]}, [{REGS[rn]}{off}]{'!' if w else ''}"
        else:
            rm = insn & 0xF
            return f"{mnem}{cs} {REGS[rd]}, [{REGS[rn]}, {sign}{REGS[rm]}]{'!' if w else ''}"

    # MUL / MLA
    if top == 0x0 and (insn & 0x0FC000F0) == 0x00000090:
        a = (insn >> 21) & 1
        s = (insn >> 20) & 1
        rd = (insn >> 16) & 0xF
        ra = (insn >> 12) & 0xF
        rm = (insn >> 8) & 0xF
        rn = insn & 0xF
        if a:
            return f"mla{'s' if s else ''}{cs} {REGS[rd]}, {REGS[rn]}, {REGS[rm]}, {REGS[ra]}"
        return f"mul{'s' if s else ''}{cs} {REGS[rd]}, {REGS[rn]}, {REGS[rm]}"

    # Data processing
    if top in (0x0, 0x1):
        i_bit = (top == 0x1)
        opcode = (insn >> 21) & 0xF
        s = (insn >> 20) & 1
        rn = (insn >> 16) & 0xF
        rd = (insn >> 12) & 0xF
        mnem = DP_OPS[opcode] + ('s' if (s and opcode not in (8,9,10,11)) else '') + cs
        if i_bit:
            val = decode_imm12(insn & 0xFFF)
            op2 = f"#0x{val:x}" if val > 9 else f"#{val}"
        else:
            rm = insn & 0xF
            if insn & 0x10:
                rs = (insn >> 8) & 0xF
                stype = (insn >> 5) & 3
                op2 = f"{REGS[rm]}, {SHIFT_OPS[stype]} {REGS[rs]}"
            else:
                stype = (insn >> 5) & 3
                shift = (insn >> 7) & 0x1F
                op2 = fmt_shift(rm, stype, shift)
        if opcode in (13, 15): # MOV, MVN
            return f"{mnem} {REGS[rd]}, {op2}"
        if opcode in (8, 9, 10, 11): # TST, TEQ, CMP, CMN
            return f"{mnem} {REGS[rn]}, {op2}"
        if opcode == 4 and rn == 15 and i_bit and read_u32 is not None:
            target = (addr + 8 + decode_imm12(insn & 0xFFF)) & 0xFFFFFFFF
            return f"{mnem} {REGS[rd]}, {REGS[rn]}, {op2} ; = 0x{target:x}"
        return f"{mnem} {REGS[rd]}, {REGS[rn]}, {op2}"

    return f".word 0x{insn:08x}"


class ELF32:
    def __init__(self, path):
        self.path = Path(path)
        self.data = self.path.read_bytes()
        self.sha256 = hashlib.sha256(self.data).hexdigest().upper()
        magic = self.data[:4]
        assert magic == b'\x7fELF' and self.data[4] == 1 and self.data[5] == 1, "Not ELF32 LE"
        self.e_phoff, self.e_shoff, self.e_flags, self.e_ehsize, self.e_phentsize, self.e_phnum = struct.unpack_from('<IIIHHH', self.data, 28)
        self.phdrs = []
        for i in range(self.e_phnum):
            off = self.e_phoff + i * self.e_phentsize
            p_type, p_offset, p_vaddr, p_paddr, p_filesz, p_memsz, p_flags, p_align = struct.unpack_from('<IIIIIIII', self.data, off)
            self.phdrs.append({
                'type': p_type, 'offset': p_offset, 'vaddr': p_vaddr, 'paddr': p_paddr,
                'filesz': p_filesz, 'memsz': p_memsz, 'flags': p_flags, 'align': p_align
            })

    def vaddr_to_offset(self, vaddr):
        for p in self.phdrs:
            if p['type'] == 1: # PT_LOAD
                if p['vaddr'] <= vaddr < p['vaddr'] + p['filesz']:
                    return p['offset'] + (vaddr - p['vaddr'])
        return None

    def offset_to_vaddr(self, offset):
        for p in self.phdrs:
            if p['type'] == 1:
                if p['offset'] <= offset < p['offset'] + p['filesz']:
                    return p['vaddr'] + (offset - p['offset'])
        return None

    def read_u32_va(self, vaddr):
        off = self.vaddr_to_offset(vaddr)
        if off is None or off + 4 > len(self.data):
            return None
        return struct.unpack_from('<I', self.data, off)[0]

    def read_bytes_va(self, vaddr, size):
        off = self.vaddr_to_offset(vaddr)
        if off is None or off + size > len(self.data):
            return None
        return self.data[off:off+size]

    def disasm_range(self, start_va, count=64, sym_map=None, read_str_lit=None):
        lines = []
        for i in range(count):
            va = start_va + i * 4
            insn = self.read_u32_va(va)
            if insn is None:
                break
            off = self.vaddr_to_offset(va)
            txt = disasm_arm32(insn, va, sym_map=sym_map, read_u32=self.read_u32_va, read_str_lit=read_str_lit)
            lines.append(f"0x{va:08x} (off 0x{off:07x}): {insn:08x}  {txt}")
        return lines

    def find_code_caves(self, min_bytes=64):
        caves = []
        for p in self.phdrs:
            if p['type'] == 1 and (p['flags'] & 1): # PT_LOAD & PF_X
                start = p['offset']
                end = start + p['filesz']
                run = 0
                run_start = 0
                for idx in range(start, end, 4):
                    if self.data[idx:idx+4] == b'\x00\x00\x00\x00':
                        if run == 0:
                            run_start = idx
                        run += 4
                    else:
                        if run >= min_bytes:
                            caves.append((run_start, p['vaddr'] + (run_start - start), run))
                        run = 0
                if run >= min_bytes:
                    caves.append((run_start, p['vaddr'] + (run_start - start), run))
        return caves


class MetadataV27:
    def __init__(self, path):
        self.path = Path(path)
        self.data = self.path.read_bytes()
        self.sha256 = hashlib.sha256(self.data).hexdigest().upper()
        magic, ver = struct.unpack_from('<II', self.data, 0)
        assert magic == 0xFAB11BAF and ver == 27, f"Unexpected magic/ver: {hex(magic)} {ver}"
        # Parse header pairs (offset, size)
        self.hdr = {}
        names = [
            'stringLiteral', 'stringLiteralData', 'string', 'events', 'properties',
            'methods', 'parameterDefaultValues', 'fieldDefaultValues', 'fieldAndParameterDefaultValueData',
            'fieldMarshaledSizes', 'parameters', 'fields', 'genericParameters', 'genericParameterConstraints',
            'genericContainers', 'nestedTypes', 'interfaces', 'vtableMethods', 'interfaceOffsets',
            'typeDefinitions', 'images', 'assemblies', 'metadataUsageLists', 'metadataUsagePairs',
            'fieldRefs', 'referencedAssemblies', 'attributesInfo', 'attributeTypes',
            'unresolvedVirtualCallParameterTypes', 'unresolvedVirtualCallParameterRanges',
            'windowsRuntimeTypeNames', 'windowsRuntimeStrings', 'exportedTypeDefinitions'
        ]
        for i, n in enumerate(names):
            off, sz = struct.unpack_from('<II', self.data, 8 + i * 8)
            self.hdr[n] = (off, sz)

    def get_string(self, idx):
        off = self.hdr['string'][0] + idx
        end = self.data.index(b'\x00', off)
        return self.data[off:end].decode('utf-8', errors='replace')

    def get_string_literals(self):
        sl_off, sl_sz = self.hdr['stringLiteral']
        sld_off, sld_sz = self.hdr['stringLiteralData']
        count = sl_sz // 8
        out = []
        for i in range(count):
            length, data_idx = struct.unpack_from('<II', self.data, sl_off + i * 8)
            raw = self.data[sld_off + data_idx : sld_off + data_idx + length]
            out.append((i, data_idx, length, raw.decode('utf-8', errors='replace')))
        return out

    def find_types(self, names):
        td_off, td_sz = self.hdr['typeDefinitions']
        # v27 Il2CppTypeDefinition size is 88 bytes
        rec_sz = 88
        count = td_sz // rec_sz
        res = []
        for i in range(count):
            base = td_off + i * rec_sz
            name_idx, ns_idx = struct.unpack_from('<II', self.data, base)
            nm = self.get_string(name_idx)
            if nm in names:
                ns = self.get_string(ns_idx)
                res.append((i, ns, nm, base))
        return res
