"""Regression checks for the exact read-only scope-selection contract."""
import argparse,copy,json,pathlib
from select_normal_scope import ALLOWED,Refusal,PINS,prepare,manifests,parse,validate_row,combined,sha,SOURCE_SIZE
def run(raw,m):
    rows={}
    for name,expected in ALLOWED.items():
        r=prepare(raw,m,name)
        if tuple(x["name"] for x in r["selected_components"])!=expected:raise AssertionError(name)
        if r["deployment_admitted"] or r["transformed_output_created"]:raise AssertionError("tried to deploy")
        rows[name]=r
    phase,normal,diag,credit=manifests(m);loads=parse(raw,phase)
    allrows=rows["phase2"]["all_normal_records"]
    drow=validate_row(raw,loads,diag[-1])
    by={r["name"]:r for r in allrows}
    bad=[]
    def refusal(name,fn):
        try:fn()
        except Refusal as e:bad.append({"case":name,"why":str(e)})
        else:raise AssertionError("invalid accepted: "+name)
    refusal("stationary selection",lambda:prepare(raw,m,"stationary"))
    refusal("multiple scopes",lambda:prepare(raw,m,"death-movement+stale-action"))
    refusal("wrong original size",lambda:prepare(raw[:-1],m,"stock"))
    wrong=bytearray(raw);wrong[-1]^=1
    refusal("same-size native mismatch",lambda:prepare(bytes(wrong),m,"stock"))
    mm=dict(m);mm["spawn"]+=b" "
    refusal("changed manifest",lambda:prepare(raw,mm,"timed-respawn"))
    def alter(p,key,v):
        q=dict(p);q[key]=v;return q
    creditrow=normal[-1]
    refusal("wrong displaced digest",lambda:validate_row(raw,loads,alter(creditrow,"entry_original_sha256","0"*64)))
    refusal("wrong transfer digest or link",lambda:validate_row(raw,loads,alter(creditrow,"entry_link",True)))
    refusal("wrong payload digest",lambda:validate_row(raw,loads,alter(creditrow,"payload_sha256","0"*64)))
    refusal("wrong external edges",lambda:validate_row(raw,loads,alter(creditrow,"external_branches",[])))
    refusal("descriptor table reservation",lambda:validate_row(raw,loads,alter(creditrow,"slot_offset",0)))
    refusal("credit entry duplicates death entry",lambda:combined([by["death_gate"],alter(by["lethal_credit"],"entry",by["death_gate"]["entry"])],loads))
    refusal("duplicate component",lambda:combined([by["death_gate"],by["death_gate"]],loads))
    refusal("stationary reserved span collision",lambda:combined([drow,by["respawn_gr"],by["respawn_bl"]],loads))
    refusal("GR-only selection",lambda:combined([by["respawn_gr"]],loads))
    refusal("BL-only selection",lambda:combined([by["respawn_bl"]],loads))
    refusal("branch enters literal space",lambda:combined([alter(by["respawn_gr"],"edges",[[14,False,by["respawn_bl"]["instruction_end"]]]),by["respawn_bl"]],loads))
    refusal("branch enters other modified site",lambda:combined([alter(by["death_gate"],"edges",[[14,False,by["stale_guard"]["entry"]]]),by["stale_guard"]],loads))
    return {"positive_scope_count":len(rows),"scope_components":{k:[p["name"] for p in v["selected_components"]] for k,v in rows.items()},
      "unique_nonempty_repair_subsets_geometry_only":len(rows["stock"]["subset_geometry"]),
      "full_layout_static_pass":rows["stock"]["static_all_normal_rows_compatible"],
      "stationary_conflicts":rows["stock"]["diagnostic_forbidden_reservation_pairs"],"negative_control_count":len(bad),
      "negative_controls":bad,"actual_original_native_read":sha(raw),"actual_android":False,"deployment_admitted":False}
if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("native",type=pathlib.Path)
    for name in PINS:a.add_argument("--"+name,type=pathlib.Path,required=True)
    x=a.parse_args();print(json.dumps(run(x.native.read_bytes(),{k:getattr(x,k).read_bytes() for k in PINS}),indent=2,sort_keys=True))
