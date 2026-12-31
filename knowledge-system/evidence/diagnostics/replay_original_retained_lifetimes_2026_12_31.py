#!/usr/bin/env python3
"""Original offline-game retained-actor lifecycle replay, analysis only.
No game, patches, APKs, network or deployment. Requires capstone and unicorn.
Only bounded exact original RX windows, initialized metadata and explicit engine mocks.
"""
import argparse,base64,hashlib,itertools,json,struct,re,sys
from collections import Counter
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_HOOK_CODE,UC_HOOK_MEM_WRITE,UC_PROT_ALL
import unicorn.arm_const as A
from unicorn import __version__ as UNICORN_VERSION

WINDOWS=[["grAI.oves",13544816,13546216,"42e43374b866d65f99df04ed788ef567b5e8897bf75cb4db69ebd0e44da965cc"],["grAI.rell",13546340,13546872,"219941dd68b8d47ebb9a10e7bf1ba3532e3b2e1837b322cbab970ca633bcc2cf"],["dai.Update",10428212,10428764,"b15381ee90f5224d200b70fbab7647b0ddbb438f22706dd772f900bef4063fef"],["dai.fuset",13528244,13529564,"265835338a22b506d4052e0433e32ead17dbe70724902045cb2fb1723033291b"],["dai.dus",13527880,13528120,"07236840d41aa950930918a0281facdbabc7462b68a4eccfeea18a55c7671963"],["dai.OnTriggerStay",10432644,10432924,"cfc6df6d2ebc716bf9638a8ba210f52e0e7626db4ab4cd331d783b4188b552ee"],["dai.OnTriggerEnter",10432460,10432644,"306470a61a05b56056c3282d6fe11ea40decbb6c382738a284f31b96709a0db1"]]
NATIVE="ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e"
sha=lambda b:hashlib.sha256(b).hexdigest()
u32=lambda b:int.from_bytes(b,"little")
word=lambda v:struct.pack("<I",v&0xffffffff)
fword=lambda v:u32(struct.pack("<f",v))
flt=lambda v:struct.unpack("<f",word(v))[0]
R=[getattr(A,"UC_ARM_REG_R%d"%i) for i in range(13)]
M={n:a for n,a,e,h in WINDOWS}
def ok(x,msg):
    if not x:raise AssertionError(msg)
def validate(rows):
    d={}
    for n,s,e,h in WINDOWS:
        raw=rows[n]
        ok(len(raw)==e-s and sha(raw)==h,"window mismatch "+n)
        d[n]=raw
    return d

class Sim:
    def __init__(self,bias,windows):
        self.b=bias;self.u=Uc(UC_ARCH_ARM,UC_MODE_ARM);self.pages=set();self.events=[];self.writes=[];self.running=False
        self.base=0x04000000+bias;self.bump=self.base
        self.stop=self.new();self.sp=self.new(0x4000)+0x2000
        self.tag=self.new();self.other=self.new();self.waitobj=self.new()
        self.marker_ids=[];self.actual_pos=[];self.clock=0;self.rng=0
        self.meta={}
        dis=Cs(CS_ARCH_ARM,CS_MODE_ARM);dis.skipdata=True
        for n,s,e,h in WINDOWS:
            b=windows[n];self.fill(bias+s,b)
            ins=list(dis.disasm(b,s))
            # Every selected method has this native cached metadata-init guard. The
            # fixture is steady-state: ensure the byte is 1, and supply only the
            # position-independent literal cells needed by the original body.
            load=next(i for i in ins[:9] if i.mnemonic=="ldr" and "[pc," in i.op_str)
            reg,imm=re.match(r"(r\d+), \[pc, #0x([0-9a-f]+)\]",load.op_str).groups()
            disp=u32(b[load.address+8+int(imm,16)-s:load.address+12+int(imm,16)-s])
            add=next(i for i in ins[:12] if i.mnemonic=="add" and i.op_str==f"{reg}, pc, {reg}")
            self.put(self.b+add.address+8+disp,1,1)
            for k,i in enumerate(ins):
                if i.mnemonic!="ldr":continue
                m=re.fullmatch(r"(r\d+), \[pc, #0x([0-9a-f]+)\]",i.op_str)
                if not m:continue
                rr,im=m.groups();p=i.address+8+int(im,16)-s
                if p<0 or p+4>len(b):continue
                v=u32(b[p:p+4])
                for j in ins[k+1:k+8]:
                    if j.mnemonic.startswith("ldr") and re.search(r"\[pc, "+rr+r"\]",j.op_str):
                        got=(self.b+j.address+8+v)&0xffffffff
                        if got not in self.meta:
                            self.meta[got]=self.new()
                            self.put(got,self.meta[got]);self.put(self.meta[got],self.tag)
                        break
        self.actor={};self.manager_by_actor={};self.collider=self.new()
        self.calls={0x6a3b5c,0x5706b4,0x582694,0x9a87f8,0x583ea0,0x25da54,0x439994,
          0xcae6c0,0x570184,0x5748c0,0x432328,0x432400,0x4326f0,0x4327d8,0x5701d4,0x6a9728,
          0x56a6c0,0xccda7c,0x574a08,0xcb3f5c,0x41f964,0xcc0ec0,0x431678,0x9f215c,0x9f221c,0x9f1dfc,0xcc5a74,
          0x25da5c,0x25da80,0x25da30,0x769c94}
        for call in self.calls:self.fill(self.b+call,word(0xe12fff1e))
        self.u.hook_add(UC_HOOK_CODE,self.code);self.u.hook_add(UC_HOOK_MEM_WRITE,self.wrote)
    def fill(self,a,b):
        for p in range(a&~4095,(a+len(b)+4095)&~4095,4096):
            if p not in self.pages:self.u.mem_map(p,4096,UC_PROT_ALL);self.pages.add(p)
        self.u.mem_write(a,b)
    def new(self,n=0x1000):
        a=self.bump;self.bump+=n
        self.fill(a,b"\0"*n);return a
    def put(self,a,v,n=4):self.fill(a,word(v)[:n])
    def get(self,a,n=4):return u32(self.u.mem_read(a,n))
    def wrote(self,uc,access,addr,n,val,ud):
        if self.running and not (self.sp-512<=addr<self.sp+16):
            self.writes.append((addr,n,val&((1<<(8*n))-1)))
    def code(self,uc,pc,size,ud):
        if pc==self.stop:uc.emu_stop();return
        a=pc-self.b
        if a not in self.calls:
            ok(any(s<=a<e for _,s,e,_ in WINDOWS),"unexpected instruction %x"%a)
            return
        arg=[uc.reg_read(r) for r in R[:4]]
        ret=0;self.events.append((a,*arg))
        if a in [0x25da5c,0x25da80,0x25da30,0x769c94]:
            raise AssertionError("unexpected null/bounds helper %x"%a)
        if a==0x6a3b5c:ret=arg[0] # collider -> tagged fixture object
        if a==0x5706b4:ret=self.tag if self.match else self.other
        if a==0x9a87f8:ret=int(arg[0]==arg[1])
        if a==0x25da54:ret=self.waitobj
        if a==0x5701d4:ret=arg[0] # actor game object, explicit fixture alias
        if a==0x6a9728:
            ret=self.actor.get(arg[0],self.comp_by_clone.get(arg[0],0))
            ok(ret!=0,"unexpected GetComponent target %x"%arg[0])
        if a in [0x570184,0x5748c0]:ret=arg[0] # component/GameObject transform alias for fixture
        if a==0x432328:self.fill(arg[0],word(self.get(arg[1]+0x80))+word(0)+word(0))
        if a==0x4326f0:self.fill(arg[0],word(0)+word(0)+word(0)+word(fword(1.0)))
        if a==0x432400:self.actual_pos.append((arg[0],arg[1]))
        if a==0x431678:ret=self.clock
        if a==0x41f964:
            lo,hi=arg[:2]
            ok(lo<=hi,"negative interval not exercised")
            ret=lo if hi==lo else lo+(self.rng%(hi-lo))
        if a in [0x9f215c,0x9f221c,0x9f1dfc]:
            pass # decision/presentation boundaries; never execute action logic
        uc.reg_write(R[0],ret)
        uc.reg_write(A.UC_ARM_REG_PC,uc.reg_read(A.UC_ARM_REG_LR))
    def setup_dai(self,hp=100.,fus=0,du=0,run=0):
        a,h,ag,anim,fx,markers,marker,audio,manager=[self.new() for _ in range(9)]
        self.actor[a]=ag;self.manager_by_actor[a]=manager
        for off,v in [(0xc,ag),(0x14,anim),(0x24,manager),(0x30,h),(0x38,markers),(0x44,audio),(0x50,fx)]:self.put(a+off,v)
        for off,v in [(0x34,fus),(0x36,run),(0x55,du),(0x54,1)]:self.put(a+off,v,1)
        self.put(h+0xc,fword(hp));self.put(markers+0xc,1);self.put(markers+0x10,marker);self.put(marker+0x80,0x111)
        self.put(fx+0xc,0)
        return a,h,ag
    def setup_ffa(self,n):
        a,ag,anim,clone,item,root,arr,col,enemy=[self.new() for _ in range(9)]
        self.comp_by_clone[clone]=item;self.put(item+0x1c,23);self.put(item+0x18,self.new())
        for off,v in [(0xc,ag),(0x10,anim),(0x2c,2),(0x34,clone),(0x40,enemy),(0x44,0),(0x60,enemy),(0x70,root),(0x74,col)]:self.put(a+off,v)
        for off,v in [(0x24,1),(0x25,1),(0x26,1),(0x27,1),(0x3c,0),(0x54,1),(0x55,1)]:self.put(a+off,v,1)
        self.put(root+0xc,n);self.put(root+8,arr);self.put(arr+0xc,n)
        for i in range(n):
            marker=self.new();self.put(arr+0x10+4*i,marker);self.put(marker+0x80,i)
        return a
    def iterator(self,a,state=0):
        it=self.new();self.put(it+8,state);self.put(it+0x10,a);return it
    def run(self,n,p,arg1=0,match=True):
        self.match=match;self.events=[];self.writes=[];self.actual_pos=[]
        self.comp_by_clone=getattr(self,"comp_by_clone",{})
        regs=[0x22220100+i for i in range(13)];regs[0]=p;regs[1]=arg1
        self.u.reg_write(A.UC_ARM_REG_CPSR,0x10)
        self.u.reg_write(A.UC_ARM_REG_FPEXC,0x40000000)
        self.u.reg_write(A.UC_ARM_REG_FPSCR,0)
        for r,v in zip(R,regs):self.u.reg_write(r,v)
        self.u.reg_write(A.UC_ARM_REG_SP,self.sp);self.u.reg_write(A.UC_ARM_REG_LR,self.stop)
        self.running=True
        try:self.u.emu_start(self.b+M[n],0,count=2000)
        finally:self.running=False
        ok(self.u.reg_read(A.UC_ARM_REG_PC)==self.stop,"no method return "+n)
        ok(self.u.reg_read(A.UC_ARM_REG_SP)==self.sp and all(self.u.reg_read(R[i])==regs[i] for i in range(4,12)),"ABI callee-saved")
        return self.u.reg_read(R[0])
    def isevent(self,a):return sum(x[0]==a for x in self.events)
    def step_stay(self,a,match=True):
        self.run("dai.OnTriggerStay",a,self.collider,match)
        return self.isevent(0x583ea0)
    def step_enter(self,a,match=True):self.run("dai.OnTriggerEnter",a,self.collider,match)
    def hp(self,h):return flt(self.get(h+0xc))
    def start_dus(self,a):
        it=self.iterator(a);ok(self.run("dai.dus",it)==1,"dus yield")
        ok(self.get(it+8)==1 and any(e[0]==0x439994 and flt(e[2])==1.5 for e in self.events),"dus delay")
        return it
    def resume_dus(self,it):
        ok(self.run("dai.dus",it)==0,"dus completion")
        ok(self.get(it+8)==0xffffffff,"dus state")
    def start_fuset(self,a,side):
        it=self.iterator(a)
        ok(self.run("dai.fuset",it,match=side)==1 and self.get(it+8)==1,"fuset initial wait")
        ok(any(e[0]==0x439994 and flt(e[2])==2.0 for e in self.events),"fuset delay")
        mgr=self.manager_by_actor[a]
        ok((self.get(mgr+0x5c),self.get(mgr+0x60))==((0,1) if side else (1,0)),"one original side score increment")
        ok(self.get(a+0x36,1)==0,"fuset clears run before wait")
        return it
    def revive_dai(self,a,it):
        ok(self.run("dai.fuset",it)==0,"fuset continuation")
        ok(self.get(a+0x34,1)==0,"fuset reset latch")
        ok(self.hp(self.get(a+0x30))==100.,"fuset reset health")
    def revive_ffa(self,a,n,rng):
        self.rng=rng;it=self.iterator(a,1)
        ok(self.run("grAI.oves",it)==1,"oves yield")
        call=[e for e in self.events if e[0]==0x41f964]
        ok(len(call)==1 and call[0][1:3]==(0,n-1),"original RNG bound")
        idx=self.actual_pos[0][1];ok(idx==0 if n==1 else idx==rng%(n-1),"marker choice")
        ok(self.get(a+0x24,1)==self.get(a+0x54,1)==0,"target reset")
        ok(self.get(a+0x26,1)==1 and self.get(a+0x44)==0,"pre-reactivation state")
        ok(self.run("grAI.oves",it)==0,"oves completion")
        ok(self.get(a+0x26,1)==0 and self.get(a+0x44)==100,"FFA fresh HP")
        return idx

def execute(windows):
    totals=Counter();samples={}
    for bias in (0,0x30000000):
        s=Sim(bias,windows);s.comp_by_clone={}
        # Exact trigger dispatch + actual iterator entry and resumption. Multiple
        # delivered pending callbacks are a fixture schedule, not Unity proof.
        for hp,fus in itertools.product((0.,100.),(0,1)):
            a,h,ag=s.setup_dai(hp,fus);other,oh,_=s.setup_dai(100.,0)
            ok(s.step_stay(a,False)==0 and s.get(a+0x55,1)==0,"wrong tag")
            ok(s.step_stay(a)==1,"initial stay")
            first=s.start_dus(a)
            ok(s.step_stay(a)==0,"du blocks duplicate same overlap")
            s.step_enter(a,False);ok(s.step_stay(a)==0,"foreign enter unchanged")
            s.step_enter(a);ok(s.get(a+0x55,1)==0,"matching re-entry clears du")
            ok(s.step_stay(a)==1,"re-entry admits second callback")
            second=s.start_dus(a)
            s.resume_dus(first);ok(s.hp(h)==hp-15 and s.get(a+0x55,1)==0,"first prior completion clears shared du")
            ok(s.get(second+8)==1,"second still pending")
            ok(s.step_stay(a)==1,"third while second pending")
            third=s.start_dus(a)
            s.resume_dus(second);s.resume_dus(third)
            ok(s.hp(h)==hp-45 and s.hp(oh)==100.,"three delivered effects, unrelated unaffected")
            totals["reentry_overlap_histories"]+=1
        for order in ("before_rebirth","after_rebirth","cancelled"):
            for late_health,side in itertools.product((0.,-10.),(False,True)):
                a,h,ag=s.setup_dai(late_health,1,0,1);other,oh,_=s.setup_dai()
                death=s.start_fuset(a,side)
                ok(s.step_stay(a)==1,"dead actor admits contact callback")
                it=s.start_dus(a)
                if order=="before_rebirth":s.resume_dus(it)
                s.revive_dai(a,death)
                mgr=s.manager_by_actor[a]
                ok((s.get(mgr+0x5c),s.get(mgr+0x60))==((0,1) if side else (1,0)),"no new score on revival")
                if order=="after_rebirth":s.resume_dus(it)
                expected=85. if order=="after_rebirth" else 100.
                ok(s.hp(h)==expected and s.hp(oh)==100.,"revival ordering")
                if order=="cancelled":
                    ok(s.get(a+0x55,1)==1,"fuset doesn't clear prior du")
                    for i in range(3):ok(s.step_stay(a)==0,"still blocked without re-entry")
                    s.step_enter(a);ok(s.step_stay(a)==1,"new enter releases du")
                totals["melee_"+order]+=1
        # Conditional contradictory-state tests, no stock reachability claim:
        # run flag can dominate movement after death branch even while fus active.
        for hp,fus,run,frame in itertools.product((-1.,0.,100.),(0,1),(0,1),(0,1)):
            if hp<=0. and not fus:continue # would require actual scheduler entry
            a,h,ag=s.setup_dai(hp,fus,0,run);s.clock=frame
            s.run("dai.Update",a)
            en=[e for e in s.events if e[0]==0x56a6c0]
            if frame==0:
                ok(len(en)==1 and en[0][1:3]==(ag,run),"movement admission")
                if hp<=0 and fus and run:totals["melee_dead_run_enable"]+=1
                else:totals["melee_update_control"]+=1
            else:ok(not en,"frame gate offered movement");totals["melee_skipped_frame_control"]+=1
        for n in (1,2,3,10):
            seen=set()
            for rng in range(n):
                a=s.setup_ffa(n);other=s.setup_ffa(n);other_snapshot=bytes(s.u.mem_read(other,0x78));idx=s.revive_ffa(a,n,rng);seen.add(idx)
                # Original state1+state2 retain busy/readiness/attribution fields and raw refs.
                ok(s.get(a+0x25,1)==1 and s.get(a+0x3c,1)==0 and s.get(a+0x2c)==2 and s.get(a+0x55,1)==1 and s.get(a+0x27,1)==1 and s.get(a+0x40)==s.get(a+0x60),"FFA retained fields")
                # An old pending completion after reuse acts on the same object.
                it=s.iterator(a,1)
                s.run("grAI.rell",it)
                ok(s.get(a+0x25,1)==0 and s.get(a+0x3c,1)==1 and s.get(a+0x2c)==23,"old completion writes current retained actor")
                ok(s.get(a+0x44)==100,"completion did not change HP")
                ok(bytes(s.u.mem_read(other,0x78))==other_snapshot,"different FFA actor preserved")
                totals["ffa_respawn_and_old_completion"]+=1
            ok(seen==set(range(max(1,n-1))),"actual sampled marker set")
            samples[str(n)]=sorted(seen)
    return {"evidence":"bounded original A32 calls; mocks and supplied iterator delivery, no Android or actual scheduler","unicorn":UNICORN_VERSION,"biases":[0,0x30000000],"counts":dict(totals),"ffa_marker_indices_by_count":samples}

def main():
    p=argparse.ArgumentParser();p.add_argument("--elf");p.add_argument("--input-stdin",action="store_true");a=p.parse_args()
    if a.elf and not a.input_stdin:
        d=open(a.elf,"rb").read();ok(sha(d)==NATIVE,"whole native identity")
        w={n:d[s:e] for n,s,e,h in WINDOWS}
    elif a.input_stdin and not a.elf:
        w={k:base64.b64decode(v,validate=True) for k,v in json.load(sys.stdin).items()}
    else:p.error("choose --elf or --input-stdin")
    print(json.dumps(execute(validate(w)),indent=2,sort_keys=True))
if __name__=="__main__":main()
