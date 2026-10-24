#!/usr/bin/env python3
"""Hash-pinned, read-only A32/T32 linear prefixes of ELF dynamic init roots.

This is an instruction-boundary-aware *prefix inventory*, not a CFG, dataflow
proof, runtime trace, or confirmation of il2cpp_codegen_register. Conditional
branch successors and called functions are deliberately not traversed.
"""
import argparse
import hashlib
import json
from pathlib import Path

from audit_grais_init_roots_e4 import (
    ORIGINAL_SHA, AuditError, headers, inventory, require,
)

MAX_BYTES = 256
MAX_INSNS = 64


def executable_at(loads, address):
    return any(lo <= address < hi and executable for lo, hi, _, executable in loads)


def executable_bytes(data, loads, address, size):
    require(0 < size <= MAX_BYTES, 'invalid executable read budget')
    matches = [(lo, hi, fileoff) for lo, hi, fileoff, x in loads
               if x and lo <= address < hi]
    require(len(matches) == 1, 'initializer is not uniquely executable/file-backed')
    lo, hi, fileoff = matches[0]
    end = min(address + size, hi)
    require(end > address, 'empty executable prefix')
    return data[fileoff + address - lo:fileoff + end - lo]


def thumb_it_unmodeled(mode, mnemonic):
    """Conservatively refuse linear Thumb fall-through after an IT block.

    IT/ITT/ITE/etc. condition the following 1-4 instructions. Without
    tracking that state, a linear decoder can mislabel conditional calls or
    control transfers as unconditional. Do not infer their reachability.
    """
    token = mnemonic.lower().split('.')[0]
    return (mode == 'Thumb' and 2 <= len(token) <= 5
            and token.startswith('it') and all(c in 'te' for c in token[2:]))


def a32_condition_is_predicated(mode, cc, always_code, invalid_code):
    """Classify A32 condition-gated instructions without importing Capstone.

    The caller supplies its enum constants. Thumb IT-state is not inferred.
    """
    return mode == 'ARM' and cc not in (always_code, invalid_code)


def conditional_jump_fallthrough(mode, mnemonic, cc, always_code, invalid_code, is_jump):
    """Conservatively mark a prefix continued past a conditional transfer.

    This describes only the straight-line not-taken successor. It is not a
    reachability proof or a reconstructed branch predicate/CFG.
    """
    if not is_jump:
        return False
    if mode == 'ARM':
        return a32_condition_is_predicated(mode, cc, always_code, invalid_code)
    token = mnemonic.lower().split('.')[0]
    return mode == 'Thumb' and token in {
        'beq', 'bne', 'bhs', 'blo', 'bmi', 'bpl', 'bvs', 'bvc',
        'bhi', 'bls', 'bge', 'blt', 'bgt', 'ble', 'cbz', 'cbnz',
    }


def disassemble_prefix(data, loads, address, mode, max_insns=MAX_INSNS,
                       max_bytes=MAX_BYTES):
    """Decode only contiguous fall-through instructions in the given mode."""
    require(mode in ('ARM', 'Thumb'), 'invalid instruction mode')
    require(address >= 0 and address % (4 if mode == 'ARM' else 2) == 0,
            'misaligned entry')
    require(0 < max_insns <= MAX_INSNS and 0 < max_bytes <= MAX_BYTES,
            'invalid decode budget')
    try:
        from capstone import (Cs, CS_ARCH_ARM, CS_MODE_ARM, CS_MODE_THUMB,
                              CS_GRP_CALL, CS_GRP_JUMP, CS_GRP_RET)
        from capstone.arm import ARM_OP_IMM, ARM_REG_PC, ARM_CC_AL, ARM_CC_INVALID
    except ImportError as exc:
        raise AuditError('capstone required for ARM/Thumb instruction boundaries') from exc
    code = executable_bytes(data, loads, address, max_bytes)
    decoder = Cs(CS_ARCH_ARM, CS_MODE_ARM if mode == 'ARM' else CS_MODE_THUMB)
    decoder.detail = True
    calls, branches, first_instructions = [], [], []
    expected = address
    count = 0
    fallthrough_guarded = False
    stop = 'decode_gap_or_end'
    for insn in decoder.disasm(code, address, count=max_insns):
        if insn.address != expected or insn.size not in (2, 4) or (
                mode == 'ARM' and insn.size != 4):
            stop = 'invalid_instruction_boundary'
            break
        count += 1
        expected += insn.size
        if len(first_instructions) < 12:
            first_instructions.append({
                'rva': hex(insn.address), 'bytes': insn.bytes.hex(),
                'mnemonic': insn.mnemonic, 'operands': insn.op_str,
            })
        direct = bool(insn.operands and insn.operands[0].type == ARM_OP_IMM)
        target = (insn.operands[0].imm & 0xffffffff) if direct else None
        if insn.group(CS_GRP_CALL):
            # Immediate BLX changes instruction set; BL preserves it.
            target_mode = ('Thumb' if mode == 'ARM' else 'ARM') if (
                insn.mnemonic.startswith('blx') and direct) else mode
            calls.append({
                'site_rva': hex(insn.address), 'mnemonic': insn.mnemonic,
                'direct': direct,
                'linear_fallthrough_guarded': fallthrough_guarded,
                'conditional_a32_execution': a32_condition_is_predicated(
                    mode, insn.cc, ARM_CC_AL, ARM_CC_INVALID),
                'target_rva': hex(target & ~1) if direct else None,
                'target_mode_hint': target_mode if direct else None,
                'target_file_backed_executable': (
                    executable_at(loads, target & ~1) if direct else False),
            })
        elif insn.group(CS_GRP_JUMP):
            branches.append({
                'site_rva': hex(insn.address), 'mnemonic': insn.mnemonic,
                'direct': direct,
                'target_rva': hex(target & ~1) if direct else None,
            })
        mnemonic = insn.mnemonic.lower()
        # Capstone decodes IT blocks but this bounded linear inventory does
        # not model their predicate state. Stop before interpreting any
        # instruction governed by IT, rather than inventing fall-through.
        if thumb_it_unmodeled(mode, mnemonic):
            stop = 'thumb_it_state_not_tracked'
            break
        # A32 instructions may write PC *conditionally* (e.g. LDREQ PC,
        # MOVNE PC,LR). Their not-taken path reaches the next instruction.
        # Record the transfer as an unfollowed alternate successor instead
        # of treating the next instruction as unreachable. This is still a
        # linear fall-through inventory, never a full CFG.
        try:
            _, written = insn.regs_access()
        except Exception as exc:
            raise AuditError(
                f'cannot establish register writes at {hex(insn.address)}'
            ) from exc
        conditional_pc_write = (
            mode == 'ARM' and ARM_REG_PC in written
            and not insn.group(CS_GRP_CALL)
            and a32_condition_is_predicated(
                mode, insn.cc, ARM_CC_AL, ARM_CC_INVALID)
        )
        if conditional_pc_write:
            fallthrough_guarded = True
            if not any(b['site_rva'] == hex(insn.address) for b in branches):
                branches.append({
                    'site_rva': hex(insn.address),
                    'mnemonic': insn.mnemonic,
                    'direct': False,
                    'target_rva': None,
                    'conditional_pc_write': True,
                })
            continue
        if conditional_jump_fallthrough(
                mode, mnemonic, insn.cc, ARM_CC_AL, ARM_CC_INVALID,
                insn.group(CS_GRP_JUMP) and not insn.group(CS_GRP_CALL)):
            fallthrough_guarded = True
        if (insn.group(CS_GRP_RET) or mnemonic in ('bx', 'bxj') or
                (mnemonic.startswith('pop') and 'pc' in insn.op_str) or
                (mnemonic.startswith('mov') and insn.op_str.startswith('pc,'))):
            stop = 'return_or_indirect_transfer'
            break
        if mnemonic in ('b', 'b.w', 'b.n'):
            stop = 'unconditional_branch_not_followed'
            break
        # Unconditional PC writes transfer control even when Capstone does
        # not classify them as jumps (e.g. LDR PC or ADD PC). Thumb IT-state
        # conditionality is not reconstructed; conservatively stop there.
        conditional_branches = {
            'beq', 'bne', 'bhs', 'blo', 'bmi', 'bpl', 'bvs', 'bvc',
            'bhi', 'bls', 'bge', 'blt', 'bgt', 'ble', 'cbz', 'cbnz',
        }
        if (ARM_REG_PC in written and not insn.group(CS_GRP_CALL)
                and mnemonic.split('.')[0] not in conditional_branches):
            stop = 'pc_write_or_indirect_transfer'
            break
    else:
        if count == max_insns:
            stop = 'instruction_budget'
        elif expected >= address + len(code):
            stop = 'byte_or_segment_budget'
    return {
        'entry_rva': hex(address), 'mode': mode,
        'instruction_count': count, 'stop_reason': stop,
        'first_instructions': first_instructions,
        'direct_and_indirect_calls': calls,
        'branches_not_followed': branches,
    }


def trace_roots(data):
    loads, _ = headers(data)
    inv = inventory(data)
    roots = []
    if inv['dt_init_rva']:
        raw = int(inv['dt_init_rva'], 16)
        roots.append((raw & ~1, 'Thumb' if raw & 1 else 'ARM'))
    for entry in inv['init_array_entries']:
        require(entry['loader_relative_pointer'] and
                entry['file_backed_executable_target'] and entry['function_rva'],
                'unverified loader init root')
        roots.append((int(entry['function_rva'], 16), entry['mode_hint']))
    require(roots and len(roots) <= 64, 'invalid initialization root count')
    prefixes = [disassemble_prefix(data, loads, address, mode)
                for address, mode in roots]
    return {
        'root_count': len(prefixes),
        'roots': prefixes,
        'scope': 'bounded contiguous linear entry prefixes only; no branch successor or callee traversal',
        'complete_cfg_verified': False,
        'registration_pointer_slot_rva': '0xffe588',
        'registration_slot_read_confirmed': False,
        'registration_argument_flow_confirmed': False,
        'il2cpp_codegen_register_identity_confirmed': False,
        'android_gameplay_verified': False,
        'native_or_apk_modified': False,
    }


def audit(data):
    require(hashlib.sha256(data).hexdigest() == ORIGINAL_SHA,
            'unknown original native SHA-256: refusing disassembly')
    result = trace_roots(data)
    result['original_native_sha256'] = ORIGINAL_SHA
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('original', type=Path)
    parser.add_argument('--output', type=Path, help='exclusive-create JSON report')
    args = parser.parse_args()
    report = audit(args.original.read_bytes())
    if args.output:
        with args.output.open('x', encoding='utf-8') as out:
            json.dump(report, out, indent=2)
            out.write('\n')
    print(json.dumps({
        'original_native_sha256': report['original_native_sha256'],
        'scope': report['scope'], 'root_count': report['root_count'],
        'roots': [
            {k: r[k] for k in ('entry_rva', 'mode', 'instruction_count',
                              'stop_reason', 'first_instructions',
                              'direct_and_indirect_calls', 'branches_not_followed')}
            for r in report['roots']
        ],
        'registration_argument_flow_confirmed': False,
        'android_gameplay_verified': False,
    }, indent=2))


if __name__ == '__main__':
    main()
