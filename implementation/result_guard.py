"""Generate two mutually exclusive authored A32 result-reentry candidates.
No transformed file, APK or original payload output. Host experiment only.
"""
import hashlib,json,struct
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
SOURCE_NATIVE='ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e'
RX=0x1081000
SLOT=RX+0x800
CAPACITY=0x240
JIES=0x4fab14
TAIL=0x4fa7b4
TIMER=0x4fa79c
NEXT=0x4fa7a0
RETURN=0x4fa7d0
SITES={'tail':(TAIL,'25f7470c789ea3069267abdb9cde829b6af5cf11e4077e17c038aeb63207b529'),
       'same_update':(TIMER,'ed4923ac7f94d7d7711efd4eb67a2da489d1203a7d3e30072f19981806bcb169')}
LITERALS=(0x1001500,0xff09fc,0x1001e32,0xff2068)
def sha(b):return hashlib.sha256(b).hexdigest()
def entry(kind):
    site,expected=SITES[kind]; d=SLOT-site-8
    if d%4 or not -(1<<25)<=d<(1<<25):raise ValueError('branch displacement')
    base=0xea000000 if kind=='tail' else 0x0b000000 # B or preserved conditional BLEQ
    return struct.pack('<I',base|((d//4)&0xffffff))
def generate(kind,bias=0):
    s=[]
    if kind=='same_update':
        s+=['push {r4,lr}',f'bl {JIES+bias:#x}','pop {r4,lr}']
    s+=['push {r0-r3,r12,lr}','mrs r12,apsr']
    if kind=='same_update':s+=['mov r0,r8'] # original manager callee-saved
    def ptr(r):s.extend([f'cmp {r},#0','beq stock',f'tst {r},#3','bne stock'])
    def deref(d,n,off):s.append(f'ldr {d},[{n},#{off}]');ptr(d)
    def bytecheck(d,n,o,val):
        s.extend([f'ldrb {d},[{n},#{o}]',f'cmp {d},#{val}','bne stock'])
    def singleton(label):
        s.extend([f'ldr r1,{label}_init','add r1,pc,r1'])
        bytecheck('r1','r1',0,1)
        s.extend([f'ldr r1,{label}_slot','add r1,pc,r1'])
        for off in (0,0,0x5c,0):deref('r1','r1',off)
    ptr('r0')
    singleton('td')
    s+=['cmp r0,r1','bne stock','ldr r2,[r0,#8]','cmp r2,#0','beq stock']
    for o,val in ((0x9c,1),(0xa4,0),(0xb9,0),(0xbb,0)):bytecheck('r1','r0',o,val)
    s+=['ldr r1,[r0,#0x4c]','cmp r1,#150','blt stock']
    singleton('stt');bytecheck('r2','r1',12,0)
    s+=['ldr r2,[r1,#16]','cmp r2,#1','bne stock','msr APSR_nzcvqg,r12','pop {r0-r3,r12,lr}']
    s+=[('bx lr' if kind=='tail' else f'b {RETURN+bias:#x}'),'stock:','msr APSR_nzcvqg,r12','pop {r0-r3,r12,lr}',
        f'b {(JIES if kind=="tail" else NEXT)+bias:#x}',
        '.align 2','td_init: .word 0','td_slot: .word 0','stt_init: .word 0','stt_slot: .word 0']
    base=SLOT+bias;code=bytearray(Ks(KS_ARCH_ARM,KS_MODE_ARM).asm('\n'.join(s),base)[0])
    n=len(code)-16;ins=list(Cs(CS_ARCH_ARM,CS_MODE_ARM).disasm(code[:n],base))
    assert len(ins)*4==n and len(code)<=CAPACITY
    adds=[u.address for u in ins if (u.mnemonic,u.op_str)==('add','r1, pc, r1')]
    assert len(adds)==len(LITERALS)
    for i,ap in enumerate(adds):
        w=struct.unpack_from('<I',code,ap-base-4)[0]
        assert w>>12==0xe59f1 and ap+4+(w&4095)==base+n+4*i
        struct.pack_into('<I',code,n+4*i,(LITERALS[i]+bias-(ap+8))&0xffffffff)
    return bytes(code)
def recipe():
    rows=[]
    for kind,(site,expected) in SITES.items():
        payload=generate(kind)
        rows.append(dict(kind=kind,site=site,expected_original_word_sha256=expected,branch_sha256=sha(entry(kind)),
                         slot_rva=SLOT,reservation_bytes=CAPACITY,payload_length=len(payload),payload_sha256=sha(payload),
                         wrapper_hex=payload.hex()))
    return dict(schema='cf-tdm-result-reentry-source-experiment-v1',source_native_sha256=SOURCE_NATIVE,
                variants_mutually_exclusive=True,release_hold=True,variants=rows)
if __name__=='__main__':print(json.dumps(recipe(),sort_keys=True,indent=2))
