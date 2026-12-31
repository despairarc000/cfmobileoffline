"""Host-only replay of original static score consumers; game services mocked.
No source bytes embedded/output; full original hash required for CLI.
"""
import argparse
import hashlib
import json
import struct
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm_const as A

NATIVE_SHA="ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e"
SPANS=(
 (0x9fdd78,0x9fdf34,"54e2f661c3c711c9c5d5a1d94a2f2d8f405d8f067f147b232863c1cd3efefd08"),
 (0xcd1b60,0xcd1d9c,"b0742caa9e5d245b59b138e8f8313b74e758a965e6759e8a5f928f64f2be2c68"),
 (0x9fdf34,0x9fe050,"d5d1c95a31efe8484a8fc18376b23fcb5fc1b6c4fb55ff7800d1672d40c31b73"),
)
# These are decoded source-qualified labels and specific literal/index-load pairs.
# Do not infer a result scene attachment from the consumer name.
REFS=(
 (0x9fdde8,0x9fddec,"zongfen"),
 (0x9fde10,0x9fde18,"score_label"),
 (0x9fde80,0x9fde88,"xp_label"),
 (0x9fdee4,0x9fdeec,"empty"),
 (0xcd1bf4,0xcd1bfc,"sss1"),
 (0xcd1c0c,0xcd1c14,"zongfen"),
 (0xcd1c34,0xcd1c3c,"points_suffix"),
 (0xcd1c70,0xcd1c78,"lvse"),
 (0xcd1cc4,0xcd1ccc,"gz_label"),
 (0xcd1d00,0xcd1d08,"gzs"),
 (0xcd1d40,0xcd1d44,"gz_zero_label"),
 (0x9fdfb4,0x9fdfb8,"jingyan"),
 (0x9fdfec,0x9fdff0,"type_holder"),
 (0x9fe014,0x9fe01c,"newmain"),
)
KEYS=("zongfen","lvse","gzs","jingyan")
MOCKS={0x41de98:"get",0x41dd10:"set",0x65e66c:"int_string",
       0x8ecb3c:"double_string",0x9a8360:"concat",0x5717fc:"cursor_lock",
       0x571764:"cursor_visible",0x583ea0:"coroutine",0x25da5c:"null_fault",0x9a4954:"single_parse",
       0x42910c:"scene"}
GPR=[getattr(A,"UC_ARM_REG_R"+str(i)) for i in range(13)]
def sha(x):
    return hashlib.sha256(x).hexdigest()
def i32(v):
    return v if v<2**31 else v-2**32
class Consumer:
    def __init__(self,raw,bias,read_values,gz_initial):
        self.b=bias
        self.u=Uc(UC_ARCH_ARM,UC_MODE_ARM)
        self.pages=set();self.log=[];self.texts={};self.read_values=iter(read_values)
        self.prefs={"zongfen":None,"lvse":-1,"gzs":gz_initial,"jingyan":13}
        self.labels={};self.strings={};self.next_str=0x35040000
        self.obj,self.text1,self.text2,self.vt=0x35000000,0x35001000,0x35002000,0x35003000
        self.sp=0x36001000;self.stop=0x37000000;self.set_text=0x37001000
        for start,end,_ in SPANS:self.put(start+bias,raw[start:end])
        for ins,add in ((0x9fdd88,0x9fdd90),(0xcd1b68,0xcd1b70),(0x9fdf40,0x9fdf48)):
            self.put((self.literal(raw,ins)+add+8+bias)&0xffffffff,b"\x01")
        slots={}
        for load,index,label in REFS:
            slot=(self.literal(raw,load)+index+8+bias)&0xffffffff
            if slot in slots:
                assert slots[slot]==label
                continue
            slots[slot]=label
            holder=0x35010000+4*len(slots)
            val=self.labels.setdefault(label,0x35020000+4*(1+len(self.labels)))
            if label=="type_holder":self.put(val+0xbb,b"\x00")
            self.strings[val]=label
            self.W(slot,holder);self.W(holder,val)
        for a in self.obj,self.text1,self.text2,self.vt:
            self.put(a,bytes(0x400))
        for a in self.text1,self.text2:
            self.W(a,self.vt)
        self.W(self.vt+0x314,self.set_text);self.W(self.vt+0x318,0)
        for addr,txt in ((self.obj+0xc,self.text1),(self.obj+0x10,self.text2),
                         (self.obj+0x24,self.text1),(self.obj+0x28,self.text2)):
            self.W(addr,txt)
        self.put(self.sp-0x800,bytes(0x1000))
        self.put(self.stop,b"\x1e\xff\x2f\xe1")
        self.put(self.set_text,b"\x1e\xff\x2f\xe1")
        for a in MOCKS:self.put(a+bias,b"\x1e\xff\x2f\xe1")
        self.u.reg_write(A.UC_ARM_REG_FPEXC,0x40000000)
        self.u.hook_add(UC_HOOK_CODE,self.hook)
    @staticmethod
    def literal(raw,site):
        w=struct.unpack_from("<I",raw,site)[0]
        assert w&0xff7f0000==0xe51f0000
        return struct.unpack_from("<I",raw,site+8+(w&4095)*(1 if w&(1<<23) else -1))[0]
    def put(self,a,d):
        for p in range(a&~4095,(a+len(d)+4095)&~4095,4096):
            if p not in self.pages:
                self.u.mem_map(p,4096);self.pages.add(p)
        self.u.mem_write(a,d)
    def W(self,a,v):
        self.put(a,struct.pack("<I",v&0xffffffff))
    def I(self,a):
        return i32(struct.unpack("<I",self.u.mem_read(a,4))[0])
    def reg(self,n):return self.u.reg_read(GPR[n])
    def r0(self,x):self.u.reg_write(GPR[0],x&0xffffffff)
    def string(self,x):
        a=self.next_str;self.next_str+=4
        self.strings[a]=x
        return a
    def hook(self,u,ad,n,data):
        if ad==self.set_text:
            owner=self.reg(0)
            assert owner in (self.text1,self.text2)
            msg=self.strings[self.reg(1)]
            self.texts[str(owner==self.text2)]=msg
            self.log.append(("ui2" if owner==self.text2 else "ui1",msg))
            return
        k=MOCKS.get(ad-self.b)
        if k is None:return
        if k=="get":
            key=self.strings[self.reg(0)]
            assert key in KEYS
            if key=="zongfen":
                try:self.prefs[key]=next(self.read_values)
                except StopIteration:
                    assert self.prefs[key] is not None
            v=self.prefs[key];self.log.append(("get",key,v));self.r0(v)
        elif k=="set":
            key=self.strings[self.reg(0)];assert key in KEYS
            val=i32(self.reg(1));self.prefs[key]=val;self.log.append(("set",key,val))
        elif k=="int_string":
            self.r0(self.string(self.I(self.reg(0))))
        elif k=="double_string":
            self.r0(self.string(struct.unpack("<d",self.u.mem_read(self.reg(0),8))[0]))
        elif k=="concat":
            self.r0(self.string((self.strings[self.reg(0)],self.strings[self.reg(1)])))
        elif k=="single_parse":
            value=float(self.strings[self.reg(0)])
            self.r0(struct.unpack("<I",struct.pack("<f",value))[0])
        elif k=="scene":
            self.log.append(("scene",self.strings[self.reg(0)]))
        elif k=="null_fault":
            raise AssertionError("unexpected original null path")
        else:
            self.log.append((k,))
            if k=="coroutine":
                assert self.reg(0)==self.obj and self.strings[self.reg(1)]=="sss1"
                self.r0(0)
    def invoke(self,start):
        self.u.reg_write(A.UC_ARM_REG_SP,self.sp)
        self.u.reg_write(A.UC_ARM_REG_LR,self.stop)
        for r in GPR:self.u.reg_write(r,0)
        self.r0(self.obj)
        self.u.emu_start(start+self.b,self.stop,count=3000)
        assert self.u.reg_read(A.UC_ARM_REG_PC)==self.stop
        assert self.u.reg_read(A.UC_ARM_REG_SP)==self.sp

def run(raw):
    if not __debug__:raise RuntimeError("assertions required")
    if sha(raw)!=NATIVE_SHA:raise ValueError("wrong original native hash")
    for a,z,d in SPANS:
        if sha(raw[a:z])!=d:raise ValueError("wrong evidence window")
    tests=0;stable=[];mixed=[];repeats=[];xp_actions=[]
    for bias in (0x900000,0x1400000):
        for val in (0,9,10,9999,10000,60000):
            x=Consumer(raw,bias,[val],41);x.invoke(SPANS[0][0])
            assert x.texts["False"]==("score_label",val) and x.texts["True"]==("xp_label",val*0.2)
            stored=x.strings[x.I(x.obj+0x14)]
            assert stored==val*0.2
            assert [e[2] for e in x.log if e[:2]==("get","zongfen")]==[val]*3
            assert not [e for e in x.log if e[0]=="set"]
            y=Consumer(raw,bias,[val],41);y.invoke(SPANS[1][0])
            assert y.I(y.obj+0x1c)==val and y.prefs["lvse"]==val
            assert y.I(y.obj+0x20)==val//10
            assert y.prefs["gzs"]==41+(val//10 if val>9 else 0)
            assert y.texts["False"]==(val,"points_suffix")
            assert y.texts["True"]==(("gz_label",val//10) if val>9 else "gz_zero_label")
            stable.append({"bias":hex(bias),"input":val,"fens_experience_value":stored,
                           "jie_award_delta":y.prefs["gzs"]-41})
            x.invoke(SPANS[2][0])
            delta=int(struct.unpack("<f",struct.pack("<f",val*0.2))[0])
            assert x.prefs["jingyan"]==13+delta
            assert x.I(x.obj+0x18)==13+delta and x.log[-1]==("scene","newmain")
            xp_actions.append({"bias":hex(bias),"input":val,"xp_increment":delta})
            tests+=2
        for values in ((9999,10000,10001),(10000,10000,9999),(9999,9999,10000)):
            x=Consumer(raw,bias,values,41);x.invoke(SPANS[0][0])
            a,b,c=values
            assert x.texts["False"]==("score_label",a)
            assert x.texts["True"]==("xp_label",b*0.2)
            assert x.strings[x.I(x.obj+0x14)]==c*0.2
            x.invoke(SPANS[2][0]);delta=x.prefs["jingyan"]-13
            assert delta==int(struct.unpack("<f",struct.pack("<f",c*0.2))[0])
            mixed.append({"award_base_input":c,"xp_request_delta":delta,"bias":hex(bias),"injected_GetInt_sequence":values,
                          "displayed_score_input":a,"displayed_xp_input":b,"cached_xp_input":c})
            tests+=1
        for values in ((9999,10000),(10000,10000),(9,10)):
            y=Consumer(raw,bias,values,41)
            y.invoke(SPANS[1][0]);first=y.prefs["gzs"]-41
            # Explicit second controlled Start; ordinary Unity doesn't start the same live
            # component twice. Represent hypothetical repeated consumer delivery, not a runtime claim.
            y.invoke(SPANS[1][0]);second=y.prefs["gzs"]-41-first
            # Independently recreate a fresh consumer with the first balance.
            fresh=Consumer(raw,bias,[values[1]],41+first);fresh.invoke(SPANS[1][0])
            separate=fresh.prefs["gzs"]-41-first
            assert first==values[0]//10 and second==values[1]//10 and separate==second
            repeats.append({"bias":hex(bias),"input_per_supplied_Start":values,
                            "first_award_delta":first,"second_award_delta":second,
                            "fresh_consumer_second_award_delta":separate})
            tests+=3
    return {"evidence":"original_ARM32_with_mocked_engine_and_prefs","executed_Start_calls":tests,
            "stable":stable,"injected_reads":mixed,"supplied_repeated_Start":repeats,
            "executed_ups_calls":len(xp_actions)+len(mixed),"xp_action":xp_actions,
            "actual_unity_render_or_persistence":False,"scene_attachment":None}
if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("native")
    a=parser.parse_args()
    with open(a.native,"rb") as f:raw=f.read()
    print(json.dumps(run(raw),indent=2))
