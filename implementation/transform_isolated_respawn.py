#!/usr/bin/env python3
"""Isolated Team Deathmatch timed-respawn adapter; read-only host verification CLI.

This is an experimental native-image constructor in memory only. No APK handling,
signing, deployment, networking, file writes, process patching, or executable bytes
returned by the CLI. It is not approved for device delivery. The original and
candidate remain process-local objects; only verification metadata is printed.
"""
import argparse
import hashlib
import json
import pathlib
import struct

SOURCE_SIZE=16776768
SOURCE_SHA="ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e"
PHASE_SHA="258166d57ae5f35f4dd4bfc3dbdf9d33885720730b6ee4675268fafc72090eeb"
SPAWN_SHA="7cf5a0a9e13c3874d43088305f3a1dcd15f44dff60746590746393841f7fbdf6"
RX=0x1081000
PAGE=4096
PT_LOAD=1
PT_PHDR=6
PT_ARM_EXIDX=0x70000001
class Refusal(ValueError):pass
def req(c,msg):
    if not c:raise Refusal(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def align(n):return (n+PAGE-1)&-PAGE
def bounded(b,o,n):
    req(type(o) is int and type(n) is int and 0<=o<=len(b) and 0<=n<=len(b)-o,"invalid range")
    return b[o:o+n]
def u32(b,o):return struct.unpack("<I",bounded(b,o,4))[0]
def word(w):return struct.pack("<I",w)
def headers(b):
    req(len(b)>=52 and b[:7]==b"\x7fELF\x01\x01\x01","not ELF32 little endian v1")
    et,ma,ver,entry,phoff,shoff,flags,ehsize,phent,phnum,shent,shnum,shstr=struct.unpack("<HHIIIIIHHHHHH",bounded(b,16,36))
    req((et,ma,ver,ehsize,phent)==(3,40,1,52,32) and 0<phnum<=32,"unexpected ELF header")
    h=(et,ma,flags,phoff,phent,phnum,shoff,shent,shnum,shstr)
    ph=tuple(struct.unpack("<8I",bounded(b,phoff+i*32,32)) for i in range(phnum))
    return h,ph
def check_loads(b,ph):
    loads=[p for p in ph if p[0]==PT_LOAD]
    req(loads and [p[2] for p in loads]==sorted(p[2] for p in loads),"nonmonotonic load order")
    for t,o,v,p,f,m,fl,a in loads:
        req(a==PAGE and o%PAGE==v%PAGE and 0<f<=m and o+f<=len(b) and v+m<2**32 and fl in (4,5,6),"load alignment or permissions")
    req(all(align(a[2]+a[5])<=b[2]//PAGE*PAGE for a,b in zip(loads,loads[1:])),"overlapping load pages")
    byfile=sorted(loads,key=lambda p:p[1])
    req(all(a[1]+a[4]<=b[1] for a,b in zip(byfile,byfile[1:])),"overlapping mapped file spans")
    return loads
def va_off(b,ph,v,n,flags=None):
    p=[x for x in ph if x[0]==PT_LOAD and x[2]<=v and v+n<=x[2]+x[4] and (flags is None or x[6]==flags)]
    req(len(p)==1,"range not in one file-backed segment")
    off=p[0][1]+v-p[0][2];bounded(b,off,n)
    return off
def relative(w):
    req(w&0x80000000==0,"invalid EXIDX PREL31 input")
    return w if w<0x40000000 else w-0x80000000
def check_exidx(b,ph,pin):
    ex=[p for p in ph if p[0]==PT_ARM_EXIDX]
    req(len(ex)==1,"missing EXIDX descriptor")
    p=ex[0];req(p[4]==8*pin["exidx_count"]==p[5] and va_off(b,ph,p[2],p[4],5)==p[1],"EXIDX extent differs")
    last=None;equal=0
    for i in range(pin["exidx_count"]):
        a=p[1]+8*i;start=p[2]+8*i+relative(u32(b,a));desc=u32(b,a+4)
        if last is not None:
            req(start>=last[0],"descending EXIDX start")
            equal+=start==last[0]
        last=(start,desc)
    req(last==(pin["exidx_end"],1) and equal==pin["exidx_equal_starts"],"EXIDX expected original boundary differs")
def branch(at,to,linked):
    d=to-at-8
    req(at%4==to%4==d%4==0 and -(1<<25)<=d<(1<<25),"A32 branch range")
    return word((0xeb000000 if linked else 0xea000000)|((d//4)&0xffffff))
def decode(w,pc):
    if (w>>25)&7!=5:return None
    req(w>>28!=15,"unreviewed immediate BLX")
    d=w&0xffffff
    return [w>>28,bool(w&(1<<24)),pc+8+4*(d if d<0x800000 else d-0x1000000)]
def rows_checked(b,ph,rows,rx,expected_pairs):
    # Internal reusable fixture/geometry checks. Public exact-entry allocator
    # supplies only the fixed existing two-side recipe.
    req([p["name"] for p in rows]==["respawn_gr","respawn_bl"],"inseparable two rows")
    seen=[];result=[]
    for i,p in enumerate(rows):
        site,target,off,cap=expected_pairs[i]
        req((p["entry"],p["slot_offset"],p["capacity"],p["slot_rva"],p["entry_link"])==(site,off,cap,rx+off,True),"row identity/linked geometry mismatch")
        req(site%4==off%4==cap%4==0 and 0x200<=off<off+cap<=PAGE,"invalid declared reservation")
        for a,z in seen:req(z<=off or off+cap<=a,"reserved slots overlap")
        seen.append((off,off+cap))
        origoff=va_off(b,ph,site,4,5)
        req(sha(bounded(b,origoff,4))==p["entry_original_sha256"] and decode(u32(b,origoff),site)==[14,True,target],"original linked replacement differs")
        va_off(b,ph,target,4,5)
        op=branch(site,rx+off,True)
        req(sha(op)==p["entry_branch_sha256"],"entry branch digest mismatch")
        body=bytes.fromhex(p["payload_hex"]);code=p["instruction_bytes"]
        req(0<code<=len(body)==p["payload_len"]<=cap and code%4==len(body)%4==0 and sha(body)==p["payload_sha256"],"authored body mismatch")
        edges=[];returns=[]
        for k in range(0,code,4):
            w=u32(body,k);pc=rx+off+k
            if w&0x0ffffff0 in (0x012fff10,0x012fff30):
                req(i==1 and w==0xe12fff1e,"unexpected indirect body transfer")
                returns.append(k)
            e=decode(w,pc)
            if e and not rx+off<=e[2]<rx+off+code:edges.append(e)
        expected=[[14,False,rx+expected_pairs[1][2]+8]] if i==0 else [[14,False,expected_pairs[0][1]],[14,False,expected_pairs[1][1]]]
        req(edges==p["external_branches"]==expected,"external branch graph differs")
        req(len(returns)==i,"missing or extra shared-body BX LR")
        result.append((origoff,off,cap,op,body,code))
    req(result[0][0]!=result[1][0],"duplicate displaced entry")
    req(result[1][5]>8,"shared entry points into data")
    return tuple(result)
def layout(raw,h,ph,rx):
    loads=check_loads(raw,ph);end=max(align(p[2]+p[5]) for p in loads)
    req(rx==end+PAGE and rx+PAGE<2**32,"reviewed RX location changed")
    fileoff=align(len(raw));size=fileoff+PAGE
    phdr=[p for p in ph if p[0]==PT_PHDR]
    req(len(phdr)==1 and ph[0]==phdr[0],"missing/duplicate original PHDR")
    old=phdr[0];req(old[1]==h[3] and old[4]==old[5]==len(ph)*32 and va_off(raw,ph,old[2],old[4],5)==old[1],"original PHDR table not readably mapped")
    table_size=(len(ph)+1)*32
    req(table_size<=0x200,"new PHDR table too large")
    new=((PT_PHDR,fileoff,rx,rx,table_size,table_size,4,4),)+ph[1:]+((PT_LOAD,fileoff,rx,rx,PAGE,PAGE,5,PAGE),)
    return new,fileoff,size
def build_image(raw,h,ph,rows,rx):
    new,fo,size=layout(raw,h,ph,rx)
    out=bytearray(raw);out.extend(b'\0'*(size-len(raw)))
    struct.pack_into("<I",out,28,fo);struct.pack_into("<H",out,44,len(new))
    for a,o,c,op,body,code in rows:
        out[a:a+4]=op
        out[fo+o:fo+o+len(body)]=body
    for i,p in enumerate(new):struct.pack_into("<8I",out,fo+i*32,*p)
    return bytes(out)
def verify_image(raw,candidate,h,ph,rows,rx):
    new,fo,size=layout(raw,h,ph,rx)
    req(len(candidate)==size,"candidate length")
    got,actual=headers(candidate)
    req(got==h[:3]+(fo,h[4],len(new))+h[6:] and actual==new,"candidate PHDR/header mismatch")
    check_loads(candidate,actual)
    req(va_off(candidate,actual,rx,len(new)*32,5)==fo,"new PHDR not readable in RX")
    req(actual[1:-1]==ph[1:],"original non-PHDR descriptors changed")
    allowed=sorted([(28,32),(44,46)]+[(p[0],p[0]+4) for p in rows])
    pos=0
    for a,z in allowed:
        req(a>=pos and raw[pos:a]==candidate[pos:a],"unexpected original-data difference")
        pos=z
    req(raw[pos:]==candidate[pos:len(raw)],"unexpected original tail change")
    req(candidate[len(raw):fo]==b'\0'*(fo-len(raw)),"nonzero alignment padding")
    cur=len(new)*32
    for site,off,cap,op,body,code in sorted(rows,key=lambda p:p[1]):
        req(candidate[site:site+4]==op,"linked entry changed")
        req(candidate[fo+cur:fo+off]==b'\0'*(off-cur),"unexpected new-page padding")
        req(candidate[fo+off:fo+off+len(body)]==body,"new payload readback differs")
        cur=off+len(body)
    req(candidate[fo+cur:]==b'\0'*(PAGE-cur),"unexpected new-page suffix")
    return {"old_native_bytes":len(raw),"host_image_bytes":len(candidate),"new_loads":1,
            "new_rx_rva":rx,"new_rx_offset":fo,"new_phdr_count":len(new),
            "changed_original_field_ranges":allowed,"linked_entry_count":len(rows),
            "host_image_sha256":sha(candidate),"original_other_bytes_preserved":True,
            "original_other_phdr_preserved":True,"new_writable_map_added":False,
            "actual_android":False,"new_unwind_verified":False,"deployment_admitted":False}
def exact_inputs(raw,phase_blob,spawn_blob):
    req(len(raw)==SOURCE_SIZE and sha(raw)==SOURCE_SHA,"wrong original native identity")
    req(sha(phase_blob)==PHASE_SHA and sha(spawn_blob)==SPAWN_SHA,"unrecognized authored manifest")
    phase=json.loads(phase_blob);spawn=json.loads(spawn_blob)
    req(phase["native_sha256"]==spawn["original_native_sha256"]==SOURCE_SHA and phase["native_size"]==SOURCE_SIZE and phase["rx"]==spawn["rx"]==RX and phase["page"]==PAGE,"inconsistent original layout pins")
    h,ph=headers(raw)
    req(h==tuple(phase["expected_elf"]) and ph==tuple(map(tuple,phase["expected_phdr"])),"original ELF headers differ")
    check_loads(raw,ph);check_exidx(raw,ph,phase)
    rows=rows_checked(raw,ph,spawn["patches"],RX,((0x59e6c8,0x4fb550,0xa40,0x20),(0x59e764,0x4fb774,0xa60,0x1a0)))
    return h,ph,rows
def host_candidate_image(raw,phase_blob,spawn_blob):
    """Return a verified process-local experimental byte string. Never a deployment gate."""
    h,ph,rows=exact_inputs(raw,phase_blob,spawn_blob)
    candidate=build_image(raw,h,ph,rows,RX)
    receipt=verify_image(raw,candidate,h,ph,rows,RX)
    receipt.update({"schema":"cf-isolated-team-respawn-host-adapter-v1","source_native_sha256":SOURCE_SHA,
                    "phase_layout_manifest_sha256":PHASE_SHA,"spawn_manifest_sha256":SPAWN_SHA})
    return candidate,receipt
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("native",type=pathlib.Path);ap.add_argument("phase_layout_manifest",type=pathlib.Path);ap.add_argument("spawn_manifest",type=pathlib.Path)
    a=ap.parse_args()
    req(a.native.stat().st_size==SOURCE_SIZE,"wrong native file size")
    candidate,receipt=host_candidate_image(a.native.read_bytes(),a.phase_layout_manifest.read_bytes(),a.spawn_manifest.read_bytes())
    del candidate
    print(json.dumps(receipt,indent=2,sort_keys=True))
if __name__=="__main__":main()
