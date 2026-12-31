"""Original authored stationary speed-argument guard; host-only generator.
No game binary input or output. All pointer/field contracts come from prior
exact-build mode, actor and setter evidence; Android runtime remains unverified.
"""
import hashlib, struct, json
from keystone import Ks, KS_ARCH_ARM, KS_MODE_ARM
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM
BASE=0x1081800
SITE=0xd188f8
STOCK_SETTER=0xcc5a74
RETURN=SITE+4
MODES=[0x1001500,0xff09fc,0x1001e32,0xff2068]
ORIGINAL_CALL_SHA="da478fbe6ef1c3c5ce48b315bd92125d3340a4955af7107279116ad1208e0f6d"
K=Ks(KS_ARCH_ARM, KS_MODE_ARM)
D=Cs(CS_ARCH_ARM, CS_MODE_ARM)
def sha(b):return hashlib.sha256(b).hexdigest()
def word(n):return struct.pack("<I",n&0xffffffff)
def branch(site,target,link=False):
    delta=target-site-8
    if delta%4 or not -0x800000<=delta//4<=0x7fffff: raise ValueError("A32 branch range")
    return word((0xeb000000 if link else 0xea000000)|((delta//4)&0xffffff))
def generate(base=BASE,bias=0):
    actual=base+bias;setter=STOCK_SETTER+bias
    code=["push {r0-r3,r12,lr}","mrs r3, apsr","push {r3,r12}",
          "cmp r2,#0","bne stock","movw r12,#0","movt r12,#0x40c0",
          "cmp r1,r12","beq eligible","movt r12,#0x4040","cmp r1,r12","bne stock","eligible:"]
    def ptr(r):
        code.extend([f"cmp {r},#0","beq stock",f"tst {r},#3","bne stock"])
    def loadptr(d,n,off):
        code.append(f"ldr {d},[{n},#{off}]")
        ptr(d)
    def init(name):
        code.extend([f"ldr r1,{name}_init", "add r1,pc,r1","ldrb r1,[r1]","cmp r1,#1","bne stock"])
    def singleton(name):
        code.extend([f"ldr r1,{name}_singleton","add r1,pc,r1"])
        loadptr("r1","r1",0);loadptr("r1","r1",0);loadptr("r1","r1",92);loadptr("r1","r1",0)
    ptr("r4")
    loadptr("r0","r4",12)
    code.extend(["ldr r1,[sp,#8]","cmp r0,r1","bne stock"])
    loadptr("r2","r4",76);loadptr("r0","r4",80)
    code.extend(["ldr r1,[r0,#12]","cmp r1,#1","blt stock",
                 "ldrb r1,[r0,#16]","cmp r1,#0","bne stock",
                 "ldr r1,[r0,#48]","cmp r1,r2","bne stock"])
    loadptr("r0","r0",32)
    init("td");singleton("td")
    code.extend(["cmp r0,r1","bne stock"])
    for off in (164,187,185):
        code.extend([f"ldrb r1,[r0,#{off}]","cmp r1,#0","bne stock"])
    init("stt");singleton("stt")
    code.extend(["ldrb r0,[r1,#12]","cmp r0,#0","bne stock",
                 "ldr r0,[r1,#16]","cmp r0,#1","bne stock",
                 "mov r12,#0","str r12,[sp,#12]", # only saved r1 argument
                 "stock:","pop {r3,r12}","msr APSR_nzcvqg,r3","pop {r0-r3,r12,lr}",
                 f"b {setter:#x}",
                 ".align 2","td_init: .word 0","td_singleton: .word 0",
                 "stt_init: .word 0","stt_singleton: .word 0"])
    source="\n".join(code)+"\n"
    payload=bytearray(K.asm(source,actual)[0]);extent=len(payload)-16
    ins=list(D.disasm(payload[:extent],actual))
    assert len(ins)*4==extent
    adds=[i.address for i in ins if i.mnemonic=="add" and i.op_str=="r1, pc, r1"]
    assert len(adds)==4
    for j,apc in enumerate(adds):
        lda=apc-4;w=struct.unpack_from("<I",payload,lda-actual)[0]
        assert (w&0xfffff000)==0xe59f1000
        assert lda+8+(w&4095)==actual+extent+4*j
        struct.pack_into("<I",payload,extent+4*j,(MODES[j]+bias-(apc+8))&0xffffffff)
    payload=bytes(payload);assert len(payload)<=1024
    assert sha(branch(SITE,STOCK_SETTER,True))==ORIGINAL_CALL_SHA
    external=[]
    for i in range(0,extent,4):
        w=struct.unpack_from("<I",payload,i)[0];cond=w>>28
        if cond<15 and ((w>>25)&7)==5:
            d=w&0xffffff
            target=actual+i+8+4*(d if d<0x800000 else d-0x1000000)
            if not actual<=target<actual+extent:external.append([cond,bool(w&(1<<24)),target-bias])
    assert external==[[14,False,STOCK_SETTER]]
    assert sum(i.mnemonic=="str" and i.op_str=="ip, [sp, #0xc]" for i in D.disasm(payload[:extent],actual))==1
    return payload,extent,source,external
if __name__=="__main__":
    p,n,source,edges=generate()
    other,nn,_,ee=generate(bias=0x40000000)
    assert p==other and n==nn and edges==ee
    print(json.dumps({"base":BASE,"site":SITE,"stock_setter":STOCK_SETTER,"stock_continuation":RETURN,
        "expected_original_word_sha256":ORIGINAL_CALL_SHA,"new_site_word_sha256":sha(branch(SITE,BASE,True)),
        "payload_len":len(p),"instruction_bytes":n,"payload_sha256":sha(p),"external_branches":edges},sort_keys=True))
