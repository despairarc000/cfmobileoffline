"""Authored, source-only sa1 timed result guard. Emits two recipe rows, not an ELF/APK."""
import hashlib
import json
import struct

RX = 0x1081000
SITE = (0x59E6C8, 0x59E764)
STOCK = (0x4FB550, 0x4FB774)
GR, BL = RX + 0xA40, RX + 0xA60
SLOT = ((GR, 0x20), (BL, 0x1A0))
EXPECTED_NATIVE = "ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e"
def sha(b):
    return hashlib.sha256(b).hexdigest()
def word(i):
    return struct.pack("<I", i)
def branch(at, target, cc=14, link=False):
    delta = target - (at+8)
    if delta % 4 or not -(1<<25) <= delta < 1<<25:
        raise ValueError("unaligned or out-of-range ARM branch")
    return (cc<<28) | 0x0A000000 | (int(link)<<24) | ((delta//4)&0xffffff)

def blocks():
    # These two incoming links are the original retirement GR/BL call sites.
    # Nonparticipant calls to TD.grup/blup elsewhere remain completely stock.
    gr = [0xe92d100e, 0xe3a03000, branch(GR+8, BL+8)]
    w = [0xe92d100e,0xe3a03001,0xe10fc000]  # preserve r1,r2,r3,ip; r3=side, ip=APSR
    lab, fix, literal = {}, [], []
    def pc(): return BL+4*len(w)
    def label(s): lab[s]=pc()
    def emit(x): w.append(x)
    def b(cc, s):
        fix.append((len(w),cc,s));emit(0)
    def guard_ne(): b(1,"stock")
    def guard_eq(): b(0,"stock")
    def byte_is(r, off, v):
        emit(0xe5d02000 | r<<16 | off); emit(0xe3520000 | v); guard_ne()
    def ptr_ok(r):
        emit(0xe3500000 | r<<16); guard_eq()
        emit(0xe3100003 | r<<16); guard_ne()
    def ptr(target):
        i=len(w);emit(0);emit(0xe08f1001)  # ldr r1,literal; add r1,pc,r1
        literal.append((i,target))
    def load_static(rva):
        ptr(rva)
        for offset in (0,0,0x5c,0):
            emit(0xe5911000|offset);ptr_ok(1)
    # r0=stock target TD, and incoming r5=the actor-cached TD. r7=stock completion false.
    emit(0xe1500005);guard_ne();ptr_ok(0);emit(0xe3570000);guard_ne()
    # Check current singleton / initialized metadata before dereferencing the supplied TD.
    ptr(0x1001500);byte_is(1,0,1);load_static(0xff09fc)
    emit(0xe1510000);guard_ne()
    byte_is(0,0x9c,1)  # TD.kes is set by timed TD.jies, NOT elimination's jiess byte
    byte_is(0,0xa4,0);byte_is(0,0xb9,0);byte_is(0,0xbb,0)
    ptr(0x1001e32);byte_is(1,0,1);load_static(0xff2068)
    byte_is(1,0xc,0);emit(0xe5912010);emit(0xe3520001);guard_ne()
    # Caller ignores the result of the void method; original r7=0 drives iterator return.
    emit(0xe128f00c);emit(0xe8bd100e);emit(0xe12fff1e)
    label("stock");emit(0xe3530000);b(1,"stockBL")
    emit(0xe128f00c);emit(0xe8bd100e);b(14,STOCK[0])
    label("stockBL");emit(0xe128f00c);emit(0xe8bd100e);b(14,STOCK[1])
    for i,cc,s in fix: w[i]=branch(BL+4*i,lab[s] if isinstance(s,str) else s,cc)
    instructions=len(w)*4
    for i,rva in literal:
        at=BL+4*i
        disp=pc()-at-8
        if not 0<=disp<=4095: raise ValueError("literal reach")
        w[i]=0xe59f1000|disp;emit((rva-(at+12))&0xffffffff)
    if len(w)*4>SLOT[1][1] or GR+len(gr)*4>BL: raise ValueError("reserved space")
    return [(b"".join(map(word,gr)),12),(b"".join(map(word,w)),instructions)]

def make_rows():
    result=[]
    for i,(data,ncode) in enumerate(blocks()):
        addr,cap=SLOT[i]; entry=SITE[i];target=STOCK[i]
        edges=[]
        for ofs in range(0,ncode,4):
            u=int.from_bytes(data[ofs:ofs+4],"little")
            if (u>>25)&7==5:
                d=((u&0xffffff)^0x800000)-0x800000
                t=addr+ofs+8+4*d
                if not addr<=t<addr+ncode:edges.append([u>>28,bool((u>>24)&1),t])
        result.append(dict(name=("respawn_gr","respawn_bl")[i],entry=entry,entry_link=True,
            entry_original_sha256=sha(word(branch(entry,target,link=True))),
            entry_branch_sha256=sha(word(branch(entry,addr,link=True))),
            slot_offset=addr-RX,slot_rva=addr,capacity=cap,instruction_bytes=ncode,
            external_branches=edges,payload_len=len(data),payload_sha256=sha(data),payload_hex=data.hex()))
    return result
if __name__=="__main__": print(json.dumps(make_rows(),indent=2))
