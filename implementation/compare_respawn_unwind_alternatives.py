#!/usr/bin/env python3
"""Read-only EXIDX alternative metadata arithmetic; no relocated index or ELF output."""
from collections import Counter
import argparse
import json
from pathlib import Path
import struct
import audit_respawn_unwind as pre

def encode_prel31(target,place):
    d=target-place
    pre.need(-(1<<30)<=d<(1<<30),"PREL31 range")
    return d&0x7fffffff

def group_state(state):
    exact={}
    for pc,depth in state:
        pre.need(pc not in exact or exact[pc]==depth,"ambiguous stack state at PC")
        exact[pc]=depth
    ranges=[]
    for pc,depth in sorted(exact.items()):
        if ranges and ranges[-1][1]==pc and ranges[-1][2]==depth:
            ranges[-1]=(ranges[-1][0],pc+4,depth)
        else:ranges.append((pc,pc+4,depth))
    markers=[]
    for i,(start,end,depth) in enumerate(ranges):
        markers.append((start,depth))
        if i+1==len(ranges) or ranges[i+1][0]!=end:markers.append((end,None))
    return exact,ranges,markers

# Short format compact recipe semantics selected from EHABI. Only VSP add and
# Finish are modeled. This is not a runtime personality implementation.
def compact_ops(desc):
    pre.need(desc>>24==0x80,"unreviewed compact personality")
    return ((desc>>16)&255,(desc>>8)&255,desc&255)
def synthetic_step(desc,regs):
    v=regs.copy();vsp=v[13]
    for code in compact_ops(desc):
        if code<0x40:vsp+=(code<<2)+4
        elif code==0xb0:
            v[13]=vsp;v[15]=v[14]
            return v
        else:raise ValueError("unmodeled opcode")
    raise ValueError("no explicit Finish")

LEAF=0x80b0b0b0
SAVE16=0x8003b0b0

def run(raw,phase_bytes,spawn_bytes):
    old=pre.audit(raw,phase_bytes,spawn_bytes)
    phase,spawn=json.loads(phase_bytes),json.loads(spawn_bytes)
    ph=phase["expected_phdr"];ex=[x for x in ph if x[0]==pre.PT_EXIDX][0]
    starts=[];original_entries=[]
    for i,(w,d) in enumerate(struct.iter_unpack("<II",pre.at(raw,ex[1],ex[4]))):
        loc=ex[2]+i*8;target=loc+pre.prel31(w)
        semantic=("cantunwind",1) if d==1 else ("compact",d) if d>>31 else ("external",loc+4+pre.prel31(d))
        starts.append(target);original_entries.append(semantic)
    state,_=pre.wrapper_state(spawn)
    exact,ranges,markers=group_state(state)
    new_starts=starts+[pc for pc,dep in markers]
    pre.need(new_starts[len(starts)]>starts[-1] and all(x<y for x,y in zip(new_starts[len(starts):],new_starts[len(starts)+1:])),"marker order")

    # Address arithmetic only. Equal new-table file/virtual placement is a
    # projection to avoid an additional file-vs-VA decoder hypothesis.
    hypothetical_table=pre.align(spawn["rx"]+4096,4096)
    rebased=Counter()
    for i,(target,(kind,value)) in enumerate(zip(starts,original_entries)):
        loc=hypothetical_table+8*i
        encoded=encode_prel31(target,loc)
        pre.need(loc+pre.prel31(encoded)==target,"changed original index target")
        if kind=="external":
            data=encode_prel31(value,loc+4)
            pre.need(loc+4+pre.prel31(data)==value,"changed extab destination")
        # Compact and cantunwind descriptors are position independent, unchanged.
        rebased[kind]+=1
    for i,(pc,_) in enumerate(markers,len(starts)):
        loc=hypothetical_table+8*i
        pre.need(loc+pre.prel31(encode_prel31(pc,loc))==pc,"new marker displacement")
    changed=[]
    controls=0
    for i,t in enumerate(starts):
        if i and t==starts[i-1]:
            a=pre.find_entry(starts,t);b=pre.find_entry(new_starts,t)
            ka,kb=original_entries[a],original_entries[b]
            changed.append({"rva":hex(t),"old_row":a,"new_row":b,"changed_descriptor_identity":ka!=kb,"old_kind":ka[0],"new_kind":kb[0]})
    # Compare semantic descriptor selection at every distinct original start and
    # at the address immediately before it, retaining duplicate pair distinctions.
    changed_exact=0;changed_before=0
    for t in sorted(set(starts)):
        for p,is_exact in ((t,True),(t-1,False)):
            a=pre.find_entry(starts,p);b=pre.find_entry(new_starts,p)
            na=original_entries[a] if a is not None else None
            nb=original_entries[b] if b is not None else None
            if na!=nb:
                if is_exact:changed_exact+=1
                else:changed_before+=1
            controls+=1
    fixture_count=Counter();actual_recipes={None:None,0:LEAF,16:SAVE16}
    for pc,depth in exact.items():
        marker_index=pre.find_entry(new_starts,pc)-len(starts)
        pre.need(0<=marker_index<len(markers),"wrapper missed")
        actual=markers[marker_index][1]
        pre.need(actual==depth,"wrong wrapper depth recipe")
        for k in range(4):
            entry_sp=0x8000+k*0x100
            values=[0x10000+i*13+k for i in range(16)]
            values[13]=entry_sp-depth;values[14]=0x200000+4*k;values[15]=pc
            want=(entry_sp,values[14],values[4:12])
            for label,d in (("range_selected",actual),("all_frameless",0),("all_save16",16)):
                r=synthetic_step(actual_recipes[d],values)
                ok=(r[13],r[15],r[4:12])==want
                fixture_count[label+"_pass" if ok else label+"_fail"]+=1
    # Every byte in two explicit holes selects CANTUNWIND in modeled appended range.
    gap_checks=0
    for i,(pc,d) in enumerate(markers):
        if d is None:
            end=markers[i+1][0] if i+1<len(markers) else spawn["rx"]+4096
            for p in range(pc,end,4):
                ix=pre.find_entry(new_starts,p)-len(starts)
                pre.need(markers[ix][1] is None,"padding classified as wrapper")
                gap_checks+=1


    # Count-neutral alternative: omit only strictly increasing interior redundant
    # CANTUNWIND boundaries AFTER final duplicate, retaining old original bytes
    # and terminal sentinel in the source. This is an abstract selection model,
    # not an emitted table; deliberately do not export removal locations.
    final_dup=max(i for i in range(1,len(starts)) if starts[i]==starts[i-1])
    eligible=[i for i in range(final_dup+1,len(starts)-1)
              if starts[i-1]<starts[i]<starts[i+1]
              and original_entries[i-1]==original_entries[i]==("cantunwind",1)]
    omit=set(eligible[:len(markers)])
    count_neutral={"eligible_adjacent_cantunwind_boundaries_after_final_duplicate":len(eligible),"eligible_for_eleven_count_neutral_boundaries":len(omit)==len(markers)}
    return {"count_neutral_abstract_counterfactual":count_neutral,"evidence":"read_only_exact_owner_index_and_authored_cfg_synthetic_unwind",
            "owner_native_sha256":old["owner_native_sha256"],"original_index_entries":len(starts),
            "original_rebase_semantic_counts":dict(rebased),"projected_new_markers":len(markers),
            "projected_total_entries":len(new_starts),"projected_index_bytes":len(new_starts)*8,
            "hypothetical_table_va_equal_file_offset":hex(hypothetical_table),
            "range_count":len(ranges),"gap_marker_count":sum(d is None for _,d in markers),
            "synthetic_recipe_checks":dict(fixture_count),"gap_lookup_checks":gap_checks,
            "original_start_and_before_selection_comparisons":controls,
            "changed_exact_original_lookup":changed_exact,"changed_before_original_lookup":changed_before,
            "duplicate_pair_comparisons":changed,"frameless_only_old_sentinel_states":old["cfg_unique_pc_depth_states"],
            "old_terminal_preserved":True,"actual_android_unwind_tested":False,
            "relocated_table_materialized":False,"vendor_image_materialized":False,
            "deployment_admitted":False}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for x in ("original_native","phase_layout_manifest","spawn_manifest"):p.add_argument(x,type=Path)
    a=p.parse_args();print(json.dumps(run(a.original_native.read_bytes(),a.phase_layout_manifest.read_bytes(),a.spawn_manifest.read_bytes()),indent=2,sort_keys=True))
