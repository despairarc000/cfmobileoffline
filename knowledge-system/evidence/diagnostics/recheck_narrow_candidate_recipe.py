#!/usr/bin/env python3
"""Read-only source/recipe check for previously published candidate and fixture receipt.
Inputs: exact authored spawn_guard.py, spawn_manifest.json, candidates_receipt.json,
previous stationary manifest.json. No original binary, installer or target writes.
"""
import hashlib, json, sys
from pathlib import Path
PINS=["f9dee539fd719d62569073df411e701603b809a4","025df0260448dd7334dd7004d9cbadd8f666df6f",
      "c3a1588a5b7e739460ffc1477836e7a1d21c6f13","852499604f5f54a9201536a35872e482db97fb83"]
def gitblob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def digest(b):return hashlib.sha256(b).hexdigest()
def decode_branch(at,word):
    if word>>25&7!=5:return None
    imm=word&((1<<24)-1)
    if imm&(1<<23):imm-=1<<24
    return [word>>28,bool(word>>24&1),at+8+4*imm]
def overlap(a,b,field):return max(a["slot_rva"],b["slot_rva"])<min(a["slot_rva"]+a[field],b["slot_rva"]+b[field])
def run(raw):
    if [gitblob(x) for x in raw]!=PINS:raise ValueError("Unexpected source blob; no QA run")
    source,manifest,old_receipt,stationary=raw
    ns={"__name__":"authored_recipe_check"};exec(compile(source,"spawn_guard.py","exec"),ns)
    m=json.loads(manifest);r=json.loads(old_receipt);s=json.loads(stationary)
    rows=ns["make_rows"]();assert rows==m["patches"],"recipe drift"
    external={}
    for p in rows:
        code=bytes.fromhex(p["payload_hex"]);assert digest(code)==p["payload_sha256"]
        assert len(code)==p["payload_len"]<=p["capacity"] and p["instruction_bytes"]%4==0
        start=p["slot_rva"];end=start+p["instruction_bytes"];allbranches=[]
        for i in range(0,p["instruction_bytes"],4):
            b=decode_branch(start+i,int.from_bytes(code[i:i+4],"little"))
            if b and not(start<=b[2]<end):allbranches.append(b)
        assert allbranches==p["external_branches"]
        external[p["name"]]=allbranches
    assert external["respawn_gr"]==[[14,False,rows[1]["slot_rva"]+8]]
    assert external["respawn_bl"]==[[14,False,0x4FB550],[14,False,0x4FB774]]
    assert not overlap(rows[0],rows[1],"capacity")
    conflicts=[[a["name"],b["name"]] for a in s["patches"] for b in rows if overlap(a,b,"capacity")]
    emitted=[[a["name"],b["name"]] for a in s["patches"] for b in rows if overlap(a,b,"payload_len")]
    assert len(conflicts)==2 and not emitted
    return {"source_pins":PINS,"manifest_exact":True,"payload_lengths":[p["payload_len"] for p in rows],
     "encoded_external_branches":external,"stationary_reserved_capacity_conflicts":conflicts,
     "stationary_emitted_byte_conflicts":emitted,"previous_external_QA_counts":r["counts"],
     "original_bytes_independently_checked":False,"new_native_executions":0,"new_android":0}
if __name__=="__main__":
    # File paths or JSON array of UTF-8 source strings from standard input.
    raw=[Path(x).read_bytes() for x in sys.argv[1:]] if len(sys.argv)==5 else [x.encode() for x in json.load(sys.stdin)]
    print(json.dumps(run(raw),indent=2,sort_keys=True))
