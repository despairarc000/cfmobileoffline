#!/usr/bin/env python3
"""Owner-local exact-build TEMPORARY STATIONARY EXPERIMENTAL native transformer. Standard library only.
Never installs, patches a running app, modifies an input, or makes an APK.
The original game and output never belong in Git.
"""
import argparse
import hashlib
import json
import os
import pathlib
import struct
import sys
import zipfile

MANIFEST_SHA256="9a37c5dbec50a27b52218ddaaf32a438a71a71e8e4af69407e287690c268150c"
MANIFEST_PATH=pathlib.Path(__file__).with_name("manifest.json")
NATIVE_MEMBER="lib/armeabi-v7a/libil2cpp.so"
PT_LOAD=1
PT_DYNAMIC=2
PT_PHDR=6
PT_ARM_EXIDX=0x70000001
PT_GNU_RELRO=0x6474e552
class Refusal(ValueError): pass
def require(ok, reason):
    if not ok:
        raise Refusal(reason)
def sha(b):return hashlib.sha256(b).hexdigest()
def file_sha(f):
    f.seek(0);h=hashlib.sha256()
    while True:
        b=f.read(4*1024*1024)
        if not b:break
        h.update(b)
    f.seek(0);return h.hexdigest()
def aligned(n,page):return (n+page-1)&-page
def read(data,offset,size):
    require(isinstance(offset,int) and isinstance(size,int) and offset>=0 and size>=0 and offset+size<=len(data),"range outside file")
    return data[offset:offset+size]
def u32(data,offset):return struct.unpack("<I",read(data,offset,4))[0]
def word(n):return struct.pack("<I",n)
def decode_prel31(w,address):
    require((w&0x80000000)==0,"invalid PREL31 function pointer")
    return address+(w if w<0x40000000 else w-0x80000000)
def parse(data):
    require(len(data)>=52 and data[:7]==b"\x7fELF\x01\x01\x01","requires ELF32 little endian v1")
    fields=struct.unpack("<HHIIIIIHHHHHH",read(data,16,36))
    et,ma,vers,entry,phoff,shoff,flags,ehsize,phentsize,phnum,shentsize,shnum,shstrndx=fields
    require(et==3 and ma==40 and vers==1 and ehsize==52 and phentsize==32 and 0<phnum<=32,"invalid ARM ET_DYN header")
    require(shentsize==40 and 0<shnum<=64 and 0<=shstrndx<shnum,"invalid section table")
    ph=tuple(struct.unpack("<8I",read(data,phoff+i*32,32)) for i in range(phnum))
    sh=tuple(struct.unpack("<10I",read(data,shoff+i*40,40)) for i in range(shnum))
    st=sh[shstrndx];names=read(data,st[4],st[5]);named={}
    for s in sh:
        n=string(names,s[0]);require(not n or n not in named,"duplicate section name");named[n]=s
    return (et,ma,flags,phoff,phentsize,phnum,shoff,shentsize,shnum,shstrndx),ph,named
def string_bytes(data,offset):
    require(0<=offset<len(data),"invalid string start")
    end=data.find(b"\0",offset);require(end>=offset,"unterminated string")
    return data[offset:end]
def string(data,offset):
    try:return string_bytes(data,offset).decode("ascii")
    except UnicodeDecodeError:raise Refusal("non-ASCII metadata name")
def mapva(data,ph,va,size,permissions=None):
    match=[p for p in ph if p[0]==PT_LOAD and p[2]<=va and va+size<=p[2]+p[4] and (permissions is None or p[6]==permissions)]
    require(len(match)==1,"ambiguous or unmapped file-backed virtual range")
    p=match[0];off=p[1]+va-p[2];read(data,off,size);return off
def maps_ok(data,ph,page):
    require(page==4096,"unexpected page size")
    loads=[p for p in ph if p[0]==PT_LOAD]
    require(loads and [p[2] for p in loads]==sorted(p[2] for p in loads),"unsorted load ranges")
    for p in loads:
        t,off,va,pa,fs,ms,fl,al=p
        require(al==page and off%page==va%page and 0<fs<=ms and off+fs<=len(data) and va+ms<2**32 and fl in (4,5,6),"invalid segment geometry or permissions")
    for a,b in zip(loads,loads[1:]):
        require(aligned(a[2]+a[5],page)<=b[2]//page*page,"load regions overlap a page")
    for a,b in zip(sorted(loads,key=lambda p:p[1]),sorted(loads,key=lambda p:p[1])[1:]):
        require(a[1]+a[4]<=b[1],"file load ranges overlap")
def layout(data,ph,spec):
    page=spec["page"];origsize=spec["native_size"];loads=[p for p in ph if p[0]==PT_LOAD]
    old_end=max(aligned(p[2]+p[5],page) for p in loads)
    rx=old_end+page;rw=rx+0x4000;code=rx+0x200
    file_rx=aligned(origsize,page);file_rw=file_rx+page
    require((rx,rw,code,code+0x4000)==(spec["rx"],spec["rw"],spec["code"],spec["flag"]),"wrong reviewed placement")
    require(len(ph)==8 and (len(ph)+2)*32<=0x200,"header table too large")
    require(rx%page==rw%page==file_rx%page==file_rw%page==0 and rx+page<=rw and rw<=spec["flag"]<rw+page-3,"invalid new maps")
    new_count=len(ph)+2;new_ph_bytes=new_count*32
    # Relocate descriptor for the PHDR table only; old LOAD/RELRO/EXIDX unchanged.
    phdr=[p for p in ph if p[0]==PT_PHDR]
    require(len(phdr)==1,"invalid PHDR descriptor count")
    new=list(ph);new[new.index(phdr[0])]=(PT_PHDR,file_rx,rx,rx,new_ph_bytes,new_ph_bytes,4,4)
    new.extend([(PT_LOAD,file_rx,rx,rx,page,page,5,page),(PT_LOAD,file_rw,rw,rw,page,page,6,page)])
    return tuple(new),file_rx,file_rw+page
def branch_word(site,target,link=False):
    delta=target-site-8;require(site%4==target%4==delta%4==0 and -0x2000000<=delta<=0x1fffffc,"A32 branch out of range or unaligned")
    return (0xeb000000 if link else 0xea000000)|((delta//4)&0xffffff)
def branch_target(w,site):
    require(w>>24 in (0xea,0xeb),"not unconditional A32 branch")
    d=w&0xffffff;return site+8+4*(d if d<0x800000 else d-0x1000000)
def immrot(w):
    x=w&255;n=2*((w>>8)&15);return ((x>>n)|(x<<(32-n)))&0xffffffff if n else x
def is_add(w,rn,rd):
    return w>>28==14 and (w>>25)&7==1 and (w>>21)&15==4 and (w>>20)&1==0 and (w>>16)&15==rn and (w>>12)&15==rd
def verify_import(data,ph,sh,spec):
    d=[p for p in ph if p[0]==PT_DYNAMIC];require(len(d)==1,"missing or duplicate dynamic region")
    d=d[0];raw=read(data,d[1],d[4]);require(len(raw)%8==0,"dynamic table size")
    tags=[]
    for i in range(0,len(raw),8):
        t,v=struct.unpack_from("<II",raw,i);tags.append((t,v))
        if t==0:break
    require(tags and tags[-1][0]==0,"missing dynamic terminator")
    def value(t):
        values=[v for k,v in tags if k==t];require(len(values)==1,"missing or duplicate dynamic tag");return values[0]
    n=value(10);require(0<n<=1024*1024,"unexpected dynamic string size");st=read(data,mapva(data,ph,value(5),n),n)
    require([string(st,v) for k,v in tags if k==1].count("liblog.so")==1,"ordinary liblog dependency absent")
    require(value(11)==16 and value(20)==17 and value(19)==8,"unexpected symbol or PLT relocation format")
    hash_off=mapva(data,ph,value(4),8);count=u32(data,hash_off+4);require(0<count<=20000,"invalid dynamic symbol count")
    sym_sz=count*16;sy=read(data,mapva(data,ph,value(6),sym_sz),sym_sz)
    idxs=[]
    for i in range(count):
        n,va,sz,info,other,section=struct.unpack_from("<IIIBBH",sy,i*16)
        if string_bytes(st,n)==b"__android_log_print":
            require(va==0 and section==0 and info>>4==1 and info&15==2,"unexpected log symbol")
            idxs.append(i)
    require(idxs==[spec["log_symbol_index"]],"log symbol mismatch")
    rel_size=value(2);require(0<rel_size<=1024*1024 and rel_size%8==0,"invalid PLT relocation size")
    rel=read(data,mapva(data,ph,value(23),rel_size),rel_size);matches=[]
    for i in range(rel_size//8):
        va,info=struct.unpack_from("<2I",rel,i*8)
        if info>>8==idxs[0]:matches.append((i,info&255,va))
    require(matches==[(spec["log_reloc_index"],22,spec["log_got"])],"log GOT relocation mismatch")
    mapva(data,ph,spec["log_got"],4,6)
    require(".plt" in sh,"missing PLT");s=sh[".plt"];require((s[3],s[5])==tuple(spec["plt_section"]) and s[5]==20+12*(rel_size//8),"PLT section geometry mismatch")
    plt=s[3]+20+12*matches[0][0];require(plt==spec["log_plt"],"unexpected PLT slot")
    a,b,c=struct.unpack("<3I",read(data,mapva(data,ph,plt,12,5),12))
    require(is_add(a,15,12) and is_add(b,12,12),"unexpected PLT add semantics")
    require(c>>28==14 and (c>>26)&3==1 and (c>>25)&1==0 and (c>>24)&1==1 and (c>>22)&1==0 and (c>>21)&1==1 and (c>>20)&1==1 and (c>>16)&15==12 and (c>>12)&15==15,"unexpected PLT indirect semantics")
    got=plt+8+immrot(a)+immrot(b)+(1 if c&(1<<23) else -1)*(c&4095)
    require(got==spec["log_got"],"PLT does not resolve intended existing GOT")
def verify_exidx(data,ph,spec):
    ex=[p for p in ph if p[0]==PT_ARM_EXIDX];require(len(ex)==1,"invalid EXIDX descriptor")
    p=ex[0];require(p[4]==spec["exidx_count"]*8 and p[5]==p[4] and mapva(data,ph,p[2],p[4],5)==p[1],"unexpected EXIDX mapping")
    prev=None;equals=0;last=None
    for i in range(spec["exidx_count"]):
        off=p[1]+i*8;pc=p[2]+i*8;start=decode_prel31(u32(data,off),pc);desc=u32(data,off+4)
        if prev is not None:
            require(start>=prev,"descending EXIDX function start")
            equals+=start==prev
        prev=start;last=(start,desc)
    require(equals==spec["exidx_equal_starts"] and last==(spec["exidx_end"],1),"unexpected EXIDX boundary")
def branch_details(w,site):
    c=w>>28
    if c>=15 or (w>>25)&7!=5:return None
    d=w&0xffffff
    return (c,bool(w&(1<<24)),site+8+4*(d if d<0x800000 else d-0x1000000))
def recipe(spec):
    patches=spec["patches"]
    require([p["name"] for p in patches]==["observer","death_gate","stale_guard","stationary_guard"],"exact stationary components missing")
    require([p["slot_offset"] for p in patches]==[0x200,0x400,0x600,0x800],"unexpected stationary RX slots")
    require([p["slot_rva"] for p in patches]==[spec["rx"]+p["slot_offset"] for p in patches],"wrong slot RVA")
    require(patches[0]["entry"]==spec["entry"] and patches[0]["slot_rva"]==spec["code"],"observer placement mismatch")
    sites=[p["entry"] for p in patches]
    require(len(set(sites))==4 and all(x%4==0 and x>=52 for x in sites),"overlapping or unaligned original entries")
    require(spec["flag"]==spec["rw"]+512,"unexpected marker offset")
    for i,p in enumerate(patches):
        require(p["slot_rva"]%4==0 and p["capacity"]==(0x400 if i==3 else 0x200) and p["slot_offset"]+p["capacity"]<=spec["page"],"bad reserved slot")
        require(p["entry_link"] is (i==3),"entry link policy mismatch")
        require(p["entry_branch_sha256"]==sha(word(branch_word(p["entry"],p["slot_rva"],p["entry_link"]))),"entry branch recipe mismatch")
    return patches
def verified_original(data,spec):
    require(len(data)==spec["native_size"] and sha(data)==spec["native_sha256"],"exact native input SHA-256 or size mismatch")
    hdr,ph,sh=parse(data);require(hdr==tuple(spec["expected_elf"]) and ph==tuple(map(tuple,spec["expected_phdr"])),"exact ELF headers/layout mismatch")
    maps_ok(data,ph,spec["page"]);patches=recipe(spec);entries=[]
    for p in patches:
        entry=mapva(data,ph,p["entry"],4,5);w=u32(data,entry)
        require(entry==p["entry"] and sha(read(data,entry,4))==p["entry_original_sha256"],"exact original gameplay entry hash mismatch: "+p["name"])
        if p["name"]=="observer":
            require(w>>28==14 and (w>>16)&0xfff==0x92d and [i for i in range(16) if w&(1<<i)]==[4,5,6,10,11,14],"original decoded entry-frame prologue mismatch")
        entries.append(entry)
    verify_import(data,ph,sh,spec);verify_exidx(data,ph,spec)
    return hdr,ph,entries
def authored_payloads(spec):
    payloads=[]
    for p in recipe(spec):
        try:payload=bytes.fromhex(p["payload_hex"])
        except (ValueError,TypeError):raise Refusal("bad authored payload")
        require(len(payload)==p["payload_len"] and 0<len(payload)<=p["capacity"] and sha(payload)==p["payload_sha256"],"authored component hash/size: "+p["name"])
        require(p["instruction_bytes"]%4==0 and 0<p["instruction_bytes"]<=len(payload),"invalid instruction range")
        edges=[]
        for i in range(0,p["instruction_bytes"],4):
            w=u32(payload,i);pc=p["slot_rva"]+i
            require(not (w>>28==15 and (w>>25)&7==5),"unexpected BLX immediate in authored component")
            require((w&0x0ffffff0) not in (0x012fff10,0x012fff30),"unexpected indirect branch in authored component")
            det=branch_details(w,pc)
            if det:
                cond,link,target=det
                if p["slot_rva"]<=target<p["slot_rva"]+p["instruction_bytes"]:
                    require(target%4==0,"unaligned internal target")
                else:edges.append([cond,link,target])
        require(edges==p["external_branches"],"unexpected component external control flow: "+p["name"])
        if p["name"]=="observer":
            require(edges==[[14,True,spec["log_plt"]],[14,False,p["entry"]+4]],"wrong observer resume/log edges")
            i=p["instruction_bytes"]-4
            require(i>=4 and branch_target(u32(payload,i),p["slot_rva"]+i)==p["entry"]+4 and (u32(payload,i-4)>>16)&0xfff==0x92d and [j for j in range(16) if u32(payload,i-4)&(1<<j)]==[4,5,6,10,11,14],"wrapper missing decoded prologue")
            require(sha(payload)==spec["wrapper_sha256"],"observer payload mismatch")
        payloads.append((p,payload))
    return payloads
def _build(data,spec):
    hdr,ph,entries=verified_original(data,spec);new,rxoff,outsize=layout(data,ph,spec);payloads=authored_payloads(spec)
    out=bytearray(data);out.extend(bytes(outsize-len(out)))
    struct.pack_into("<I",out,28,rxoff);struct.pack_into("<H",out,44,len(new))
    for patch,entry in zip(recipe(spec),entries):
        struct.pack_into("<I",out,entry,branch_word(patch["entry"],patch["slot_rva"],patch["entry_link"]))
    for i,p in enumerate(new):struct.pack_into("<8I",out,rxoff+i*32,*p)
    for patch,payload in payloads:
        offset=rxoff+patch["slot_offset"];out[offset:offset+len(payload)]=payload
    candidate=bytes(out);_verify(data,candidate,spec);return candidate
def _verify(data,candidate,spec):
    hdr,old,entries=verified_original(data,spec)
    expected,rxoff,outsize=layout(data,old,spec)
    require(len(candidate)==outsize,"wrong output size")
    n,actual,sections=parse(candidate);require(actual==expected,"unexpected new/old program headers")
    require(n==hdr[:3]+(rxoff,hdr[4],len(expected))+hdr[6:],"unexpected ELF header metadata")
    allowed=sorted([(28,32),(44,46)]+[(e,e+4) for e in entries]);start=0
    for lo,hi in allowed:
        require(lo>=start and data[start:lo]==candidate[start:lo],"unexpected modified original bytes");start=hi
    require(data[start:]==candidate[start:len(data)],"unexpected modified original tail")
    for patch,entry in zip(recipe(spec),entries):
        require(sha(read(candidate,entry,4))==patch["entry_branch_sha256"] and u32(candidate,entry)>>24==(0xeb if patch["entry_link"] else 0xea) and branch_target(u32(candidate,entry),patch["entry"])==patch["slot_rva"],"entry transfer is not exact branch: "+patch["name"])
    maps_ok(candidate,actual,spec["page"])
    ph=[p for p in actual if p[0]==PT_PHDR];require(len(ph)==1 and ph[0][1]==rxoff and mapva(candidate,actual,ph[0][2],ph[0][4],5)==rxoff and ph[0][4]==len(actual)*32,"relocated table not file-backed")
    append=bytearray(outsize-len(data));i=rxoff-len(data)
    for j,p in enumerate(actual):struct.pack_into("<8I",append,i+j*32,*p)
    reports=[]
    for patch,payload in authored_payloads(spec):
        off=patch["slot_offset"];append[i+off:i+off+len(payload)]=payload
        require(mapva(candidate,actual,patch["slot_rva"],len(payload),5)==rxoff+off,"wrong code mapping")
        reports.append({"name":patch["name"],"entry":patch["entry"],"entry_original_sha256":patch["entry_original_sha256"],"entry_branch_sha256":patch["entry_branch_sha256"],"entry_link":patch["entry_link"],"slot_offset":off,"slot_rva":patch["slot_rva"],"payload_len":len(payload),"payload_sha256":sha(payload),"external_branches":patch["external_branches"]})
    require(candidate[len(data):]==bytes(append),"unexpected append data, state or code")
    require(mapva(candidate,actual,spec["flag"],4,6)==rxoff+4096+512,"state mapping mismatch")
    require(u32(candidate,mapva(candidate,actual,spec["flag"],4,6))==0,"private flag is not initially zero")
    verify_import(candidate,actual,sections,spec);verify_exidx(candidate,actual,spec)
    return {"schema":"phase2-stationary-diagnostic-elf-v1","native_sha256":sha(data),"candidate_sha256":sha(candidate),"candidate_bytes":len(candidate),"approved_prefix_spans":[{"offset":lo,"length":hi-lo} for lo,hi in allowed],"prefix_changed_bytes":sum(sum(a!=b for a,b in zip(data[lo:hi],candidate[lo:hi])) for lo,hi in allowed),"append_bytes":len(candidate)-len(data),"original_prefix_elsewhere_identical":True,"old_BSS_RELRO_GOT_EXIDX_unchanged":True,"mapped_relocated_phdr":True,"separate_RX_RW_no_RWX":True,"original_log_import_verified":True,"wrapper_sha256":spec["wrapper_sha256"],"components":reports,"tag":spec["tag"],"message":spec["message"],"debug_only":True,"experimental_behavior_guards":True,"temporary_stationary_diagnostic":True,"stationary_speed_scope":"strict_sa1_living_ordinary_3_or_6_only_to_zero","new_unwind_coverage":False,"actual_Android_loader_verified":False,"gameplay_verified":False,"apk_built":False,"install_action":"none"}
def manifest():
    b=MANIFEST_PATH.read_bytes();require(sha(b)==MANIFEST_SHA256,"reviewed manifest hash mismatch")
    m=json.loads(b);require(m["format"]=="owner-local-phase2-stationary-v1","unknown manifest version");return m
def build_native(data):return _build(data,manifest())
def verify_native(data,candidate):
    receipt=_verify(data,candidate,manifest());receipt["manifest_sha256"]=MANIFEST_SHA256;return receipt
def source(path,spec):
    with path.open("rb") as f:
        length=os.fstat(f.fileno()).st_size;digest=file_sha(f)
        if length==spec["apk_size"] and digest==spec["apk_sha256"]:
            with zipfile.ZipFile(f) as z:
                entries=[i for i in z.infolist() if i.filename==NATIVE_MEMBER]
                require(len(entries)==1 and entries[0].file_size==spec["native_size"],"native member missing/duplicate/wrong size")
                with z.open(entries[0]) as native:data=native.read(spec["native_size"]+1)
        elif length==spec["native_size"] and digest==spec["native_sha256"]:data=f.read()
        else:raise Refusal("owner original APK/native SHA-256 or size mismatch")
    return data,digest
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=["build","verify"]);p.add_argument("original",type=pathlib.Path);p.add_argument("candidate",type=pathlib.Path);args=p.parse_args()
    spec=manifest();require(args.original.resolve()!=args.candidate.resolve(),"output must differ from source")
    if args.action=="build":require(not args.candidate.exists() and not args.candidate.is_symlink(),"candidate already exists")
    data,digest=source(args.original,spec)
    if args.action=="build":candidate=_build(data,spec)
    else:
        _,_,expected_size=layout(data,tuple(map(tuple,spec["expected_phdr"])),spec)
        require(args.candidate.stat().st_size==expected_size,"unexpected candidate size")
        candidate=args.candidate.read_bytes()
    result=_verify(data,candidate,spec);result["manifest_sha256"]=MANIFEST_SHA256
    with args.original.open("rb") as f:require(file_sha(f)==digest,"original changed before output")
    if args.action=="build":
        with args.candidate.open("xb") as f:f.write(candidate);f.flush();os.fsync(f.fileno())
        require(args.candidate.stat().st_size==len(candidate) and sha(args.candidate.read_bytes())==result["candidate_sha256"],"candidate readback mismatch")
    with args.original.open("rb") as f:require(file_sha(f)==digest,"original changed during candidate verification")
    result.update({"original_source_sha256":digest,"source_sha_rechecked":True,"candidate_readback_verified":True})
    print(json.dumps(result,sort_keys=True,indent=2))
if __name__=="__main__":
    try:main()
    except (OSError,Refusal,ValueError,zipfile.BadZipFile) as exc:
        print("REFUSED:",str(exc),file=sys.stderr);sys.exit(1)
