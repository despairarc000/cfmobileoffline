# Read-only original player avatar ARM replay
Research receipt, not a gameplay implementation. The actual run used scoped original bytes from authenticated evidence native blob 2401fc1c29241fdfddc91938141e3197adf004a2 and verified the exact 16,092-byte span. Equivalent owner-local reproducer below adds full native hash/size check, then the same scoped bytes. Copy the Python block into a temporary script with Python 3 and Unicorn 2.1.x; supply the authorized local original native library as its sole argument. No vendor bytes are included. It only runs host-emulated memory, not an installer, phone or actual app.

Expected counters from the actual run:
```json
{"canControl_false_nonzero_motion":56,"crouch_getter_pairs":8,"fixed_full_body":120,"hc_fps_tier_native_cases":24,"injected_jump_request":8,"input_disable_state_cases":8,"mobile_forward_over_unity":8,"mobile_original_sampling":128,"original_trigger_tail":16}
```

The nonzero-motion and forward-over-unity counters are subsets. Two image biases. CanStand mocked boolean, Move returns supplied Below and captures delta, digital/mobile values fixture; actor/transform/metadata mocked. Input, trigger, getter and tier slices stop at declared original exits/continuations. No Unity scheduler, collision solver, animation, phone or actual controller ownership proof. The original native input path in the reproduction block verifies the full SHA; the actual audit only retrieved the bounded source span, not the whole APK.

```python
import struct,collections,itertools,math,json,hashlib,sys
from unicorn import *
from unicorn import arm_const as A
from unicorn import arm_const as arm
G=[getattr(A,'UC_ARM_REG_R'+str(i)) for i in range(13)];SP,LR,PC=A.UC_ARM_REG_SP,A.UC_ARM_REG_LR,A.UC_ARM_REG_PC
w=lambda n:struct.pack('<I',n); f=lambda v:struct.pack('<f',v); bits=lambda v:struct.unpack('<I',f(v))[0]
flt=lambda n:struct.unpack('<f',w(n))[0]
B=lambda v:bytes([v]);BASE=0xd0da24
with open(sys.argv[1],'rb') as source: native=source.read()
if len(native)!=16776768 or hashlib.sha256(native).hexdigest()!='ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e':
 raise SystemExit("Refuse: incompatible native source")
D=native[BASE:0xd11900]
assert hashlib.sha256(D).hexdigest()=='e1a09856827fabc82c860cd222b581fb8b2ef93533be7340a2f7361c789f9c67'
del native
def same(x,y):return abs(x-y)<1e-6
class Fixture:
 def __init__(self,bias):
  self.u=u=Uc(UC_ARCH_ARM,UC_MODE_ARM);self.bias=bias;self.pages=set();self.H=0x30000000;self.STACK=0x50000000;self.done=0x51000000
  self.HP=self.H+0x100;self.act=self.H+0x300;self.controller=self.H+0x600;self.tf=self.H+0x800;self.inp=self.H+0x900;self.tmp=self.H+0xa00
  for p in range(BASE&~4095,(BASE+len(D)+4095)&~4095,4096):u.mem_map(p+bias,4096);self.pages.add(p+bias)
  u.mem_write(BASE+bias,D)
  for x in (self.H,self.STACK,self.done):self.pg(x)
  self.addr=self.act
  for x,v in ((0x3c,self.controller),(0x6c,self.tf),(0x70,self.inp),(0xA8,1),(0xAC,1)):self.write(x,w(v))
  for x,v in ((0x10,20.),(0x14,6.),(0x18,11.),(0x1c,8.),(0x20,2.),(0xbc,.75),(0xE0,1.2),(0xE4,46.),(0xE8,6.)):self.write(x,f(v))
  self.u.mem_write(self.inp+0xC,B(1))
  for x in (0x34,0x35,0x36,0x37,0xA0):self.write(x,B(1))
  self.moves=[];self.inputs=[(0.,0.)]*3;self.sidx=0;self.ground=True;self.canstand=True;self.runbtn=1;self.jumpbtn=0;self.crouchbtn=0;self.tag=False;self.dt=.02;self.stop=None
  self.mock={0xcbde60:'keyDown',0x433680:'transformDirection',0x4314c0:'deltaTime',0xcb3a54:'move',0x432328:'getPos',0x41edd0:'up',0xcb4b54:'raycast',0xcb70e4:'normal',0x4386c0:'angle',0xd0fc7c:'canStand',0xd10a9c:'run',0xd10b68:'movement',0xd10bd0:'crouch',0xd10c9c:'jump',0x5701d4:'getGO',0x574b50:'compareTag',0x25da5c:'throw',0x25d980:'unexpected-init'}
  for x in self.mock:self.pg(x+bias)
  self.u.reg_write(A.UC_ARM_REG_FPEXC,1<<30)
  u.hook_add(UC_HOOK_CODE,self.hook)
 def pg(self,a):
  a&=~4095
  if a not in self.pages:self.u.mem_map(a,4096);self.pages.add(a)
 def write(self,x,v):self.u.mem_write(self.addr+x,v)
 def readf(self,x):return struct.unpack('<f',self.u.mem_read(self.addr+x,4))[0]
 def readb(self,x):return self.u.mem_read(self.addr+x,1)[0]
 def reg(self,i):return self.u.reg_read(G[i])
 def out(self,r,v):self.u.reg_write(G[r],v)
 def start(self,a,stop=None,setup=None):
  u=self.u;self.stop=(stop+self.bias if stop else self.done)
  for i,v in enumerate([self.act]+[0]*12):self.out(i,v)
  u.reg_write(SP,self.STACK+0xE70);u.reg_write(LR,self.done)
  for k,v in (setup or {}).items():self.out(k,v)
  try:u.emu_start(a+self.bias,0,count=1600)
  except Exception as e:raise AssertionError((hex(u.reg_read(PC)),self.moves,[hex(self.reg(i)) for i in range(13)],e))
  assert u.reg_read(PC)==self.stop or u.reg_read(PC)==self.done
 def hook(self,u,addr,size,user):
  if addr==self.stop or addr==self.done:u.emu_stop();return
  k=self.mock.get(addr-self.bias)
  if not k:return
  if k=='throw' or k=='unexpected-init':raise AssertionError(k)
  a,b,c,d=(self.reg(i) for i in range(4));sp=u.reg_read(SP)
  if k=='transformDirection':
   u.mem_write(a,w(c)+w(d)+u.mem_read(sp,4))
  elif k=='getPos':u.mem_write(a,f(0.)*3)
  elif k=='up' or k=='normal':u.mem_write(a,f(0)+f(1)+f(0))
  elif k=='angle':self.out(0,bits(0.0))
  elif k=='move':self.moves.append((flt(b),flt(c),flt(d)));self.out(0,4 if self.ground else 0)
  elif k=='movement':
   x,z=self.inputs[self.sidx%len(self.inputs)];self.sidx+=1;u.mem_write(a,f(x)+f(0)+f(z))
  else:self.out(0,{'keyDown':0,'deltaTime':bits(self.dt),'canStand':int(self.canstand),'raycast':1,'run':self.runbtn,'crouch':self.crouchbtn,'jump':self.jumpbtn,'getGO':self.tmp,'compareTag':int(self.tag)}[k])
  u.reg_write(PC,u.reg_read(LR))
def replay():
 C=collections.Counter()
 for bias in (0,0x40000000):
  for x,z,ground,allow in itertools.product((0.,.3,1.),(-1.,0.,.5,1.,2.),(False,True),(False,True)):
   a=Fixture(bias);a.write(0xD,B(allow));a.write(0xA2,B(ground));a.write(0xA6,B(1));a.write(0xCC,f(x));a.write(0xD0,f(z));a.start(0xd0f5a4)
   assert len(a.moves)==1
   scale=.7071 if x and z else 1.0; speed=11.0 if ground else 6.
   if not (same(a.moves[0][0],x*scale*speed*a.dt) and same(a.moves[0][2],z*scale*speed*a.dt)):
    raise AssertionError((bias,x,z,ground,allow,a.moves))
   C['fixed_full_body']+=1
   if not allow and (x or z):C['canControl_false_nonzero_motion']+=1
  # Original input sampling block. Stops at next stock branch to avoid unrelated posture updates.
  for x,z,run,crouching,canrun in itertools.product((0.,.3),(-1.,0.,.5,1.),(0,1),(0,1),(0,1)):
   a=Fixture(bias);a.runbtn=run;a.write(0xD,B(1));a.write(0xA1,B(crouching));a.write(0x37,B(canrun));a.inputs=[(x,z)]*3
   a.start(0xd10558,0xd10704,{4:a.act})
   fwd=z+(1 if run and not crouching and canrun else 0);assert same(a.readf(0xD0),fwd) and same(a.readf(0xD4),z) and same(a.readf(0xCC),x)
   C['mobile_original_sampling']+=1
   if fwd>1:C['mobile_forward_over_unity']+=1
  for held,cancontrol in itertools.product((0.,.8),(0,1)):
   a=Fixture(bias);a.write(0xd,B(cancontrol));a.write(0xCC,f(held));a.write(0xD0,f(held));a.inputs=[(0.,0.)]*3;a.runbtn=0
   # Stop at branch destination of disabled control or after true-path input.
   a.start(0xd10558,0xd10704 if cancontrol else 0xd10a2c,{4:a.act})
   assert same(a.readf(0xcc),0. if cancontrol else held)
   assert same(a.readf(0xd0),0. if cancontrol else held)
   C['input_disable_state_cases']+=1
  # Special airborne request is first consumed, then ordinary mobile sampling can overwrite it.
  for control,held in itertools.product((0,1),(0,1)):
   a=Fixture(bias);a.jumpbtn=held;a.runbtn=0;a.write(0xd,B(control));a.write(0xc,B(1))
   a.start(0xd10540,0xd10704 if control else 0xd10a2c,{4:a.act})
   assert a.readb(0xc)==0 and a.readb(0xa5)==(held if control else 1)
   C["injected_jump_request"]+=1
  # Original hc FPS tier selection. Prepare native singleton holder/class/fields.
  for n in (-1,0,35,36,37,65,66,67,100,101,102,144):
   a=Fixture(bias);h=a.H+0xb00;k=a.H+0xc00;fs=a.H+0xd00;c=a.H+0xe00
   a.u.mem_write(h,w(k));a.u.mem_write(k+92,w(fs));a.u.mem_write(fs,w(c));a.u.mem_write(c+0x30,w(n&0xffffffff));a.write(0xfc,f(50))
   a.start(0xd0fb44,0xd0fbc0,{4:a.act,5:h,6:c})
   out=struct.unpack("<I",a.u.mem_read(a.act+0x100,4))[0]
   assert out==(40 if n>=101 else 30 if n>=66 else 20 if n>=36 else 10)
   assert same(a.readf(0x104),2.5)
   C["hc_fps_tier_native_cases"]+=1
  for request,actual in itertools.product((0,1),(0,1)):
   a=Fixture(bias);a.write(0xa4,B(request));a.write(0xa1,B(actual));a.start(0xd10ee8)
   assert a.reg(0)==request;C['crouch_getter_pairs']+=1
  for was,got,entry in itertools.product((0,1),(0,1),('stay','exit')):
   a=Fixture(bias);a.tag=bool(got);a.write(0xa2,B(0));a.write(0xf0,B(was));a.u.mem_write(a.STACK+0xE70,w(0)*5+w(a.done))
   # Supply resolved literal/GOT cells for stock callback interior after method-init; stand-in tag matcher.
   p=(0xd0fe2c if entry=='stay' else 0xd0fecc)
   L=(0xd0fe58 if entry=='stay' else 0xd0fee8)
   value=struct.unpack('<I',D[L-BASE:L-BASE+4])[0];a.pg((p+8+value+bias)&0xffffffff)
   a.u.mem_write((p+8+value+bias)&0xffffffff,w(a.tmp));a.u.mem_write(a.tmp,w(a.HP))
   # Instead of executing prologue/metadata, start at original comparison/field-write tail with r0 as CompareTag result, r6=0; fake stack epilogue carries exact return.
   a.start(0xd0fe38 if entry=='stay' else 0xd0fed8,setup={0:got,4:a.act,6:0})
   assert a.readb(0xf0)==(got if entry=='stay' else 0 if got else was)
   assert a.readb(0xa2)==int(got and entry=='stay')
   C['original_trigger_tail']+=1
 return dict(C)
print(json.dumps(replay(),sort_keys=True))

```
