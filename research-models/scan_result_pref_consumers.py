"""Bounded direct ARM preference-call/string reference inventory. Read-only."""
import argparse,hashlib,json,struct,bisect
from capstone import *
from capstone.arm import *
NATIVE="ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e"
SCRIPTS="003a9328531c129813b71313bd5de49e1cf34d4fb4649a4f97b19e7b1f38dccf"
def run(raw,symbols):
 if hashlib.sha256(raw).hexdigest()!=NATIVE or hashlib.sha256(symbols).hexdigest()!=SCRIPTS:raise ValueError("wrong exact original evidence")
 script=json.loads(symbols)
 phoff=struct.unpack_from('<I',raw,28)[0];phn=struct.unpack_from('<H',raw,44)[0];phs=struct.unpack_from('<H',raw,42)[0]
 load=[struct.unpack_from('<8I',raw,phoff+k*phs) for k in range(phn) if struct.unpack_from('<I',raw,phoff+k*phs)[0]==1]
 def word(a):
  for _,o,v,_,fs,_,_,_ in load:
   if v<=a and a+4<=v+fs:return struct.unpack_from('<I',raw,o+a-v)[0]
  return None
 rs={x['Address']:x['Value'] for x in script['ScriptString']}
 names={x['Address']:x['Name'] for x in script['ScriptMethod']}
 m=Cs(CS_ARCH_ARM,CS_MODE_ARM)
 m.detail=True
 zaddr=next(a for a,v in rs.items() if v=='zongfen')
 targets={x['Address'] for x in script['ScriptMethod'] if x['Name'] in ('UnityEngine.PlayerPrefs$$GetInt','UnityEngine.PlayerPrefs$$SetInt')}
 starts=sorted(set(script['Addresses'])|set(names))
 candidates={}
 for a,w in enumerate(struct.iter_unpack('<I',raw[:16121904-(16121904%4)])):
  ins=w[0]
  if ins>>28==15 or (ins&0x0e000000)!=0xa000000:continue
  delta=ins&0xffffff
  if delta&0x800000:delta-=0x1000000
  tgt=a*4+8+delta*4
  if tgt not in targets:continue
  k=bisect.bisect_right(starts,a*4)-1
  if k<0 or k+1>=len(starts):continue
  start,end=starts[k:k+2]
  if start not in names or end-start>100000:continue
  candidates.setdefault((start,end),[]).append((a*4,tgt))
 hits=[]
 for (a,z),calls in candidates.items():
  ins=list(m.disasm(raw[a:z],a))
  by={x.address:x for x in ins}
  matches=[]
  for i,o in enumerate(ins):
   if o.id!=ARM_INS_LDR or len(o.operands)!=2:continue
   d,src=o.operands
   if d.type!=ARM_OP_REG or src.type!=ARM_OP_MEM or src.mem.base!=ARM_REG_PC or src.mem.index:continue
   val=word(o.address+8+src.mem.disp)
   if val is None:continue
   for p in ins[i+1:i+10]:
    if p.id==ARM_INS_LDR and len(p.operands)==2:
     dd,ss=p.operands
     if ss.type==ARM_OP_MEM and ss.mem.base==ARM_REG_PC and ss.mem.index==d.reg and ss.mem.disp==0 and word((p.address+8+val)&0xffffffff)==zaddr:
      matches.append((o.address,p.address,(p.address+8+val)&0xffffffff))
      break
    rw=p.regs_access()[1]
    if d.reg in rw or p.mnemonic.startswith(("bl","bx","pop")):break
  if matches:
   hits.append((a,z,calls,matches))
 
 return {"evidence":"static_direct_branch_and_pcrel_string_inventory","matched_method_candidates":len(candidates),
         "string_reference_matches":len(hits),"methods":[{"name":names[a],"start":hex(a),"end_exclusive":hex(z),
          "range_sha256":hashlib.sha256(raw[a:z]).hexdigest(),"preference_branches":[[hex(ad),names[t]] for ad,t in calls],
          "exact_string_loads":[[hex(x) for x in row] for row in matches]} for a,z,calls,matches in hits],
         "limit":"Same-method reference and direct branch candidates; not complete call graph, call argument dataflow, reachability or scene binding."}
if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("native");p.add_argument("script_map")
 a=p.parse_args()
 with open(a.native,"rb") as f: raw=f.read()
 with open(a.script_map,"rb") as f: symbols=f.read()
 print(json.dumps(run(raw,symbols),indent=2))
