# Read-only reproduction: original multitouch widget histories

Analysis-only; requires an existing, authorized local ARM32 `libil2cpp.so` from the pinned archive and Unicorn 2 (tested 2.1.4). No network, APK, Android connection, binary change or vendor code redistribution. Save the Python block below as `player_multitouch_witness.py`; run `python3 player_multitouch_witness.py /path/to/libil2cpp.so`. The input hash is checked before use.

Ten original slices (start inclusive, end exclusive; identities in the [receipt](../manifests/ORIGINAL_PLAYER_MULTITOUCH_OWNERSHIP_2026-12-31.json)) execute in an ARM32 host. Callback slices start **after event delivery and type admission** and stop before optional delegates/engine presentation side effects. The actual look Update and getter run through return. The harness supplies a separate event per finger, an identity joystick coordinate conversion and fixed positive frame time (1/32 s). It does not run Unity OS ingestion, event-system dispatch, UI raycasting, drag threshold, camera/RectTransform updates, button-release coroutine, dispatcher order, player movement, APK or device. The press-camera/rectangle conversion and real Unity contact loop are separate **static** observations. Do not extrapolate the synthetic frequency or swipe magnitude to a player.

Expected identical outputs when rerun: 16 separate joystick/look + 16 button/look + 8 per same-widget kind (3 kinds) + 4 each of two release/sample orders = 64 distinct histories, not 128 independent cases.

```python
"""Replay admitted offline game UI widget slices on the original owner-pinned armv7 lib.
Usage: python3 player_multitouch_witness.py /path/to/libil2cpp.so (Unicorn 2).
Read-only local input; emits counters and conditional findings; never runs Android.
"""
import json, struct, hashlib, sys, itertools
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE, __version__ as unicorn_version
from unicorn.arm_const import (UC_ARM_REG_R0 as R0, UC_ARM_REG_R1 as R1, UC_ARM_REG_R2 as R2, UC_ARM_REG_R4 as R4, UC_ARM_REG_R5 as R5, UC_ARM_REG_R6 as R6, UC_ARM_REG_FPEXC as FPEXC, UC_ARM_REG_C1_C0_2 as CPACR, UC_ARM_REG_PC as PC, UC_ARM_REG_SP as SP, UC_ARM_REG_LR as LR)
from collections import Counter
SLICES=((0xd11d90,0xd11dc0),(0xd12038,0xd12060),(0xd12100,0xd1210c),
        (0xd12e10,0xd12e3c),(0xd12efc,0xd12f0c),(0xd12f48,0xd12f54),
        (0xd12d08,0xd12d64),(0xd11590,0xd115cc),
        (0xd0d860,0xd0d89c),(0xd0d9f0,0xd0d9fc))
U32=lambda n:struct.pack("<I",n)
def xy(x,y):return struct.pack("<ff",x,y)
class Widget:
 def __init__(self,bias,read):
  self.b=bias; self.u=u=Uc(UC_ARCH_ARM,UC_MODE_ARM); mapped=set()
  def mapping(a):
   page=a&~4095
   if page not in mapped:u.mem_map(page,4096);mapped.add(page)
  for a,z in SLICES:
   for i in range(a+bias,z+bias,4):mapping(i)
   u.mem_write(a+bias,read(a,z))
  self.j,self.l,self.btn,self.event,self.result=0x1001000,0x1002000,0x1003000,0x1004000,0x1005000
  self.stack,self.sentinel=0x1108000,0x1200000
  for a in (self.j,self.l,self.btn,self.event,self.result,self.stack-4096,self.stack,self.sentinel,0xd11e2c+bias,0x4314c0+bias):mapping(a)
  u.reg_write(CPACR,u.reg_read(CPACR)|0xf00000);u.reg_write(FPEXC,0x40000000)
  self.dt=1/32
  # Mock only GetJoystickOffset (identity canvas), Time.deltaTime.
  def hook(u,a,size,_):
   if a==0xd11e2c+bias:
    u.mem_write(u.reg_read(R0),bytes(u.mem_read(u.reg_read(R2)+0xb4,8)))
   elif a==0x4314c0+bias:
    u.reg_write(R0,struct.unpack("<I",struct.pack("<f",self.dt))[0])
   else:return
   u.reg_write(PC,u.reg_read(LR))
  for a in (0xd11e2c+bias,0x4314c0+bias):u.hook_add(UC_HOOK_CODE,hook,begin=a,end=a)
 def clear(self):
  for a in (self.j,self.l,self.btn,self.event,self.result):self.u.mem_write(a,b"\0"*256)
 def ec(self,index,end=None,regs=()):
  u=self.u;a,z=SLICES[index]
  for r,v in regs:u.reg_write(r,v)
  u.reg_write(SP,self.stack);u.reg_write(LR,self.sentinel)
  until=self.sentinel if end=="return" else z+self.b
  u.emu_start(a+self.b,until,count=70)
  assert u.reg_read(PC)==until
 def event_at(self,kind,finger,pos=(0,0)):
  u=self.u;e=self.event+256*finger  # one distinct, stable event object per finger
  u.mem_write(e+0xb0,U32(finger));u.mem_write(e+0xb4,xy(*pos))
  i,obj={"J+":(0,self.j),"J>":(1,self.j),"J-":(2,self.j),
         "L+":(3,self.l),"L>":(4,self.l),"L-":(5,self.l),
         "B+":(8,self.btn),"B-":(9,self.btn)}[kind]
  self.ec(i,regs=((R0,0),(R1,0),(R4,obj),(R5,e if kind in ("J+","J>") else 0),(R6,e)))
 def frame(self):
  self.ec(6,"return",((R0,self.l),))
  self.ec(7,"return",((R0,self.result),(R1,self.l)))
  return self.vec(self.result)
 def flags(self):
  return tuple(self.u.mem_read(obj+off,1)[0] for obj,off in ((self.j,0x29),(self.l,0x24),(self.btn,0x1a)))
 def vec(self,address):return struct.unpack("<ff",self.u.mem_read(address,8))
def run(read):
 c=Counter()
 for bias in (0x200000,0x500000):
  w=Widget(bias,read)
  for fi,fj in ((0,1),(9,2)):
   for jt in ("J","B"):
    for order,ends in itertools.product((0,1),repeat=2):
     w.clear();op=w.event_at
     events=[(jt+"+",fi,(24,12)),("L+",fj,(300,200))]
     for k,p,pt in events[::(-1 if order else 1)]:op(k,p,pt)
     x=(1 if jt=="J" else 0,1,1 if jt=="B" else 0)
     assert w.flags()==x
     op("L>",fj,(312,197))
     if jt=="J":
      op("J>",fi,(28,10));assert w.vec(w.j+0x3c)==(28,10)
     assert w.frame()==(12,-3)
     orderup=[(jt+"-",fi),("L-",fj)][::(-1 if ends else 1)]
     op(*orderup[0]);live=list(x);live[{"J":0,"L":1,"B":2}[orderup[0][0][0]]]=0
     assert w.flags()==tuple(live)
     if live[1]:op("L>",fj,(316,202));assert w.frame()==(4,5)
     elif live[0]:op("J>",fi,(17,16));assert w.vec(w.j+0x3c)==(17,16)
     op(*orderup[1]);assert w.flags()==(0,0,0)
     c["separate_joystick_look" if jt=="J" else "separate_button_look"]+=1
   # Counterfactual: two OS contacts have already been delivered to ONE component.
   for who in (fi,fj):
    for k in ("J","L","B"):
     w.clear();op=w.event_at
     op(k+"+",fi,(10,8));op(k+"+",fj,(110,68))
     if k=="L":
      assert w.vec(w.l+0x14)==(110,68)
      op("L>",fi,(13,9));assert w.frame()==(-97,-59)
     op(k+"-",who)
     assert w.flags()==(0,0,0)
     remaining=fj if who==fi else fi
     if k=="L":
      op("L>",remaining,(18,11));assert w.frame()==(5,2) and w.flags()[1]==0
     elif k=="J":
      op("J>",remaining,(18,11));assert w.vec(w.j+0x3c)==(18,11) and w.flags()[0]==0
     c["same_widget_"+k]+=1
   for when in ("before_sample","after_sample"):
    w.clear();w.event_at("L+",fi,(300,200));w.event_at("L>",fi,(310,195))
    if when=="after_sample": assert w.frame()==(10,-5)
    w.event_at("L-",fi);assert w.vec(w.l+0xc)==(0,0) and w.flags()[1]==0
    reread=w.frame();expected=(10,-5) if when=="before_sample" else (0,0)
    assert reread==expected and w.frame()==(0,0)
    c["release_"+when]+=1
 return {"engine":"unicorn "+unicorn_version,"biases":["0x200000","0x500000"],"test_histories":dict(sorted(c.items())),"total":sum(c.values()),"all_expected":True}
if __name__=="__main__":
 native=open(sys.argv[1],"rb").read()
 if hashlib.sha256(native).hexdigest()!="ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e":raise SystemExit("wrong native input")
 print(json.dumps(run(lambda a,b:native[a:b]),indent=2))
```
