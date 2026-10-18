"""Native E1 byte, refusal, rollback and ARM control-flow checks; no game emulation."""
import hashlib, importlib.util, json, os, struct, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
NATIVE = ROOT / 'implementation/native'
DIAGNOSTIC = ROOT / 'knowledge-system/evidence/diagnostics/replay_grai_movement_gate.py'
if not DIAGNOSTIC.exists():
    DIAGNOSTIC = ROOT / 'analysis/replay_grai_movement_gate.py'
sys.path.insert(0, str(NATIVE))
from patch_grai_recovery import transform
modspec = importlib.util.spec_from_file_location('gate', DIAGNOSTIC)
gate = importlib.util.module_from_spec(modspec)
modspec.loader.exec_module(gate)

class E1Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = os.environ.get('CF_ORIGINAL_NATIVE')
        if not path:
            raise unittest.SkipTest('Set CF_ORIGINAL_NATIVE to the exact original library; never commit it')
        cls.original = Path(path).read_bytes()
        cls.spec = json.loads((NATIVE / 'grai_recovery_e1.json').read_text())
        cls.patched = transform(cls.original, cls.spec)

    def test_byte_guards_and_roundtrip(self):
        self.assertEqual(transform(self.patched, self.spec, True), self.original)
        bad = bytearray(self.original);bad[0x100] ^= 1
        with self.assertRaises(ValueError):transform(bad, self.spec)
        with self.assertRaises(ValueError):transform(self.patched, self.spec)
        with self.assertRaises(ValueError):transform(self.original, self.spec, True)

    def test_only_three_allowed_ranges_change(self):
        ranges = [(self.spec[k]['offset'], self.spec[k]['offset'] + len(bytes.fromhex(self.spec[k]['expected']))) for k in ('hook','payload','rx_sizes')]
        self.assertEqual(len(self.original), len(self.patched))
        for i, (old, new) in enumerate(zip(self.original, self.patched)):
            if old != new:self.assertTrue(any(lo <= i < hi for lo, hi in ranges), hex(i))

    def test_source_reassembles_exact_payload(self):
        from keystone import Ks, KS_ARCH_ARM, KS_MODE_ARM, KS_MODE_LITTLE_ENDIAN
        source = (NATIVE / 'grai_recovery_e1.s').read_bytes()
        self.assertEqual(hashlib.sha256(source).hexdigest(), self.spec['assembly_sha256'])
        text = '\n'.join(line.split('@')[0] for line in source.decode().splitlines())
        encoded = bytes(Ks(KS_ARCH_ARM, KS_MODE_ARM | KS_MODE_LITTLE_ENDIAN).asm(text, addr=self.spec['payload']['offset'])[0])
        self.assertEqual(encoded.hex(), self.spec['payload']['replacement'])

    def test_payload_is_in_rx_segment_without_overlap(self):
        from elftools.elf.elffile import ELFFile
        import io
        segments = [s for s in ELFFile(io.BytesIO(self.patched)).iter_segments() if s.header.p_type == 'PT_LOAD']
        rx, rw = segments
        start = self.spec['payload']['offset'];end = start + self.spec['payload']['size']
        self.assertEqual(rx['p_flags'], 5)
        self.assertLessEqual(end, rx['p_filesz'])
        self.assertLessEqual(rx['p_vaddr'] + rx['p_memsz'], rw['p_vaddr'])
        self.assertLessEqual(rx['p_offset'] + rx['p_filesz'], rw['p_offset'])

    def test_far_stall_original_vs_candidate(self):
        before = gate.replay(self.original, frames=360)
        after = gate.replay(self.patched, frames=360)
        self.assertEqual(before['calls'].get('newDestination', 0), 0)
        self.assertEqual(len(after['retry_times']), 2)
        self.assertGreater(after['retry_times'][0], 2.)
        self.assertTrue(all(b-a >= 2. for a,b in zip(after['retry_times'], after['retry_times'][1:])))

    def test_motion_and_action_controls_do_not_retry(self):
        for kwargs in (dict(velocity=1.), dict(act=True), dict(se=True), dict(ammee=False), dict(off_link=True), dict(pending=True)):
            with self.subTest(kwargs=kwargs):
                result = gate.replay(self.patched, frames=360, **kwargs)
                self.assertEqual(result['calls'].get('newDestination', 0), 0)

    def test_existing_arrival_and_pending_paths_unchanged(self):
        for kwargs in (dict(remaining=0.), dict(remaining=0., has_path=False), dict(remaining=0.,velocity=1.), dict(pending=True)):
            with self.subTest(kwargs=kwargs):
                self.assertEqual(gate.replay(self.original, **kwargs), gate.replay(self.patched, **kwargs))

    def test_motion_resets_wait(self):
        result = gate.replay(self.patched, frames=360, velocity=lambda frame: 1. if 90 <= frame < 150 else 0.)
        self.assertEqual(len(result['retry_times']), 1)
        self.assertGreater(result['retry_times'][0], 4.5)

    def test_apk_builder_refuses_wrong_inputs_and_existing_outputs(self):
        import tempfile
        sys.path.insert(0,str(ROOT / 'implementation/termux'))
        from build_grai_recovery import build
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);src=root/'original.apk';dst=root/'output.apk'
            src.write_bytes(b'wrong build')
            with self.assertRaises(ValueError):build(src,dst)
            self.assertFalse(dst.exists())
            self.assertEqual(src.read_bytes(),b'wrong build')
            dst.write_bytes(b'preserve existing output')
            with self.assertRaises(ValueError):build(src,dst)
            self.assertEqual(dst.read_bytes(),b'preserve existing output')
            with self.assertRaises(ValueError):build(src,src)

    def test_payload_preserves_registers_and_stack(self):
        from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
        import unicorn.arm_const as ar
        for expired in (False, True):
            u=Uc(UC_ARCH_ARM,UC_MODE_ARM);u.mem_map(0,0x1100000);u.mem_write(0,self.patched)
            u.mem_map(gate.BOT,0x2000);u.mem_map(0x3000000,0x10000)
            u.reg_write(ar.UC_ARM_REG_C1_C0_2,0xf<<20);u.reg_write(ar.UC_ARM_REG_FPEXC,1<<30)
            u.mem_write(gate.BOT+0xc,gate.u32(gate.AGENT));u.mem_write(gate.BOT+0x3c,b'\x01')
            u.mem_write(gate.BOT+0x15,bytes([int(expired)]))
            regs=[getattr(ar,'UC_ARM_REG_R'+str(i)) for i in range(13)] + [ar.UC_ARM_REG_LR]
            for i,reg in enumerate(regs):u.reg_write(reg,0x10000000+i)
            u.reg_write(ar.UC_ARM_REG_R10,gate.BOT);u.reg_write(ar.UC_ARM_REG_SP,gate.STACK)
            before={reg:u.reg_read(reg) for reg in regs}
            dregs=[getattr(ar,'UC_ARM_REG_D'+str(i)) for i in range(16)]
            for i,reg in enumerate(dregs):u.reg_write(reg,0x3ff0000000000000+i)
            dbefore={reg:u.reg_read(reg) for reg in dregs}
            def hook(uc,address,size,unused):
                if address==0xcc952c:uc.emu_stop();return
                if address not in (0xcc5804,0xcc56dc,0x431430,0xcc9cec):return
                if address==0xcc56dc:uc.mem_write(uc.reg_read(ar.UC_ARM_REG_R0),struct.pack('<fff',0.,0.,0.))
                if address==0x431430:uc.reg_write(ar.UC_ARM_REG_R0,gate.fbits(10.))
                else:uc.reg_write(ar.UC_ARM_REG_R0,0)
                for reg in [ar.UC_ARM_REG_R1,ar.UC_ARM_REG_R2,ar.UC_ARM_REG_R3,ar.UC_ARM_REG_R12]:uc.reg_write(reg,0x12345678)
                for reg in dregs[:8]:uc.reg_write(reg,0x4000000000000000)
                uc.reg_write(ar.UC_ARM_REG_PC,uc.reg_read(ar.UC_ARM_REG_LR))
            u.hook_add(UC_HOOK_CODE,hook);u.emu_start(0xcc9528,0xcc952c+4,count=1000)
            self.assertEqual(u.reg_read(ar.UC_ARM_REG_PC),0xcc952c)
            for reg,value in before.items():self.assertEqual(u.reg_read(reg),gate.AGENT if reg==ar.UC_ARM_REG_R5 else value)
            for reg,value in dbefore.items():self.assertEqual(u.reg_read(reg),value)
            self.assertEqual(u.reg_read(ar.UC_ARM_REG_SP),gate.STACK)

    def test_distant_no_path_is_bounded(self):
        result = gate.replay(self.patched, frames=360, has_path=False)
        self.assertEqual(len(result['retry_times']), 2)

if __name__ == '__main__':unittest.main()
