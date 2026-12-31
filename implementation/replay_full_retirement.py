"""Read-only full original team retirement iterator replay with bounded engine substitutions."""
import argparse,collections,hashlib,itertools,json,pathlib,struct
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn import arm_const as A
EXPECTED="ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e"
MAN="7cf5a0a9e13c3874d43088305f3a1dcd15f44dff60746590746393841f7fbdf6"
BEGIN,END=0x59e3b8,0x59e7ec
LATCH=0x4fab6c
def digest(b):return hashlib.sha256(b).hexdigest()
def word(x):return struct.pack('<I',x&0xffffffff)
def read32(b,i):return struct.unpack_from('<I',b,i)[0]
def target(raw,at,relative_base):
    ins=read32(raw,at)
    assert ins&0xff7f0000 ==0xe51f0000
    addr=at+8+(ins&4095)*(1 if ins&(1<<23) else -1)
    return (read32(raw,addr)+relative_base)&0xffffffff
class Fixture:
    def __init__(self,raw,man,bias,side,patched):
        self.b=bias
        self.mu=Uc(UC_ARCH_ARM,UC_MODE_ARM)
        self.pages=set();self.got_slot=0
        self.regs=[getattr(A,"UC_ARM_REG_R"+str(i)) for i in range(13)]
        self.SP,self.LR,self.PC=A.UC_ARM_REG_SP,A.UC_ARM_REG_LR,A.UC_ARM_REG_PC
        h=0x30000000
        (self.iterator,self.hp,self.controller,self.td,self.other,self.mode,
         self.td_type,self.td_cls,self.td_static,self.md_type,self.md_cls,self.md_static,
         self.list,self.credit,self.deaths,self.go,self.wait_cls,self.wait,self.tag0,self.tag1,
         self.meta,self.stack,self.stop)=tuple(h+i*0x1000 for i in range(23))
        self.sp=self.stack+0x800
        self.events=[]; self.writes=[]; self.timing="never";self.flag=1
        self.put(BEGIN+bias,raw[BEGIN:END]);self.put(LATCH+bias,raw[LATCH:LATCH+8])
        self.put(self.stop,word(0xe320f000));self.put(self.sp-256,b'\0'*512)
        for i,p in enumerate(man["patches"]):
            address=p["entry"]; old=raw[address:address+4]
            assert digest(old)==p["entry_original_sha256"]
            addr=p["slot_rva"];body=bytes.fromhex(p["payload_hex"])
            assert digest(body)==p["payload_sha256"]
            if patched:
                delta=addr-address-8;assert delta%4==0 and -(1<<25)<=delta<(1<<25)
                op=word(0xeb000000|((delta//4)&0xffffff))
                assert digest(op)==p["entry_branch_sha256"]
                self.put(address+bias,op);self.put(addr+bias,body)
        self.put(target(raw,0x59e3c4,0x59e3d4)+bias,b'\1')
        self.got(target(raw,0x59e45c,0x59e468)+bias,self.meta)
        assert target(raw,0x59e45c,0x59e468)==target(raw,0x59e5a4,0x59e5b0)
        self.got(target(raw,0x59e55c,0x59e568)+bias,self.wait_cls)
        self.got(target(raw,0x59e5e8,0x59e5f4)+bias,self.wait_cls)
        self.putw(self.wait_cls+0xbb,0)
        assert target(raw,0x59e61c,0x59e628)==0xff09fc
        self.got(0xff09fc+bias,self.td_cls, holder=self.td_type)
        self.putw(self.td_cls+0x5c,self.td_static);self.putw(self.td_static,self.td)
        self.got(0xff2068+bias,self.md_cls,holder=self.md_type)
        self.putw(self.md_cls+0x5c,self.md_static);self.putw(self.md_static,self.mode)
        self.put(0x1001500+bias,b'\1');self.put(0x1001e32+bias,b'\1')
        self.got(target(raw,0x59e64c,0x59e65c)+bias,self.tag0)
        self.got(target(raw,0x59e710,0x59e724)+bias,self.tag1)
        assert target(raw,0x59e6d0,0x59e6e4)==target(raw,0x59e710,0x59e724)
        for a,x in [(self.iterator+8,0),(self.iterator+16,self.hp),(self.hp+0x38,2),(self.hp+0x20,self.td),
                    (self.hp+0x24,self.tag0 if side==0 else self.tag1),(self.hp+0x18,7),
                    (self.controller+0x88,3),(self.controller+0x58,5),(self.td+0x5c,self.list),
                    (self.td+0xa8,5),(self.td+0xac,5),(self.list+0x1c,self.credit),(self.list+0x20,self.deaths),
                    (self.credit+0xc,8),(self.deaths+0xc,8),(self.mode+0x10,1)]:
            self.putw(a,x)
        self.mock={0x6a3b5c:'component',0x25da54:'allocate',0x439994:'wait',0x5701d4:'gameobject',
                   0x585468:'destroy',0x9a87f8:'tag',0x4fb550:'gr-replacement',0x4fb774:'bl-replacement'}
        self.fail={0x25da5c,0x25da80,0x25da30,0x25da38,0x25d980}
        for a in set(self.mock)|self.fail:self.put(a+bias,word(0xe12fff1e))
        self.mu.hook_add(UC_HOOK_CODE,self.hook)
        self.mu.hook_add(UC_HOOK_MEM_WRITE,lambda u,k,a,n,v,d:self.writes.append((a,n,v)))
    def put(self,a,b):
        for p in range(a&~4095,(a+len(b)-1&~4095)+4096,4096):
            if p not in self.pages:self.mu.mem_map(p,4096);self.pages.add(p)
        self.mu.mem_write(a,b)
    def putw(self,a,x):self.put(a,word(x))
    def get(self,a):return read32(self.mu.mem_read(a,4),0)
    def got(self,a,obj,holder=None):
        self.got_slot+=1;holder=holder or (0x32000000+4*self.got_slot)
        self.putw(a,holder); self.putw(holder,obj)
    def r(self,i):return self.mu.reg_read(self.regs[i])
    def wr(self,i,x):self.mu.reg_write(self.regs[i],x)
    def hook(self,u,pc,n,data):
        offset=pc-self.b
        if pc==self.stop or offset==LATCH+8:u.emu_stop();return
        if offset in self.fail:raise AssertionError("stock unexpected exception request")
        k=self.mock.get(offset)
        if not k:return
        if k=="component":assert self.r(0)==self.hp;self.wr(0,self.controller)
        elif k=="allocate":self.wr(0,self.wait)
        elif k=="wait":assert self.r(0)==self.wait and self.r(1)==0x40400000;self.events.append(("wait-three-scaled-seconds-request",))
        elif k=="gameobject":assert self.r(0)==self.hp;self.wr(0,self.go)
        elif k=="destroy":
            assert self.r(0)==self.go;self.events.append(("destroy-request",))
            if self.timing=="destroy_return":self.put(self.td+0x9c,bytes([self.flag]))
        elif k=="tag":self.wr(0,int(self.r(0)==self.r(1)))
        else:
            self.events.append((k,self.r(0)-self.td,self.r(1),self.r(2),self.r(3),self.get(u.reg_read(self.SP))))
            # Stock replacement is deliberately a mock; request arguments are
            # checked, no instantiated actor or actual admission is claimed.
            self.wr(0,0x55)
    def call(self,addr,regs):
        for i in range(13):self.wr(i,0x5ed10000+i)
        self.mu.reg_write(A.UC_ARM_REG_CPSR,0x10|0xa8050000)
        self.mu.reg_write(self.SP,self.sp);self.mu.reg_write(self.LR,self.stop)
        for i,x in regs.items():self.wr(i,x)
        self.mu.emu_start(addr+self.b,0,count=1500)
        return self.r(0),self.mu.reg_read(self.PC)
    def step(self):
        result,pc=self.call(BEGIN,{0:self.iterator})
        assert pc==self.stop and self.mu.reg_read(self.SP)==self.sp
        return result
    def latch(self):
        _,pc=self.call(LATCH,{4:self.td})
        assert pc==LATCH+8+self.b and self.get(self.td+0x9c)&255==1
    def state(self):
        return (self.get(self.iterator+8), self.get(self.iterator+12)==self.wait,
                self.get(self.credit+0x10+8),self.get(self.deaths+0x10+12),
                self.get(self.td+0x9c)&255,self.get(self.td+0xa8),self.get(self.td+0xac))
def run(raw,manifest):
    if not __debug__: raise ValueError("assertions disabled")
    assert len(raw)==16776768 and digest(raw)==EXPECTED
    assert digest(manifest)==MAN
    m=json.loads(manifest);counts=collections.Counter()
    for bias,side,timing in itertools.product((0,0x40000000),(0,1),
            ("never","before_first","during_wait","destroy_return","unknown2","unknown255","elimination","foreign_manager")):
        results=[]
        for patched in (False,True):
            f=Fixture(raw,m,bias,side,patched)
            f.timing=timing
            if timing=="before_first":f.latch()
            if timing=="elimination":f.put(f.td+0xa4,b'\1');f.putw(f.mode+0x10,7);f.latch()
            assert f.step()==1
            assert f.state()[:4]==(1,True,1,1)
            assert f.events==[("wait-three-scaled-seconds-request",)]
            if timing in ("during_wait","foreign_manager"):f.latch()
            if timing=="foreign_manager":
                f.putw(f.td_static,f.other);f.put(f.other+0xa4,b'\0')
            if timing.startswith("unknown"):f.put(f.td+0x9c,bytes([int(timing[7:])]))
            assert f.step()==0
            completed=f.state();events=tuple(f.events)
            assert completed[0]==0xffffffff and completed[2:4]==(1,1)
            assert f.step()==0 and f.state()==completed and tuple(f.events)==events
            assert events[0:2]==(("wait-three-scaled-seconds-request",),("destroy-request",))
            held=patched and timing in ("before_first","during_wait","destroy_return")
            if timing=="elimination":
                assert len(events)==2 and completed[5:]==((5,4) if side==0 else (4,5))
            elif held:assert len(events)==2
            else:
                assert events[2:]==((("gr-replacement","bl-replacement")[side],0,7,5,3,0),)
            results.append((completed,events))
        assert results[0][0]==results[1][0]
        counts["pairs"]+=1
        if timing in ("before_first","during_wait","destroy_return"):
            assert len(results[0][1])==3 and results[1][1]==results[0][1][:2]
            counts["post_result_requests_omitted"]+=1;counts[timing]+=1
        else:
            assert results[0]==results[1];counts["stock_preserved"]+=1;counts[timing]+=1
    return {"counts":dict(counts),"iterator_state0_and_state1_original":True,"repeat_completion_original":True,
            "source_native_sha256":EXPECTED,"spawn_manifest_sha256":MAN,"actual_android":False,
            "real_scheduler_or_destruction":False,"replacement_body_executed":False}
if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("native",type=pathlib.Path);ap.add_argument("manifest",type=pathlib.Path)
    a=ap.parse_args();print(json.dumps(run(a.native.read_bytes(),a.manifest.read_bytes()),indent=2,sort_keys=True))
