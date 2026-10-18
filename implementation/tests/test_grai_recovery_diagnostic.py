"""E1D ARM-byte/HUD-call tests. Unity calls are mocked, not Android validation."""
import hashlib,json,os,struct,sys,unittest
from pathlib import Path
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_HOOK_CODE
import unicorn.arm_const as ar
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'implementation/native'))
from patch_grai_recovery import transform
from test_grai_recovery import gate

class E1DTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  path=os.environ.get('CF_ORIGINAL_NATIVE')
  if not path:raise unittest.SkipTest('Set CF_ORIGINAL_NATIVE')
  cls.original=Path(path).read_bytes()
  cls.spec=json.loads((ROOT/'implementation/native/grai_recovery_e1d.json').read_text())
  cls.binary=transform(cls.original,cls.spec)

 def fixture(self,base=0):
  u=Uc(UC_ARCH_ARM,UC_MODE_ARM);u.mem_map(base,0x1100000);u.mem_write(base,self.binary)
  u.mem_map(0x2000000,0x10000);u.mem_map(0x3000000,0x10000)
  u.reg_write(ar.UC_ARM_REG_C1_C0_2,0xf<<20);u.reg_write(ar.UC_ARM_REG_FPEXC,1<<30)
  u.reg_write(ar.UC_ARM_REG_SP,gate.STACK)
  regs=[getattr(ar,'UC_ARM_REG_R'+str(i)) for i in range(13)]+[ar.UC_ARM_REG_LR]
  for i,r in enumerate(regs):u.reg_write(r,0x12340000+i)
  for i in range(16):u.reg_write(getattr(ar,'UC_ARM_REG_D'+str(i)),0x3ff0000000000000+i)
  u.mem_write(base+0xffb104,gate.u32(0x2007000))
  u.mem_write(0x2007000,gate.u32(0x2005000));u.mem_write(0x200505c,gate.u32(0x2006000))
  u.mem_write(0x2006000,gate.u32(0x2003000));u.mem_write(0x2003020,gate.u32(0x2004000))
  u.mem_write(0x2003024,gate.u32(7))
  return u,regs

 def test_exact_rollback_and_five_ranges(self):
  self.assertEqual(transform(self.binary,self.spec,True),self.original)
  patches=[self.spec[k] for k in ('hook','payload','rx_sizes')]+self.spec['extra_patches']
  spans=[(p['offset'],p['offset']+len(bytes.fromhex(p['expected']))) for p in patches]
  for i,(a,b) in enumerate(zip(self.original,self.binary)):
   if a!=b:self.assertTrue(any(lo<=i<hi for lo,hi in spans))
  bad=bytearray(self.original);bad[0x88]^=1
  with self.assertRaises(ValueError):transform(bad,self.spec)
  with self.assertRaises(ValueError):transform(self.binary,self.spec)

 def test_combined_source_and_load_ranges(self):
  def asm(name,addr):
   src=(ROOT/'implementation/native'/name).read_bytes()
   code=bytes(Ks(KS_ARCH_ARM,KS_MODE_ARM).asm('\n'.join(l.split('@')[0] for l in src.decode().splitlines()),addr=addr)[0])
   return src,code
  s,a=asm('grai_recovery_e1d.s',0xf60040);h,b=asm('grai_recovery_e1d_hud.s',0xf60400)
  self.assertEqual(hashlib.sha256(s).hexdigest(),self.spec['assembly_sha256'])
  self.assertEqual(hashlib.sha256(h).hexdigest(),self.spec['hud_assembly_sha256'])
  self.assertEqual((a+bytes(0x3c0-len(a))+b).hex(),self.spec['payload']['replacement'])
  self.assertEqual(struct.unpack_from('<I',self.binary,0x88)[0],1169968+16)
  self.assertLess(0xf60040+len(bytes.fromhex(self.spec['payload']['replacement'])),0xf60ed0)

 def test_movement_control_flow_matches_plain_e1(self):
  e1=transform(self.original,json.loads((ROOT/'implementation/native/grai_recovery_e1.json').read_text()))
  for opts in ({},{'velocity':1.},{'act':True},{'se':True},{'ammee':False},{'off_link':True},{'pending':True},{'remaining':0.}):
   with self.subTest(opts=opts):self.assertEqual(gate.replay(e1,frames=360,**opts),gate.replay(self.binary,frames=360,**opts))

 def test_counter_changes_only_on_retry_and_saturates_under_aslr(self):
  for base in (0,0x10000000):
   for expired,initial in ((False,0),(True,0),(True,999999)):
    with self.subTest(base=base,expired=expired,initial=initial):
     u,regs=self.fixture(base);u.reg_write(ar.UC_ARM_REG_R10,gate.BOT)
     u.mem_write(gate.BOT+0xc,gate.u32(gate.AGENT));u.mem_write(gate.BOT+0x3c,b'\1')
     u.mem_write(gate.BOT+0x15,bytes([int(expired)]));u.mem_write(base+0x107f900,gate.u32(initial));calls=[]
     def hook(uc,address,size,data):
      a=address-base
      if a==0xcc952c:uc.emu_stop();return
      if a not in (0xcc5804,0xcc56dc,0x431430,0xcc9cec):return
      if a==0xcc56dc:uc.mem_write(uc.reg_read(ar.UC_ARM_REG_R0),bytes(12))
      uc.reg_write(ar.UC_ARM_REG_R0,gate.fbits(10.) if a==0x431430 else 0)
      if a==0xcc9cec:calls.append(a)
      uc.reg_write(ar.UC_ARM_REG_PC,uc.reg_read(ar.UC_ARM_REG_LR))
     before={r:u.reg_read(r) for r in regs}
     u.hook_add(UC_HOOK_CODE,hook);u.emu_start(base+0xcc9528,base+0xcc952c+4,count=1500)
     for r,v in before.items():self.assertEqual(u.reg_read(r),gate.AGENT if r==ar.UC_ARM_REG_R5 else v)
     self.assertEqual(u.reg_read(ar.UC_ARM_REG_SP),gate.STACK)
     count=struct.unpack('<I',u.mem_read(base+0x107f900,4))[0]
     self.assertEqual(count,min(initial+int(expired),999999));self.assertEqual(len(calls),int(expired))

 def hud(self,*,base=0,count=42,score=7,missing=None,destroyed=False,times=(1.,1.1,1.6)):
  u,regs=self.fixture(base);u.mem_write(base+0x107f900,gate.u32(count));u.mem_write(0x2003024,struct.pack('<i',score))
  if missing is not None:
   addr={'got':base+0xffb104,'type':0x2007000,'encoded_type':0x2007000,'statics':0x200505c,'manager':0x2006000,'label':0x2003020}[missing]
   u.mem_write(addr,gate.u32(0x12345 if missing=='encoded_type' else 0))
  created=[];shown=[];flags=[];now=0.;strings={}
  def clobber(uc):
   for r in (ar.UC_ARM_REG_R1,ar.UC_ARM_REG_R2,ar.UC_ARM_REG_R3,ar.UC_ARM_REG_R12):uc.reg_write(r,0xdeadbeef)
   for i in range(8):uc.reg_write(getattr(ar,'UC_ARM_REG_D'+str(i)),0x4000000000000000)
  def hook(uc,address,size,data):
   a=address-base
   if a==0xcc984c:uc.emu_stop();return
   if a not in (0x431430,0x579c60,0xb5e0cc,0xb5e4c0,0xb5e550,0x65e66c,0x1dad84,0x9a8360,0xb5dfd4):return
   r0=uc.reg_read(ar.UC_ARM_REG_R0);r1=uc.reg_read(ar.UC_ARM_REG_R1);result=0
   if a==0x431430:result=gate.fbits(now)
   elif a==0x579c60:result=int(not (destroyed is True or (destroyed=='label' and r0==0x2004000)))
   elif a in (0xb5e0cc,0xb5e4c0,0xb5e550):flags.append((a,r0,r1))
   elif a==0x65e66c:result=0x2008000;strings[result]=str(struct.unpack('<i',uc.mem_read(r0,4))[0])
   elif a==0x1dad84:
    value=bytes(uc.mem_read(r0,100)).split(b'\0')[0].decode();created.append(value);result=0x2008100;strings[result]=value
   elif a==0x9a8360:result=0x2008200;strings[result]=strings[r0]+strings[r1]
   elif a==0xb5dfd4:self.assertEqual(r0,0x2004000);shown.append(strings[r1])
   clobber(uc);uc.reg_write(ar.UC_ARM_REG_R0,result);uc.reg_write(ar.UC_ARM_REG_PC,uc.reg_read(ar.UC_ARM_REG_LR))
  u.hook_add(UC_HOOK_CODE,hook)
  for now in times:
   u.reg_write(ar.UC_ARM_REG_SP,gate.STACK)
   before={r:u.reg_read(r) for r in regs};ds={getattr(ar,'UC_ARM_REG_D'+str(i)):u.reg_read(getattr(ar,'UC_ARM_REG_D'+str(i))) for i in range(16)}
   u.emu_start(base+0xcc9848,base+0xcc984c+4,count=5000)
   self.assertEqual(u.reg_read(ar.UC_ARM_REG_PC),base+0xcc984c)
   for r,v in before.items():self.assertEqual(u.reg_read(r),v)
   for r,v in ds.items():self.assertEqual(u.reg_read(r),v)
   self.assertEqual(u.reg_read(ar.UC_ARM_REG_SP),gate.STACK-36)
   self.assertEqual(struct.unpack('<i',u.mem_read(0x2003024,4))[0],score)
  return shown,flags

 def test_hud_text_refresh_score_and_abi_with_aslr(self):
  for base in (0,0x10000000):
   shown,flags=self.hud(base=base)
   self.assertEqual(len(shown),2)
   self.assertEqual(shown[0],'7\n<size=22><color=#00ff00>E1 ON\nRETRY 000042</color></size>')
   self.assertEqual(len(flags),6)
  for count in (0,1,999999):
   shown,_=self.hud(count=count,score=-2,times=(1.,))
   self.assertTrue(shown[0].startswith('-2\n'));self.assertIn(f'RETRY {count:06d}',shown[0])

 def test_no_ui_call_when_unavailable_or_destroyed(self):
  for missing in ('got','type','encoded_type','statics','manager','label'):
   with self.subTest(missing=missing):self.assertEqual(self.hud(missing=missing)[0],[])
  self.assertEqual(self.hud(destroyed=True)[0],[])
  self.assertEqual(self.hud(destroyed='label')[0],[])

if __name__=='__main__':unittest.main()
