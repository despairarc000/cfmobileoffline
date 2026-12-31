#!/usr/bin/env python3
"""Run on the same source bytes as check_mode_oracles.py, supplied on stdin."""
from check_mode_oracles import WIRING, confirmed_difference, report
import hashlib
import copy, json, sys
raw=sys.stdin.buffer.read()
if hashlib.sha1(('blob %d\0' % len(raw)).encode('ascii')+raw).hexdigest()!=WIRING:
    raise SystemExit('source pin mismatch; no tests run')
src=json.loads(raw)
r=report(src)
def expect(k,cond):
    if not cond: raise SystemExit('MISMATCH: '+k)
    print(k)
p=r["projections"]; o=r["ordinary_active_only"]; f=r["prefabs"]
expect("all_pairs_vs_typed_requests", p["all"]["not_separated"]==[[1,7]] and p["all"]["total_pairs"]==36)
expect("four_ordinary_prefixes_have_no_conflicting_active_request", o["separated"]==0 and len(o["not_separated"])==6)
expect("team_requests_identical_in_order",r["td_ordered_requests_equal_after_omitting_site"] and r["td_ordered_lengths"]==[20,20])
expect("partial_fields_do_not_default_false",not confirmed_difference({("enabled","grd"):"1"},{},{("enabled","grd")}) and confirmed_difference({("enabled","grd"):"1"},{("enabled","grd"):"0"},{("enabled","grd")}))
expect("missing_false_on_ffa_gate",r["grd_explicitly_enabled_by"]==[8] and r["grd_explicitly_disabled_by"]==[])
expect("actor_label_ambiguity_by_family",[f["owners"][x]["cross_family_name"] for x in ("TD","GR","dz")]==[14,20,20])
expect("root_disjoint_but_shared_names",f["entries"]==f["distinct_roots"]==71 and f["cross_family_roots"]==0 and f["cross_family_name_entries"]==54)
expect("class_signature_positive_control",len(f["enabled_component_class_sets"])==3 and all(len(x["owners"])==1 for x in f["enabled_component_class_sets"]))
# Mutations are read-only artificial variants in RAM of the authored fixture.
# The public pinned CLI deliberately cannot accept these variants.
x=copy.deepcopy(src); e=next(a for a in x["mode_activations"] if a["mode_sa"]==7 and a["field"]=="td"); e["value"]="0"
m=report(x)
expect("opposite_team_enable_request_visible_to_type_aware_projection",m["projections"]["all"]["separated"]==36 and m["ordinary_active_only"]["separated"]==0)
x=copy.deepcopy(src); refs=[i for i,a in enumerate(x["mode_activations"]) if a["mode_sa"]==7]
a,b=refs[:2];x["mode_activations"][a],x["mode_activations"][b]=x["mode_activations"][b],x["mode_activations"][a]
m=report(x)
expect("order_not_confused_with_last_value",not m["td_ordered_requests_equal_after_omitting_site"] and m["projections"]["all"]==p["all"])
x=copy.deepcopy(src); own=next(a for a in x["manager_wiring"] if a["manager"]=="TD"); other=next(a for a in x["manager_wiring"] if a["manager"]=="GR")
elsewhere={a["name"] for a in other["prefab_registries"]["rl"]}; obj=next(a for field in ("grs","bls") for a in own["prefab_registries"][field] if a["name"] in elsewhere)
obj["name"]="fixture-name-not-shared"; m=report(x)
expect("same_root_new_label_does_not_reassign_family",m["prefabs"]["cross_family_name_entries"] < f["cross_family_name_entries"] and m["prefabs"]["enabled_component_class_sets"]==f["enabled_component_class_sets"] and m["prefabs"]["distinct_roots"]==f["distinct_roots"])
