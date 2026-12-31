"""Read-only A32 subset experiment for FFA marker argument and index lookup.
No output game bytes, transform file, executable injection or Unity operation.
Local CLI accepts owner native only after exact complete file hash; harness may
receive hash-checked archival windows for the bounded analysis.
"""
import hashlib, struct, json, sys
FULL="ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e"
WINDOWS=[
 (0xd15c30,0xd15ca0,"c3aff5d4e74ecab4b5f571db8e3a2c14c925702ce99b7f3f55001fc2ac5c47e2"),
 (0xceb0ec,0xceb170,"d42a0b6d14f7b60eda4a555bf0683450165c6553e17222af5c4e3125cd64d5db"),
 (0x25da5c,0x25da90,"91f424b47a9e06950839f6463aba82f91dab5cda37f0bddebc0870c6d52bffb2"),
 (0x41f964,0x41f9e8,"a37f281e33066482bcfe5fa687cf4d0e54e300f71ceff4dfe67bf52528252a0c"),
 (0x207fd0,0x208034,"b998ea8baec1aa0199e5c7a14634658348d97c3650b0cd3f992ccf6fb147df82"),
 (0xceb060,0xceb138,"3387f84c43f322f257634ee4e6a1093faa76304d5d06338187812a7d2c600b68"),
 (0xd15c74,0xd15df8,"e41194e2dd749622500a3ee4104cf5d0104c6dab29d4d7f931dbcbbab970540b")
]
MASK=(1<<32)-1
def u(x):return x&MASK
def signed(x):return x-(1<<32) if x&(1<<31) else x
def ror(x,n):return u(x>>n|x<<(32-n)) if n else x
def data(cond,op,s,rn,rd,imm=None,rm=0,shift=0):
    base=cond<<28|op<<21|s<<20|rn<<16|rd<<12
    return base|(1<<25)|imm if imm is not None else base|shift<<7|rm
# Proposed two-word *analysis variant*. It never writes an original/patched file.
PATCH={0xd15c64:data(14,2,1,0,1,imm=1),0xd15c68:data(12,13,0,0,1,rm=0),
       0xceb128:data(14,2,1,0,1,imm=1),0xceb12c:data(12,13,0,0,1,rm=0)}
SITES=[("initial",0xd15c54,0xd15c70,4,0xd15c74,0xd15d00),
       ("rebirth",0xceb118,0xceb134,6,0xceb138,0xceb168)]
RANGE=0x41f964;NULL=0x25da5c
class CPU:
    def __init__(self,words,memory,regs=None,flags=(0,0,1,0),pc=0,bias=0):
        self.w=words;self.mem=dict(memory);self.r=list(regs or [0]*16);self.f=flags
        self.pc=pc;self.bias=bias;self.trace=[];self.calls=[];self.stop=None
    def reg(self,n):return u(self.pc+8) if n==15 else self.r[n]
    def cc(self,c):
        n,z,ca,v=self.f
        return {0:z==1,1:z==0,2:ca==1,3:ca==0,8:ca==1 and z==0,
                10:n==v,11:n!=v,12:z==0 and n==v,13:z==1 or n!=v,14:True}[c]
    def read(self,a):
        self.trace.append(("read",a))
        if a not in self.mem:raise KeyError(a)
        return self.mem[a]
    def store(self,a,v):
        self.trace.append(("write",a,u(v)));self.mem[a]=u(v)
    def subflags(self,a,b,res):
        self.f=(res>>31,int(res==0),int(a>=b),int(((a^b)&(a^res)&0x80000000)!=0))
    def step(self,call):
        pc=self.pc;w=self.w[pc];cond=w>>28;nxt=pc+4
        if not self.cc(cond):self.pc=nxt;return
        if (w&0x0ffffff0)==0x012fff10:
            self.stop=("tail",self.reg(w&15));return
        if ((w>>25)&7)==5:
            d=(w&0xffffff)<<2
            if d&0x2000000:d-=0x4000000
            target=u(pc+8+d)
            if w&(1<<24):
                self.r[14]=nxt;self.calls.append((target,tuple(self.r[:15]),self.f))
                self.stop=call(self,target)
            else:nxt=target
        elif ((w>>25)&7)==4:
            # Exact wrapper PUSH/POP shapes only.
            rn=(w>>16)&15;regs=[i for i in range(16) if w&(1<<i)];assert rn==13 and w&(1<<21)
            if w&(1<<20):
                assert w&(1<<23) and not w&(1<<24)
                for k,i in enumerate(regs):self.r[i]=self.read(u(self.r[13]+4*k))
                self.r[13]+=4*len(regs)
            else:
                assert w&(1<<24) and not w&(1<<23)
                self.r[13]-=4*len(regs)
                for k,i in enumerate(regs):self.store(self.r[13]+4*k,self.reg(i))
        elif ((w>>26)&3)==1:
            assert w&(1<<24) and not w&(1<<21) and not w&(1<<22)
            rn,rd=(w>>16)&15,(w>>12)&15
            if w&(1<<25):
                assert (w&0x70)==0
                off=u(self.reg(w&15)<<((w>>7)&31))
            else:off=w&4095
            addr=u(self.reg(rn)+(off if w&(1<<23) else -off))
            if w&(1<<20):self.r[rd]=self.read(addr)
            else:self.store(addr,self.reg(rd))
        elif ((w>>26)&3)==0:
            op,s,rn,rd=(w>>21)&15,(w>>20)&1,(w>>16)&15,(w>>12)&15
            if w&(1<<25):b=ror(w&255,2*((w>>8)&15))
            else:
                assert (w&0x70)==0
                b=u(self.reg(w&15)<<((w>>7)&31))
            a=self.reg(rn)
            if op in (2,10):
                res=u(a-b)
                if s or op==10:self.subflags(a,b,res)
                if op!=10:self.r[rd]=res
            elif op==4:
                assert not s;self.r[rd]=u(a+b)
            elif op==13:
                assert not s;self.r[rd]=b
            else:raise ValueError(("unknown-op",hex(pc),op))
        else:raise ValueError(("unknown-insn",hex(pc)))
        self.pc=nxt
    def run(self,end,call):
        for _ in range(128):
            if self.stop or self.pc==end:return self
            try:self.step(call)
            except KeyError as e:self.stop=("fault",self.pc,e.args[0]);return self
        raise RuntimeError("bounded execution did not stop")
def readwindows(parts):
    words={}
    for lo,hi,h in WINDOWS:
        bs=parts[lo]
        assert len(bs)==hi-lo and hashlib.sha256(bs).hexdigest()==h,(hex(lo),"identity")
        for i in range(0,len(bs),4):
            v=int.from_bytes(bs[i:i+4],"little");a=lo+i
            assert a not in words or words[a]==v
            words[a]=v
    # Confirm exact original operations and avoid any trust in a historical name.
    for _,a,call,base,_,_ in SITES:
        assert words[a]==data(14,10,1,base,0,imm=0)
        assert words[call-12]==data(14,13,0,0,2,imm=0)
        assert words[call-8]==data(14,2,0,0,1,imm=1)
        assert words[call-4]==data(14,13,0,0,0,imm=0)
    return words
def regs():
    r=[0x1200+i*17 for i in range(16)]
    r[13]=0x700100;r[14]=0x7e0010
    return r
def fixture(words,site,bias,variant,count,kind):
    name,a,call,base,_,_=site
    w={k+bias:v for k,v in words.items()}
    if variant:
        w.update({k+bias:v for k,v in PATCH.items() if k in (call-12,call-8)})
    r=regs();ptr=0x600000 if kind!="null" else 0;r[base]=ptr;r[4]=ptr
    r[8]=0x610000
    mem={}
    if kind=="valid":mem[ptr+12]=u(count)
    def stop(cpu,target):
        if target==NULL+bias:return ("null-guard",target)
        assert target==RANGE+bias;return ("range",target)
    return CPU(w,mem,r,pc=a+bias,bias=bias).run(call+4+bias,stop)
def wrapper(words,bias,pre,cached):
    w={k+bias:v for k,v in words.items()}
    mem={k+bias:v for k,v in words.items() if RANGE<=k<0x41f9bc}
    # Derive the cache address using the already decoded PC-relative load path.
    literal_addr=RANGE+8+4*2+60+bias
    rel=mem[literal_addr];cacheaddr=u(0x41f978+8+bias+rel)
    tail=0x5000fff0;mem[cacheaddr]=tail if cached else 0
    def resolve(cpu,target):
        cpu.r[0]=tail
        cpu.f=(0,1,0,0)
        return None
    return CPU(w,mem,pre.r,pre.f,pc=RANGE+bias,bias=bias).run(0xffffffff,resolve)
def lookup(words,site,bias,pre,index,count,use_count=None):
    name,_,_,_,start,end=site
    w={k+bias:v for k,v in words.items()}
    r=pre.r.copy();r[0]=u(index);r[1:4]=[0x1133,0x2244,0x3355]
    ptr=0x600000;back=0x620000;pref=0x630000;manager=0x610000
    if use_count is None:use_count=count
    mem={ptr+12:u(use_count),ptr+8:back,manager+12:pref,manager+20:ptr,pref+12:1,pref+16:0x640000}
    for k in range(max(use_count,0)):
        mem[back+16+4*k]=0x650000+4*k
    def stub(cpu,target):
        if target==RANGE+bias:cpu.r[0]=0;return None # original unrelated prefab draw
        return ("existing-guard",target)
    return CPU(w,mem,r,(0,0,1,0),pc=start+bias,bias=bias).run(end+bias,stub)
def test(parts):
    words=readwindows(parts);result={}
    for site in SITES:
        name=site[0];pos=0;bad=0;fault=0;wrap=0;idx=0;shrink=0;tables={}
        for bias in (0,0x02000000):
            for count in (-(1<<31),-4,-1,0,1,2,3,10,(1<<31)-1):
                old=fixture(words,site,bias,False,count,"valid")
                new=fixture(words,site,bias,True,count,"valid")
                assert old.stop==new.stop==("range",RANGE+bias)
                assert old.r[1]==u(count-1) and new.r[1]==u(count if count>=2 else count-1)
                assert old.r[0]==new.r[0]==0 and old.trace==new.trace
                assert all(old.r[k]==new.r[k] for k in range(15) if k not in (1,2))
                for cached in (True,False):
                    o=wrapper(words,bias,old,cached);n=wrapper(words,bias,new,cached)
                    assert o.stop==n.stop==("tail",0x5000fff0),(name,count,bias,cached,o.stop,n.stop)
                    assert o.f==n.f and o.trace==n.trace
                    assert all(o.r[k]==n.r[k] for k in range(15) if k!=1)
                    assert o.r[1]==old.r[1] and n.r[1]==new.r[1]
                    assert len(o.calls)==len(n.calls)==(0 if cached else 1)
                    if not cached:
                        oc,nc=o.calls[0],n.calls[0]
                        assert oc[0]==nc[0] and oc[2]==nc[2] and oc[1][0]==nc[1][0]
                        assert all(oc[1][k]==nc[1][k] for k in range(15) if k not in (1,4))
                    wrap+=1
                if count<=1:bad+=1
                else:pos+=1
                if count in (1,2,3,10):
                    bounds=[];common={}
                    for pre,lim in [(old,max(1,count-1)),(new,count)]:
                        support=[]
                        for k in range(lim):
                            got=lookup(words,site,bias,pre,k,count)
                            assert got.stop is None,(name,k,count,got.stop,got.trace)
                            marker=got.r[6 if name=="initial" else 4]
                            assert marker==0x650000+4*k;support.append(k);idx+=1
                            if name=="initial":
                                assert len(got.calls)==1 and got.calls[0][0]==RANGE+bias and got.calls[0][1][:3]==(0,1,0)
                            else:assert not got.calls
                            obs=(got.r,got.f,got.trace,got.calls)
                            if k in common:assert obs==common[k]
                            else:common[k]=obs
                        bounds.append(support)
                    tables[count]=bounds
            for kind in ("null","invalid-pointer"):
                o=fixture(words,site,bias,False,0,kind);n=fixture(words,site,bias,True,0,kind)
                assert o.stop==n.stop and o.r==n.r and o.f==n.f and o.trace==n.trace and o.calls==n.calls
                fault+=1
            # Counterexample if count of the list used at indexing becomes 1
            # after the observed count2 draw; new terminal index 1 is possible.
            old=fixture(words,site,bias,False,2,"valid");new=fixture(words,site,bias,True,2,"valid")
            o=lookup(words,site,bias,old,0,2,use_count=1)
            n=lookup(words,site,bias,new,1,2,use_count=1)
            assert o.stop is None and n.stop and n.stop[0]=="existing-guard"
            shrink+=1
        result[name]={"positiveCountPairs":pos,"unchangedCountLE1Pairs":bad,"wrapperCachedOrResolverPairs":wrap,
            "originalAndVariantIndexLookups":idx,"nullAndReadFaultPairs":fault,
            "suppliedShrinkCounterexamples":shrink,"selectionSupport":tables}
    return result
def load_local(path):
    with open(path,"rb") as f:
        h=hashlib.file_digest(f,"sha256").hexdigest()
        if h!=FULL:raise ValueError("not exact owner native")
        p={}
        for a,b,_ in WINDOWS:
            f.seek(a);p[a]=f.read(b-a)
        return p
if __name__=="__main__": print(json.dumps(test(load_local(sys.argv[1])),indent=2))
