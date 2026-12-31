# Original non-team AI bounded replay

[Analysis and counterexamples](ORIGINAL_NON_TEAM_AI_DECISIONS_2026-12-31.md) · exact native source Git blob `2401fc1c29241fdfddc91938141e3197adf004a2`, SHA256 `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`, archive commit `b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f`. Each span below is a method start to the next distinct generated native method. No vendor bytes or device/save data are included.

| Original routine | Range (end exclusive) | SHA256 |
|---|---|---|
| `dai.zuse` | `0x9f239c..0x9f2618` | `ca4b1472fedfd29282ca720c297b70e2b01dc0c86129e12ffb92df38417570b9` |
| `dai.Update` | `0x9f1f34..0x9f215c` | `b15381ee90f5224d200b70fbab7647b0ddbb438f22706dd772f900bef4063fef` |
| `dai.tus` | `0x9f1dfc..0x9f1f34` | `495b914f508a69acad71955828eb201b6333480880478b439b7ff89d0c22345b` |
| `enemys_gr.Update` | `0x9fb6f8..0x9fb7d8` | `cc9835ae0cc933b7e19794cd4f299b38c9d3cedf2d2041e5d114fbdceacd01ed` |
| `grAI.add` | `0xcc9848..0xcc9cec` | `0617f731492a9271595d2b998c18fc324d6755e0c6c00fc75e95f4aa307f81b5` |
| `grAI.Update` | `0xcc90f0..0xcc9848` | `036f758bb733b0495725d89d8d803aa7bd4d1a874bb058b621e797f82b319a0e` |
| `zuai.Update` | `0x59dc60..0x59e260` | `a135388102e6a0ffbb6fb7aceca3b5b012d761ccb553a2ec60a1833d665d5943` |

Run twice using Unicorn 2.1.4 with fixed original span hashes; each returned identical JSON receipt. 1,833 top-level host calls. Seven native method spans in memory, original grAI.add and dai.tus executed as nested calls where reached. Other native engine calls deliberately substituted; old literal addresses and calls identified via Capstone bounded control-flow inspection. No false claim that the whole game engine or every branch inside these methods is exercised.

```json
{
  "engine": "2.1.4",
  "hashes": {
    "dai.zuse": "ca4b1472fedfd29282ca720c297b70e2b01dc0c86129e12ffb92df38417570b9",
    "dai.Update": "b15381ee90f5224d200b70fbab7647b0ddbb438f22706dd772f900bef4063fef",
    "dai.tus": "495b914f508a69acad71955828eb201b6333480880478b439b7ff89d0c22345b",
    "enemys_gr.Update": "cc9835ae0cc933b7e19794cd4f299b38c9d3cedf2d2041e5d114fbdceacd01ed",
    "grAI.add": "0617f731492a9271595d2b998c18fc324d6755e0c6c00fc75e95f4aa307f81b5",
    "grAI.Update": "036f758bb733b0495725d89d8d803aa7bd4d1a874bb058b621e797f82b319a0e",
    "zuai.Update": "a135388102e6a0ffbb6fb7aceca3b5b012d761ccb553a2ec60a1833d665d5943"
  },
  "runs": 1833,
  "melee_selection": 1621,
  "example": [
    [
      0,
      []
    ],
    [
      1,
      [
        0
      ]
    ]
  ],
  "melee_update": 96,
  "ffa_roster_refresh": 18,
  "ffa_add": 8,
  "ffa_retained": 16,
  "ffa_rejected_example": [
    {
      "death_flag": 1,
      "visible_on_scan": 1,
      "visible_on_recheck": 1,
      "same_type": 0,
      "new_admissions": 0,
      "dispatch_requests": 1
    }
  ],
  "special_speed": 72,
  "special_example": [
    1,
    6,
    1,
    6,
    1,
    6
  ]
}
```

Fixture below is project-authored research only. Supply a pre-existing authorized exact native file, using an already available Python environment with Unicorn 2.1.4. `python3 -B replay.py /path/to/libil2cpp.so`. An optional --spans loader receives exact authorized ranges from stdin and verifies hashes; this was the executed transport on both runs. Keep assertions enabled. The code executes only in a memory emulator, writes no APK/save and installs nothing.

Substitutions include synthetic class/metadata setup, Unity GameObjects, transforms, distances, positivity/availability predicates, frame count, animation predicates, simulated NavMesh speed reads/setters, accepted SetDestination, and a stubbed FFA action dispatcher. Original raw visibility is statically inspected, not executed by this fixture. Coroutine admission is recorded, not scheduled by actual Unity. Null/exception cases intentionally fail the harness rather than impersonate Unity recovery. Animation state names and native item effects remain unvalidated.

<details>
<summary>Complete reproducibility fixture</summary>

```python
import base64,json,sys,struct,math,itertools,hashlib
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_HOOK_CODE
from unicorn.arm_const import *
META=json.loads(r'''[["dai.zuse",10429340,10429976,"ca4b1472fedfd29282ca720c297b70e2b01dc0c86129e12ffb92df38417570b9",{"0x25d980":["9f23d0","9f23dc"],"GameObject.FindGameObjectsWithTag":["9f23f4"],"0x25da5c":["9f2408","9f24a8","9f24d0","9f24ec","9f2558","9f257c","9f25d0"],"0x25da80":["9f244c"],"0x25da30":["9f2454"],"0x25da38":["9f2478"],"Object.op_Implicit":["9f2484"],"Component.get_transform":["9f2498"],"Transform.get_position":["9f24b8","9f24fc"],"GameObject.get_transform":["9f24dc"],"Vector3.Distance":["9f2524"],"0x6a9728":["9f256c"]}],["dai.Update",10428212,10428764,"b15381ee90f5224d200b70fbab7647b0ddbb438f22706dd772f900bef4063fef",{"0x25d980":["9f1f60","9f1f6c","9f1f78"],"Time.get_frameCount":["9f1f88"],"0x25da5c":["9f1fa8","9f201c","9f203c","9f2080","9f20d4","9f2100","9f2120"],"dai.tms":["9f1fc0"],"dai.zhuan":["9f1fc8"],"dai.tus":["9f1fe8"],"MonoBehaviour.StartCoroutine":["9f2000","9f20c4t"],"Behaviour.set_enabled":["9f202c","9f2110"],"Animator.SetBool":["9f2058","9f20f0"],"Random.Range":["9f2068"],"NavMeshAgent.set_speed":["9f2090","9f2138t"]}],["dai.tus",10427900,10428212,"495b914f508a69acad71955828eb201b6333480880478b439b7ff89d0c22345b",{"0x25da5c":["9f1e40","9f1e58","9f1e80","9f1e94","9f1ec0","9f1ed8","9f1f00","9f1f0c","9f1f18","9f1f24"],"sli.ws1":["9f1e68","9f1ee8"]}],["enemys_gr.Update",10467064,10467288,"cc9835ae0cc933b7e19794cd4f299b38c9d3cedf2d2041e5d114fbdceacd01ed",{"0x25d980":["9fb720"],"Time.get_frameCount":["9fb730"],"0x25da5c":["9fb764","9fb788","9fb7b0","9fb7c0"]}],["grAI.add",13408328,13409516,"0617f731492a9271595d2b998c18fc324d6755e0c6c00fc75e95f4aa307f81b5",{"0x25d980":["cc9874","cc9880","cc988c","cc9898","cc98a4"],"0x25da5c":["cc98e8","cc994c","cc998c","cc99b8","cc99d4","cc99f0","cc9a1c","cc9a38","cc9a68","cc9a94","cc9ab8","cc9aec","cc9b18","cc9b44","cc9b60","cc9bd8","cc9bfc","cc9c28","cc9c4c","cc9c80"],"ThrowHelper.ThrowArgumentOutOfRangeException":["cc98fc","cc9960","cc99a0","cc9a04","cc9b2c","cc9c94"],"0x25da38":["cc9928"],"Object.op_Implicit":["cc9934"],"grAI.raw":["cc9974","cc9a74","cc9c08"],"0x6a9728":["cc99c4","cc9a28"],"String.op_Inequality":["cc9a48","cc9ac8","cc9c5c"],"Component.get_transform":["cc9adc"],"Transform.get_position":["cc9afc","cc9b70"],"GameObject.get_transform":["cc9b50"],"Vector3.Distance":["cc9b98"]}],["grAI.Update",13406448,13408328,"036f758bb733b0495725d89d8d803aa7bd4d1a874bb058b621e797f82b319a0e",{"0x25d980":["cc9124","cc9130","cc913c","cc9148","cc9154","cc9160"],"Component.get_transform":["cc9190","cc9368","cc93a4","cc9770","cc97a4"],"0x25da5c":["cc91a0","cc91d8","cc91e8","cc9208","cc9250","cc927c","cc92ec","cc92fc","cc9328","cc9338","cc9378","cc93b4","cc948c","cc94c0","cc94e4","cc9504","cc953c","cc9574","cc9598","cc9694","cc96c0","cc9730","cc974c","cc9780","cc97b4"],"Transform.get_position":["cc91b0","cc9218","cc9388","cc975c","cc9794"],"GameObject.get_transform":["cc91f8","cc973c"],"Vector3.Distance":["cc9238"],"NavMeshAgent.set_speed":["cc926c","cc947c"],"Animator.SetBool":["cc9298","cc94a8"],"Time.get_time":["cc92a0","cc92bc","cc9628","cc9644"],"Random.Range":["cc930c","cc95f8","cc9610"],"0x25da80":["cc9348"],"0x25da30":["cc9350"],"Transform.get_rotation":["cc93c4"],"0x25da38":["cc93f8","cc96f4"],"0x6ad8d8":["cc9424"],"Object.Destroy":["cc9430"],"MonoBehaviour.StartCoroutine":["cc9468"],"grAI.add":["cc94b0"],"NavMeshAgent.get_pathPending":["cc94cc"],"NavMeshAgent.get_remainingDistance":["cc94f0"],"NavMeshAgent.get_stoppingDistance":["cc9514"],"NavMeshAgent.get_pathEndPosition":["cc954c"],"grAI.checkTargetDirForMe":["cc955c"],"NavMeshAgent.get_hasPath":["cc9580"],"NavMeshAgent.get_velocity":["cc95a8"],"Vector3.get_sqrMagnitude":["cc95c4"],"grAI.NewDestination":["cc9664"],"grAI.raw":["cc96a0","cc9718"],"Object.op_Implicit":["cc9704"],"Transform.LookAt":["cc97cc"],"grAI.kd":["cc97d4"]}],["zuai.Update",5889120,5890656,"a135388102e6a0ffbb6fb7aceca3b5b012d761ccb553a2ec60a1833d665d5943",{"0x25d980":["59dc8c","59dc98","59dca4","59dcb0","59dcbc","59dcc8","59dcd4"],"Component.get_gameObject":["59dd18","59dde8","59e1a8"],"0x25da5c":["59dd28","59dd4c","59ddac","59ddcc","59ddf8","59de14","59de6c","59de9c","59decc","59deec","59df0c","59df38","59df54","59df70","59dfa0","59dfcc","59dfec","59e044","59e060","59e08c","59e0c8","59e0f0","59e10c","59e12c","59e158","59e178","59e190"],"0x6a9728":["59dd3c","59de04"],"Animator.GetCurrentAnimatorStateInfo":["59dd64","59de28"],"AnimatorStateInfo.IsName":["59dd94","59de54"],"NavMeshAgent.set_speed":["59ddbc","59defc"],"NavMeshAgent.get_speed":["59de78","59dea8"],"Animator.SetBool":["59df28","59e148"],"Component.get_transform":["59df90"],"Transform.get_position":["59dfb0","59dffc","59e074"],"GameObject.get_transform":["59dfdc","59e050"],"Vector3.Distance":["59e01c"],"NavMeshAgent.SetDestination":["59e0a4"],"Behaviour.set_enabled":["59e0d8","59e168"],"ZJ.se":["59e19c"],"0x25da38":["59e1d4"],"Object.Destroy":["59e1e8"],"MonoBehaviour.StartCoroutine":["59e218"]}]]''')
if len(sys.argv)!=2: raise SystemExit('pass the exact original native file')
if sys.argv[1]=='--spans':
    slices=json.load(sys.stdin)
else:
    with open(sys.argv[1],'rb') as f: native=f.read()
    assert hashlib.sha256(native).hexdigest()=='ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e'
    slices={n:base64.b64encode(native[a:b]).decode() for n,a,b,h,c in META}
assert set(slices)=={n for n,a,b,h,c in META}
I=[]
for n,a,b,h,c in META:
    data=base64.b64decode(slices[n],validate=True)
    assert len(data)==b-a and hashlib.sha256(data).hexdigest()==h
    I.append([n,a,slices[n],c])
u=Uc(UC_ARCH_ARM,UC_MODE_ARM);u.mem_map(0,0x1200000);u.mem_map(0x2000000,0x40000)
W=lambda a,x:u.mem_write(a,struct.pack('<I',x&0xffffffff));R=lambda a:struct.unpack('<I',u.mem_read(a,4))[0]
B=lambda a,x:u.mem_write(a,bytes([x]));b=lambda a:u.mem_read(a,1)[0]
f2i=lambda x:struct.unpack('<I',struct.pack('<f',x))[0];i2f=lambda x:struct.unpack('<f',struct.pack('<I',x))[0]
F=lambda a,x:W(a,f2i(x))
RR=lambda i:u.reg_read(i); WR=lambda i,v:u.reg_write(i,v&0xffffffff)
WR(UC_ARM_REG_C1_C0_2,0x00f00000); WR(UC_ARM_REG_FPEXC,0x40000000)
O=0x2001000; D=0x2002000; H=0x2003000; AR=0x2004000; CLR=0x2005000; META=0x2006000; STATIC=0x2007000; PLAYERMAN=0x2008000; PLAYER=0x2009000; OBJS=[0x200a000,0x200b000,0x200c000]; HPs=[0x2010000,0x2011000,0x2012000]; WAIT=0x2013000; SP=0x203e000; STOP=0x2030000
W(0,D);W(D+0x5c,STATIC);W(STATIC,PLAYERMAN);W(PLAYERMAN+0x18,PLAYER)
M={};byname={}; hs={}
for n,a,s,calls in I:
 data=base64.b64decode(s);u.mem_write(a,data);byname[n]=a;hs[n]=hashlib.sha256(data).hexdigest()
 for name,sites in calls.items():
  for site in sites:M[int(site.rstrip('t'),16)]=(name,site.endswith('t'))
state={};runs=0
def hook(u,pc,size,user):
 if pc==0xcc9ca8:state.setdefault('admissions',[]).append(RR(UC_ARM_REG_R0))
 pair=M.get(pc)
 if pair is None:return
 name,tail=pair;a=RR(UC_ARM_REG_R0);r1=RR(UC_ARM_REG_R1);r2=RR(UC_ARM_REG_R2);r3=RR(UC_ARM_REG_R3)
 val=0
 if name in ('0x25d980','0x25da38'):pass
 elif name.startswith('0x25da') and name!='0x25da54':raise AssertionError(('unexpected null or bounds',hex(pc)))
 elif name=='ThrowHelper.ThrowArgumentOutOfRangeException':raise AssertionError('list index')
 elif name in ('dai.tus','grAI.add'):return # execute actual original body
 elif name=='GameObject.FindGameObjectsWithTag':val=AR
 elif name=='Object.op_Implicit':val=int(a!=0 and a not in state.get('missing',[]))
 elif name in ('Component.get_transform','GameObject.get_transform','Component.get_gameObject'):val=a
 elif name=='Transform.get_position':
  for j,x in enumerate(state.get('positions',{}).get(r1,(0.,0.,0.))):F(a+4*j,x)
 elif name=='Vector3.Distance':
  v0=list(map(i2f,[a,r1,r2]));v1=list(map(i2f,[r3,R(RR(UC_ARM_REG_SP)),R(RR(UC_ARM_REG_SP)+4)]));val=f2i(math.dist(v0,v1))
 elif name=='0x6a9728':
  if pc in (0x59dd3c,0x59de04):val=CLR
  else:val=HPs[OBJS.index(a)];state.setdefault('health_checks',[]).append(a)
 elif name=='Time.get_frameCount':val=state['frame']
 elif name in ('dai.tms','dai.zhuan'):state['edges'].append(name)
 elif name=='Random.Range':val=9
 elif name=='MonoBehaviour.StartCoroutine':state['coroutines']+=1
 elif name=='Behaviour.set_enabled':state['enabled'].append(r1)
 elif name=='Animator.SetBool':state['anim'].append(r2)
 elif name=='NavMeshAgent.set_speed':state['speed'].append(i2f(r1));state['agentSpeed']=i2f(r1)
 elif name=='NavMeshAgent.get_speed':val=f2i(state['agentSpeed'])
 elif name=='Animator.GetCurrentAnimatorStateInfo':u.mem_write(a,b'\0'*36)
 elif name=='AnimatorStateInfo.IsName':val=int(state['stage']==(1 if pc==0x59dd94 else 2))
 elif name=='NavMeshAgent.SetDestination':val=1
 elif name=='0x25da54':val=WAIT
 elif name=='WaitForSeconds..ctor':state['wait'].append(i2f(r1))
 elif name=='grAI.raw':
  val=int(r1 in state['visibility']) if 'ffa_raw_sequence' not in state else int(state['ffa_raw_sequence'].pop(0));state['queries'].append(r1)
 elif name=='String.op_Inequality':val=int(a!=r1)
 elif name=='NavMeshAgent.get_pathPending':val=1
 elif name=='Transform.LookAt':state['look']+=1
 elif name=='grAI.kd':state['dispatch']+=1
 else:raise AssertionError(('unhandled',name,hex(pc)))
 WR(UC_ARM_REG_R0,val)
 if tail: WR(UC_ARM_REG_PC,RR(UC_ARM_REG_LR))
 else:WR(UC_ARM_REG_LR,pc+4);WR(UC_ARM_REG_PC,pc+4)
u.hook_add(UC_HOOK_CODE,hook)
def run(n):
 global runs
 runs+=1
 regs=[UC_ARM_REG_R4,UC_ARM_REG_R5,UC_ARM_REG_R6,UC_ARM_REG_R7,UC_ARM_REG_R8,UC_ARM_REG_R9,UC_ARM_REG_R10,UC_ARM_REG_R11]
 for j,i in enumerate(regs):WR(i,0x7120+j)
 for i,v in [(UC_ARM_REG_SP,SP),(UC_ARM_REG_LR,STOP),(UC_ARM_REG_R0,O),(UC_ARM_REG_R1,0),(UC_ARM_REG_R2,0),(UC_ARM_REG_R3,0)]:WR(i,v)
 u.emu_start(byname[n],STOP,count=40000)
 assert RR(UC_ARM_REG_PC)==STOP and RR(UC_ARM_REG_SP)==SP and all(RR(i)==0x7120+j for j,i in enumerate(regs)),(n,hex(RR(UC_ARM_REG_PC)))
 return RR(UC_ARM_REG_R0)
def reset():
 u.mem_write(O,b'\0'*0x100);u.mem_write(H,b'\0'*0x100)
 state.clear();state.update(health_checks=[],edges=[],coroutines=0,anim=[],enabled=[],speed=[],wait=[],queries=[],visibility=[],positions={},look=0,dispatch=0)
def objects(order):
 W(AR+0xc,len(order))
 for j,x in enumerate(order):W(AR+0x10+j*4,x)
def zuse(order,hp,dist):
 reset();objects(order)
 for x,h,d,hpobj in zip(OBJS,hp,dist,HPs):F(hpobj+0xc,h);state['positions'][x]=(d,0.,0.)
 actual=run('dai.zuse')
 expected=0;best=0.
 for x in order:
  k=OBJS.index(x);d=dist[k]
  if (not best) or (d<best and hp[k]>0): expected=x;best=d
 assert actual==expected,(order,hp,dist,actual,expected)
 return (OBJS.index(actual) if actual else -1,[OBJS.index(i) for i in state['health_checks']])
ztests=0
for n in (1,2,3):
 for order in itertools.permutations(OBJS,n):
  for hp in itertools.product([-1.,0.,10.],repeat=3):
   for dist in [(1.,4.,7.),(7.,1.,4.),(2.,2.,5.),(0.,2.,5.)]:
    zuse(order,hp,dist);ztests+=1
reset();objects([]);assert run('dai.zuse')==0
ztests+=1
example=[zuse(OBJS[:2],(0.,10.,10.),(1.,5.,7.)),zuse(list(reversed(OBJS[:2])),(0.,10.,10.),(1.,5.,7.))]
assert example[0][0]==0 and example[1][0]==1
updates=0
for frame,hp,dead,running,audio in itertools.product([7,8,9,16],[-1.,0.,1.],[0,1],[0,1],[0,1]):
 reset();state['frame']=frame;W(O+0x30,H);W(O+0xc,D);W(O+0x14,CLR);F(H+0xc,hp);B(O+0x34,dead);B(O+0x36,running);B(O+0x54,audio)
 run('dai.Update')
 gate=frame%8==0;alive=hp>0
 expected_new=gate and not alive and not dead
 assert state['edges']==(['dai.tms','dai.zhuan'] if gate and alive else [])
 assert state['enabled']==([running] if gate else []) and state['anim']==([running] if gate else []) and state['speed']==([9. if running else 0.] if gate else [])
 assert b(O+0x34)==(1 if expected_new else dead)
 assert state['coroutines']==int(expected_new)+int(gate and running and not audio)
 updates+=1
refresh=0
for frame,old in itertools.product([0,1,59,60,61,119,120,240,241],[AR,CLR]):
 reset();state['frame']=frame;W(O+0xc,H);W(H+0x64,old);W(PLAYERMAN+0x18,AR)
 run('enemys_gr.Update')
 assert R(H+0x64)==(AR if frame%60==0 else old)
 refresh+=1
ffa=0
for oldact,oldzhu,seen in itertools.product([0,1],[0,1],[False,True]):
 reset();W(O+0x28,0);W(O+0x64,H);W(H+0x8,AR);W(H+0xc,2);W(AR+0x10,OBJS[0]);W(AR+0x14,OBJS[1]);W(O+0x6c,D);W(HPs[1]+0x6c,CLR);B(HPs[1]+0x26,0);B(O+0x24,oldact);B(O+0x54,oldzhu);W(O+0x40,OBJS[2]);W(PLAYERMAN+0x18,PLAYER);B(PLAYERMAN+0x68,0);W(PLAYERMAN+0x64,CLR)
 state['visibility']=[OBJS[1]] if seen else []
 run('grAI.add')
 assert b(O+0x24)==(1 if seen else oldact) and b(O+0x54)==(0 if seen else oldzhu) and R(O+0x40)==(OBJS[1] if seen else OBJS[2])
 ffa+=1
retained=0
observed=[]
for dead,candidate_raw,old_raw,same_type in itertools.product([0,1],[0,1],[0,1],[0,1]):
 reset();W(O+0x28,0);W(O+0x64,H);W(H+0x8,AR);W(H+0xc,2);W(AR+0x10,OBJS[0]);W(AR+0x14,OBJS[1]);W(O+0x6c,D);W(HPs[1]+0x6c,D if same_type else CLR);B(HPs[1]+0x26,dead);B(O+0x24,1);B(O+0x54,0);W(O+0x40,OBJS[1]);W(O+0x44,100);W(O+0xc,D);W(O+0x10,CLR);W(PLAYERMAN+0x18,PLAYER);B(PLAYERMAN+0x68,0);W(PLAYERMAN+0x64,CLR)
 # For this example the previously retained object itself is also the registry candidate.
 # Use independent synthetic ray-query responses so acquisition and later revalidation can be distinguished.
 state['visibility']=[OBJS[1]] if candidate_raw else []
 state['ffa_raw_sequence']=[candidate_raw,False,old_raw]
 run('grAI.Update')
 assert state['queries']==[OBJS[1],PLAYER,OBJS[1]] and not state['ffa_raw_sequence']
 assert bool(state.get('admissions',[]))==bool(candidate_raw and not dead and not same_type)
 assert state['dispatch']==old_raw and state['look']==old_raw
 assert b(O+0x24)==old_raw and R(O+0x40)==(OBJS[1] if old_raw else 0)
 if dead and candidate_raw and old_raw and not same_type:observed.append(dict(death_flag=dead,visible_on_scan=candidate_raw,visible_on_recheck=old_raw,same_type=same_type,new_admissions=len(state.get('admissions',[])),dispatch_requests=state['dispatch']))
 retained+=1
special=0; example_speeds=[]
for stage,start_speed in itertools.product([0,1,2],[0.,1.,3.,6.]):
 reset();W(O+0x14,D);W(O+0x10,CLR);W(O+0x18,PLAYER);W(O+0x1c,H);W(O+0x28,META);B(O+0x31,1);B(H+0x14,1);W(H+0x18,1);F(META+0x28,100.);F(O+0x2c,1.)
 state['positions'][PLAYER]=(10.,0.,0.);state['stage']=stage;state['agentSpeed']=start_speed
 sequence=[];current=start_speed
 for i in range(6):
  run('zuai.Update')
  expected=0. if stage==1 else (1. if stage==2 and current!=1. else 6.)
  assert state['agentSpeed']==expected and b(O+0x31)==1,(stage,start_speed,sequence,state)
  current=expected;sequence.append(current);special+=1
 if stage==2 and start_speed==6.:example_speeds=sequence
assert example_speeds==[1.,6.,1.,6.,1.,6.]
print(json.dumps(dict(engine=__import__('unicorn').__version__,hashes=hs,runs=runs,melee_selection=ztests,example=example,melee_update=updates,ffa_roster_refresh=refresh,ffa_add=ffa,ffa_retained=retained,ffa_rejected_example=observed,special_speed=special,special_example=example_speeds)))
```

</details>
