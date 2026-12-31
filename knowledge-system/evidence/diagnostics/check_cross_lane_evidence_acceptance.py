#!/usr/bin/env python3
"""Synthetic evidence acceptance comparator, not a native/Android receipt parser.
Independent verifier context (expected scope, trusted rows, source stages, closed
windows) is fixed by fixture. A receipt's self-declared authority proves nothing.
Every SUPPORTED verdict means supported ONLY within this synthetic evidence class.
No trust authentication, cryptographic signature, game APIs or device proof here.
"""
import copy, json
H="illustrative-build-fingerprint"
S={"build":H,"variant":"ordinary-control","scene":1,"manager":1,"round":1,"mode":"TDM","rule":"respawn"}
A={"slot":7,"object":"object-address-7","birth":10}
B={"slot":7,"object":"object-address-7","birth":11}
K={"scene":1,"binding":2,"contactA":"unity:4/1","contactB":"unity:8/1"}
V={"actor":A,"binding":4,"target":"effect:11","serial":3}
def ev(src,n,kind,identity,**kw):
    return {"source":src,"seq":n,"kind":kind,"scope":dict(S),"tier":"synthetic_fixture","identity":copy.deepcopy(identity),**kw}
def label(e): return (e["source"],e["seq"])
def row_id(e): return ":".join(map(str,label(e)))
def spec(kind,ids):return {"claim":kind,"identities":ids}
# Each trust source has authorized observation types, not generic authority.
ALLOW={
 "motor":{"request","wait_admission","wait_terminal"},
 "world":{"position","pose"},
 "life":{"removal_confirmed","birth","health_ready"},
 "ledger":{"ledger_commit"},
 "os":{"os_overlap"},
 "ui":{"unity_overlap"},
 "route":{"contact_correlation"},
 "widget":{"widget_overlap"},
 "consumer":{"consumer_overlap"},
 "binding":{"binding_resolved"},
 "producer":{"effect_request"},
 "renderer":{"submission"},
 "screen":{"visible"},
 "observer":{"window_marker"},
}
SYNTH="SUPPORTED_SYNTHETIC"
U="INSUFFICIENT"
I="INVALID"
C="CONFLICTING"
def read(receipt,ctx):
    if receipt.get("scope")!=ctx["scope"] or receipt.get("tier")!=ctx["tier"]: return I,{},set()
    if receipt.get("claim")!=ctx["claim"]["claim"]:return I,{},set()
    rows,dup={},set()
    for r in receipt["events"]:
        try:k=row_id(r)
        except (KeyError,TypeError):return I,{},set()
        if not isinstance(r.get("seq"),int) or isinstance(r["seq"],bool) or r["seq"]<0:return I,{},set()
        if (r.get("source") not in ALLOW or r.get("kind") not in ALLOW[r["source"]] or
            r.get("scope")!=ctx["scope"] or r.get("tier")!=ctx["tier"]):
            continue # irrelevant/untrusted rows cannot strengthen a claim
        # Authorization is not boolean supplied by the row. We compare exact
        # authenticated fixture observation content independently from transport.
        ref=ctx["trusted"].get(k)
        # In the verifier's context, distinct authenticated assertions for the
        # same ID are a conflict, not two independent observations.
        if isinstance(ref,list):
            if any(candidate!=ref[0] for candidate in ref[1:]):return C,{},set()
            ref=ref[0] if ref else None
        if ref is None or r!=ref:continue
        if k in rows:
            if rows[k]!=r:return C,{},set()
            dup.add(k)
        rows[k]=r
    # Contradictory identities from the actual authorized observation set cannot be
    # silently repaired by selecting the convenient row. Trusted events are immutable.
    # Check consistency of authoritative bridge directions AND source-local order.
    arcs=[(a,b) for a,b in ctx.get("bridges",[]) if a in rows and b in rows]
    arcs += [(k,l) for k,x in rows.items() for l,y in rows.items()
             if x["source"]==y["source"] and x["source"] in ctx["acquisition_order_sources"] and x["seq"]<y["seq"]]
    for source in {a for a,b in arcs}:
        seen={source}
        while True:
            more={b for a,b in arcs if a in seen}
            if source in more:return C,{},set()
            if more<=seen:break
            seen|=more
    return None,rows,dup
def ordered(x,y,ctx,rows):
    if not x or not y:return False
    if x["source"]==y["source"]:
        return x["seq"]<y["seq"] and x["source"] in ctx["acquisition_order_sources"]
    # Cross-source causal bridges are authenticated separately with specific IDs.
    # Presence in same file or after[] typed into a row does not grant authority.
    arcs=ctx.get("bridges",[])
    src,dst=row_id(x),row_id(y)
    nodes={src}
    while True:
        more={b for a,b in arcs if a in nodes and a in rows and b in rows}
        if dst in more:return True
        if more<=nodes:return False
        nodes|=more
def verdict(receipt,ctx):
    err,rows,dup=read(receipt,ctx)
    if err:return err
    def one(kind,ident):
        matches=[r for r in rows.values() if r["kind"]==kind and r["identity"]==ident]
        return matches[0] if len(matches)==1 else None
    claimed=ctx["claim"]; ident=claimed["identities"]; q=claimed["claim"]
    if q=="motion":
        a=[r for r in rows.values() if r["kind"]=="position" and r["identity"]==ident]
        if len(a)!=2:return U
        a.sort(key=lambda r:r["seq"])
        if not ordered(*a,ctx,rows) or not a[0].get("basis") or a[0].get("basis")!=a[1].get("basis"):return U
        if any(not isinstance(x.get("position"),list) or len(x["position"])!=3 or any(type(v) not in (int,float) for v in x["position"]) for x in a):return U
        if a[0].get("position")==a[1].get("position"):return "SAME_SAMPLED_POSITION_SYNTHETIC" # no proof of no motion
        return SYNTH # observed displacement only
    if q=="movement_pose":
        a=one("position",ident);p=one("pose",ident)
        return SYNTH if a and p and a.get("frame")==p.get("frame") and a.get("frame") is not None else U
    if q=="replacement":
        old,new=ident
        a=one("removal_confirmed",old);b=one("birth",new);c=one("health_ready",new)
        if old["birth"]==new["birth"] or old["slot"]!=new["slot"]:return U
        return SYNTH if a and b and c and ordered(a,b,ctx,rows) and ordered(b,c,ctx,rows) else U
    if q=="ledger":
        a=one("ledger_commit",ident)
        if not a or a.get("ledger_scope")!=claimed.get("ledger_scope") or a.get("observer_receipt")==None:return U
        return SYNTH
    if q=="touch_end_to_end":
        # Each stage has own identity domain; require explicit correct correlation.
        o=one("os_overlap",ident["os"]);u=one("unity_overlap",ident["unity"])
        l=one("contact_correlation",ident)
        w=one("widget_overlap",ident["unity"]);c=one("consumer_overlap",ident["unity"])
        if not all([o,u,l,w,c]):return U
        if len(set(ident["os"]))!=2 or ident["unity"]["contactA"]==ident["unity"]["contactB"]:return U
        if l.get("os_event")!=row_id(o) or l.get("ui_event")!=row_id(u):return U
        if not ordered(u,w,ctx,rows) or not ordered(w,c,ctx,rows):return U
        return SYNTH if w.get("both_held") is True and c.get("both_active") is True else U
    if q=="visual_causal":
        a,b,c,d=[one(k,ident) for k in ("binding_resolved","effect_request","submission","visible")]
        if not all([a,b,c,d]) or a.get("binding_stage")!="live" or a.get("status")!="resolved" or c.get("submitted") is not True:return U
        if not all(ordered(x,y,ctx,rows) for x,y in ((a,b),(b,c),(c,d))):return U
        if d.get("visibility")=="seen":return SYNTH
        vc=ctx.get("visual_negative_coverage",{})
        if d.get("visibility")=="explicit_absent" and vc=={"event":row_id(d),"identity":ident,"scope":ctx["scope"],"matched_window":True,"unobstructed":True,"complete":True}:
            return "CONTRADICTED_SYNTHETIC_IN_SAMPLED_WINDOW"
        return U
    if q=="one_admission_complete_window":
        # Absence claim needs trusted completeness for this exact domain/range.
        w=ctx.get("window")
        if not w or not w["closed"] or w["lost"]!=0 or w["scope"]!=ctx["scope"]:return U
        src=w["source"]
        a=[r for r in rows.values() if r["source"]==src and w["first"]<=r["seq"]<=w["last"]]
        if src not in ctx["acquisition_order_sources"] or {r["seq"] for r in a}!=set(range(w["first"],w["last"]+1)):return U
        if any(row_id(r) in dup for r in a):return U # duplicate transport not unique game execution evidence
        admissions=[r for r in a if r["kind"]=="wait_admission" and r["identity"]==ident]
        return SYNTH if len(admissions)==1 else U
    return I

def setup(q,identity,events,bridges=(),**extra):
    c={"scope":S,"tier":"synthetic_fixture","claim":spec(q,identity),
       "trusted":{row_id(x):copy.deepcopy(x) for x in events},
       "acquisition_order_sources":list(ALLOW),"bridges":[(row_id(a),row_id(b)) for a,b in bridges],
       **extra}
    receipt={"scope":copy.deepcopy(S),"tier":"synthetic_fixture","claim":q,"events":copy.deepcopy(events)}
    return receipt,c

def main():
    results={}
    def run(name,r,c,expected):
        got=verdict(r,c);assert got==expected,(name,expected,got);results[name]=got
    def test(name,q,identity,events,expected=SYNTH,bridges=(),**kw):
        r,c=setup(q,identity,events,bridges,**kw);run(name,r,c,expected);return r,c
    def alter(r):return copy.deepcopy(r)
    m1=ev("world",1,"position",A,position=[1,2,3],basis="world-meter")
    m2=ev("world",2,"position",A,position=[2,2,3],basis="world-meter")
    pose=ev("world",3,"pose",A,frame=6,label="moving")
    r,c=test("net_displacement_is_observed_not_causal","motion",A,[m1,m2])
    run("reordered_transport_not_acquisition_order",{"scope":S,"tier":"synthetic_fixture","claim":"motion","events":[m2,m1]},c,SYNTH)
    x=alter(r);x["scope"]["variant"]="stationary-diagnostic";run("variant_mismatch",x,c,I)
    x=alter(r);x["tier"]="runtime_trace";run("self_upgraded_evidence_class",x,c,I)
    x=alter(r);x["events"][1]["position"]=[999,0,0];run("self_asserted_tampered_row",x,c,U)
    cc=copy.deepcopy(c);cc["trusted"][row_id(m2)]=[m2,x["events"][1]];run("authenticated_conflicting_same_event_id",r,cc,C)
    test("motion_stage_disguised_as_motor_source","motion",A,[m1,ev("motor",2,"position",A,position=[2,2,3],basis="world-meter")],U)
    test("motor_request_not_actual_motion","motion",A,[ev("motor",1,"request",A,intent="travel")],U)
    test("same_looking_replacement_not_motion","motion",A,[m1,ev("world",2,"position",B,position=[2,2,3],basis="world-meter")],U)
    test("different_coordinate_basis","motion",A,[m1,ev("world",2,"position",A,position=[2,2,3],basis="local-screen")],U)
    test("missing_world_coordinates_not_displacement","motion",A,[m1,ev("world",2,"position",A,basis="world-meter")],U)
    test("same_endpoints_not_proof_no_motion","motion",A,[m1,ev("world",2,"position",A,position=[1,2,3],basis="world-meter")],"SAME_SAMPLED_POSITION_SYNTHETIC")
    test("observed_pose_same_frame", "movement_pose",A,[ev("world",1,"position",A,position=[0,0,0],frame=6),pose])
    test("other_frame_pose_not_simultaneous", "movement_pose",A,[ev("world",1,"position",A,position=[0,0,0],frame=7),pose],U)
    rem=ev("life",1,"removal_confirmed",A);birth=ev("life",2,"birth",B);ready=ev("life",3,"health_ready",B)
    test("separate_lifetimes_same_storage_proven","replacement",[A,B],[rem,birth,ready])
    test("birth_not_readiness","replacement",[A,B],[rem,birth],U)
    test("same_life_same_label_not_birth","replacement",[A,A],[rem,ev("life",2,"birth",A),ev("life",3,"health_ready",A)],U)
    test("removal_order_wrong","replacement",[A,B],[ev("life",3,"removal_confirmed",A),ev("life",1,"birth",B),ev("life",2,"health_ready",B)],U)
    led={"manager":1,"round":1,"ledgerEpoch":5}
    r,c=setup("ledger",A,[ev("ledger",1,"ledger_commit",A,ledger_scope=led,observer_receipt="r0")]);c["claim"]["ledger_scope"]=led
    run("old_ledger_independent_settlement",r,c,SYNTH)
    r,c=setup("ledger",A,[ev("ledger",1,"ledger_commit",A,ledger_scope={"manager":1,"round":2,"ledgerEpoch":5},observer_receipt="r1")]);c["claim"]["ledger_scope"]=led
    run("visible_score_new_round_not_old_ledger",r,c,U)
    T={"os":["os:4/1","os:8/1"],"unity":K}
    os=ev("os",1,"os_overlap",T["os"]);ui=ev("ui",3,"unity_overlap",K)
    bridge=ev("route",4,"contact_correlation",T,os_event=row_id(os),ui_event=row_id(ui))
    w=ev("widget",7,"widget_overlap",K,both_held=True)
    co=ev("consumer",2,"consumer_overlap",K,both_active=True)
    test("qualified_two_contact_chain","touch_end_to_end",T,[os,ui,bridge,w,co],bridges=[(ui,w),(w,co)])
    test("OS_overlap_not_Unity_delivery","touch_end_to_end",T,[os],U)
    test("integer_contact_ids_are_not_cross_layer_correlation","touch_end_to_end",T,[os,ui,w,co],U,bridges=[(ui,w),(w,co)])
    test("widget_overlap_not_visible_consumer","touch_end_to_end",T,[os,ui,bridge,w],U,bridges=[(ui,w)])
    test("independent_local_ordinals_not_causality","touch_end_to_end",T,[os,ui,bridge,w,co],U)
    vb=ev("binding",10,"binding_resolved",V,binding_stage="live",status="resolved");vr=ev("producer",7,"effect_request",V);vs=ev("renderer",2,"submission",V,submitted=True);vv=ev("screen",1,"visible",V,visibility="seen")
    test("qualified_visual_binding_call_submission_and_visibility","visual_causal",V,[vb,vr,vs,vv],bridges=[(vb,vr),(vr,vs),(vs,vv)])
    test("static_metadata_cannot_promote_live_binding","visual_causal",V,[ev("binding",10,"binding_resolved",V,binding_stage="static",status="resolved"),vr,vs,vv],U,bridges=[(vb,vr),(vr,vs),(vs,vv)])
    test("source_local_sequence_and_bridge_conflict","motion",A,[m1,m2],C,bridges=[(m2,m1)])
    test("causal_cycle_conflicting","visual_causal",V,[vb,vr,vs,vv],C,bridges=[(vb,vr),(vr,vs),(vs,vv),(vv,vb)])
    vk=ev("screen",1,"visible",V,visibility="explicit_absent")
    test("negative_without_complete_matched_view_unknown","visual_causal",V,[vb,vr,vs,vk],U,bridges=[(vb,vr),(vr,vs),(vs,vk)])
    test("direct_negative_only_in_complete_sampled_window","visual_causal",V,[vb,vr,vs,vk],"CONTRADICTED_SYNTHETIC_IN_SAMPLED_WINDOW",bridges=[(vb,vr),(vr,vs),(vs,vk)],visual_negative_coverage={"event":row_id(vk),"identity":V,"scope":S,"matched_window":True,"unobstructed":True,"complete":True})
    test("resolved_effect_not_rendered","visual_causal",V,[vb,vr],U,bridges=[(vb,vr)])
    test("render_submission_not_visible","visual_causal",V,[vb,vr,vs],U,bridges=[(vb,vr),(vr,vs)])
    old=copy.deepcopy(V);old["serial"]=2
    test("old_pulse_visible_not_current_pulse", "visual_causal",V,[vb,vr,vs,ev("screen",1,"visible",old,visibility="seen")],U,bridges=[(vb,vr),(vr,vs)])
    test("cross_source_list_order_not_visual_link","visual_causal",V,[vb,vr,vs,vv],U)
    # Window protocol distinguishes a missing event from an observed quiet interval.
    a=ev("motor",1,"request",A);b=ev("motor",2,"wait_admission",A);d=ev("motor",3,"wait_terminal",A)
    window={"source":"motor","scope":S,"first":1,"last":3,"closed":True,"lost":0}
    r,c=test("complete_window_exactly_one_qualified_admission","one_admission_complete_window",A,[a,b,d],window=window)
    x=alter(r);x["events"]=[a,d];run("sequence_gap_cannot_prove_absence",x,c,U)
    x=alter(r);x["events"].append(b);run("transport_duplicate_cannot_be_extra_or_absent_game_admission",x,c,U)
    test("declared_lost_event_cannot_prove_absence","one_admission_complete_window",A,[a,b,d],U,window={**window,"lost":1})
    test("unclosed_window_cannot_prove_absence","one_admission_complete_window",A,[a,b,d],U,window={**window,"closed":False})
    print(json.dumps({"schema":"cross-lane-synthetic-receipt-gate-v1","cases":len(results),"results":results,
      "evidence":"synthetic only; no provider/authentication/runtime proof"},indent=2,sort_keys=True))
if __name__=="__main__":main()
