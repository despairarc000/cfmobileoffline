#!/usr/bin/env python3
"""Independent AArch32 Unicorn cross-check of a small, exact, offline game candidate.
No game execution, package generation, installs, network, or source mutation.
Use --input-stdin for connector-fed exact original windows or --elf with pinned git objects.
"""
import argparse, base64, hashlib, itertools, json, struct, subprocess, sys
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE, UC_HOOK_MEM_WRITE, UC_PROT_ALL
from unicorn import __version__ as unicorn_version
import unicorn.arm_const as A

SHA=lambda b:hashlib.sha256(b).hexdigest()
def ok(c,msg):
    if not c: raise ValueError(msg)
def word(n):return struct.pack('<I',n&0xffffffff)
def u32(b):return int.from_bytes(b,'little')
def branch(src,dst,link):
    delta=dst-(src+8)
    ok(delta%4==0 and -(1<<25)<=delta<(1<<25),'branch reach')
    return word(0xea000000+(0x01000000 if link else 0)+((delta>>2)&0xffffff))
REG=[getattr(A,'UC_ARM_REG_R%d'%i) for i in range(13)]+[A.UC_ARM_REG_SP,A.UC_ARM_REG_LR,A.UC_ARM_REG_PC]
FREG=[getattr(A,'UC_ARM_REG_D%d'%i) for i in range(32)]
ENDMASK=0xf80f0000
OLD='ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e'
NORM='ecebf47f21458ce8d4c466fb64708cd4e8674e94'
DIAG='72b7b400072fb728cbd4b763713f381219538173'
SPAWN='f3e94fe119c63a3f72dfd44dc4bb66cc9f342f49'
DEATH='c342c3e10d576f370d0757e0d8d750069b3e9f3e'
REFS={'normal':(NORM,'manifest.json'),'diag':(DIAG,'manifest.json'),'spawn':(SPAWN,'spawn_manifest.json'),'death':(DEATH,'manifest.json')}
WINDOWS=[[5221140,5221848,"284f6bedfef3ac59ce12580a202bfdbb5709209dbf725f9b5d408f1caf820886"],[5891000,5892076,"8db42496a94dac373c05b9ac363b64ce75dab9e9c8a787c9b34976a56792104f"],[8426488,8426660,"0b5dd9d5daa1f6898095cd3408cee8e9b91ec91f960fd8f1c41229e898605e77"]]
HEXHASH={"normal":"258166d57ae5f35f4dd4bfc3dbdf9d33885720730b6ee4675268fafc72090eeb","diag":"9a37c5dbec50a27b52218ddaaf32a438a71a71e8e4af69407e287690c268150c","spawn":"7cf5a0a9e13c3874d43088305f3a1dcd15f44dff60746590746393841f7fbdf6","death":"4bfa171180f39db6d830c266535469db0cb9c5733037de12e32bae4f0776a290"}
RX=0x1081000; HPS=0x8093f8; HPSSITE=0x809420
SIDES=((0x59e6b0,0x59e6c8,0x4fb550),(0x59e74c,0x59e764,0x4fb774))
def validate(x):
    w={int(k):base64.b64decode(v,validate=True) for k,v in x['windows'].items()}
    for a,e,h in WINDOWS:
        ok(a in w and e-a==len(w[a]) and SHA(w[a])==h,'original source window %x'%a)
    m={}
    for k,h in HEXHASH.items():
        val=x['manifests'][k];ok(SHA(val.encode('utf-8'))==h,'unrecognized '+k+' manifest')
        m[k]=json.loads(val)
    return w,m
def original(w,addr,n):
    s=[v[addr-a:addr-a+n] for a,v in w.items() if a<=addr and addr+n<=a+len(v)]
    ok(len(s)==1,'original window mapping');return s[0]
def specs(man):
    # Require the normal-speed baseline. Stationary is an independently identified incompatible allocation.
    d=man['death'];row={'name':'lethal_owner','entry':d['entry'],'entry_original_sha256':d['displaced_sha256'],'entry_branch_sha256':d['branch_sha256'],'slot_rva':d['slot_rva'],'slot_offset':d['slot_offset'],'capacity':d['limit_exclusive']-d['slot_rva'],'payload_hex':d['guard_hex'],'payload_sha256':d['guard_sha256']};return man['spawn']['patches']+[row]
def intervals(rows,rx):
    result=[]
    for p in rows:
        a=p['slot_rva'];end=a+p['capacity'];data=bytes.fromhex(p['payload_hex'])
        ok(a==rx+p['slot_offset'] and rx<=a<end<=rx+4096 and 0<len(data)<=p['capacity'] and SHA(data)==p['payload_sha256'],'slot/size/digest '+p['name'])
        ok(all(end<=b or e<=a for b,e,n in result),'overlapping declared slot '+p['name'])
        result.append((a,end,p['name']))
    return result

class Sim:
    def __init__(self,bias,w,rows):
        self.b=bias;self.mu=Uc(UC_ARCH_ARM,UC_MODE_ARM);self.mapped=set()
        off=0x2200000+bias
        for i,name in enumerate('td other mode tdG tdC tdS mG mC mS hit hp neutral list array actorHandle hpHandle tdHandle stackTop stop'.split()):setattr(self,name,off+i*0x4000)
        self.sp=self.stackTop+0x810;self.rwi=0
        self.fill(self.stackTop,b'\0'*0x2000);self.fill(self.stop,b'\0'*8)
        self.native={}
        for a,d in w.items():self.fill(a+bias,d)
        for p in rows:
            src=p['entry'];prior=original(w,src,4);ok(SHA(prior)==p['entry_original_sha256'],'displaced digest')
            link=bool(p.get('entry_link',False));op=branch(src,p['slot_rva'],link);ok(SHA(op)==p['entry_branch_sha256'],'transfer digest')
            self.native[src]=(prior,op);self.fill(p['slot_rva']+bias,bytes.fromhex(p['payload_hex']))
        for e,site,callee in SIDES:self.fill(callee+bias,b'\0'*4)
        self.mu.hook_add(UC_HOOK_CODE,self.code);self.mu.hook_add(UC_HOOK_MEM_WRITE,self.wrote)
        self.stops={};self.writes=[];self.seen=[];self.reached=None
    def fill(self,a,x):
        if not x:return
        for p in range(a&~4095,((a+len(x)-1)&~4095)+1,4096):
            if p not in self.mapped:self.mu.mem_map(p,4096,UC_PROT_ALL);self.mapped.add(p)
        self.mu.mem_write(a,x)
    def put(self,a,n,width=4):self.fill(a,word(n)[:width])
    def get(self,a,width=4):return u32(bytes(self.mu.mem_read(a,width)))
    def code(self,uc,pc,size,user):
        if pc in self.stops:self.reached=pc;uc.emu_stop()
        elif self.trace:self.seen.append(pc)
    def wrote(self,uc,mode,addr,width,value,user):self.writes.append((addr,width,value&((1<<(8*width))-1)))
    def run(self,pc,stops,regs,flags=0xb80a0000,trace=False):
        self.stops=set(stops);self.reached=None;self.writes=[];self.seen=[];self.trace=trace
        self.mu.reg_write(A.UC_ARM_REG_CPSR,0x10|flags)
        for i in range(15):self.mu.reg_write(REG[i],regs[i]&0xffffffff)
        self.mu.reg_write(A.UC_ARM_REG_FPSCR,0x01000000)
        for i,reg in enumerate(FREG):self.mu.reg_write(reg,0x3ff0000000000000+171*i)
        self.mu.emu_start(pc,0,count=500);ok(self.reached is not None,'no expected return at %08x'%pc)
        return ([self.mu.reg_read(r) for r in REG],self.mu.reg_read(A.UC_ARM_REG_CPSR)&ENDMASK,
                [self.mu.reg_read(r) for r in FREG],self.mu.reg_read(A.UC_ARM_REG_FPSCR))
    def toggle(self,candidate):
        for site,pair in self.native.items():self.fill(self.b+site,pair[int(candidate)])
        self.mu.ctl_remove_cache(self.b+0x59e000,self.b+0x59f000);self.mu.ctl_remove_cache(self.b+0x809000,self.b+0x80a000)
    def context(self,kw):
        b=self.b;put=self.put
        for ptr,pointee in [(b+0xff09fc,self.tdG),(self.tdG,self.tdC),(self.tdC+0x5c,self.tdS),(self.tdS,self.other if kw.get('foreign') else self.td),(b+0xff2068,self.mG),(self.mG,self.mC),(self.mC+0x5c,self.mS),(self.mS,self.mode)]:
            put(ptr,pointee)
        put(b+0x1001500,kw.get('tdinit',1),1);put(b+0x1001e32,kw.get('stinit',1),1)
        for off,key,value in [(0x9c,'kes',0),(0xa4,'jm',0),(0xb9,'jiess',0),(0xbb,'cleanup',0)]:put(self.td+off,kw.get(key,value),1)
        put(self.mode+0x10,kw.get('mode',1));put(self.mode+0xc,kw.get('modejm',0),1)
        for o,addr in [('lostTDGOT',b+0xff09fc),('lostTDSingleton',self.tdS),('lostSttGOT',b+0xff2068),('lostSttSingleton',self.mS)]:
            if kw.get(o):put(addr,0)
        self.put(self.td+8,0 if kw.get('tdhandle0') else self.tdHandle)
        self.put(self.hit+8,0 if kw.get('hithandle0') else self.actorHandle)
        self.put(self.hp+8,0 if kw.get('hphandle0') else self.hpHandle)
        self.put(self.td+0x5c,0 if kw.get('statsMissing') else self.list)
        self.put(self.list+0x1c,0 if kw.get('arrayMissing') else self.array)
        self.put(self.array+0xc,kw.get('rosters',16))
    def regset(self):
        r=[(0x22334451+i*0x10301+self.b)&0xffffffff for i in range(16)]
        r[13]=self.sp;r[14]=self.stop;return r

def run_spawn(sim,side,kw,eligible,flag):
    prefix,site,callee=SIDES[side];b=sim.b;sim.context(kw)
    r=sim.regset();r[5]=sim.td;r[6]=11;r[8]=27;r[4]=9
    at=prefix
    if kw.get('badR0') or kw.get('badR7'):at=site;r[0]=sim.other if kw.get('badR0') else sim.td;r[1]=11;r[2]=27;r[3]=9;r[7]=1 if kw.get('badR7') else 0
    res=[]
    # Both runs use an unchanged real retirement prefix (or explicit malformed-at-site fixtures).
    for patched in (False,True):
        sim.toggle(patched);out=sim.run(b+at,{b+site+4,b+callee},r,flag);ww=sim.writes[:]
        ok(all((sim.sp-16<=a and a+l<=sim.sp) or (at==prefix and a==sim.sp and l==4 and v==0) for a,l,v in ww),'spawn write outside scratch/stock outgoing arg')
        res.append(out)
    old,new=res
    ok(old[0][15]==b+callee and new[0][15]==(b+site+4 if eligible else b+callee),'wrong spawn branch')
    ok(old[0][:15]==new[0][:15] and old[1:]==new[1:] and old[1]==flag&ENDMASK and old[0][14]==b+site+4,'spawn damaged ABI, FPU or LR')
    if at==prefix:ok(new[0][:4]==[sim.td,11,27,9] and new[0][7]==0,'lost stock args/return')
    return eligible

def hpstate(s):return (s.get(s.hp+0xc),s.get(s.hp+0x10,1),s.get(s.hp+0x11,1),s.get(s.hp+0x12,1),s.get(s.hp+0x38))
def setup_hp(s,k):
    s.context(k);s.put(s.hit+0xc,s.hp);s.put(s.hit+0x10,k.get('head',0),1);s.put(s.hp+0x20,s.other if k.get('wrongOwner') else s.td)
    s.put(s.hp+0xc,k['hp']);s.put(s.hp+0x10,k.get('over',0),1);s.put(s.hp+0x11,k.get('oldhead',0),1);s.put(s.hp+0x12,k.get('oldby',0),1);s.put(s.hp+0x38,k.get('oldid',8))
def run_hps(s,k,candidate):
    # Run complete original method incl prologue and normal return, with only its first store site patched.
    s.toggle(candidate);setup_hp(s,k);before=hpstate(s);r=s.regset();r[0]=s.hit;r[1]=k['amount'];r[2]=k.get('by',0);r[3]=k.get('newid',4)
    out=s.run(s.b+HPS,{s.stop},r,k.get('flag',0x98030000))
    ok(out[0][4:12]==r[4:12] and out[0][13]==s.sp,'death return did not preserve callee-saved state')
    ok(out[2]==[0x3ff0000000000000+171*i for i in range(32)] and out[3]==0x01000000,'death FPU changed')
    writes=[(a,n,v) for a,n,v in s.writes if not (s.sp-112<=a and a+n<=s.sp)]
    return before,hpstate(s),writes,out
def run(inputs):
    w,m=validate(inputs); rows=specs(m);normal=intervals(m['normal']['patches']+rows,RX)
    diag_conflicts=sorted((p['name'],q['name']) for p in m['diag']['patches'] for q in rows if p['slot_rva']<q['slot_rva']+q['capacity'] and q['slot_rva']<p['slot_rva']+p['capacity'])
    flags=[0,0xf80f0000,0x78050000,0xa00a0000];tot={};summary=[]
    def inc(k,n=1):tot[k]=tot.get(k,0)+n
    for b in [0,0x30000000]:
        s=Sim(b,w,rows)
        for side,flag in itertools.product([0,1],flags):
            for latch in [0,1,2,255]:
                for extra in [{},{'jm':1},{'jiess':1},{'cleanup':1},{'modejm':1},{'mode':7},{'mode':8},{'tdinit':0},{'stinit':0},{'foreign':True},{'lostTDGOT':1},{'lostSttGOT':1},{'lostTDSingleton':1},{'lostSttSingleton':1},{'badR7':1},{'badR0':1}]:
                    expected=(latch==1 and not extra)
                    run_spawn(s,side,{'kes':latch,**extra},expected,flag);inc('spawn_skip' if expected else 'spawn_unchanged')
            # Same retired AIHP, fresh *distinct* manager now active -> no suppression. Old TD remains valid and latched; only current singleton changed.
            run_spawn(s,side,{'kes':1,'foreign':True},False,flag);inc('different_manager_preserved')
        # A real, archived TD.jies latch store is composed with the late-retirement shape. It does not prove callback delivery, elapsed seconds, or scene progression.
        s.context({});r=s.regset();r[4]=s.td
        s.run(b+0x4fab6c,{b+0x4fab74},r)
        ok(s.get(s.td+0x9c,1)==1 and s.get(s.td+0xb9,1)==0,'stock timed latch wrong')
        timed=s.get(s.td+0x9c,1)
        for side in [0,1]:
            run_spawn(s,side,{'kes':timed},True,flags[side]);inc('actualStoreThenLateCallback')
        for hp,amount,head,by,over in itertools.product([-12,0,1,90],[-2,0,1,30,150],[0,1],[0,1],[0,1]):
            k={'hp':hp,'amount':amount,'head':head,'by':by,'over':over}
            # Valid source fields/owners only. Clamp/fallback is never invented for malformed state.
            baseline=run_hps(s,k,False);candidate=run_hps(s,k,True)
            sup=hp<=0 and amount>0
            check_hit(s,baseline,candidate,sup,k);inc('dead_positive_preserved' if sup else 'other_hit_unchanged')
        for patch in [{'mode':7},{'mode':8},{'modejm':1},{'jm':1},{'jiess':1},{'cleanup':1},{'foreign':1},{'tdinit':0},{'stinit':0},{'oldid':-1},{'newid':-1},{'newid':16},{'oldid':16},{'oldhead':2},{'oldby':2},{'over':2},{'by':2},{'head':2},{'tdhandle0':1},{'hphandle0':1},{'hithandle0':1},{'statsMissing':1},{'arrayMissing':1},{'rosters':0},{'wrongOwner':1}]:
            k={'hp':0,'amount':2,'by':1,'head':1,**patch};check_hit(s,run_hps(s,k,False),run_hps(s,k,True),False,k);inc('invalid_scope_fallback')
        for latch in (1,2,255):
            for phase in (0,1):
                k={'kes':latch,'hp':0,'amount':3,'over':phase,'by':1,'newid':999,'oldid':999}
                check_hit(s,run_hps(s,k,False),run_hps(s,k,True),True,k)
                inc('deathGuardIgnoresTimedEndOrUnknownLatch')
        for identity in [(999,999),(999,4),(7,999)]:
            for statsmissing in [False,True]:
                k={'hp':0,'amount':1,'newid':identity[1],'oldid':identity[0],'statsMissing':statsmissing}
                yes=not statsmissing or identity==(999,999)
                check_hit(s,run_hps(s,k,False),run_hps(s,k,True),yes,k);inc('sentinel_checks')
        # Cross-event histories carry previous state into the next invocation; the original actor's score latch is represented, not simulated as an actual score callback.
        for side,order,endpoint in itertools.product([0,1],['pre-latch','post-latch'],[0,1]):
            for patched in (False,True):
                k={'hp':5,'amount':5,'newid':6,'oldid':8,'head':0,'by':1}
                before,first,_,_=run_hps(s,k,patched)
                ok(first==(0,0,0,1,6),'first lethal hit changed')
                second={'hp':first[0],'amount':3,'newid':3,'oldid':first[4],'head':1,'by':0,'oldhead':first[2],'oldby':first[3],'over':int(order=='post-latch')}
                _,n,_,_=run_hps(s,second,patched)
                ok((n[4],n[2],n[3])==((6,0,1) if patched else (3,1,0)),'cross-event attribution mismatch')
            run_spawn(s,side,{'kes':endpoint},endpoint==1,flags[side]);inc('two_hits_then_respawn_decisions')
    return {'emulator':'Unicorn '+unicorn_version+' ARM/A32','biases':['0x0','0x30000000'],'counts':tot,'normalSlotsDisjoint':True,'stationaryDeclaredCapacityConflicts':diag_conflicts,'realAndroid':False,'proofBoundary':'Exact local method slices, authored candidate words, supplied engine state. No device, caller frequency, in-game credit, score routine, final result or map load observed.'}
def check_hit(s,old,new,expected_suppression,k):
    before,after,writes,out=new
    if expected_suppression:ok(after==before and writes==[],'postlethal write not prevented: '+str(k))
    else:ok(after==old[1] and writes==old[2] and out==old[3],'stock fallback or first lethal diverged: '+str(k))
def data_from_elf(path):
    raw=open(path,'rb').read();ok(len(raw)==16776768 and SHA(raw)==OLD,'wrong exact ARM32 original')
    off=struct.unpack_from('<I',raw,28)[0];ent,num=struct.unpack_from('<HH',raw,42)
    ok(ent==32 and off+ent*num<=len(raw),'bad PHDR')
    p=[struct.unpack_from('<8I',raw,off+i*ent) for i in range(num)];w={}
    for a,e,h in WINDOWS:
        match=[v for v in p if v[0]==1 and v[6]&1 and v[2]<=a<e<=v[2]+v[4] and v[1]+v[4]<=len(raw)]
        ok(len(match)==1,'ELF window not mapped');v=match[0];w[str(a)]=base64.b64encode(raw[v[1]+a-v[2]:v[1]+e-v[2]]).decode()
    m={k:subprocess.check_output(['git','show',r+':implementation/'+name]).decode() for k,(r,name) in REFS.items()};return {'windows':w,'manifests':m}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);grp=p.add_mutually_exclusive_group(required=True);grp.add_argument('--input-stdin',action='store_true');grp.add_argument('--elf');args=p.parse_args()
    print(json.dumps(run(json.load(sys.stdin) if args.input_stdin else data_from_elf(args.elf)),indent=2,sort_keys=True))
