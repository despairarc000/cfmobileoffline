#!/usr/bin/env python3
"""Read-only exact-build ARM branch replay; Unity returns are mocked, not gameplay.

Requires unicorn. Reads the original libil2cpp.so; writes only a NEW JSON output.
No APK patching, live process attachment, game installation or vendor writes.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R4,
                              UC_ARM_REG_R6, UC_ARM_REG_PC, UC_ARM_REG_LR)

EXPECTED = 'ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e'
BOT, STATE, COMPONENT = 0x2000000, 0x2001000, 0x2010000

def machine(binary):
    u = Uc(UC_ARCH_ARM, UC_MODE_ARM)
    u.mem_map(0, 0x1100000)
    u.mem_write(0, binary)
    u.mem_map(BOT, 0x20000)
    return u

def replay_rng_gate(binary, start, exits, supplied):
    u = machine(binary)
    trace = []
    def hook(uc, pc, size, _):
        if pc in exits:
            uc.emu_stop()
        elif pc == 0x41f964:
            lo, hi = uc.reg_read(UC_ARM_REG_R0), uc.reg_read(UC_ARM_REG_R1)
            if not lo <= supplied < hi:
                raise ValueError('Mock violates Unity integer Range contract')
            trace.append({'min_inclusive': lo, 'max_exclusive': hi, 'returned': supplied})
            uc.reg_write(UC_ARM_REG_R0, supplied)
            uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))
    u.hook_add(UC_HOOK_CODE, hook)
    u.emu_start(start, 0x1100000, count=100)
    pc = u.reg_read(UC_ARM_REG_PC)
    if pc not in exits or len(trace) != 1:
        raise RuntimeError('Unexpected native exit or call count')
    return {'range': trace[0], 'exit_pc': hex(pc), 'entered_damage_body': exits[pc]}

def replay_frame_gate(binary, frame):
    u = machine(binary)
    def hook(uc, pc, size, _):
        if pc in (0xd1881c, 0xd18824):
            uc.emu_stop()
        elif pc == 0x431678:
            uc.reg_write(UC_ARM_REG_R0, frame)
            uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))
    u.hook_add(UC_HOOK_CODE, hook)
    u.emu_start(0xd187f4, 0x1100000, count=100)
    pc = u.reg_read(UC_ARM_REG_PC)
    if pc not in (0xd1881c, 0xd18824):
        raise RuntimeError('Unexpected frame-gate exit')
    return pc == 0xd18824

def replay_mode_prefix(binary, sa):
    # Start after successful binding of the stt component. Stop after the first
    # relevant activation writes; deliberately do not execute scene destruction.
    stops = {1: 0x95e8d4, 7: 0x95fb5c, 8: 0x95ff48}
    u = machine(binary)
    u.mem_write(BOT + 0xc, struct.pack('<I', STATE))
    u.mem_write(STATE + 0x10, struct.pack('<I', sa))
    fields = {0x10: 'mos', 0x14: 'TD', 0x88: 'GR', 0x8c: 'grhp'}
    pointers = {}
    for offset, name in fields.items():
        ptr = COMPONENT + offset * 16
        u.mem_write(BOT + offset, struct.pack('<I', ptr))
        pointers[ptr] = name
    u.reg_write(UC_ARM_REG_R4, BOT)
    u.reg_write(UC_ARM_REG_R6, STATE)
    writes = []
    def hook(uc, pc, size, _):
        if pc == stops[sa]:
            uc.emu_stop()
        elif pc == 0x56a6c0:
            ptr = uc.reg_read(UC_ARM_REG_R0)
            writes.append({'component': pointers[ptr], 'enabled': uc.reg_read(UC_ARM_REG_R1)})
            uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))
        elif pc == 0x25da5c:
            raise RuntimeError('Unexpected null component')
    u.hook_add(UC_HOOK_CODE, hook)
    u.emu_start(0x95e4bc, 0x1100000, count=1000)
    if u.reg_read(UC_ARM_REG_PC) != stops[sa]:
        raise RuntimeError('Unexpected mode-prefix exit')
    td = COMPONENT + 0x14 * 16
    return {'stt_sa': sa, 'activation_calls': writes,
            'TD_jm': bool(u.mem_read(td + 0xa4, 1)[0]),
            'scope': 'Native selection and activation prefix; scene lifecycle mocked'}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('native', type=Path)
    p.add_argument('--output', type=Path)
    a = p.parse_args()
    if a.output and (a.output.exists() or a.output.resolve() == a.native.resolve()):
        p.error('Output must be new and distinct from the native input')
    binary = a.native.read_bytes()
    if hashlib.sha256(binary).hexdigest() != EXPECTED:
        p.error('Unsupported original native SHA-256')
    bot = replay_rng_gate(binary, 0xd19498, {0xd194b0: True, 0xd19640: False}, 0)
    player = [replay_rng_gate(binary, 0xd192dc,
              {0xd192f4: True, 0xd19330: False}, value) for value in (0, 1)]
    frames = [{'frame': f, 'passes': replay_frame_gate(binary, f)} for f in range(20)]
    modes = [replay_mode_prefix(binary, mode) for mode in (1, 7, 8)]
    assert not bot['entered_damage_body']
    assert [r['entered_damage_body'] for r in player] == [False, True]
    assert [r['frame'] for r in frames if r['passes']] == [0, 5, 10, 15]
    assert modes[0]['activation_calls'] == [{'component': 'mos', 'enabled': 0}, {'component': 'TD', 'enabled': 1}]
    assert modes[0]['TD_jm'] is False and modes[1]['TD_jm'] is True
    assert modes[2]['activation_calls'] == [{'component': 'GR', 'enabled': 1}, {'component': 'grhp', 'enabled': 1}, {'component': 'mos', 'enabled': 0}, {'component': 'TD', 'enabled': 0}]
    result = {'native_sha256': EXPECTED, 'evidence': 'host ARM execution with mocked Unity returns',
              'boundary': 'No Android, actual RNG, physics, NavMesh or installed-build verification',
              'bot_damage_gate': bot, 'player_damage_controls': player,
              'GRais_frame_gate': frames, 'mode_activation_prefixes': modes,
              'assertions': 'passed'}
    out = json.dumps(result, indent=2) + '\n'
    if a.output:
        with a.output.open('x') as f:
            f.write(out)
    print(out)

if __name__ == '__main__':
    main()
