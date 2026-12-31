# Loadout and rank: original-instruction host replay

[Mechanics explanation and boundaries](ORIGINAL_EQUIPMENT_AND_PROGRESSION_2026-12-31.md). These are functional tests of three original ARM32 method bodies, not a patch proposal or a request for another phone test.

**Source:** original `despairarc000/cfmobileoffline@b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f`, `source-evidence/raw/libil2cpp.so` (Git blob `2401fc1c29241fdfddc91938141e3197adf004a2`; SHA256 `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`). The source APK is the owner's `96bbd6f3…e5209`. This report contains **no game bytes, save data or assets**. A separate prior static/native source audit used original dump method boundaries, branch/call instructions, virtual calls and, where applicable, an explicit bounded switch table; named callsites are not execution counts.

| Routine | Start…exclusive end | Exact instruction span SHA256 |
|---|---|---|
| `itemss.Start` | `0xcd068c…0xcd09f4` | `a1b5ebff3af344bce7cce1058a96860ce2d3d8386ff537f5f06d8c5f31712b3b` |
| `itemss.scc` | `0xccfecc…0xcd02a8` | `1dae585c418c51341f070888a4761fee4b6e4a594f197c55f41cd49951eb6fda` |
| `dengji.Update` | `0x9f42d8…0x9f462c` | `86578b0d2a25f990e47993a3d23de7b0830e8328e663ed69e6486dd3d17fc2e4` |

**Actual host run:** Unicorn 2.1.4, ARM mode with VFP enabled, exact spans above. 276 calls returned with original stack pointer and callee-saved general registers R4–R11 intact. The three purposes are separate; do not count fixture rows as phone sessions.

| Question | Cases | Observation |
|---|---:|---|
| Restore a populated player loadout | 1 startup | 28 isolated return values from substituted preferences populated all seven × four array cells in order; no setter call. |
| Change one loadout selection | 28 | One selected cell changed and one preference write received the chosen value in every case. |
| Unknown bank selector | 3 | −1, 7, 8 × position 1: no cell or preference write. Invalid **positions** with valid bank were not tested. |
| Which sampled rank input crosses a tier? | 240 | 4 frames × 10 input values × 2 last-input states × 3 stored ranks. Every case matched the expected rank, award request and write. At low tested tiers equality did not cross the threshold. |
| Can passage of time catch up after one large jump? | 4 calls in sequence, preserving one object | Frames 10, 20, 30, 40 with inputs 100000, 100000, 100000, 100001 produced ranks 1, 1, 1, 2. Two identical samples produced no further award request. |

**What was real:** the arithmetic, control flow, branches, memory updates and original function prologues/epilogues within these three routines. **What was substituted:** frame count, preference reads/writes, metadata initialization/stub object graph, string conversion/concatenation, an item cleanup call, graphics/text and downstream reward implementation. Synthetic valid arrays had four entries per bank. Preferences returned unique integers by call order, **not by real string key**. Thus this tests slot isolation inside the routine, not the uniqueness of actual preference keys. No phone profiling, natural score-gain history, Unity frame order, disk save, award delivery or full scene loading was observed.

### Reproduction

Use Python 3 and `unicorn==2.1.4` in an existing test environment. Supply only an **already-authorized** copy of the exact original native file from above to the script below (`python3 -B replay.py /path/to/libil2cpp.so`). It accepts only the pinned file; an optional `--spans` transport accepts a JSON map of these three method names to their exact base64 spans on standard input, verifies each length and hash, and was the transport used for the archived run. The function bodies execute only in a memory-backed emulator against synthetic objects. Do not run with Python `-O`: assertions are the test oracle. No application, account, device or network is accessed.

<details>
<summary>Self-contained fixture (project-authored, no original bytes)</summary>

```python
import base64,json,sys,struct,hashlib
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_HOOK_CODE
from unicorn.arm_const import *
# No writes to disk, no patch or game launch. Input is an authorized exact-build native file.
META=json.loads(r'''[["itemss.Start",13436556,13437428,"a1b5ebff3af344bce7cce1058a96860ce2d3d8386ff537f5f06d8c5f31712b3b",{"0x25d980":["cd06b8","cd06c4","cd06d0"],"Int32.ToString":["cd06fc","cd070c"],"String.Concat":["cd0734"],"PlayerPrefs.GetInt":["cd075c","cd07b0","cd0800","cd0850","cd08a0","cd08f0","cd0940"],"0x25da5c":["cd076c","cd07c0","cd0810","cd0860","cd08b0","cd0900","cd0950","cd09c0"],"0x25da80":["cd077c","cd07d0","cd0820","cd0870","cd08c0","cd0910","cd0960"],"0x25da30":["cd0784","cd07d8","cd0828","cd0878","cd08c8","cd0918","cd0968"],"deswens.add":["cd09cc"]}],["itemss.scc",13434572,13435560,"1dae585c418c51341f070888a4761fee4b6e4a594f197c55f41cd49951eb6fda",{"0x25d980":["ccff04","ccff10","ccff1c","ccff28","ccff34","ccff40","ccff4c"],"0x25da5c":["ccff70","ccffe0","cd0050","cd00c0","cd0130","cd01a0","cd0210"],"0x25da80":["ccff80","ccfff0","cd0060","cd00d0","cd0140","cd01b0","cd0220"],"0x25da30":["ccff88","ccfff8","cd0068","cd00d8","cd0148","cd01b8","cd0228"],"Int32.ToString":["ccff9c","cd000c","cd007c","cd00ec","cd015c","cd01cc","cd023c"],"String.Concat":["ccffb4","cd0024","cd0094","cd0104","cd0174","cd01e4","cd0254"],"PlayerPrefs.SetInt":["ccffc0","cd0030","cd00a0","cd0110","cd0180","cd01f0","cd0260"]}],["dengji.Update",10437336,10438188,"86578b0d2a25f990e47993a3d23de7b0830e8328e663ed69e6486dd3d17fc2e4",{"0x25d980":["9f430c","9f4318","9f4324"],"Time.get_frameCount":["9f433c"],"0x25da5c":["9f43ac","9f43d8","9f4404","9f4424","9f4450","9f4488","9f44fc","9f45a4","9f45ec"],"0x25da80":["9f43bc","9f43e8","9f4434","9f446c","9f458c"],"0x25da30":["9f43c4","9f43f0","9f443c","9f4474","9f4594"],"RawImage.set_texture":["9f4414","9f4498","9f45b4"],"Single.ToString":["9f44ac","9f44d0","9f45c8"],"String.Concat":["9f44ec","9f45dc"],"dengji.tis":["9f455c"],"PlayerPrefs.SetInt":["9f4574"]}]]''')
if len(sys.argv)!=2: raise SystemExit('pass extracted original libil2cpp.so')
if sys.argv[1]=='--spans':
    parts=json.load(sys.stdin)  # optional exact-range transport; originals are not included here
else:
    with open(sys.argv[1],'rb') as f: native=f.read()
    if hashlib.sha256(native).hexdigest()!='ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e': raise SystemExit('wrong original')
    parts={n:base64.b64encode(native[a:b]).decode() for n,a,b,h,m in META}
if set(parts)!={n for n,a,b,h,m in META}: raise SystemExit('incorrect range set')
info=[]
for n,a,b,h,m in META:
    data=base64.b64decode(parts[n],validate=True)
    if len(data)!=b-a or hashlib.sha256(data).hexdigest()!=h: raise SystemExit('incorrect range: '+n)
    info.append([n,a,parts[n],m])
byname={x[0]:x for x in info}
u=Uc(UC_ARCH_ARM,UC_MODE_ARM);u.mem_map(0,0x1200000);u.mem_map(0x2000000,0x30000)
W=lambda a,x:u.mem_write(a,struct.pack('<I',x&0xffffffff))
R=lambda a:struct.unpack('<I',u.mem_read(a,4))[0]
F=lambda a,x:u.mem_write(a,struct.pack('<f',x))
Fget=lambda a:struct.unpack('<f',u.mem_read(a,4))[0]
O=0x2001000; D=0x2002000; ARR=0x2004000; STAT=0x2003000; UI=0x2009000; VIRT=0x2008000; SP=0x202e000; STOP=0x2020000
W(0,D);W(D+0x5c,STAT);W(STAT,UI);W(UI,VIRT)
RR=lambda i:u.reg_read(i);WR=lambda i,v:u.reg_write(i,v & 0xffffffff)
WR(UC_ARM_REG_C1_C0_2,0x00f00000);WR(UC_ARM_REG_FPEXC,0x40000000)
M={};dig={}
for name,a,bs,calls in info:
 data=base64.b64decode(bs);u.mem_write(a,data);dig[name]=hashlib.sha256(data).hexdigest()
 for nam,sites in calls.items():
  for i in sites: M[int(i.rstrip('t'),16)]=nam
VIRT_CALLS={0x9f4514,0x9f4604}
state={}; callsN=0
def hook(u,pc,sz,user):
 name=M.get(pc)
 if pc in VIRT_CALLS:name='virtual UI text write'
 if name is None:return
 if name.startswith('0x25da'):raise AssertionError(('IL null/bounds path',hex(pc)))
 if name=='0x25d980': val=0
 elif name=='Time.get_frameCount':val=state['frame']
 elif name=='PlayerPrefs.GetInt':
  if state.get('fixture')=='bank':
   val=1001+len(state['reads']);state['reads'].append(val)
  else:raise AssertionError(('unexpected GetInt',name,hex(pc)))
 elif name=='PlayerPrefs.SetInt':val=0;state['writes'].append([hex(pc),RR(UC_ARM_REG_R1)])
 elif name=='dengji.tis':val=0;state['rewards'].append(RR(UC_ARM_REG_R1))
 elif name=='RawImage.set_texture':val=0;state['images']+=1
 elif name in ('Int32.ToString','String.Concat','Single.ToString'):val=D
 elif name in ('virtual UI text write','deswens.add'):val=0
 else:raise AssertionError(('unhandled stub',hex(pc),name))
 WR(UC_ARM_REG_R0,val);WR(UC_ARM_REG_LR,pc+4);WR(UC_ARM_REG_PC,pc+4)
u.hook_add(UC_HOOK_CODE,hook)
def run(n,r1=0,r2=0):
 global callsN
 callsN+=1
 regs=[UC_ARM_REG_R4,UC_ARM_REG_R5,UC_ARM_REG_R6,UC_ARM_REG_R7,UC_ARM_REG_R8,UC_ARM_REG_R9,UC_ARM_REG_R10,UC_ARM_REG_R11]
 for j,i in enumerate(regs):WR(i,0x3000+j)
 for i,v in [(UC_ARM_REG_SP,SP),(UC_ARM_REG_LR,STOP),(UC_ARM_REG_R0,O),(UC_ARM_REG_R1,r1),(UC_ARM_REG_R2,r2),(UC_ARM_REG_R3,0)]:WR(i,v)
 u.emu_start(byname[n][1],STOP,count=30000)
 assert RR(UC_ARM_REG_PC)==STOP,(n,hex(RR(UC_ARM_REG_PC)))
 assert RR(UC_ARM_REG_SP)==SP and all(RR(i)==0x3000+j for j,i in enumerate(regs))
def reset_state(typ):
 state.clear();state.update(fixture=typ,reads=[],writes=[],rewards=[],images=0,frame=0)
def restore():
 for i in range(7):
  a=ARR+i*0x100;W(O+0x30+4*i,a);W(a+0xc,4)
  for j in range(4):W(a+0x10+4*j,0xcaff)
def snapshot():
 return [R(ARR+i*0x100+0x10+4*j) for i in range(7) for j in range(4)]
reset_state('bank');restore();run('itemss.Start')
assert len(state['reads'])==28 and snapshot()==list(range(1001,1029)) and state['writes']==[]
bankTests=0
for bank in range(7):
 for slot in range(4):
  reset_state('bank');restore();W(O+0x4c,bank);before=snapshot();value=2000+4*bank+slot
  run('itemss.scc',slot,value)
  want=before[:];want[4*bank+slot]=value
  assert snapshot()==want and len(state['writes'])==1 and state['writes'][0][1]==value
  bankTests+=1
for bank in (7,8,0xffffffff):
 reset_state('bank');restore();W(O+0x4c,bank);before=snapshot();run('itemss.scc',1,222);assert before==snapshot() and state['writes']==[]
def setup_rank(x,prev,rank):
 W(O+0xc,ARR);W(ARR+0xc,104)
 for i in range(104):W(ARR+0x10+4*i,D)
 W(O+0x10,ARR+0x400);W(ARR+0x40c,2);W(ARR+0x410,UI);W(ARR+0x414,UI)
 W(O+0x1c,UI);W(O+0x20,rank);F(O+0x14,x);F(O+0x18,prev)
rankTests=0
for frame in (9,10,11,20):
 for v in (0,10,19999,20000,20001,39999,40000,40001,100000,2060001):
  for prior in (v,float(v)-1):
   for lvl in (0,1,2):
    reset_state('rank');setup_rank(v,prior,lvl);state['frame']=frame;run('dengji.Update')
    expectedReward=[lvl+1] if frame%10==0 and prior!=v and (lvl+1)*20000<v and lvl+1<=103 else []
    expectedLvl=expectedReward[0] if expectedReward else lvl
    if state['rewards']!=expectedReward or R(O+0x20)!=expectedLvl or [x[1] for x in state['writes']]!=expectedReward:raise AssertionError(('matrix',frame,v,prior,lvl,state,R(O+0x20),expectedReward))
    rankTests+=1
reset_state('rank');setup_rank(100000,0,0)
seq=[]
for frame,score in [(10,100000),(20,100000),(30,100000),(40,100001)]:
 state['frame']=frame;F(O+0x14,score);state['rewards']=[];run('dengji.Update');seq.append([frame,score,R(O+0x20),state['rewards']])
assert [x[2] for x in seq]==[1,1,1,2]
print(json.dumps(dict(engine=__import__('unicorn').__version__,hashes=dig,total_runs=callsN,restore_reads=28,bank_single_write_tests=bankTests,invalid_bank_no_write=3,rank_matrix=rankTests,followup=seq)))
```

</details>

The threshold/award oracle is independently stated in the fixture; the executable span, not a Python translation, produces the actual result. This finite matrix is not an exhaustive numeric proof. The large score jump is a deliberately constructed edge case; if such jumps never occur naturally the user-visible severity may be negligible.
