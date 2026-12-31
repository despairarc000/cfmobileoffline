#!/usr/bin/env python3
"""Read-only CF Mobile Offline team action replay. No third-party packages.

python team_shot_replay.py <original cf.apk OR original libil2cpp.so>
The CLI accepts only a complete hash-pinned input, not snippets or modified APKs.
It does not attach, install, patch, write a file or run native game code.
"""
import argparse
import hashlib
import json
import struct
import sys
import zipfile
from itertools import product
from pathlib import Path

APK = (1062994494, '96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209')
ELF = (16776768, 'ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e')
META = (3550160, 'cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36')
NATIVE_PATH = 'lib/armeabi-v7a/libil2cpp.so'
META_PATH = 'assets/bin/Data/global-metadata.dat'
K1, K2, RE, GO = 0xcf7aa8, 0xcf7d4c, 0xcf7ff0, 0xd18fd0
SPANS = {
    K1: (0xcf7d4c, 'bf3d6f1ef763f6ad2897fce39926b609b96bc665681ad9a2f1e04575697cafde'),
    K2: (0xcf7ff0, '6559d974d7ced447ede7626e6b40acfb305814335f3569e02db69a329c8c067e'),
    RE: (0xcf8274, '643c00d6bf15bff16a05dfe42f9f31f6bcfda595ca93d8a4986422b48e5ce50c'),
    GO: (0xd191b4, '71e5a8afed2580bb8b258835e0fdc6ebb6e6bf09b90224212703446227c646d5'),
}
U32 = 0xffffffff


class Invalid(ValueError):
    pass


def need(condition, why):
    # Explicit failures still run under python -O.
    if not condition:
        raise Invalid(why)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify(data, identity, name):
    need((len(data), digest(data)) == identity, name + ' identity mismatch')
    return data


def elf_ranges(data):
    need(len(data) >= 52 and data[:6] == b'\x7fELF\x01\x01', 'not little-endian ELF32')
    need(struct.unpack_from('<H', data, 18)[0] == 40, 'not ARM')
    table = struct.unpack_from('<I', data, 28)[0]
    width, count = struct.unpack_from('<HH', data, 42)
    need(width == 32 and 0 < count <= 256 and table + width * count <= len(data), 'invalid ELF table')
    spans = {}
    for start, (end, _) in SPANS.items():
        matches = []
        for j in range(count):
            typ, off, va, _, size, mem, flags, _ = struct.unpack_from('<8I', data, table + width*j)
            if typ == 1 and flags & 1 and va <= start and end <= va + size:
                need(size <= mem and off + size <= len(data), 'invalid executable segment')
                matches.append(data[off+start-va:off+end-va])
        need(len(matches) == 1, 'ambiguous or missing executable range')
        spans[start] = matches[0]
    return spans


def source(path):
    # Read from ONE descriptor, including verification and ZIP member reads.
    with path.open('rb') as src:
        size = src.seek(0, 2)
        src.seek(0)
        if size == ELF[0]:
            return 'exact-native', elf_ranges(verify(src.read(), ELF, 'native'))
        need(size == APK[0], 'not the owner APK or native length')
        sha = hashlib.sha256()
        for part in iter(lambda: src.read(1 << 20), b''):
            sha.update(part)
        need(sha.hexdigest() == APK[1], 'not the exact original owner APK')
        src.seek(0)
        with zipfile.ZipFile(src) as bag:
            def member(name, expected):
                entries = [z for z in bag.infolist() if z.filename == name]
                need(len(entries) == 1 and entries[0].file_size == expected[0], 'wrong or duplicate member ' + name)
                return verify(bag.read(entries[0]), expected, name)
            native = member(NATIVE_PATH, ELF)
            member(META_PATH, META)
        return 'exact-owner-apk-native-and-metadata', elf_ranges(native)


class Mem:
    def __init__(self):
        self.bytes = {}

    def put(self, a, v, size=4):
        for i in range(size):
            self.bytes[a+i] = (v >> (8*i)) & 255

    def get(self, a, size=4):
        need(all(a+i in self.bytes for i in range(size)), 'uninitialized synthetic read')
        return sum(self.bytes[a+i] << (8*i) for i in range(size))


class Slice:
    """Only the observed A32 integer subset. Everything else fails closed.

    Current PCs select a few pinned read-only blocks. No JIT, native execution,
    binary rewriting, general-purpose loader or process introspection.
    """
    def __init__(self, words, base, mem):
        self.words, self.base, self.m = words, base, mem
        self.r = [0]*16
        self.z = False
        self.reads, self.writes = [], []

    def word(self, pc):
        i, rem = divmod(pc-self.base, 4)
        need(rem == 0 and 0 <= i < len(self.words), 'outside pinned block')
        return self.words[i]

    def step(self, pc, call=None):
        w, r = self.word(pc), self.r
        r[15] = pc+8
        n, d, cc = (w >> 16) & 15, (w >> 12) & 15, w >> 28
        need(cc in (0, 1, 14), 'unsupported condition')
        if (cc == 0 and not self.z) or (cc == 1 and self.z):
            return pc+4
        if ((w >> 25) & 7) == 5:  # A32 B/BL, signed 24-bit displacement * 4
            rel = w & 0xffffff
            dest = pc+8 + ((rel-0x1000000 if rel & 0x800000 else rel)*4)
            if w & (1 << 24):
                need(call is not None, 'unexpected external call')
                call(dest)
                return pc+4
            return dest
        if (w & 0x0ff000f0) == 0x01c000b0:  # STRH immediate pre-index, +, no writeback
            a = r[n]+(((w >> 4) & 0xf0) | (w & 15))
            self.m.put(a, r[d], 2)
            self.writes.append((a, 2))
            return pc+4
        if ((w >> 26) & 3) == 1:
            need(w & (1 << 24) and w & (1 << 23) and not w & (1 << 21), 'unsupported address mode')
            off = w & 4095
            if w & (1 << 25):
                need(not (w & 0xff0), 'unsupported register offset')
                off = r[w & 15]
            a = (r[n]+off) & U32
            sz = 1 if w & (1 << 22) else 4
            if w & (1 << 20):
                r[d] = self.word(a) if self.base <= a < self.base+4*len(self.words) else self.m.get(a,sz)
                self.reads.append((a,sz))
            else:
                self.m.put(a,r[d],sz)
                self.writes.append((a,sz))
            return pc+4
        need(((w >> 26) & 3) == 0, 'unsupported A32 instruction')
        if w & (1 << 25):
            rot = ((w >> 8) & 15)*2
            low = w & 255
            val = ((low >> rot) | (low << (32-rot))) & U32
        else:
            val = r[w & 15]
            if w & 0xff0:
                need(((w >> 5) & 3) == 2 and ((w >> 7) & 31) == 31 and not (w & 16), 'unsupported shift')
                val = U32 if val & 0x80000000 else 0
        op = (w >> 21) & 15
        if op == 0: r[d] = r[n] & val
        elif op == 2: r[d] = (r[n]-val) & U32
        elif op == 10: self.z = r[n] == val
        elif op == 13: r[d] = val
        elif op == 15: r[d] = (~val) & U32
        else: raise Invalid('unsupported data operation')
        return pc+4


def selector(words, B, P, sd, state, scope, ammo, busy, ready, valid, first, shadow):
    owner, sensor = 0x820000, 0x830000
    m = Mem()
    for a,v,sz in [(owner+109,busy,1),(owner+108,ready,1),(owner+100,ammo,4),
                   (owner+76,sensor,4),(sensor+28,B,1),(sensor+29,P,1),(sensor+36,sd,1)]:
        m.put(a,v,sz)
    cpu = Slice(words,GO,m)
    cpu.r[4] = owner  # post-initialization register in this fixture
    labels = {}
    for load,second,label,slot in [(0xd19168,0xd1916c,'player',0xa20000),
                                    (0xd19174,0xd19178,'bot',0xa30000),
                                    (0xd19058,0xd19060,'reload',0xa40000)]:
        # The original code loads PC-relative constants; represent its named
        # metadata handles and StartCoroutine as supplied, not actual engine GOs.
        literal = load+8+(cpu.word(load) & 4095)
        got = (second+8+cpu.word(literal)) & U32
        m.put(got,slot)
        m.put(slot,slot+4)
        labels[slot+4] = label
    events = []
    def dispatch(dest):
        need(dest == 0x583ea0 and cpu.r[1] in labels, 'unexpected dispatch')
        label = labels[cpu.r[1]]
        events.append(label)
        if first and label != 'reload':
            # Optional modeled immediate shot-to-first-wait booking only.
            # Separate authenticated slices below test the original field writes.
            m.put(owner+100,m.get(owner+100)-1)
            m.put(owner+109,1,1)
    pc = 0xd1902c
    for _ in range(120):
        if pc == 0xd19070:  # normal return epilogue
            return tuple(events), {a-sensor for a,_ in cpu.reads if sensor <= a < sensor+64}
        if pc == 0xd19084:
            # Supplied results of class init/player reference/transform getters.
            # Not executing physics or destroyed-object semantics.
            pc = 0xd19130 if valid else 0xd19038
        elif shadow and pc == 0xd19130 and scope == 'respawn' and state == 1 and not (B or P):
            # Counterfactual **interpreter edge**, not an original instruction or
            # proposed patch. Scope/state come from the fixture, not a live hook.
            pc = 0xd19038
        else:
            pc = cpu.step(pc,dispatch)
    raise Invalid('dispatch instruction ceiling')


def action_slice(words, base, m, actor, equipment, it, start):
    m.put(it+8,0 if start else 1)
    cpu = Slice(words,base,m)
    cpu.r[4] = it
    pc = base+0x4c
    end = (0xcf8124 if start else 0xcf80fc) if base == RE else base+(0xdc if start else 0xac)
    for _ in range(80):
        if pc == end:
            # The rest of a state-0 iterator (including waits/HP/animation)
            # and common epilogues are not replayed.
            need(m.get(it+8) == U32,'wrong visited iterator branch')
            return
        if base == RE and pc == 0xcf8098:
            # Metadata/argument setup and Animator.SetBool boundary.
            pc = 0xcf80b4
        elif base == RE and pc == 0xcf80c4:
            # Metadata/argument setup and GetComponent<iteme> boundary.
            cpu.r[0] = equipment
            pc = 0xcf80d8
        else:
            pc = cpu.step(pc)
            need(all((it <= a and a+sz <= it+24) or (actor <= a and a+sz <= actor+160)
                     for a,sz in cpu.writes), 'unexpected write address')
    raise Invalid('iterator instruction ceiling')


def callback_matrix(words):
    actor, item, it1, it2, it_rel = 0x500,0x800,0x900,0xa00,0xb00
    matrix = []
    for one,two,wait in product((K1,K2),(K1,K2),(False,True)):
        m = Mem()
        m.put(actor+100,0); m.put(actor+108,1,2)
        m.put(actor+24,0xc00); m.put(actor+92,0xd00); m.put(item+28,8)
        for it in (it1,it2,it_rel): m.put(it+16,actor)
        active = {'route'} if wait else set()
        snapshots = []
        for method,it,label,start in [(one,it1,'old-shot',True),(RE,it_rel,'reload',True),
                (RE,it_rel,'reload',False),(two,it2,'new-shot',True),
                (one,it1,'old-shot',False),(two,it2,'new-shot',False)]:
            action_slice(words[method],method,m,actor,item,it,start)
            if start: active.add(label)
            else: active.remove(label)
            val = m.get(actor+100)
            ammo = val if val < 2**31 else val-2**32
            snapshots.append(([m.get(actor+108,1),m.get(actor+109,1),ammo],sorted(active)))
        expected = [[1,1,-1],[0,1,-1],[1,0,8],[1,1,7],[1,0,7],[1,0,7]]
        need([x[0] for x in snapshots] == expected,'original field-write history disagrees')
        need('new-shot' in snapshots[-2][1] and 'new-shot' not in snapshots[-1][1],
             'fixture lost token distinction')
        matrix.append(snapshots)
    return {'histories':len(matrix),'field_slices':6*len(matrix),
            'indistinguishable_last_two_snapshots':len(matrix),
            'example_without_waypoint_wait':matrix[0],
            'boundary':'The ledger, schedule, valid references and 8-round fixture are supplied. No elapsed time is measured.'}


def replay(spans):
    need(set(spans) == set(SPANS), 'missing or extra original range')
    words = {}
    for a,(b,h) in SPANS.items():
        raw = verify(spans[a],(b-a,h),'original method range')
        words[a] = struct.unpack('<'+'I'*(len(raw)//4),raw)
    matched = changed = preserved_reload = reload_caused_only_by_shot = 0
    read_offsets = set()
    for B,P,sd,state,scope,ammo,busy,ready,valid,first in product((0,1),(0,1),(0,1),(0,1,2),
            ('respawn','elimination','unknown'),(-1,0,1),(0,1),(0,1),(False,True),(False,True)):
        inp = (B,P,sd,state,scope,ammo,busy,ready,valid,first)
        stock, read = selector(words[GO],*inp,False)
        shadow, _ = selector(words[GO],*inp,True)
        read_offsets |= read
        qualifies = not (B or P or busy) and ready and valid and scope == 'respawn' and state == 1
        # Independent expected outcomes. A common decoder bug cannot win merely
        # because stock and counterfactual made the same wrong decision.
        can_start = bool(not busy and ready and valid)
        def expected(start_shot):
            seq = (['player' if sd and P else 'bot'] if start_shot else [])
            if ready and ammo-int(first and start_shot) < 0: seq.append('reload')
            return tuple(seq)
        need(stock == expected(can_start) and shadow == expected(can_start and not qualifies),
             'request order disagrees with independent expected outcomes')
        if not qualifies:
            need(stock == shadow,'unintended difference')
            matched += 1
            continue
        changed += 1
        need(stock.count('bot') == 1 and not any(x != 'reload' for x in shadow),'wrong delta')
        if ammo < 0:
            need('reload' in stock and 'reload' in shadow, 'lost independently due reload')
            preserved_reload += 1
        elif ammo == 0 and first:
            need('reload' in stock and 'reload' not in shadow, 'zero-ammo distinction lost')
            reload_caused_only_by_shot += 1
    need((matched,changed,preserved_reload,reload_caused_only_by_shot)==(3444,12,4,2)
         and read_offsets=={0x24,0x1d}, 'matrix totals differ')
    return {'evidence':'original A32 integer field/branch slices with explicit synthetic engine boundaries',
            'stock_vs_host_only_counterfactual':{'pairs':matched+changed,'unchanged':matched,
              'no_flag_bot_requests_suppressed':changed,'independently_due_reload_preserved':preserved_reload,
              'reload_caused_only_by_stopped_shot':reload_caused_only_by_shot,
              'selector_cached_sensor_offsets_read':sorted(read_offsets)},
            'overlapping_callback_fixture':callback_matrix(words),
            'original_range_sha256':{hex(a):h for a,(_,h) in SPANS.items()},
            'changed_apk':False,'android_executed':False,
            'limitations':['Synthetic mode and controller state; no in-game mode, map or lifetime binding.',
              'Visibility flags are cached, not proof of a fresh scan. No new aiming or patrol behavior is implemented.',
              'Property/field observations are not measurements of timing, hit rate, paths, damage or real gameplay.']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('original',type=Path)
    args = parser.parse_args()
    try:
        identity,spans = source(args.original)
        out = replay(spans)
        out['verified_input'] = identity
        print(json.dumps(out,indent=2))
    except (Invalid,OSError,ValueError,KeyError,struct.error,zipfile.BadZipFile) as exc:
        parser.exit(2,'REFUSED: '+str(exc)+'\n')


if __name__ == '__main__':
    main()
