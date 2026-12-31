"""Single-build ordinary-TDM lethal-hit ownership guard. Generates authored A32 only.
No vendor binary, generic patcher, live process access or signature operations.
Run the host replay separately against a verified owner-local native file.
"""
import hashlib, struct
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
K=Ks(KS_ARCH_ARM,KS_MODE_ARM)
D=Cs(CS_ARCH_ARM,CS_MODE_ARM)
SOURCE_NATIVE="ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e"
SOURCE_APK="96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209"
SOURCE_META="cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36"
RECEIVER=0x8093f8
SITE=0x809420
NEXT=SITE+4
RETURN=0x8094a0
END=RETURN+4
GUARD=0x1081c00
SOURCE_METHOD="0b5dd9d5daa1f6898095cd3408cee8e9b91ec91f960fd8f1c41229e898605e77"
SOURCE_WORD="eef8897c4f80e6b2a9dd2a3f12fa7b486a73822480b2776938c86c148a477bd2"
TUS=(0x77e108,0x77e200,"232337abeff2498d9316b8b9178620061519cf7526e9003e373f38a6439e0316")
STAT=(0x59e494,0x59e500,"74a17e5e54d04062efd3c349b1c9535580aa9bb7bb80c7e5eacb2325dca0f781")
LITERAL_TARGETS=(0x1001500,0xff09fc,0x1001e32,0xff2068)
def sha(buf):return hashlib.sha256(buf).hexdigest()
def branch(site,dst):
    d=dst-(site+8)
    if d%4 or not -0x800000<=d//4<0x800000: raise ValueError("A32 range/alignment")
    return struct.pack("<I",0xea000000|(d//4&0xffffff))
def generate(bias=0):
    base=GUARD+bias
    s=["push {r0-r3,r12,lr}","mrs r12,apsr","cmp r9,#0","ble stock"]
    def ptr(x):
        s.extend([f"cmp {x},#0","beq stock",f"tst {x},#3","bne stock"])
    def readptr(d,n,off):
        s.append(f"ldr {d},[{n},#{off}]");ptr(d)
    def u8check(d,n,off,val,op):
        s.extend([f"ldrb {d},[{n},#{off}]",f"cmp {d},#{val}",op+" stock"])
    def singleton(label):
        s.extend([f"ldr r1,{label}_init","add r1,pc,r1"])
        u8check("r1","r1",0,1,"bne")
        s.extend([f"ldr r1,{label}_slot","add r1,pc,r1"])
        for off in (0,0,92,0):readptr("r1","r1",off)
    ptr("r4")
    s.extend(["ldr r0,[r4,#12]","cmp r0,#0","bgt stock"])
    ptr("r5")
    s.extend(["ldr r0,[r5,#12]","cmp r0,r4","bne stock","cmp r8,#1","bhi stock"])
    u8check("r0","r4",16,1,"bhi")
    u8check("r0","r4",17,1,"bhi")
    u8check("r0","r4",18,1,"bhi")
    u8check("r0","r5",16,1,"bhi")
    # Only local positive checks on Unity cached native handle; never follow it.
    for x in ("r4","r5"):s.extend([f"ldr r0,[{x},#8]","cmp r0,#0","beq stock"])
    readptr("r0","r4",32)
    singleton("td")
    s.extend(["cmp r0,r1","bne stock","ldr r1,[r0,#8]","cmp r1,#0","beq stock"])
    # TD.kes (+0x9C) is the admitted timed-result latch; unknown encodings also use stock.
    for off in (156,164,185,187):u8check("r1","r0",off,0,"bne")
    singleton("stt")
    u8check("r2","r1",12,0,"bne")
    s.extend(["ldr r2,[r1,#16]","cmp r2,#1","bne stock"])
    # Sentinel 999 is a valid non-index attribution; otherwise validate both IDs
    # against the same actual stats array the original retirement entry reads.
    s.extend(["ldr r2,[r4,#56]","movw r3,#999","cmp r2,r3","cmpeq r7,r3","beq ignored"])
    readptr("r1","r0",92);readptr("r1","r1",28)
    s.extend(["ldr r1,[r1,#12]","cmp r1,#0","ble stock","cmp r2,r3","beq old_ok",
              "cmp r2,r1","bhs stock","old_ok:",
              "cmp r7,r3","beq ignored","cmp r7,r1","bhs stock",
              "ignored:","msr APSR_nzcvqg,r12","pop {r0-r3,r12,lr}",f"b {RETURN+bias:#x}",
              "stock:","msr APSR_nzcvqg,r12","pop {r0-r3,r12,lr}","str r7,[r4,#56]",f"b {NEXT+bias:#x}",
              ".align 2","td_init: .word 0","td_slot: .word 0","stt_init: .word 0","stt_slot: .word 0"])
    s="\n".join(s)
    b=bytearray(K.asm(s,base)[0]);n=len(b)-16;ins=list(D.disasm(b[:n],base))
    if len(ins)*4!=n or len(b)>1024: raise ValueError("slot")
    adds=[u.address for u in ins if (u.mnemonic,u.op_str)==("add","r1, pc, r1")]
    if len(adds)!=len(LITERAL_TARGETS):raise ValueError("literal sites")
    for j,ap in enumerate(adds):
        word=struct.unpack_from("<I",b,ap-base-4)[0]
        if word>>12!=0xe59f1 or ap+4+(word&4095)!=base+n+4*j:raise ValueError("literal address")
        struct.pack_into("<I",b,n+4*j,(LITERAL_TARGETS[j]+bias-(ap+8))&0xffffffff)
    edges=[]
    for u in ins:
        w=int.from_bytes(u.bytes,"little")
        if w>>25&7!=5:continue
        x=w&0xffffff
        dst=u.address+8+4*(x if x<0x800000 else x-0x1000000)
        if not base<=dst<base+n:edges.append((w>>28,bool(w>>24&1),dst-bias))
    if edges!=[(14,False,RETURN),(14,False,NEXT)]:raise ValueError("external edges")
    if any(u.mnemonic in ('bl','blx') for u in ins):raise ValueError("unexpected call")
    return bytes(b),n,s,edges
def recipe():
    b,n,_,e=generate()
    if generate(0x40000000)[0]!=b:raise ValueError("load bias")
    return {"schema":"cf-team-lethal-hit-ownership-v2-timed-end-scope","source_apk_sha256":SOURCE_APK,
            "source_native_bytes":16776768,"source_native_sha256":SOURCE_NATIVE,"source_metadata_sha256":SOURCE_META,
            "owner_method":"aiges.hps","original_method_start":RECEIVER,"original_method_end":END,
            "original_method_sha256":SOURCE_METHOD,"entry":SITE,"displaced_sha256":SOURCE_WORD,
            "branch_hex":branch(SITE,GUARD).hex(),"branch_sha256":sha(branch(SITE,GUARD)),
            "slot_rva":GUARD,"slot_offset":0xc00,"limit_exclusive":0x1082000,"guard_len":len(b),"instruction_bytes":n,
            "guard_hex":b.hex(),"guard_sha256":sha(b),"external_edges":e,"control":"ordinary_sa1_same_receiver_positive_late_hit",
            "new_calls":0,"new_game_field_writes":0,"new_unwind_coverage":False,"actual_android":False}
if __name__=="__main__":
    import json
    print(json.dumps(recipe(),indent=2))
