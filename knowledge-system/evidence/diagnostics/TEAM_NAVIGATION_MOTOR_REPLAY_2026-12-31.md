# Read-only original team navigation motor replay

See [analysis](../../vault/TEAM_NAVIGATION_MOTOR_ORDER_2026-12-31.md). Use a preinstalled Python 3 + Unicorn 2.1.4 environment and an already-authorized **original** native file. This project-authored code runs bounded original ARM32 bytes only in host process memory; no vendor payload included. The actual analysis used only the exact pinned archive range, with Git blob and span SHA match. This local reproduction additionally verifies full size/hash. No APK/game launch, device writes, installation or raw asset export. Assertions must remain enabled. The two artificial load biases do not imply Android relocation/linker testing. Mock fields explicitly label path_state substitutions not read by the executed code.

```python
import struct, math, hashlib, json, collections, sys
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_HOOK_CODE,UC_HOOK_MEM_INVALID
from unicorn.arm_const import *
G=[UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_R4,UC_ARM_REG_R5,UC_ARM_REG_R6,UC_ARM_REG_R7,UC_ARM_REG_R8,UC_ARM_REG_R9,UC_ARM_REG_R10,UC_ARM_REG_R11,UC_ARM_REG_R12]
BASE=0xd185fc
W=lambda n:struct.pack('<I',n&0xffffffff)
F=lambda n:struct.pack('<f',n)
B=lambda n:struct.pack('<B',n)
bits=lambda n:struct.unpack('<I',F(n))[0]
flt=lambda n:struct.unpack('<f',W(n))[0]
class Fixture:
 def __init__(self,code,bias):
  self.u=u=Uc(UC_ARCH_ARM,UC_MODE_ARM)
  self.bias=bias;self.pages=set();self.obj=0x34000000;self.nav=self.obj+0x100;self.anim=self.obj+0x200;self.hp=self.obj+0x300;self.sensor=self.obj+0x400;self.td=self.obj+0x500;self.classptr=self.obj+0x800;self.statics=self.obj+0x900;self.arr=self.obj+0x1100;self.marks=[self.obj+0x1200+i*0x100 for i in range(3)];self.tf=self.obj+0x1800;self.meta=self.obj+0x2000;self.stack=0x36001000;self.quit=0x37000000
  for p in range(BASE&~4095,(BASE+len(code)+4095)&~4095,4096):self.map(p+bias)
  u.mem_write(BASE+bias,code)
  for p in [self.obj,self.obj+0x1000,self.obj+0x2000,self.stack-0x1000,self.stack,self.quit]:self.map(p)
  for a in [0x10068d3,0x10068d4,0x10068da]:
   self.map(a+bias);u.mem_write(a+bias,B(1))
  self.gslot(0xff09fc,self.classptr)
  # TD jump/Updates both resolve current static TD through shared class field.
  self.write(self.classptr,0x5c,self.statics)
  self.write(self.statics,0,self.td)
  for adr,sym in [(0xff9bf0,11),(0xff09e8,12),(0xffee84,13),(0xff2048,14),(0xfefba8,self.classptr+0x200)]:self.gslot(adr,sym)
  self.write(self.classptr+0x200,0, self.classptr+0x300)
  self.write(self.obj,0xc,self.nav);self.write(self.obj,0x18,self.anim);self.write(self.obj,0x1c,self.arr);self.write(self.obj,0x3c,self.marks[1]);self.write(self.obj,0x4c,self.sensor);self.write(self.obj,0x50,self.hp);self.write(self.hp,0xc,100)
  self.write(self.arr,0xc,3)
  for i,v in enumerate(self.marks):self.write(self.arr,0x10+4*i,v)
  self.ww(self.obj,0x30,B(1));self.ww(self.obj,0x34,F(6));self.ww(self.obj,0x40,B(0));self.ww(self.obj,0x41,B(0));self.ww(self.obj,0x78,B(1))
  self.ww(self.td,0xba,B(1));self.ww(self.td,0xbb,B(0))
  self.trace=[];self.poses={self.tf:(0.,0.,0.),self.marks[0]:(10.,0.,0.),self.marks[1]:(2.,0.,0.),self.marks[2]:(20.,0.,0.)};self.frame=5;self.link=False;self.enabled=True;self.accept=True;self.booleans={11:False,12:False};self.speed=None;self.pending=False;self.path_status='unknown';self.haspath=False
  self.api={0x56a670:'enabled',0xcc5804:'link',0xcae6c0:'anim',0x431678:'frame',0x56a6c0:'enable',0xcc5a74:'speed',0x570184:'tf',0x5748c0:'marktf',0x432328:'pos',0x438854:'dist',0x583ea0:'coroutine',0xcc55d4:'dest',0x41f964:'randint',0x41f90c:'randfloat',0x569fd0:'different',0xd19668:'look',0x25da5c:'badnull',0x25da80:'badarray',0x25da30:'badthrow',0x25da38:'badtype',0x25d980:'badinit',0xd18f94:'unexpectedqin',0xd18f38:'unexpectedfds',0x5701d4:'unexpectedGO',0x585468:'unexpecteddestroy'}
  for addr in self.api:self.map(addr+bias)
  u.reg_write(UC_ARM_REG_FPEXC,1<<30);u.hook_add(UC_HOOK_CODE,self.hook);u.hook_add(UC_HOOK_MEM_INVALID,lambda u,access,addr,size,val,_: print('FAULT',hex(u.reg_read(UC_ARM_REG_PC)),hex(addr)) or False)
 def map(self,p):
  p&=~4095
  if p not in self.pages:self.u.mem_map(p,4096);self.pages.add(p)
 def ww(self,o,x,v):self.u.mem_write(o+x,v)
 def write(self,o,x,n):self.ww(o,x,W(n))
 def gslot(self,addr,value):
  self.map(addr+self.bias) # synthetic global-slot address derived from native address
  dst=self.meta+((addr&0xfff)//4)*4
  # distinct metadata slot per native GOT offset modulo page; assert all selected addresses differ on that projection
  self.map(dst);self.write(addr+self.bias,0,dst);self.write(dst,0,value)
 def rg(self,i):return self.u.reg_read(G[i])
 def rr(self,a):return struct.unpack('<I',self.u.mem_read(a,4))[0]
 def readb(self,o,x):return self.u.mem_read(o+x,1)[0]
 def readf(self,o,x):return flt(self.rr(o+x))
 def ret(self,val=0):
  self.u.reg_write(UC_ARM_REG_R0,val&0xffffffff);self.u.reg_write(UC_ARM_REG_PC,self.u.reg_read(UC_ARM_REG_LR))
 def hook(self,u,addr,size,_):
  if addr==self.quit:u.emu_stop();return
  n=self.api.get(addr-self.bias)
  if not n:return
  a,b,c,d=[self.rg(i) for i in range(4)]
  if n=='enabled':self.ret(int(self.enabled))
  elif n=='link':self.ret(int(self.link))
  elif n=='enable':assert a==self.nav;self.enabled=bool(b);self.trace.append(('enabled',bool(b)));self.ret()
  elif n=='frame':self.ret(self.frame)
  elif n=='anim':
   assert a==self.anim and b in (11,12),(hex(addr),hex(a),hex(b),c)
   self.booleans[b]=bool(c);self.trace.append(('jump' if b==11 else 'run',bool(c)));self.ret()
  elif n=='speed':
   assert a==self.nav
   self.speed=flt(b);self.trace.append(('speed',self.speed));self.ret()
  elif n=='tf':assert a==self.obj;self.ret(self.tf)
  elif n=='marktf':assert a in self.marks;self.ret(a)
  elif n=='pos':
   assert b in self.poses;self.u.mem_write(a,struct.pack('<fff',*self.poses[b]));self.ret(a)
  elif n=='dist':
   sp=self.u.reg_read(UC_ARM_REG_SP);x=(flt(a),flt(b),flt(c));y=(flt(d),flt(self.rr(sp)),flt(self.rr(sp+4)));self.ret(bits(math.dist(x,y)))
  elif n=='coroutine':self.trace.append(('coroutine','jus' if b==13 else 's1' if b==14 else 'unknown'));assert b in (13,14);self.ret(self.obj+0x50)
  elif n=='dest':
   assert a==self.nav;self.trace.append(('destination',(flt(b),flt(c),flt(d)),self.accept));self.ret(int(self.accept))
  elif n=='randint':assert a==0 and b==3;self.ret(2)
  elif n=='randfloat':self.ret(bits(1.25))
  elif n=='different':self.ret(int(a!=b))
  elif n=='look':assert a==self.obj and b in self.marks;self.trace.append(('look',self.marks.index(b)));self.ret()
  else:raise RuntimeError('unexpected '+str((n,hex(addr),self.trace)))
 def tick(self,frame=None,pos=None,air=None,link=None,accept=None,pending=None,haspath=None,status=None):
  if frame is not None:self.frame=frame
  if pos is not None:self.poses[self.tf]=pos
  if air is not None:self.ww(self.td,0xba,B(air))
  if link is not None:self.link=link
  if accept is not None:self.accept=accept
  if pending is not None:self.pending=pending
  if haspath is not None:self.haspath=haspath
  if status is not None:self.path_status=status
  self.trace=[]
  u=self.u;u.reg_write(UC_ARM_REG_SP,self.stack);u.reg_write(UC_ARM_REG_LR,self.quit);u.reg_write(UC_ARM_REG_R0,self.obj)
  for i in range(4,12):u.reg_write(G[i],0x11220000+i)
  u.emu_start(0xd187b0+self.bias,self.quit,count=2000)
  assert u.reg_read(UC_ARM_REG_PC)==self.quit
  assert u.reg_read(UC_ARM_REG_SP)==self.stack
  assert all(self.rg(i)==0x11220000+i for i in range(4,12))
  return {'frame':self.frame,'trace':self.trace.copy(),'agentRequest':self.speed,'stored':self.readf(self.obj,0x34),'jump':self.booleans[11],'run':self.booleans[12],'waiting':self.readb(self.obj,0x40),'turn':self.readb(self.obj,0x41),'goal':self.marks.index(self.rr(self.obj+0x3c))}
def driver(code):
 out={};c=collections.Counter()
 for bias in [0,0x2000000]:
  # Simulated match-start hold while standing far from a destination. No pathfinding or animation advancement.
  f=Fixture(code,bias);hist=[f.tick(frame=i*5,air=False,pos=(0,0,0)) for i in range(1,5)]
  assert all(t['agentRequest']==0 and t['stored']==6 and t['run'] and not t['jump'] for t in hist);assert all(('run',False) in t['trace'] and ('run',True) in t['trace'] for t in hist)
  c['hold_far_contradiction']+=len(hist)
  f=Fixture(code,bias);f.tick(frame=5,air=True,link=False,pos=(0,0,0));hist2=[f.tick(frame=i*5,link=True,air=a,pos=(0,0,0)) for i,a in [(2,True),(3,False),(4,False)]]
  assert all(t['agentRequest']==4 and t['jump'] and t['run'] for t in hist2);assert all(not any(x[0]=='run' for x in t['trace']) for t in hist2)
  c['offmesh_retains_run']+=len(hist2)
  f=Fixture(code,bias);f.tick(frame=5,air=True,link=False,pos=(0,0,0));hist3=[f.tick(frame=i*5,air=True,link=False,pos=(0.5,0,0),haspath=True,pending=False,status='partial') for i in range(2,7)]
  assert all(t['agentRequest']==6 and t['stored']==0 and not t['run'] and t['waiting']==1 and all(x[0]!='destination' for x in t['trace']) for t in hist3)
  assert [('look',2),('look',0),('look',0),('look',0),('look',0)]==[next(x for x in t['trace'] if x[0]=='look') for t in hist3]
  assert sum(x==('coroutine','s1') for t in hist3 for x in t['trace'])==1
  c['near_wait_nonzero_request']+=len(hist3)
  # Same tag/positions, different unknown path outcome; test distinct paths and no path-reading callback.
  for near in [False,True]:
   reference=None
   for haspath in [False,True]:
    for pending in [False,True]:
     for status in ['complete','partial','invalid']:
      f=Fixture(code,bias);f.tick(frame=5,air=True,pos=(0,0,0))
      t=f.tick(frame=10,air=True,pos=((.5 if near else 0),0,0),haspath=haspath,pending=pending,status=status)
      if reference is None:reference=t
      else:assert reference==t
      assert not any(x[0] in ('path','pending','status') for x in t['trace']);c['path_state_orthogonality']+=1
  # Confirm first disabled-agent link iteration skips jump query and may apply stale speed; next callback corrects.
  f=Fixture(code,bias);f.tick(frame=5,air=True,pos=(0,0,0));f.enabled=False
  h4=[f.tick(frame=10,air=False,link=True,pos=(0,0,0)),f.tick(frame=15,air=False,link=True,pos=(0,0,0))]
  assert h4[0]['agentRequest']==6 and not h4[0]['jump'] and h4[1]['agentRequest']==4 and h4[1]['jump']
  c['disabled_reenable_transition']+=len(h4)
  # A skipped frame does not update side effects, then returns to the currently admitted state.
  f=Fixture(code,bias);a=f.tick(frame=5,air=True,pos=(0,0,0));b=f.tick(frame=6,link=True,air=False);d=f.tick(frame=10,link=True,air=False)
  assert b['trace']==[] and b['agentRequest']==a['agentRequest'] and d['agentRequest']==4
  c['skip_and_admit_order']+=3
  # A movement request can reappear even though the original single wait has not resumed, and the
  # wait marker remains set through leaving and then re-entering geometric arrival.
  f=Fixture(code,bias);f.tick(frame=5,air=True,pos=(0,0,0))
  h5=[f.tick(frame=i*5,air=True,pos=(x,0,0),haspath=True) for i,x in [(2,.5),(3,0.),(4,.5),(5,0.),(6,.5)]]
  assert all(t['waiting']==1 and t['goal']==1 and t['agentRequest']==6 for t in h5)
  assert [t['run'] for t in h5]==[False,True,False,True,False]
  assert [any(x[0]=='destination' for x in t['trace']) for t in h5]==[False,True,False,True,False]
  assert sum(x==('coroutine','s1') for t in h5 for x in t['trace'])==1
  c['leave_near_while_waiting']+=len(h5)
  family={'hold':hist,'link':hist2,'near':hist3,'reenable':h4,'skip':[a,b,d],'leave_near':h5}
  if not out:out=family
  else:assert out==family
 print(json.dumps({'counts':dict(c),'total':sum(c.values()),'ordered':out},separators=(',',':')))

if __name__=='__main__':
 with open(sys.argv[1],'rb') as f: native=f.read()
 assert len(native)==16776768
 assert hashlib.sha256(native).hexdigest()=='ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e'
 code=native[0xd185fc:0xd18f38]
 assert len(code)==2364 and hashlib.sha256(code).hexdigest()=='d189cdfa041762ed1c517ea8131b12d6adc15e3980c5e963516e1fbdbd47f4c8'
 driver(code)
```

Expected exact evaluated counts: {"hold_far_contradiction":8,"offmesh_retains_run":6,"near_wait_nonzero_request":10,"path_state_orthogonality":48,"disabled_reenable_transition":4,"skip_and_admit_order":6,"leave_near_while_waiting":10}; total 92. Fixture priming callbacks are not counted. Runtime behavior not proven.
