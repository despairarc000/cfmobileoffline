"""E2 exact ARM policy with mocked Unity APIs. Not a NavMesh/Android simulation."""
import hashlib,io,json,os,struct,sys,tempfile,unittest
from pathlib import Path
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_HOOK_CODE
import unicorn.arm_const as ar
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'implementation/native'))
from patch_grai_recovery import transform

def word(n):return struct.pack('<I',n&0xffffffff)
def float_bits(f):return struct.unpack('<I',struct.pack('<f',f))[0]
def as_float(n):return struct.unpack('<f',word(n))[0]

class Engine:
 BOT=0x2000000;AGENT=0x2001000;TARGET=0x2002000;ANIM=0x2003000;SELFTR=0x2004000;TARGETTR=0x2005000
 def __init__(self,binary,base=0):
  self.base=base;self.u=Uc(UC_ARCH_ARM,UC_MODE_ARM);self.u.mem_map(base,0x1100000);self.u.mem_write(base,binary)
  self.u.mem_map(0x2000000,0x20000);self.u.mem_map(0x3000000,0x10000)
  self.u.reg_write(ar.UC_ARM_REG_C1_C0_2,0xf<<20);self.u.reg_write(ar.UC_ARM_REG_FPEXC,1<<30)
  self.now=1.;self.bot=self.BOT;self.id=101;self.calls=[];self.destinations=[];self.speeds=[];self.animations=[];self.positions={self.SELFTR:(0.,0.,0.),self.TARGETTR:(10.,0.,0.)}
  self.sample=True;self.sample_override=None;self.path=True;self.status=0;self.occluded=False;self.accept=True;self.pending=False;self.link=False;self.class_available=True;self.path_allocates=True
  self.samples=[];self.calculations=[];self.rays=[];self.target_reads=0;self.frame_calls=[];self.kd_calls=0;self.original_ammo=30
  self.reset_bot()
  self.u.mem_write(self.AGENT,word(0x2006000));self.u.mem_write(0x2006000,word(0x2007000))
  self.u.mem_write(base+0xff09e8,word(0x200a000));self.u.mem_write(0x200a000,word(0x200b000))
  self.u.mem_write(0x200c000,word(0x200d000));self.u.mem_write(0x200d05c,word(0x200e000));self.u.mem_write(0x200e000,word(0x200f000));self.u.mem_write(0x200f018,word(self.TARGET))
  self.u.hook_add(UC_HOOK_CODE,self.hook)
 def reset_bot(self):
  u=self.u;b=self.bot;u.mem_write(b+0xc,word(self.AGENT));u.mem_write(b+0x10,word(self.ANIM));u.mem_write(b+0x24,b'\1\0\0\0');u.mem_write(b+0x2c,word(30));u.mem_write(b+0x3c,b'\1');u.mem_write(b+0x40,word(self.TARGET));u.mem_write(b+0x44,word(100))
 def w(self,offset,n):self.u.mem_write(self.bot+offset,word(n))
 def byte(self,offset,n):self.u.mem_write(self.bot+offset,bytes([n]))
 def read(self,addr):return struct.unpack('<I',self.u.mem_read(addr,4))[0]
 def f(self,addr):return struct.unpack('<f',self.u.mem_read(addr,4))[0]
 def cstr(self,addr):return bytes(self.u.mem_read(addr,80)).split(b'\0')[0].decode()
 def reg(self,i):return self.u.reg_read(getattr(ar,'UC_ARM_REG_R'+str(i)))
 def stack(self,offset):return self.read(self.u.reg_read(ar.UC_ARM_REG_SP)+offset)
 def vec(self,values):return tuple(as_float(v) for v in values)
 def state(self):
  for i in range(64):
   p=self.base+0x107f900+i*64
   if self.read(p)==self.id:return p
  return None
 def hook(self,u,address,size,unused):
  a=address-self.base
  if a in (0xcc97d8,0xcc97f8,0xcc8b44):u.emu_stop();return
  apis={0x431430,0x56eab8,0x570184,0x5748c0,0x432328,0xcca5c4,0xcc5804,0xcc58a4,0x1da330,0x1dad00,0xcc5ae0,0xcc54f4,0xcc5310,0xcc5e08,0xcb4488,0xcc55d4,0xcc5a74,0xcae6c0,0xcc9e00}
  if a not in apis:return
  self.calls.append(a);self.frame_calls.append(a);r0=self.reg(0);r1=self.reg(1);result=0
  if a==0x431430:result=float_bits(self.now)
  elif a==0x56eab8:
   assert r0==self.bot;result=self.id
  elif a==0x570184:
   assert r0==self.bot;result=self.SELFTR
  elif a==0x5748c0:
   assert r0==self.TARGET;result=self.TARGETTR;self.target_reads+=1
  elif a==0x432328:
   u.mem_write(r0,struct.pack('<fff',*self.positions[r1]))
  elif a==0xcca5c4:
   assert r0==self.bot;self.kd_calls+=1
   if not u.mem_read(self.bot+0x25,1)[0] and u.mem_read(self.bot+0x3c,1)[0]:
    ammo=struct.unpack('<i',u.mem_read(self.bot+0x2c,4))[0]
    self.w(0x2c,ammo-1);self.byte(0x25,1)
  elif a==0xcc5804:result=int(self.link)
  elif a==0xcc58a4:result=int(self.pending)
  elif a==0x1da330:
   assert r0==0x2007000;assert self.cstr(r1)=='UnityEngine.AI';assert self.cstr(self.reg(2))=='NavMeshPath';result=0x2008000 if self.class_available else 0
  elif a==0x1dad00:
   assert r0==0x2008000;result=0x2009000 if self.path_allocates else 0
  elif a==0xcc5ae0:assert r0==0x2009000
  elif a==0xcc54f4:
   point=self.vec([self.reg(i) for i in range(3)]);self.samples.append(point)
   assert as_float(self.stack(0))==1.5;assert self.stack(4)==1
   value=self.sample_override or point
   u.mem_write(self.reg(3),struct.pack('<fff',*value)+bytes(24));result=int(self.sample)
  elif a==0xcc5310:
   source=self.vec([self.reg(i) for i in range(3)]);dest=self.vec([self.reg(3),self.stack(0),self.stack(4)])
   assert self.stack(8)==1;assert self.stack(12)==0x2009000;self.calculations.append((source,dest));result=int(self.path)
  elif a==0xcc5e08:result=self.status
  elif a==0xcb4488:
   origin=self.vec([self.reg(i) for i in range(3)]);direction=self.vec([self.reg(3),self.stack(0),self.stack(4)])
   assert self.stack(12)==0xfffffffb;assert self.stack(16)==1
   self.rays.append((origin,direction,as_float(self.stack(8))));result=int(self.occluded)
  elif a==0xcc55d4:
   assert r0==self.AGENT;dest=self.vec([self.reg(i) for i in (1,2,3)]);self.destinations.append(dest);result=int(self.accept)
  elif a==0xcc5a74:
   assert r0==self.AGENT;self.speeds.append(as_float(r1))
  elif a==0xcae6c0:
   assert r0==self.ANIM;assert r1==0x200b000;self.animations.append(self.reg(2))
  elif a==0xcc9e00:
   assert r0==self.bot
  # Deliberately clobber AAPCS caller-scratch and VFP d0-d7 on every mocked callee.
  for reg in (ar.UC_ARM_REG_R1,ar.UC_ARM_REG_R2,ar.UC_ARM_REG_R3,ar.UC_ARM_REG_R12):u.reg_write(reg,0xdeadbeef)
  for i in range(8):u.reg_write(getattr(ar,'UC_ARM_REG_D'+str(i)),0x4000000000000000)
  u.reg_write(ar.UC_ARM_REG_R0,result);u.reg_write(ar.UC_ARM_REG_PC,u.reg_read(ar.UC_ARM_REG_LR))
 def run(self,visible):
  u=self.u;self.frame_calls=[]
  for i in range(13):u.reg_write(getattr(ar,'UC_ARM_REG_R'+str(i)),0x11110000+i)
  u.reg_write(ar.UC_ARM_REG_R0,self.bot);u.reg_write(ar.UC_ARM_REG_R10,self.bot);u.reg_write(ar.UC_ARM_REG_R9,0x200c000)
  u.reg_write(ar.UC_ARM_REG_SP,0x3008000);u.reg_write(ar.UC_ARM_REG_R11,0x3008028);u.reg_write(ar.UC_ARM_REG_LR,0x12345678)
  regs=[getattr(ar,'UC_ARM_REG_R'+str(i)) for i in range(13)]+[ar.UC_ARM_REG_LR]
  before={r:u.reg_read(r) for r in regs}
  for i in range(16):u.reg_write(getattr(ar,'UC_ARM_REG_D'+str(i)),0x3ff0000000000000+i)
  ds={getattr(ar,'UC_ARM_REG_D'+str(i)):u.reg_read(getattr(ar,'UC_ARM_REG_D'+str(i))) for i in range(16)}
  start,end=(0xcc8b40,0xcc8b44) if visible is None else ((0xcc97d4,0xcc97d8) if visible else (0xcc97f4,0xcc97f8))
  u.emu_start(self.base+start,self.base+end+4,count=100000)
  assert u.reg_read(ar.UC_ARM_REG_PC)==self.base+end,hex(u.reg_read(ar.UC_ARM_REG_PC))
  assert all(u.reg_read(r)==v for r,v in before.items()),'register preservation'
  assert all(u.reg_read(r)==v for r,v in ds.items()),'VFP preservation'
  assert u.reg_read(ar.UC_ARM_REG_SP)==0x3008000-(36 if visible is None else 0),'stack restoration'
 def burst(self):
  self.run(True);self.run(False)
  self.now+=.3;self.byte(0x25,0);self.run(True);self.run(False)
  self.now+=.3;self.byte(0x25,0);self.run(True);self.run(False)

class E2Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  path=os.environ.get('CF_ORIGINAL_NATIVE')
  if not path:raise unittest.SkipTest('Set CF_ORIGINAL_NATIVE')
  cls.original=Path(path).read_bytes();cls.spec=json.loads((ROOT/'implementation/native/grai_shoot_reposition_e2.json').read_text());cls.binary=transform(cls.original,cls.spec)
 def test_two_shots_then_visible_retreat_aslr_and_abi(self):
  for base in (0,0x10000000):
   with self.subTest(base=base):
    e=Engine(self.binary,base);e.burst()
    self.assertEqual(e.kd_calls,2);self.assertEqual(len(e.destinations),1)
    self.assertEqual(len(e.samples),4);self.assertEqual(len(e.calculations),4)
    self.assertEqual(e.speeds[-1],6.5);self.assertEqual(e.animations[-1],1)
    self.assertLess(e.destinations[0][0],-4.)
    self.assertEqual(e.read(e.state()+44),2)
 def test_no_shots_no_destination_and_original_gates(self):
  e=Engine(self.binary);e.byte(0x25,1)
  for _ in range(5):e.run(True);e.run(False);e.now+=.1
  self.assertEqual(e.destinations,[]);self.assertEqual(e.read(e.state()+48),0)
 def test_reposition_suppresses_shooting_then_resumes(self):
  e=Engine(self.binary);e.burst();before=e.kd_calls
  e.now+=.5;e.run(True);e.run(False)
  self.assertEqual(e.kd_calls,before);self.assertEqual(e.speeds[-1],6.5)
  e.now+=3.;e.run(True);e.run(False);e.run(True)
  self.assertGreater(e.kd_calls,before)
 def test_near_destination_finishes_movement(self):
  e=Engine(self.binary);e.burst();e.positions[e.SELFTR]=e.destinations[0];e.now+=.1;e.run(True);e.run(False)
  self.assertEqual(e.read(e.state()+44),0);self.assertEqual(e.speeds[-1],0.)
 def test_occluded_complete_candidate_preferred(self):
  e=Engine(self.binary);e.occluded=True;e.burst()
  self.assertEqual(len(e.samples),1);self.assertEqual(len(e.destinations),1)
  origin,direction,length=e.rays[0];self.assertAlmostEqual(sum(v*v for v in direction),1.,places=5)
  self.assertGreater(origin[1],.9);self.assertGreater(length,1.)
 def test_sample_partial_invalid_rejected_destination_and_missing_path(self):
  for options in ({'sample':False},{'path':False},{'status':1},{'status':2},{'sample_override':(0.,5.,0.)},{'sample_override':(0.,0.,0.)},{'sample_override':(float('nan'),0.,0.)},{'class_available':False},{'path_allocates':False},{'accept':False}):
   with self.subTest(options=options):
    e=Engine(self.binary)
    for k,v in options.items():setattr(e,k,v)
    e.burst();self.assertEqual(e.read(e.state()+44),0)
    self.assertNotIn(6.5,e.speeds)
    if options!={'accept':False}:self.assertEqual(e.destinations,[])
 def test_pending_and_offmesh_no_search(self):
  for kind in ('pending','link'):
   e=Engine(self.binary);setattr(e,kind,True);e.burst();self.assertEqual(e.samples,[]);self.assertEqual(e.destinations,[])
 def test_dead_reload_and_target_lost_do_not_override(self):
  for kind in ('dead','reload','over'):
   e=Engine(self.binary);e.burst();n=len(e.speeds)
   if kind=='dead':e.w(0x44,0)
   elif kind=='reload':e.byte(0x3c,0)
   else:e.byte(0x26,1)
   e.now+=.1;e.run(False)
   self.assertEqual(len(e.speeds),n);self.assertEqual(e.read(e.state()+44),0)
 def test_no_unseen_position_reads_and_ttl(self):
  e=Engine(self.binary);e.burst();reads=e.target_reads;e.positions[e.TARGETTR]=(999.,100.,999.)
  e.now+=.5;e.run(False);self.assertEqual(e.target_reads,reads)
  e=Engine(self.binary);e.run(True);e.run(False);e.byte(0x25,0);e.now+=.3;e.run(True);e.run(False)
  e.now+=4.;e.byte(0x25,0);e.byte(0x24,0);e.run(False)
  self.assertEqual(e.destinations,[]);self.assertEqual(e.read(e.state()+44),0)
 def test_failed_search_rate_limit(self):
  e=Engine(self.binary);e.sample=False;e.burst();n=len(e.samples)
  e.now+=.3;e.run(True);e.run(False);e.byte(0x25,0);e.now+=.3;e.run(True);e.run(False)
  for _ in range(5):e.byte(0x25,0);e.now+=.1;e.run(True);e.run(False)
  self.assertEqual(len(e.samples),n)
 def test_independent_bots_capacity_and_expiry(self):
  e=Engine(self.binary);e.run(True);e.run(False);a=e.state()
  e.bot+=0x10000;e.id=202;e.reset_bot();e.run(True);e.run(False);b=e.state()
  self.assertNotEqual(a,b);self.assertEqual(e.read(a+48),1);self.assertEqual(e.read(b+48),1)
  e=Engine(self.binary)
  for i in range(64):e.u.mem_write(e.base+0x107f900+i*64,word(1000+i)+struct.pack('<f',e.now))
  e.run(True);e.run(False);self.assertIsNone(e.state());self.assertEqual(e.destinations,[]);self.assertEqual(e.kd_calls,1)
  e.now+=11;e.byte(0x25,0);e.run(True);self.assertIsNotNone(e.state())
 def test_zhu_accepted_player_target_branch(self):
  e=Engine(self.binary);e.byte(0x54,1);e.w(0x40,0);e.run(True);e.run(False)
  self.assertEqual(e.target_reads,1);self.assertEqual(e.kd_calls,1)
 def test_start_reuse_and_post_death_respawn_reset(self):
  e=Engine(self.binary);e.burst();self.assertEqual(e.read(e.state()+44),2)
  e.run(None);self.assertIsNone(e.state());e.byte(0x25,0);e.run(True);e.run(False)
  self.assertEqual(e.read(e.state()+44),0);self.assertEqual(e.read(e.state()+48),1)
  e.w(0x44,0);e.run(False);self.assertEqual(e.read(e.state()+48),0)
  e.w(0x44,100);e.byte(0x25,0);e.run(True);e.run(False);self.assertEqual(e.read(e.state()+48),1)
 def test_exact_hash_ranges_rollback_and_source_identity(self):
  self.assertEqual(transform(self.binary,self.spec,True),self.original)
  for name,expected in self.spec['source_sha256'].items():self.assertEqual(hashlib.sha256((ROOT/'implementation/native'/name).read_bytes()).hexdigest(),expected)
  patches=[self.spec[k] for k in ('hook','payload','rx_sizes')]+self.spec['extra_patches'];spans=[(p['offset'],p['offset']+len(bytes.fromhex(p['expected']))) for p in patches]
  for i,(a,b) in enumerate(zip(self.original,self.binary)):
   if a!=b:self.assertTrue(any(lo<=i<hi for lo,hi in spans))
  with self.assertRaises(ValueError):transform(self.binary,self.spec)
  altered=bytearray(self.original);altered[0xcc97d4]^=1
  with self.assertRaises(ValueError):transform(altered,self.spec)
 def test_payload_and_owned_state_fit_load_segments(self):
  from elftools.elf.elffile import ELFFile
  old=[s for s in ELFFile(io.BytesIO(self.original)).iter_segments() if s['p_type']=='PT_LOAD']
  new=[s for s in ELFFile(io.BytesIO(self.binary)).iter_segments() if s['p_type']=='PT_LOAD']
  end=self.spec['payload']['offset']+self.spec['payload']['size']
  self.assertEqual(new[0]['p_filesz'],end);self.assertEqual(new[0]['p_memsz'],end)
  self.assertLess(end,new[1]['p_offset']);self.assertEqual(new[0]['p_flags'],5);self.assertEqual(new[1]['p_flags'],6)
  self.assertEqual(old[1]['p_vaddr']+old[1]['p_memsz'],self.spec['state']['rva'])
  self.assertEqual(new[1]['p_memsz']-old[1]['p_memsz'],64*64)
  self.assertEqual(old[1]['p_filesz'],new[1]['p_filesz'])
 def test_recorded_source_rebuilds_exact_spec(self):
  zig=os.environ.get('CF_E2_ZIG')
  if not zig:self.skipTest('Set CF_E2_ZIG to recorded Zig 0.13.0')
  from build_grai_e2_spec import build
  with tempfile.TemporaryDirectory(prefix='e2-reproduce-') as t:
   output=Path(t)/'e2.json'
   actual=build(Path(zig),Path(os.environ['CF_ORIGINAL_NATIVE']),output)
   self.assertEqual(actual,self.spec)
 def test_builder_mode_and_missing_input_refusal(self):
  sys.path.insert(0,str(ROOT/'implementation/termux'))
  from build_grai_recovery import build
  with tempfile.TemporaryDirectory(prefix='e2-refusal-') as t:
   src=Path(t)/'missing.apk';dst=Path(t)/'test.apk'
   with self.assertRaisesRegex(ValueError,'Original APK not found'):build(src,dst,shoot_reposition=True)
   with self.assertRaisesRegex(ValueError,'Choose either'):build(src,dst,diagnostic=True,shoot_reposition=True)
   self.assertFalse(dst.exists())

if __name__=='__main__':unittest.main()
