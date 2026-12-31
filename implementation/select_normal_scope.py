"""Strict read-only scope selector and preflight for one pinned offline game build.

No ELF writing, package creation, signing, network, raw instruction/payload export,
or deployment. Exact existing authored manifests are only used to check compatibility.
"""
import argparse
import collections
import hashlib
import itertools
import json
import pathlib
import struct

SOURCE_SHA="ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e"
SOURCE_SIZE=16776768
APK_SHA="96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209"
RX=0x1081000
RW=0x1085000
PAGE=4096
PINS={
 "phase2":("d165d9feaf0d9743f11b041daa14769e87eeaba8","implementation/manifest.json","258166d57ae5f35f4dd4bfc3dbdf9d33885720730b6ee4675268fafc72090eeb"),
 "spawn":("f3e94fe119c63a3f72dfd44dc4bb66cc9f342f49","implementation/spawn_manifest.json","7cf5a0a9e13c3874d43088305f3a1dcd15f44dff60746590746393841f7fbdf6"),
 "credit":("a9d7a338c69d4471f87d43f19c52a60f889b08f2","implementation/manifest.json","0c39de8dc4ab29ac53839b118fb418c4c65f29c435b12ef118381edd49791a6a"),
 "stationary":("72b7b400072fb728cbd4b763713f381219538173","implementation/manifest.json","9a37c5dbec50a27b52218ddaaf32a438a71a71e8e4af69407e287690c268150c")
}
ALLOWED={
 "stock":(), "phase2":("observer","death_gate","stale_guard"),
 "death-movement":("death_gate",), "stale-action":("stale_guard",),
 "lethal-credit":("lethal_credit",), "timed-respawn":("respawn_gr","respawn_bl")
}
class Refusal(ValueError):pass
def req(v,msg):
    if not v:raise Refusal(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def integer(v):return type(v) is int
def u32(b,o):return struct.unpack_from("<I",b,o)[0]
def word(n):return struct.pack("<I",n)
def transfer(a,t,link):
    d=t-a-8
    req(a%4==t%4==d%4==0 and -(1<<25)<=d<(1<<25),"unreachable direct transfer")
    return word((0xeb000000 if link else 0xea000000)|((d//4)&0xffffff))
def decoded(w,pc):
    if (w>>25)&7!=5:return None
    req(w>>28!=15,"unexpected immediate BLX")
    d=w&0xffffff
    if d>=0x800000:d-=0x1000000
    return [w>>28,bool(w&(1<<24)),pc+8+d*4]
def parse(raw,phase):
    req(len(raw)==SOURCE_SIZE and sha(raw)==SOURCE_SHA,"wrong original native identity")
    req(raw[:7]==b"\x7fELF\x01\x01\x01","not little-endian ELF32")
    et,ma,ver,entry,phoff,shoff,flags,ehsz,phentsz,phnum,shentsz,shnum,shstr=struct.unpack_from("<HHIIIIIHHHHHH",raw,16)
    hdr=[et,ma,flags,phoff,phentsz,phnum,shoff,shentsz,shnum,shstr]
    req(ver==1 and ehsz==52 and hdr==phase["expected_elf"],"original ELF header differs")
    ph=[list(struct.unpack_from("<8I",raw,phoff+i*32)) for i in range(phnum)]
    req(ph==phase["expected_phdr"],"original program headers differ")
    loads=[p for p in ph if p[0]==1]
    align=lambda x:(x+PAGE-1)&-PAGE
    req(all(p[7]==PAGE and p[1]%PAGE==p[2]%PAGE and 0<p[4]<=p[5] and p[1]+p[4]<=len(raw) and p[6] in (4,5,6) for p in loads),"invalid original load")
    req(all(align(a[2]+a[5])<=b[2]//PAGE*PAGE for a,b in zip(loads,loads[1:])),"overlapping original load pages")
    req(RX==max(align(p[2]+p[5]) for p in loads)+PAGE and RW==RX+4*PAGE,"reviewed hypothetical layout differs")
    req((phnum+2)*32<=0x200,"reserved descriptor table does not fit")
    return loads
def map_exec(loads,a,n):
    m=[p for p in loads if p[6]==5 and p[2]<=a and a+n<=p[2]+p[4]]
    req(len(m)==1,"not one file-backed executable original region")
    return m[0][1]+a-m[0][2]
def manifests(data):
    req(set(data)==set(PINS),"exact manifest set needed")
    parsed={}
    for name,(_,_,expected) in PINS.items():
        req(sha(data[name])==expected,"manifest hash differs: "+name)
        parsed[name]=json.loads(data[name])
    phase,spawn,credit,diag=(parsed[n] for n in ("phase2","spawn","credit","stationary"))
    req(phase["native_sha256"]==diag["native_sha256"]==spawn["original_native_sha256"]==credit["source_native_sha256"]==SOURCE_SHA,"source native mismatch")
    req(phase["apk_sha256"]==diag["apk_sha256"]==credit["source_apk_sha256"]==APK_SHA and phase["native_size"]==diag["native_size"]==credit["source_native_bytes"]==SOURCE_SIZE,"source package mismatch")
    req(phase["rx"]==spawn["rx"]==diag["rx"]==RX and phase["rw"]==diag["rw"]==RW and phase["page"]==diag["page"]==PAGE and phase["flag"]==diag["flag"]==RW+512,"layout pins differ")
    r=dict(name="lethal_credit",entry=credit["entry"],entry_link=False,
        entry_original_sha256=credit["displaced_sha256"],entry_branch_sha256=credit["branch_sha256"],
        slot_rva=credit["slot_rva"],slot_offset=credit["slot_offset"],capacity=credit["limit_exclusive"]-credit["slot_rva"],
        instruction_bytes=credit["instruction_bytes"],payload_len=credit["guard_len"],payload_sha256=credit["guard_sha256"],
        payload_hex=credit["guard_hex"],external_branches=credit["external_edges"])
    def normalize(p):return {**p,"entry_link":p.get("entry_link",False)}
    normal=[normalize(p) for p in phase["patches"]]+[normalize(p) for p in spawn["patches"]]+[r]
    stationary=[normalize(p) for p in diag["patches"]]
    req([p["name"] for p in normal]==["observer","death_gate","stale_guard","respawn_gr","respawn_bl","lethal_credit"],"unexpected row identity")
    req([p["name"] for p in stationary]==["observer","death_gate","stale_guard","stationary_guard"],"unexpected diagnostic identity")
    return phase,normal,stationary,credit
def validate_row(raw,loads,p,allow_return=False):
    n,a,slot,cap,code=p["name"],p["entry"],p["slot_rva"],p["capacity"],p["instruction_bytes"]
    req(all(integer(i) and i%4==0 for i in (a,slot,cap,code)) and 0x200<=p["slot_offset"]==slot-RX and 0<cap<=PAGE-p["slot_offset"],"invalid row reservation "+n)
    ix=map_exec(loads,a,4)
    req(ix==a and sha(raw[ix:ix+4])==p["entry_original_sha256"],"original displaced word mismatch "+n)
    if p["entry_link"]:
        orig=decoded(u32(raw,ix),a)
        req(orig and orig[0]==14 and orig[1],"original linked entry is not direct BL")
        targets={"respawn_gr":0x4fb550,"respawn_bl":0x4fb774,"stationary_guard":0xcc5a74}
        req(targets.get(n)==orig[2],"original linked callee differs: "+n)
        map_exec(loads,orig[2],4)
    req(sha(transfer(a,slot,p["entry_link"]))==p["entry_branch_sha256"],"new transfer digest mismatch "+n)
    body=bytes.fromhex(p["payload_hex"])
    req(0<code<=len(body)==p["payload_len"]<=cap and len(body)%4==0 and sha(body)==p["payload_sha256"],"authored body mismatch "+n)
    edges=[];returns=[]
    for i in range(0,code,4):
        w=u32(body,i);pc=slot+i
        if w&0x0ffffff0 in (0x012fff10,0x012fff30):
            req(allow_return and w==0xe12fff1e,"unknown indirect branch "+n)
            returns.append(pc-slot)
        e=decoded(w,pc)
        if e and not slot<=e[2]<slot+code:
            req(not slot+code<=e[2]<slot+cap,"branch enters own literal/reserved span "+n);edges.append(e)
    req(edges==p["external_branches"],"authored branch edges mismatch "+n)
    if allow_return:req(len(returns)==1,"spawn BL body lacks exact caller return")
    return {"name":n,"entry":a,"entry_link":p["entry_link"],"original_word_sha256":p["entry_original_sha256"],"new_transfer_sha256":p["entry_branch_sha256"],
         "slot":[slot,slot+cap],"emitted_end":slot+len(body),"instruction_end":slot+code,"payload_sha256":p["payload_sha256"],"edges":edges,"returns":returns}
def overlaps(a,b):return a[0]<b[1] and b[0]<a[1]
def combined(rows,loads):
    names=[p["name"] for p in rows];req(len(names)==len(set(names)),"duplicate component")
    entries=[(p["entry"],p["entry"]+4) for p in rows]
    for i,p in enumerate(rows):
        for j,q in enumerate(rows[:i]):
            req(not overlaps(p["slot"],q["slot"]),"reserved slot overlap: "+p["name"]+" + "+q["name"])
            req(not overlaps(entries[i],entries[j]),"original entry collision")
    byname={p["name"]:p for p in rows};gr="respawn_gr" in byname;bl="respawn_bl" in byname
    req(gr==bl,"two respawn sides are inseparable")
    for p in rows:
        for _,_,dst in p["edges"]:
            if RX<=dst<RX+PAGE:
                targets=[q for q in rows if q["slot"][0]<=dst<q["instruction_end"]]
                req(len(targets)==1 and p["name"]=="respawn_gr" and targets[0]["name"]=="respawn_bl" and dst==targets[0]["slot"][0]+8,"unexpected cross-component branch target")
            else:
                map_exec(loads,dst,4)
                req(not any(a<=dst<b for a,b in entries),"branch points into another modified entry")
    return True
def prepare(raw,pinned,scope):
    req(scope in ALLOWED,"scope is not a defined isolated planning selection")
    phase,normal,diag,credit=manifests(pinned);loads=parse(raw,phase)
    start,end=credit["original_method_start"],credit["original_method_end"]
    e=map_exec(loads,start,end-start);req(sha(raw[e:e+end-start])==credit["original_method_sha256"],"original receiver span mismatch")
    records=[validate_row(raw,loads,p,p["name"]=="respawn_bl") for p in normal]
    diagnostics=[validate_row(raw,loads,p) for p in diag]
    byname={x["name"]:x for x in records}
    selected=[byname[n] for n in ALLOWED[scope]]
    req(combined(selected,loads),"selected layout refused")
    req(combined(records,loads),"full layout conflict")
    matrix={}
    distinct_groups=("death-movement","stale-action","lethal-credit","timed-respawn")
    for k in range(1,len(distinct_groups)+1):
        for subset in itertools.combinations(distinct_groups,k):
            union=[byname[n] for s in subset for n in ALLOWED[s]]
            req(combined(union,loads),"unexpected compatibility")
            matrix["+".join(subset)]="static_geometry_only"
    conflicts=[(a["name"],b["name"]) for a in diagnostics for b in records if a["name"]=="stationary_guard" and overlaps(a["slot"],b["slot"])]
    req(conflicts==[("stationary_guard","respawn_gr"),("stationary_guard","respawn_bl")],"diagnostic reservations changed")
    # Old/new entry observers compete at the same site despite their distinct marker.
    old_observer=next(p for p in diagnostics if p["name"]=="observer")
    req(old_observer["entry"]==byname["observer"]["entry"] and old_observer["payload_sha256"]!=byname["observer"]["payload_sha256"],"diagnostic observer identity unexpectedly changed")
    return {"schema":"cf-normal-speed-isolated-guard-preflight-v1","original_native_sha256":SOURCE_SHA,
            "selection":scope,"manifest_pins":{k:{"commit":v[0],"path":v[1],"sha256":v[2]} for k,v in PINS.items()},
            "selected_components":selected,"all_normal_records":records,"subset_geometry":matrix,
            "diagnostic_forbidden_reservation_pairs":conflicts,
            "static_all_normal_rows_compatible":True,"descriptor_reserved":[RX,RX+0x200],
            "observer_flag_reserved_if_selected":[RW+512,RW+516],
            "alternative_branch_semantics":"B for Phase2/credit and BL for both spawn call sites",
            "phase2_existing_adapter_compatible_only_for_phase2":True,
            "new_unwind_verified":False,"actual_android":False,"combined_runtime_verified":False,
            "deployment_admitted":False,"transformed_output_created":False}
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("native",type=pathlib.Path);ap.add_argument("scope",choices=sorted(ALLOWED))
    for n in PINS:ap.add_argument("--"+n,type=pathlib.Path,required=True)
    a=ap.parse_args()
    req(a.native.stat().st_size==SOURCE_SIZE,"wrong native input size")
    result=prepare(a.native.read_bytes(),{n:getattr(a,n).read_bytes() for n in PINS},a.scope)
    print(json.dumps(result,indent=2,sort_keys=True))
if __name__=="__main__":main()
