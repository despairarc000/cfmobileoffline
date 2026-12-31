#!/usr/bin/env python3
"""Read-only original ELF / prescribed wrapper coverage check. No image generation."""
from pathlib import Path
import argparse
import hashlib
import json
import struct
from collections import Counter

SOURCE_SHA="ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e"
SPAWN_SHA="7cf5a0a9e13c3874d43088305f3a1dcd15f44dff60746590746393841f7fbdf6"
PHASE_SHA="258166d57ae5f35f4dd4bfc3dbdf9d33885720730b6ee4675268fafc72090eeb"
PT_LOAD,PT_PHDR,PT_EXIDX=1,6,0x70000001

def need(ok,what):
    if not ok:raise ValueError(what)
def digest(b):return hashlib.sha256(b).hexdigest()
def at(b,off,n):
    need(0<=off<=len(b) and 0<=n<=len(b)-off,"file extent")
    return b[off:off+n]
def align(n,p):return (n+p-1)//p*p
def prel31(w):
    need(w>>31==0,"unexpected EXIDX sign marker")
    return w-(1<<31) if w&(1<<30) else w
def geometry(ph,n,page):
    loads=[x for x in ph if x[0]==PT_LOAD]
    return {"congruence":all(x[1]%page==x[2]%page for x in loads),
            "align_at_least_page":all(x[7]>=page for x in loads),
            "disjoint_rounded_loads":all(align(a[2]+a[5],page)<=b[2]//page*page for a,b in zip(loads,loads[1:])),
            "file_bounds":all(0<x[4]<=x[5] and x[1]+x[4]<=n for x in loads)}
def phdr_predicates(ph,phoff,n):
    q=[x for x in ph if x[0]==PT_PHDR]; size=len(ph)*32
    return {"table_file_range":0<phoff and phoff%4==0 and phoff+size<=n and size<65536,
            "exactly_one_pt_phdr":len(q)==1,
            "first_descriptor_pt_phdr":ph[0][0]==PT_PHDR,
            "mapped_phdr_file_backed":len(q)==1 and any(
                x[0]==PT_LOAD and (x[6]&4) and x[2]<=q[0][2] and q[0][2]+size<=x[2]+x[4] and
                x[1]+q[0][2]-x[2]==phoff==q[0][1] and q[0][4]==q[0][5]==size
                for x in ph)}
def find_entry(starts,pc):
    # Same equality-and-predecessor semantics as AOSP Android12 Arm index lookup.
    low,high=0,len(starts)
    while low<high:
        mid=(low+high)//2
        if starts[mid]==pc:return mid
        if pc<starts[mid]:high=mid
        else:low=mid+1
    return high-1 if high else None
def wrapper_state(spawn):
    rows=spawn["patches"]
    need(len(rows)==2 and [r["name"] for r in rows]==["respawn_gr","respawn_bl"],"wrapper names")
    code={}
    for r in rows:
        p=bytes.fromhex(r["payload_hex"])
        need(digest(p)==r["payload_sha256"],"wrapper payload digest")
        need(0<r["instruction_bytes"]<=len(p) and r["instruction_bytes"]%4==0,"wrapper code extent")
        for off in range(0,r["instruction_bytes"],4):
            pc=r["slot_rva"]+off
            need(pc not in code,"wrapper overlap")
            code[pc]=struct.unpack("<I",at(p,off,4))[0]
    # Precise *authored* A32 stack read/write recognition, conservative CFG.
    # No stock game instructions execute; both conditional branches explored.
    entry=[r["slot_rva"] for r in rows]
    pending=[(x,0) for x in entry]; seen=set();exits=[]
    expected_stock={0x4FB550,0x4FB774}
    while pending:
        pc,delta=pending.pop()
        if (pc,delta) in seen:continue
        need(pc in code and delta in (0,16),"unexpected code/depth")
        seen.add((pc,delta));w=code[pc]
        if w==0xe92d100e:
            need(delta==0,"repeated save frame")
            pending.append((pc+4,16));continue
        if w==0xe8bd100e:
            need(delta==16,"unexpected restore")
            pending.append((pc+4,0));continue
        if w==0xe12fff1e:
            need(delta==0,"return with unrestored SP")
            exits.append(("return",delta));continue
        if (w>>25)&7==5:
            cond=w>>28;need(cond!=15 and not (w&(1<<24)),"unreviewed linked or BLX transfer")
            disp=w&0xffffff;dest=pc+8+4*(disp if disp<0x800000 else disp-(1<<24))
            if dest in code:pending.append((dest,delta))
            else:
                need(cond==14 and delta==0 and dest in expected_stock,"unreviewed external branch")
                exits.append(("stock_tail",delta))
            if cond!=14:pending.append((pc+4,delta))
            continue
        # Source has no other use of SP register; check common data-processing/
        # transfer operands and reject all other block transfers or indirect jumps.
        need((w>>25)&7!=4 and w&0x0ffffff0 not in (0x012fff10,0x012fff30),"unexpected other transfer")
        need(((w>>16)&15)!=13 and ((w>>12)&15)!=13,"unreviewed SP operand")
        pending.append((pc+4,delta))
    need({pc for pc,d in seen}==set(code),"unreachable wrapper instruction")
    need(len(exits)==3,"unexpected exit count")
    return seen,exits

def audit(raw,phase_bytes,spawn_bytes):
    need(len(raw)==16776768 and digest(raw)==SOURCE_SHA,"wrong exact owner native")
    need(digest(phase_bytes)==PHASE_SHA and digest(spawn_bytes)==SPAWN_SHA,"wrong authored manifest")
    phase,spawn=json.loads(phase_bytes),json.loads(spawn_bytes)
    need(raw[:7]==b"\x7fELF\x01\x01\x01","not ELF32 LE")
    et,ma,ver,entry,phoff,shoff,eflags,ehsize,phent,phnum,shent,shnum,shstr=struct.unpack("<HHIIIIIHHHHHH",at(raw,16,36))
    need((et,ma,ver,ehsize,phent,shent)==(3,40,1,52,32,40),"ELF identities")
    ph=tuple(struct.unpack("<8I",at(raw,phoff+i*32,32)) for i in range(phnum))
    need(ph==tuple(map(tuple,phase["expected_phdr"])),"PHDR differs")
    sections=[struct.unpack("<10I",at(raw,shoff+i*40,40)) for i in range(shnum)]
    names=at(raw,sections[shstr][4],sections[shstr][5])
    def name(s):
        a=s[0];z=names.index(0,a);return names[a:z].decode("ascii")
    named={name(s):s for s in sections}
    # Only geometry of projected descriptors, not creation/modification of a game binary.
    rx=spawn["rx"];fo=align(len(raw),4096);n=fo+4096;sz=(phnum+1)*32
    projected=((PT_PHDR,fo,rx,rx,sz,sz,4,4),)+ph[1:]+((PT_LOAD,fo,rx,rx,4096,4096,5,4096),)
    for p in (ph,projected):
        need(all(x[6] in (4,5,6) for x in p if x[0]==PT_LOAD),"load permission")
    ex=[x for x in ph if x[0]==PT_EXIDX];need(len(ex)==1,"EXIDX descriptor count")
    ex=ex[0];need(ex[4]==ex[5] and ex[4]%8==0,"EXIDX extent")
    idx=[];desc=[];range_bytes=at(raw,ex[1],ex[4])
    for i,(w,d) in enumerate(struct.iter_unpack("<II",range_bytes)):
        idx.append(ex[2]+i*8+prel31(w));desc.append(d)
    need(all(x<=y for x,y in zip(idx,idx[1:])),"EXIDX descending")
    need(idx[-1]==phase["exidx_end"] and desc[-1]==1,"terminal sentinel")
    duplicate=sum(x==y for x,y in zip(idx,idx[1:]))
    need(duplicate==phase["exidx_equal_starts"],"EXIDX duplicate count")
    s=named[".ARM.exidx"];need((s[1],s[3],s[4],s[5])==(PT_EXIDX,ex[2],ex[1],ex[4]),"section/segment EXIDX discord")
    dyn=named[".dynamic"]; strs=sections[dyn[6]]; dp=[x for x in ph if x[0]==2]
    need(len(dp)==1 and dyn[1]==6 and strs[1]==3,"dynamic / string section classification")
    need((dyn[3],dyn[4],dyn[5])==(dp[0][2],dp[0][1],dp[0][4]),"dynamic section/segment discord")
    need(all(0<x[4] and x[4]+x[5]<=len(raw) for x in (dyn,strs)),"section range")
    need(0<shoff and shoff%4==0 and shoff+shnum*40<=len(raw),"section table range")
    state,exits=wrapper_state(spawn)
    # Different PC normalization choices still exceed the original sentinel in this projection.
    scans={}
    for label,shift in (("wrapper_rva",0),("wrapper_file_offset",rx-fo)):
        cnt=Counter()
        for pc,depth in sorted(state):
            i=find_entry(idx,pc-shift)
            cnt["terminal_cantunwind" if i==len(idx)-1 and desc[i]==1 else "other_or_none"]+=1
        scans[label]=dict(cnt)
    return {"owner_native_sha256":SOURCE_SHA,"exidx_range_sha256":digest(range_bytes),"exidx_entries":len(idx),
            "duplicate_original_starts":duplicate,"terminal_exidx_rva":hex(idx[-1]),
            "old_geometry_4096":geometry(ph,len(raw),4096),"projected_geometry_4096":geometry(projected,n,4096),
            "old_geometry_16384":geometry(ph,len(raw),16384),"projected_geometry_16384":geometry(projected,n,16384),
            "old_phdr_predicates":phdr_predicates(ph,phoff,len(raw)),"projected_phdr_predicates":phdr_predicates(projected,fo,n),
            "section_header_count":len(sections),"original_dynamic_sections_match":True,
            "original_unwind_section_names":[key for key in named if "exidx" in key or "extab" in key or "eh_frame" in key or "debug_frame" in key],
            "new_wrapper_pc_states_in_original_alloc_executable_sections":sum(any((s[2]&6)==6 and s[3]<=pc< s[3]+s[5] for s in sections) for pc,_ in state),
            "cfg_unique_pc_depth_states":len(state),"cfg_saved_depths":dict(Counter(str(d) for pc,d in state)),
            "cfg_normal_exits":dict(Counter(x[0] for x in exits)),"modeled_exidx_lookup":scans,
            "actual_android_loader_tested":False,"native_unwinder_executed":False,"new_unwind_verified":False,"deployment_admitted":False}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("original_native","phase_layout_manifest","spawn_manifest"):p.add_argument(n,type=Path)
    a=p.parse_args()
    print(json.dumps(audit(a.original_native.read_bytes(),a.phase_layout_manifest.read_bytes(),a.spawn_manifest.read_bytes()),indent=2,sort_keys=True))
