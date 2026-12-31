# Reproduce stock GRais decision/wait lifecycle replay
Read-only host research. Actual run used three bounded owner-authorized original native slices at b2a9ec05... / blob 2401fc1c29241fdfddc91938141e3197adf004a2. This equivalent owner-local script uses exact full input SHA and each scope hash before executing. No native bytes are distributed; Python code contains only addresses and authored fixtures. Extract the Python fenced text to a temporary script and use Python3 + Unicorn 2.1.x against the exact authorized original ARM32 IL2CPP library, no APK install. It only runs original instructions within isolated emulated memory. 
Expected terminal counters:
```json
{"already_ending_still_live":16,"completed_iterator_resumes_idempotent":4,"conditional_canceled_wait_deadlock":8,"conditional_post_cancel_callbacks":96,"eight_pending_waits":4,"far_waypoint_control":4,"full_cadence_eight_waits":12,"full_cadence_histories":24,"full_cadence_native_callbacks":3384,"full_cadence_player_check_stuck_control":12,"manager_boundary_cases":128,"normal_player_enabled_control":4,"normal_uncanceled_resume_control":8,"old_wait_invalidates_new_route":4,"overlapping_wait_reachable":4,"second_stale_wait_invalidates_third":4,"third_wait_admitted_before_second_finishes":4}
```
Counters deliberately mix histories, callbacks in those histories and result subclasses; **do not add them as one test total**. Fixture slot values are not proven opposite sides. Real scheduler, movement, sight, Unity object lifetime and device outcomes unverified. See the main report.

```python
import sys,hashlib
with open(sys.argv[1],"rb") as fp:
    native=fp.read()
if len(native)!=16776768 or hashlib.sha256(native).hexdigest()!="ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e":
    raise SystemExit("Refuse: incompatible original native")
spans=[(0xd17f88,0xd198f8,"62985992741806d09e2a527e2908783745e8ea967fe093a4a4bf894213640543"),(0xcf77ec,0xcf8410,"c2c975284b18e0e6cbb3b9ae79d64451b1071b2bed48bc2459b69ba533ac8f4f"),(0xa49348,0xa49650,"098c7551c9a5efdb19ab07926158818de73a6d4b9b5a33aadbc5b27896d7b41d")]
SOURCES=[]
for start,end,digest in spans:
    data=native[start:end]
    assert hashlib.sha256(data).hexdigest()==digest,"unexpected span"
    SOURCES.append((start,data))
del native
import itertools,collections,struct,base64,json,math
from unicorn import *
from unicorn import arm_const as A
W=lambda n:struct.pack('<I',n&0xffffffff)
F=lambda v:struct.pack('<f',v)
B=lambda v:bytes([v&255])
U=lambda b:struct.unpack('<I',b)[0]
V=lambda b:struct.unpack('<f',b)[0]
BITS=lambda v:U(F(v))
GR=[getattr(A,'UC_ARM_REG_R'+str(i)) for i in range(13)]
SP,PC,LR=A.UC_ARM_REG_SP,A.UC_ARM_REG_PC,A.UC_ARM_REG_LR
class Lab:
 def __init__(self,bias,sd,near=True,wait=5.):
  self.u=u=Uc(UC_ARCH_ARM,UC_MODE_ARM);self.pages=set();self.bias=bias;self.heap=0x30000000;self.stack=0x50000000;self.stop=0x51000000
  self.bot,self.agent,self.object,self.pose,self.anim,self.aihp,self.sensor,self.aim,self.player,self.target,self.manager,self.cls,self.statics,self.type,self.table,self.waitname,self.effectname,self.runname,self.klass,self.waitklass=[self.heap+i*0x100 for i in range(1,21)]
  self.roads=[self.heap+0x2000+i*0x100 for i in range(3)]
  self.transforms=[self.heap+0x2500+i*0x100 for i in range(3)]
  self.pos={self.pose:(0.,0.,0.),**{tf:((.2*i+.15 if near else 8.+i),0.,0.) for i,tf in enumerate(self.transforms)}}
  self.positions={**dict(zip(self.roads,self.transforms)),self.object:self.pose}
  self.t=0.;self.frame=0;self.newwait=wait;self.requested=[];self.events=[];self.allwait=[];self.active={};self.routeindex=1;self.nextiter=self.heap+0x3000;self.quiet=False
  self.returned=[];self.goal=None;self.waitseconds=None;self.missing=[];self.paused=False
  for a,v in SOURCES:self.write(a+bias,v)
  for p in range(self.heap,self.heap+0x8000,4096):self.pg(p)
  for p in (self.stack,self.stop):self.pg(p)
  for a,v in [(self.bot+0xc,self.agent),(self.bot+0x14,self.player),(self.bot+0x18,self.anim),(self.bot+0x1c,self.table),(self.bot+0x48,self.aim),(self.bot+0x4c,self.sensor),(self.bot+0x50,self.aihp),(self.bot+0x3c,self.roads[0]),(self.aihp+0xc,100),(self.sensor+0xc,self.target),(self.table+0xc,3),(self.type,self.cls),(self.cls+92,self.statics),(self.statics,self.manager)]:self.write(a,W(v))
  for i,obj in enumerate(self.roads):self.write(self.table+0x10+i*4,W(obj))
  for a,v in [(0x10068d4,1),(0x10068da,1),(0x100681f,1)]:self.write(a+bias,B(v))
  for a,v in [(0xff09fc,self.type),(0xfefba8,self.klass),(0xff09e8,self.heap+0x7000),(0xffee84,self.heap+0x7010),(0xff2048,self.heap+0x7020),(0xff2428,self.heap+0x7030)]:self.write(a+bias,W(v))
  for a,v in [(self.heap+0x7000,self.runname),(self.heap+0x7010,self.effectname),(self.heap+0x7020,self.waitname),(self.heap+0x7030,self.waitklass)]:self.write(a,W(v))
  self.w(self.klass,self.heap+0x7300);self.write(self.bot+0x34,F(6.));self.write(self.bot+0x30,B(1));self.write(self.bot+0x38,F(wait));self.write(self.sensor+0x24,B(sd))
  mock={0x431678:'frame',0x25da5c:'null',0x25da80:'bounds',0x25da30:'throw',0x25d980:'metadata',
    0x5701d4:'gameobject',0x585468:'destroy_request',0xd185fc:'jump_boundary',0x56a6c0:'agent_enabled',
    0xcc5a74:'speed',0x570184:'transform',0x432328:'position',0x5748c0:'object_transform',0x438854:'distance',
    0x41f964:'random_int',0x41f90c:'random_float',0xcae6c0:'anim',0x583ea0:'start_coroutine',
    0xcc55d4:'route',0x569fd0:'neq',0xd19668:'turn_boundary',0xd18fd0:'action_boundary',
    0x25da54:'allocate_wait',0x439994:'wait_ctor',0x25da38:'class_init'}
  self.mock=mock
  for a in mock:self.pg(a+bias)
  u.reg_write(A.UC_ARM_REG_FPEXC,1<<30)
  u.hook_add(UC_HOOK_CODE,self.hook)
 def pg(self,a):
  a&=~4095
  if a not in self.pages:self.u.mem_map(a,4096);self.pages.add(a)
 def write(self,a,d):
  if d:
   for p in range(a&~4095,(a+len(d)-1&~4095)+4096,4096):self.pg(p)
   self.u.mem_write(a,d)
 def w(self,a,v):self.write(a,W(v))
 def byte(self,a):return self.u.mem_read(a,1)[0]
 def word(self,a):return U(self.u.mem_read(a,4))
 def y(self,a):return V(self.u.mem_read(a,4))
 def reg(self,n):return self.u.reg_read(GR[n])
 def out(self,n,v):self.u.reg_write(GR[n],v&0xffffffff)
 def run(self,a,r0):
  for i in range(13):self.out(i,0)
  self.out(0,r0)
  self.u.reg_write(SP,self.stack+0xf00);self.u.reg_write(LR,self.stop)
  try:self.u.emu_start(a+self.bias,0,count=2000)
  except Exception as ex:raise Exception((hex(self.u.reg_read(PC)),self.events[-8:],[hex(self.reg(i)) for i in range(13)],self.snapshot(),ex)) from ex
  assert self.u.reg_read(PC)==self.stop
  assert self.u.reg_read(SP)==self.stack+0xf00
  return self.reg(0)
 def snapshot(self):
  return {"type":self.word(self.bot+0x2c),"ove":self.byte(self.bot+0x30),"wait":self.byte(self.bot+0x40),
  "turn":self.byte(self.bot+0x41),"aim_enabled":self.byte(self.aim+0x1c),"aim_object":self.word(self.aim+0x18),
  "mus":self.word(self.bot+0x3c),"pending_ids":sorted(self.active)}
 def hook(self,u,addr,size,context):
  if addr==self.stop:u.emu_stop();return
  q=addr-self.bias
  if q not in self.mock:return
  k=self.mock[q];a,b,c,d=[self.reg(i) for i in range(4)];sp=u.reg_read(SP)
  if k in ('null','bounds','throw','metadata','class_init'):raise AssertionError(k)
  if k=='frame':self.out(0,self.frame)
  elif k=='gameobject':self.out(0,self.object)
  elif k=='destroy_request':self.events.append((self.t,k,a))
  elif k=='jump_boundary':self.events.append((self.t,k,a))
  elif k=='agent_enabled':self.events.append((self.t,k,b))
  elif k=='speed':self.events.append((self.t,k,V(W(b))))
  elif k=='transform':self.out(0,self.pose)
  elif k=='object_transform':self.out(0,self.positions[a])
  elif k=='position':
   self.write(a,b''.join(F(x) for x in self.pos[b]))
  elif k=='distance':
   x=[V(W(t)) for t in (a,b,c)]; y=[V(W(d)),V(u.mem_read(sp,4)),V(u.mem_read(sp+4,4))]
   self.out(0,BITS(math.dist(x,y)))
  elif k=='random_int':
   assert a==0 and b==3
   self.out(0,self.routeindex%3);self.routeindex+=1
  elif k=='random_float':
   assert V(W(a))==.5 and V(W(b))==20.;assert .5<=self.newwait<=20.
   self.out(0,BITS(self.newwait))
  elif k=='route':self.events.append((self.t,'destination',(V(W(b)),V(W(c)),V(W(d)))));self.out(0,1)
  elif k=='turn_boundary':self.events.append((self.t,'turn',b))
  elif k=='action_boundary':self.events.append((self.t,'action',self.snapshot()['type']))
  elif k=='neq':self.out(0,int(a!=b))
  elif k=='anim':self.events.append((self.t,'animation',c))
  elif k=='start_coroutine':
   assert b in [self.effectname,self.waitname]
   if b==self.waitname:
    self.requested.append((self.t,self.word(self.bot+0x3c)))
    self.events.append((self.t,'request_wait',self.word(self.bot+0x3c)))
   else:self.events.append((self.t,'effect_request',a))
   self.out(0,self.heap+0x7200)
  elif k=='allocate_wait':self.out(0,self.heap+0x7500)
  elif k=='wait_ctor':
   self.waitseconds=V(W(b));self.events.append((self.t,'yield_wait',self.waitseconds))
  else:raise AssertionError(k)
  u.reg_write(PC,u.reg_read(LR))
 def dispatch(self,t,frame,se,pl=0):
  assert t>=self.t
  self.t=t;self.frame=frame;self.write(self.sensor+0x1c,B(se)+B(pl))
  self.requested=[]
  self.run(0xd187b0,self.bot)
  for when,route in self.requested:
   off=self.nextiter;self.nextiter+=0x40
   self.w(off+8,0);self.w(off+0x10,self.bot)
   self.waitseconds=None
   ret=self.run(0xcf8274,off)
   assert ret==1 and self.word(off+8)==1 and .5<=self.waitseconds<=20.
   ident=len(self.allwait)+1; d={"id":ident,"ptr":off,"started":when,"due":when+self.waitseconds,"route":route}
   self.allwait.append(d);self.active[ident]=d
  return self.snapshot()
 def resume(self,i,t,allow_canceled=False):
  d=self.allwait[i-1]
  assert t>=self.t and (i in self.active or allow_canceled)
  if not allow_canceled:assert t>=d['due']
  self.t=t;pre=self.snapshot(); r=self.run(0xcf8274,d['ptr']);assert r==0 and self.word(d['ptr']+8)==0xffffffff
  self.active.pop(i,None);post=self.snapshot()
  self.events.append((t,"resume",i,pre,post))
  return post
 def dispose(self,i,t):
  assert i in self.active and t>=self.t;self.t=t;d=self.active.pop(i);self.run(0xcf8270,d['ptr'])
 def decision(self,t,se,pl=0):return self.dispatch(t,int(round(t*100)),se,pl)
def run():
 C=collections.Counter();observations=[]
 for bias,side in itertools.product((0,0x40000000),(0,1)):
  # The loop varies two fabricated spawn-slot values, not actual side identity.
  for sd in (0,1):
   a=Lab(bias,sd,wait=5.); a.w(a.aihp+0x18,side)
   v=a.decision(0,0);assert v['pending_ids']==[1] and v['type']==0 and v['wait']==1 and v['turn']==1
   v=a.decision(.2,1);assert v['type']==1 and len(a.active)==1
   v=a.decision(.4,0);assert v['type']==1 and not (v['ove'] or v['wait'] or v['turn'])
   v=a.decision(.6,1);assert v['type']==(1 if sd else 0)
   a.newwait=8.;v=a.decision(.8,0)
   if sd:
    assert list(a.active)==[1] and v['type']==1;C["normal_player_enabled_control"]+=1;continue
   assert sorted(a.active)==[1,2] and a.allwait[0]['route']!=a.allwait[1]['route']
   C["overlapping_wait_reachable"]+=1
   old=a.allwait[0]['route'];current=v['mus'];assert current==a.allwait[1]['route']
   before=v.copy();v=a.resume(1,5.)
   assert v['ove']==0 and v['wait']==1 and v['mus']==current and sorted(a.active)==[2] and v['aim_enabled']==0
   C["old_wait_invalidates_new_route"]+=1
   a.newwait=7.;v=a.decision(5.2,0)
   assert sorted(a.active)==[2,3] and v['wait']==1 and v['ove']==1
   C["third_wait_admitted_before_second_finishes"]+=1
   # Same completed iterator is idempotent; a distinct later iterator drives corruption.
   old_state=a.snapshot()
   ret=a.run(0xcf8274,a.allwait[0]['ptr'])
   assert ret==0 and old_state==a.snapshot()
   C["completed_iterator_resumes_idempotent"]+=1
   b=a.resume(2,8.8)
   assert not b['ove'] and b['wait'] and sorted(a.active)==[3]
   C["second_stale_wait_invalidates_third"]+=1
   observations.append({"bias":bias,"slot":side,"prior_route":hex(old),"current_route":hex(current),"requests":[(d["id"],d["started"],d["due"]) for d in a.allwait]})
  # Prove the real Dispose is a no-op, and what follows IF scheduler cancels it without a qin.
  for sd in (0,1):
   a=Lab(bias,sd,wait=2.);a.decision(0,0)
   original=a.snapshot();a.dispose(1,.1);after=a.snapshot()
   assert {k:v for k,v in original.items() if k!='pending_ids'}=={k:v for k,v in after.items() if k!='pending_ids'}
   for n in range(1,13):
    ss=a.decision(.2*n,0)
    assert ss['type']==0 and ss['ove']==1 and ss['wait']==1 and not a.active and len(a.allwait)==1
   C["conditional_canceled_wait_deadlock"]+=1;C["conditional_post_cancel_callbacks"]+=12
   b=Lab(bias,sd,wait=2.);b.decision(0,0);b.resume(1,2.);v=b.decision(2.2,0);assert len(b.allwait)==2 and v['pending_ids']==[2]
   C["normal_uncanceled_resume_control"]+=1
  # Fully delivered ideal 0.1s controller callbacks, sensor cache changes only on
  # its nominal 0.2s cadence, exact integer frames at steady 30/60/90 FPS.
  for fps,sd in itertools.product((30,60,90),(0,1)):
   a=Lab(bias,sd,wait=20.);se=0
   for k in range(141):
    if k%2==0:se=((k+4)//5)%2
    a.dispatch(k/10,k*(fps//10),se)
   assert len(a.active)==(1 if sd else 8) and all(d["due"]>=20 for d in a.active.values())
   C["full_cadence_histories"]+=1;C["full_cadence_native_callbacks"]+=141
   C["full_cadence_eight_waits" if not sd else "full_cadence_player_check_stuck_control"]+=1
  # Many legitimate state transitions: fixed legal near-waypoint fixture, wait=20.
  a=Lab(bias,0,wait=20.);a.decision(0,0)
  for n in range(1,8):
   start=float(n)
   for dx,se in [(0.,1),(.2,0),(.4,1),(.6,0)]:a.decision(start+dx,se)
   assert len(a.active)==n+1
  assert len(a.active)==8 and all(d["due"]>=20 for d in a.active.values())
  C["eight_pending_waits"]+=1
  # Far map control: exact same decisions never admit waypoint coroutine; no claim about travel.
  far=Lab(bias,0,near=False,wait=20.);far.decision(0,0)
  for n in range(1,4):
   for dt,se in [(0,1),(.2,0),(.4,1),(.6,0)]:far.decision(n+dt,se)
  assert not far.active and not far.allwait
  C["far_waypoint_control"]+=1
  # Non-divisible frames skip decisons irrespective of end flags. Compare end/cleanup at admitted frame.
  for state,case,residue,hp in itertools.product((0,1),(0,1,2,3),(0,1),(0,100)):
   a=Lab(bias,0)
   a.w(a.bot+0x2c,state);a.w(a.aihp+0xc,hp);a.write(a.manager+0x9c,B(int(case==1)));a.write(a.manager+0xb9,B(int(case==2)));a.write(a.manager+0xbb,B(int(case==3)));a.write(a.manager+0xa4,B(int(case in (2,3))))
   pre=a.snapshot();a.dispatch(0,residue,0);ks=[e[1] for e in a.events]
   C["manager_boundary_cases"]+=1
   if residue:
    assert not ks and pre==a.snapshot();continue
   assert ('destroy_request' in ks)==(case==3)
   if hp==100:
    assert 'jump_boundary' in ks and 'speed' in ks
    if state==1:assert 'action' in ks
    if case in (1,2):C["already_ending_still_live"]+=1
   else:
    assert 'jump_boundary' not in ks and not ('speed' in ks or 'action' in ks)
 print(json.dumps({"counts":dict(C),"overlap_example":observations[0]},sort_keys=True))
run()

```
