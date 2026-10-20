"""Execute compiled ARM policy against mocked Unity calls; no Android/physics claim."""
import copy,hashlib,io,json,os,struct,sys,tempfile,unittest
from pathlib import Path
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_HOOK_CODE
import unicorn.arm_const as ar
from elftools.elf.elffile import ELFFile
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'implementation/native'))
from patch_team_melee_e3 import transform
W=lambda n:struct.pack('<I',n&0xffffffff)
FB=lambda f:struct.unpack('<I',struct.pack('<f',f))[0]
AF=lambda n:struct.unpack('<f',W(n))[0]
class Engine:
 def __init__(self,binary,spec,base=0):
  self.base=base;self.spec=spec;self.u=Uc(UC_ARCH_ARM,UC_MODE_ARM);self.u.mem_map(base,0x1200000)
  for s in ELFFile(io.BytesIO(binary)).iter_segments():
   if s['p_type']=='PT_LOAD':self.u.mem_write(base+s['p_vaddr'],s.data())
  self.u.mem_map(0x2000000,0x200000);self.u.mem_map(0x3000000,0x10000)
  self.u.reg_write(ar.UC_ARM_REG_C1_C0_2,0xf<<20);self.u.reg_write(ar.UC_ARM_REG_FPEXC,1<<30)
  self.next=0x2000000;self.alive={};self.active={};self.names={};self.transforms={};self.positions={};self.owners={};self.controllers={};self.handles={};self.hnext=1
  self.now=1.;self.offset=.2;self.onmesh=True;self.link=False;self.pending=False;self.path=True;self.enabled=True;self.velocity=(2.,0.,0.);self.missing=None
  self.dest=[];self.speeds=[];self.bools=[];self.parents=[];self.local={};self.scales={};self.euler={};self.texts={};self.roams=0;self.target_reads=0;self.rng=0;self.calls=[]
  self.td=self.obj();self.dz=self.obj();self.mode=self.obj();self.stt=self.obj();self.put(self.mode+0x14,self.td);self.put(self.mode+0x6c,self.dz);self.put(self.mode+0xc,self.stt);self.put(self.stt+0x10,1)
  self.source=self.obj('屠龙');self.melee=self.obj('樱-GR');self.candidate=self.obj('樱-GR');self.control=self.obj();self.ma=self.obj();self.controllers[self.ma]=self.control
  self.put(self.td+0x34,self.array([0]*4+[self.candidate]+[0]*5));self.put(self.dz+0x2c,self.array([0]*7+[self.melee]+[0]*6));self.put(self.dz+0x10,self.array([self.source]))
  self.label=self.obj();self.owners[self.label]=self.obj();self.put(self.td+0x60,self.label);self.texts[self.label]='0/0'
  self.slot=self.obj();self.put(base+0xff0660,self.slot);self.put(self.slot,0xc000786f)
  self.bot=self.makebot();self.u.hook_add(UC_HOOK_CODE,self.hook)
 def put(self,a,n):self.u.mem_write(a,W(n))
 def read(self,a):return struct.unpack('<I',self.u.mem_read(a,4))[0]
 def f(self,a):return AF(self.read(a))
 def obj(self,name=''):
  p=self.next;self.next+=0x100;self.alive[p]=True;self.active[p]=True;self.names[p]=name;return p
 def string(self,s):
  b=s.encode('utf-16-le');p=self.next;self.next+=(len(b)+40+0xff)&~0xff;self.put(p+8,len(b)//2);self.u.mem_write(p+12,b);return p
 def array(self,items):
  p=self.obj();self.put(p+0xc,len(items))
  for i,v in enumerate(items):self.put(p+0x10+4*i,v)
  return p
 def tr(self,o):
  if o not in self.transforms:self.transforms[o]=self.obj();self.positions[self.transforms[o]]=(0.,0.,0.)
  return self.transforms[o]
 def makebot(self,name='樱-GR(Clone)'):
  b=self.obj();go=self.obj(name);self.owners[b]=go;agent=self.obj();anim=self.obj();cess=self.obj();hp=self.obj();fd=self.obj();gun=self.obj();hand=self.obj();original=self.obj();enemy=self.obj('enemy')
  self.controllers[anim]=original
  for off,val in [(0xc,agent),(0x18,anim),(0x48,cess),(0x50,hp),(0x4c,fd),(0x5c,gun),(0x60,hand)]:self.put(b+off,val)
  self.put(hp+0xc,100);self.put(fd+0xc,enemy);self.u.mem_write(fd+0x1c,b'\1');self.put(b+0x34,FB(3.));self.positions[self.tr(enemy)]=(10.,0.,0.);self.tr(b)
  return b
 def field(self,off):return self.read(self.bot+off)
 def g(self,off):return self.read(self.base+0x107f900+off)
 def state(self):return self.base+0x107f900+96
 def reg(self,i):return self.u.reg_read(getattr(ar,'UC_ARM_REG_R'+str(i)))
 def cstr(self,p):return bytes(self.u.mem_read(p,240)).split(b'\0')[0].decode()
 def managed(self,p):return bytes(self.u.mem_read(p+12,2*self.read(p+8))).decode('utf-16-le')
 def hook(self,u,address,size,unused):
  a=address-self.base
  api={0x579c60,0x1dabd4,0x1dabdc,0x1dac20,0x431430,0x56eab8,0x582694,0x1da2dc,0x25d980,0x6a9728,0x1dad84,0x41f964,0x5701d4,0x585070,0x574a08,0x5748c0,0x570184,0x433378,0x433050,0x432590,0x43295c,0xcaee1c,0xcae6c0,0x585468,0x56a670,0xcc5804,0x432328,0xcc55d4,0xcc5a74,0xd19668,0xd18a84,0xcc58a4,0xcc5854,0xcc56dc,0x423bfc,0x4324b8,0xb5e0cc,0xb5e4c0,0xb5e550,0xb5e430,0xb5e31c,0xb5dfd4,0x1100000,0x1100010,0x1100020,0x1100030}
  if a not in api:return
  self.calls.append(a);r=[self.reg(i) for i in range(4)];r0,r1,r2,r3=r;result=0
  if a==0x579c60:result=int(self.alive.get(r0,False))
  elif a==0x1dabd4:
   assert r1==0;result=self.hnext;self.hnext+=1;self.handles[result]=r0
  elif a==0x1dabdc:result=self.handles[r0]
  elif a==0x1dac20:del self.handles[r0]
  elif a==0x431430:result=FB(self.now)
  elif a==0x56eab8:result=r0
  elif a==0x582694:result=self.string(self.names[r0])
  elif a==0x1da2dc:
   s=self.cstr(r0);suffix=s.split('::')[1];mapping={'get_baseOffset':0x1100000,'set_baseOffset':0x1100010,'get_isOnNavMesh':0x1100020,'get_runtimeAnimatorController':0x1100030};result=0 if suffix==self.missing else self.base+mapping[suffix]
  elif a==0x25d980:assert r0==self.slot;self.put(r0,0x20ff000)
  elif a==0x6a9728:assert (r0,r1)==(self.melee,0x20ff000);result=self.ma
  elif a==0x1dad84:result=self.string(self.cstr(r0))
  elif a==0x41f964:self.rng+=1;result=2
  elif a==0x5701d4:result=self.owners[r0]
  elif a==0x585070:
   result=self.obj(self.names[r0]);self.owners[result]=self.obj();self.tr(result)
   if r0==self.label:self.texts[result]=self.texts[r0]
  elif a==0x574a08:self.active[r0]=bool(r1)
  elif a in (0x5748c0,0x570184):
   result=self.tr(r0)
   if r0==self.read(self.field(0x4c)+0xc):self.target_reads+=1
  elif a==0x433378:self.parents.append((r0,r1,r2))
  elif a in (0x433050,0x432590,0x43295c):
   v=tuple(AF(x) for x in r[1:]);{0x433050:self.scales,0x432590:self.local,0x43295c:self.euler}[a][r0]=v
  elif a==0xcaee1c:self.controllers[r0]=r1
  elif a==0xcae6c0:self.bools.append((r0,self.managed(r1),r2))
  elif a==0x585468:self.alive[r0]=False
  elif a==0x56a670:result=int(self.enabled)
  elif a==0xcc5804:result=int(self.link)
  elif a in (0x432328,0x4324b8):u.mem_write(r0,struct.pack('<fff',*self.positions[r1]))
  elif a==0xcc55d4:self.dest.append(tuple(AF(x) for x in r[1:]));result=1
  elif a==0xcc5a74:self.speeds.append(AF(r1))
  elif a==0xd19668:pass
  elif a==0xd18a84:self.roams+=1
  elif a==0xcc58a4:result=int(self.pending)
  elif a==0xcc5854:result=int(self.path)
  elif a==0xcc56dc:u.mem_write(r0,struct.pack('<fff',*self.velocity))
  elif a==0x423bfc:result=0
  elif a==0xb5dfd4:self.texts[r0]=self.managed(r1)
  elif a in (0xb5e0cc,0xb5e4c0,0xb5e550,0xb5e430,0xb5e31c):pass
  elif a==0x1100000:result=FB(self.offset)
  elif a==0x1100010:self.offset=AF(r1)
  elif a==0x1100020:result=int(self.onmesh)
  elif a==0x1100030:result=self.controllers[r0]
  for reg in (ar.UC_ARM_REG_R1,ar.UC_ARM_REG_R2,ar.UC_ARM_REG_R3,ar.UC_ARM_REG_R12):u.reg_write(reg,0xdeadbeef)
  for i in range(8):u.reg_write(getattr(ar,'UC_ARM_REG_D'+str(i)),0x4000000000000000)
  u.reg_write(ar.UC_ARM_REG_R0,result);u.reg_write(ar.UC_ARM_REG_PC,u.reg_read(ar.UC_ARM_REG_LR))
 def run(self,name,*args):
  for i in range(13):self.u.reg_write(getattr(ar,'UC_ARM_REG_R'+str(i)),0x11110000+i)
  for i,v in enumerate(args):self.u.reg_write(getattr(ar,'UC_ARM_REG_R'+str(i)),v)
  self.u.reg_write(ar.UC_ARM_REG_SP,0x3008000);self.u.reg_write(ar.UC_ARM_REG_LR,self.base+0x11ff000)
  self.u.emu_start(self.base+self.spec['symbols'][name],self.base+0x11ff000,count=500000)
  assert self.u.reg_read(ar.UC_ARM_REG_PC)==self.base+0x11ff000
  assert self.u.reg_read(ar.UC_ARM_REG_SP)==0x3008000
  return self.reg(0)
 def setup(self):self.run('e3_mode_pre',self.mode,self.base);self.run('e3_mode_post',self.mode,self.base)
 def start(self):self.run('e3_start',self.bot,self.base)
 def frame(self):self.run('e3_frame',self.field(0x48),self.base)
class Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=os.environ.get('CF_ORIGINAL_NATIVE')
  if not p:raise unittest.SkipTest('Set CF_ORIGINAL_NATIVE to immutable original')
  cls.original=Path(p).read_bytes();cls.spec=json.loads((ROOT/'implementation/native/team_melee_chase_e3.json').read_text());cls.binary=transform(cls.original,cls.spec)
 def engine(self,base=0):e=Engine(self.binary,self.spec,base);e.setup();return e
 def test_capture_gc_and_roster_aslr(self):
  for base in (0,0x40000000):
   e=self.engine(base);self.assertEqual(e.g(48),1);self.assertEqual(e.g(64),0);self.assertEqual(len(e.handles),5)
   self.assertEqual(e.run('e3_pick',0,10,0,base),4);self.assertEqual(e.rng,1)
   self.assertEqual(e.run('e3_pick',0,9,0,base),2)
 def test_missing_icall_original_fallback(self):
  e=Engine(self.binary,self.spec);e.missing='get_isOnNavMesh';e.setup();self.assertEqual(e.g(48),0);self.assertEqual(e.g(64),2)
  self.assertEqual(e.run('e3_pick',0,10,0,0),2);e.start();self.assertEqual(e.g(52),0)
 def test_wrong_rig_original_fallback(self):
  e=Engine(self.binary,self.spec);e.names[e.candidate]='other';e.setup();self.assertEqual(e.g(64),3);e.start();self.assertEqual(e.g(52),0)
 def test_nonteam_and_other_character_untouched(self):
  for mode in (0,9):
   e=self.engine();e.put(e.base+0x107f900+44,mode);e.start();self.assertEqual(e.g(52),0)
  e=self.engine();e.names[e.owners[e.bot]]='BL(Clone)';e.start();self.assertEqual(e.g(52),0)
 def test_equip_original_pose_and_restore_on_death(self):
  e=self.engine();anim=e.field(0x18);old=e.controllers[anim];gun=e.field(0x5c);e.start()
  self.assertEqual(e.controllers[anim],e.control);self.assertFalse(e.active[gun]);self.assertEqual(e.g(52),1)
  self.assertEqual(list(e.scales.values()),[(-1.,-1.,-1.)]);self.assertAlmostEqual(list(e.local.values())[0][0],-.0413,places=5)
  self.assertEqual(e.run('e3_intercept',e.bot,0),1)
  e.put(e.field(0x50)+0xc,0);self.assertEqual(e.run('e3_intercept',e.bot,0),0)
  self.assertEqual(e.controllers[anim],old);self.assertTrue(e.active[gun]);self.assertEqual(len(e.handles),5)
 def test_chase_only_visible_and_action_cadence(self):
  e=self.engine();e.start();e.frame();self.assertEqual(e.dest,[(10.,0.,0.)]);self.assertEqual(e.speeds[-1],6.)
  e.now+=.1;e.frame();self.assertEqual(len(e.dest),1)
  n=e.target_reads;e.u.mem_write(e.field(0x4c)+0x1c,b'\0\0');e.now+=.4;e.frame()
  self.assertEqual(e.target_reads,n);self.assertEqual(e.roams,1);self.assertEqual(len(e.dest),1)
 def test_hop_peak_landing_after_los_loss(self):
  e=self.engine();e.start();e.now=3.;e.frame();self.assertEqual(e.g(60),1)
  e.now+=.325;e.frame();self.assertAlmostEqual(e.offset,1.,places=5)
  e.u.mem_write(e.field(0x4c)+0x1c,b'\0\0');n=e.target_reads;e.now+=.33;e.frame();self.assertAlmostEqual(e.offset,.2,places=5)
  e.now+=3.;e.frame();self.assertEqual(e.g(60),1);self.assertEqual(e.target_reads,n)
 def test_hop_navigation_gates(self):
  for setting,value in [('onmesh',False),('link',True),('pending',True),('path',False),('velocity',(0.,0.,0.)),('enabled',False)]:
   with self.subTest(setting=setting):
    e=self.engine();e.start();setattr(e,setting,value);e.now=3.;e.frame();self.assertEqual(e.g(60),0)
 def test_near_target_stops(self):
  e=self.engine();enemy=e.read(e.field(0x4c)+0xc);e.positions[e.tr(enemy)]=(1.,0.,0.);e.start();e.now=3.;e.frame();self.assertEqual(e.speeds[-1],0.);self.assertEqual(e.dest,[]);self.assertEqual(e.g(60),0)
 def test_match_end_and_reset_release_handles(self):
  e=self.engine();e.start();e.now=3.;e.frame();e.now+=.3;e.frame();e.u.mem_write(e.td+0xbb,b'\1');e.frame();self.assertAlmostEqual(e.offset,.2,places=5)
  e.run('e3_hud',e.td,0);e.run('e3_mode_pre',e.mode,0);self.assertEqual(len(e.handles),5);self.assertEqual(e.g(52),0)
 def test_hud_separate_original_score_and_rate(self):
  e=self.engine();e.start();e.run('e3_hud',e.td,0);self.assertEqual(e.texts[e.label],'0/0')
  label=e.handles[e.g(12)];self.assertIn('E3 TEAM KNIFE / GR ONLY',e.texts[label]);self.assertIn('ACTIVE 0001',e.texts[label]);n=len(e.calls)
  e.now+=.1;e.run('e3_hud',e.td,0);self.assertEqual(len(e.calls),n+1)
 def test_independent_bots_destroyed_cleanup_capacity(self):
  e=self.engine();e.start();first=e.bot;e.bot=e.makebot();e.start();self.assertEqual(e.g(52),2)
  e.alive[first]=False;e.run('e3_hud',e.td,0);self.assertEqual(e.read(e.state()),0)
  for i in range(64):e.put(e.state()+48*i,1000+i)
  e.bot=e.makebot();e.start();self.assertEqual(e.g(52),2)
 def test_patch_guard_rollback_and_source_identity(self):
  self.assertEqual(transform(self.binary,self.spec,True),self.original)
  for data in (self.binary,self.original[:-1],b'bad'):
   with self.assertRaises(ValueError):transform(data,self.spec)
  s=copy.deepcopy(self.spec);s['patches'].append(s['patches'][0])
  with self.assertRaisesRegex(ValueError,'Overlapping'):transform(self.original,s)
  s=copy.deepcopy(self.spec);s['patched_native_sha256']='0'*64
  with self.assertRaisesRegex(ValueError,'result hash'):transform(self.original,s)
  for name,h in self.spec['source_sha256'].items():self.assertEqual(hashlib.sha256((ROOT/'implementation/native'/name).read_bytes()).hexdigest(),h)
 def test_elf_loader_geometry_and_hook_targets(self):
  from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
  e=ELFFile(io.BytesIO(self.binary));segs=list(e.iter_segments());loads=[s for s in segs if s['p_type']=='PT_LOAD'];self.assertEqual(e.num_segments(),9)
  self.assertEqual(loads[-1]['p_flags'],5);self.assertEqual(loads[1]['p_flags'],6)
  self.assertLessEqual(loads[1]['p_vaddr']+loads[1]['p_memsz'],loads[-1]['p_vaddr'])
  self.assertEqual(segs[0]['p_vaddr'],loads[-1]['p_vaddr']);self.assertEqual(segs[0]['p_filesz'],9*32)
  cs=Cs(CS_ARCH_ARM,CS_MODE_ARM)
  for p in self.spec['patches']:
   if p['label'].startswith('e3_'):
    ins=next(cs.disasm(bytes.fromhex(p['replacement']),p['offset']));self.assertEqual(int(ins.op_str.lstrip('#'),16),self.spec['symbols'][p['label']])
  # Every stub's explicit resume is an absolute linker symbol, never IAS relative-immediate syntax.
  app=bytes.fromhex(self.spec['append']['hex']);start=self.spec['elf']['code_rva'];code=app[start-self.spec['elf']['segment_rva']+(self.spec['elf']['segment_offset']-self.spec['original_size']):]
  targets={int(i.op_str[1:],16) for i in cs.disasm(code[:324],start) if i.mnemonic=='b' and i.op_str.startswith('#')}
  self.assertTrue({0x95e31c,0xd18590,0xd187b4,0xa49358,0x4fa220}.issubset(targets))
 def test_hook_abi_at_two_load_addresses(self):
  cases=[('e3_mode_pre_entry',0x95e31c,24),('e3_start_entry',0xd18590,0),('e3_frame_entry',0xa49358,16),('e3_hud_entry',0x4fa220,32),('e3_intercept_entry',0xd187b4,24),('e3_pick_entry',0x11ff000,0),('e3_mode_post_entry',0x11ff000,-24)]
  for base in (0,0x40000000):
   for name,resume,stack_delta in cases:
    with self.subTest(base=base,name=name):
     e=self.engine(base);u=e.u
     for i in range(13):u.reg_write(getattr(ar,'UC_ARM_REG_R'+str(i)),0x11110000+i)
     arg=e.mode if 'mode' in name else (e.td if 'hud' in name else (e.field(0x48) if 'frame' in name else e.bot))
     u.reg_write(ar.UC_ARM_REG_R0,arg);u.reg_write(ar.UC_ARM_REG_R4,arg);u.reg_write(ar.UC_ARM_REG_R11,0x300801c)
     u.reg_write(ar.UC_ARM_REG_SP,0x3008000);u.reg_write(ar.UC_ARM_REG_LR,base+0x11ff000)
     if 'pick' in name:
      u.reg_write(ar.UC_ARM_REG_R0,0);u.reg_write(ar.UC_ARM_REG_R1,10);u.reg_write(ar.UC_ARM_REG_R2,0)
     regs=[getattr(ar,'UC_ARM_REG_R'+str(i)) for i in range(13)]+[ar.UC_ARM_REG_LR];before={r:u.reg_read(r) for r in regs}
     if 'mode_post' in name:
      u.mem_write(0x3008000,b''.join(W(before[r]) for r in [ar.UC_ARM_REG_R4,ar.UC_ARM_REG_R5,ar.UC_ARM_REG_R6,ar.UC_ARM_REG_R10,ar.UC_ARM_REG_R11,ar.UC_ARM_REG_LR]))
     for i in range(16):u.reg_write(getattr(ar,'UC_ARM_REG_D'+str(i)),0x3ff0000000000000+i)
     ds={getattr(ar,'UC_ARM_REG_D'+str(i)):u.reg_read(getattr(ar,'UC_ARM_REG_D'+str(i))) for i in range(16)}
     stop=base+resume
     def halt(uu,address,size,unused):
      if address==stop:uu.emu_stop()
     u.hook_add(UC_HOOK_CODE,halt)
     u.emu_start(base+self.spec['symbols'][name],stop+4,count=500000)
     self.assertEqual(u.reg_read(ar.UC_ARM_REG_PC),stop)
     self.assertEqual(u.reg_read(ar.UC_ARM_REG_SP),0x3008000-stack_delta)
     for r,v in before.items():
      if name=='e3_pick_entry' and r==ar.UC_ARM_REG_R0:v=4
      self.assertEqual(u.reg_read(r),v)
     for r,v in ds.items():self.assertEqual(u.reg_read(r),v)
 def test_equipped_intercept_hook_skips_original(self):
  e=self.engine(0x40000000);e.start();u=e.u;u.reg_write(ar.UC_ARM_REG_R0,e.bot);u.reg_write(ar.UC_ARM_REG_SP,0x3008000);u.reg_write(ar.UC_ARM_REG_LR,e.base+0x11ff000)
  u.emu_start(e.base+self.spec['symbols']['e3_intercept_entry'],e.base+0x11ff000,count=500000)
  self.assertEqual(u.reg_read(ar.UC_ARM_REG_SP),0x3008000);self.assertEqual(u.reg_read(ar.UC_ARM_REG_PC),e.base+0x11ff000)
 def test_source_reproduction(self):
  zig=os.environ.get('CF_E3_ZIG')
  if not zig:self.skipTest('Set CF_E3_ZIG to Zig 0.13.0')
  from build_team_melee_e3_spec import build
  with tempfile.TemporaryDirectory() as t:self.assertEqual(build(Path(zig),Path(os.environ['CF_ORIGINAL_NATIVE']),Path(t)/'spec.json'),self.spec)
if __name__=='__main__':unittest.main()
