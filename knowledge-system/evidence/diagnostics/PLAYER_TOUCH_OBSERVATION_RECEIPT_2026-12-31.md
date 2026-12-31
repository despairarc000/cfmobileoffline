# Authored observation receipt oracle

The Python below is an offline **validator/test fixture**, not a game's input controller or instrumentation. It needs no file, external dependency, phone, original library or APK. Tested on Python 3.12.16. Save as `touch_receipt_oracle.py`, run `python3 touch_receipt_oracle.py`; compare `count` and case results with [receipt JSON](../manifests/PLAYER_TOUCH_OBSERVATION_RECEIPT_2026-12-31.json). `evaluate(r,attested)` requires trusted caller-established source authority separately from input receipt. The included synthetic fixtures provide that authority for themselves; it cannot be copied into a real runtime receipt. An actual collection/attestation system does not yet exist. Scope for this oracle is deliberately bounded; after scene replacement or a fresh receiver use a new trial. Pure structural validation, not authentication or proof of the source. No game fixes.

```python
"""Authored receipt evaluator, not an observer or game patch. Python 3.10+."""
import json,copy
STAGES=("os","ui","widget","consumer","lifecycle")
SCENARIOS={
 "tap":{"roles":("look",),"drag":False,"release":"look","windows":(),"reset":False},
 "drag":{"roles":("look",),"drag":True,"release":"look","windows":(("drag","look"),),"reset":False},
 "joystick_first":{"roles":("joystick","look"),"drag":True,"release":"look",
                   "windows":(("both","joystick"),("both","look"),("remaining","joystick")),"reset":False},
 "look_first":{"roles":("look","joystick"),"drag":True,"release":"joystick",
               "windows":(("both","joystick"),("both","look"),("remaining","look")),"reset":False},
 "press_transfer":{"roles":("look",),"drag":True,"release":"look","windows":(("drag","look"),),"reset":False},
 "deactivation":{"roles":("look",),"drag":True,"release":None,"windows":(),"reset":True},
}
U="UNKNOWN"; A="AMBIGUOUS"; P="PASS"; F="FAIL"
def grade(b):return U if b is None else (P if b else F)
def evaluate(r,attested=None):
    # attested comes from an independent source verification step; NEVER from receipt labels.
    # The fixture harness may supply simulated authority. No real producer is available.
    attested=set(attested or ())
    def invalid(reason):return {"status":"INVALID","reason":reason}
    try:
        s=r["scope"]; scenario=SCENARIOS[r["scenario"]]; evidence=r["evidence_class"]; rows=r["observations"]
        if evidence not in ("synthetic_fixture","owner_visual","runtime_trace"):return invalid("evidence class")
        if r["schema"]!="cf-touch-observation-v1":return invalid("schema")
        if not isinstance(rows,list) or not isinstance(r["coverage"],dict):return invalid("row or coverage type")
        if any(r["coverage"].get(k) not in ("complete","partial","not_observed") for k in STAGES):return invalid("coverage")
        if not all(isinstance(x["seq"],int) and not isinstance(x["seq"],bool) for x in rows):return invalid("sequence type")
        if any(a["seq"]>=b["seq"] for a,b in zip(rows,rows[1:])):return invalid("duplicate / out-of-order receipt sequence")
        if any(not isinstance(x.get("record_id"),str) or not x["record_id"] for x in rows):return invalid("missing source record ID")
        ids=[(x["stage"],x["record_id"]) for x in rows]
        if len(ids)!=len(set(ids)):return invalid("duplicate source record")
        if any(x["trial"]!=s["trial"] or x["scene"]!=s["scene_epoch"] or x["stage"] not in STAGES for x in rows):
            return invalid("mixed trial/scene (new scope gets separate receipt)")
        bindings=r.get("bindings",{})
        if not isinstance(bindings,dict) or any(not isinstance(v,dict) or not all(isinstance(v.get(k),str) for k in ("receiver","epoch")) for v in bindings.values()):return invalid("malformed binding")
        links=r.get("links",[]); byos={a["os"]:a for a in links}; byui={a["unity"]:a for a in links}; byrole={a["role"]:a for a in links}
        if len(byos)!=len(links) or len(byui)!=len(links) or len(byrole)!=len(links):return invalid("nonbijective contact link set")
        if any(a["role"] not in scenario["roles"] or not all(isinstance(a.get(k),str) and a[k] not in ("","?","unknown") for k in ("os","unity","role")) for a in links):return invalid("unexpected or missing contact identity")
        if any(x.get("kind") not in ("down","move","up","cancel") for x in rows if x["stage"]=="os"):return invalid("OS phase")
        if any(x.get("kind") not in ("down","drag","up","end_drag","cancel") for x in rows if x["stage"]=="ui"):return invalid("UI callback")
        for x in rows:
            st=x["stage"]
            if st=="os" and not isinstance(x.get("contact"),str):return invalid("OS contact token missing")
            if st=="ui" and not all(isinstance(x.get(k),str) for k in ("contact","receiver","binding","role")):return invalid("UI receiver identity missing")
            if st=="widget" and (not all(isinstance(x.get(k),str) for k in ("role","receiver","binding","window")) or (x.get("held") is not None and not isinstance(x["held"],bool))):
                return invalid("widget sample")
            if st=="consumer" and (not all(isinstance(x.get(k),str) for k in ("role","window")) or any(x.get(k) is not None and not isinstance(x[k],bool) for k in ("demand","response"))):
                return invalid("consumer sample")
    except (KeyError,TypeError,ValueError):return invalid("malformed receipt")
    # Only independently established source coverage counts. Visual owner report is still useful
    # in raw receipt, but cannot grant internal stage authority.
    scope_known=all(isinstance(s.get(k),(str,int)) and not isinstance(s.get(k),bool) and s[k] not in ("","?", "unknown") for k in ("build","mode","map","rule","scene_epoch","round_epoch","trial"))
    def ready(stage):return (evidence!="owner_visual" and scope_known and "scope" in attested and "order" in attested and stage in attested and r["coverage"].get(stage)=="complete")
    def stage_rows(k):return [x for x in rows if x["stage"]==k]
    os,ui,widget,consumer,life=map(stage_rows,STAGES)
    axes={k:U for k in ("os_contacts","unity_delivery","recipient_binding","termination","consumer","scope_reset","press_transfer")}
    facts=[]; terminal={}; active=set(); live_at={}; downs={}; os_valid=False; overlapped=False
    if ready("os"):
        for x in rows:
            if x["stage"]=="os":
                c=x["contact"];k=x["kind"]
                if k=="down":
                    if c in active or c in downs:return invalid("reused OS lifetime token")
                    active.add(c);downs[c]=x["seq"]
                elif c not in active:return invalid("OS phase outside contact life")
                elif k in ("up","cancel"):terminal[c]=x["seq"];active.remove(c)
            if len(active)>=2:overlapped=True
            live_at[x["seq"]]=set(active)
        os_valid=True
        # OS-only overlap is meaningful without mapping numeric OS IDs to Unity IDs.
        axes["os_contacts"]=grade(len(downs)==len(scenario["roles"]) and (len(scenario["roles"])==1 or overlapped))
    linked=ready("os") and "correlation" in attested and set(byrole)==set(scenario["roles"])
    # Receipts from complete OS traces can prove role order only through authenticated links.
    if linked and axes["os_contacts"]==P:
        order=[byrole[k]["os"] for k in scenario["roles"]]
        if any(c not in downs for c in order) or any(downs[a]>=downs[b] for a,b in zip(order,order[1:])):axes["os_contacts"]=F
        elif scenario["release"] is not None:
            rel=byrole[scenario["release"]]["os"]
            if rel not in terminal:axes["os_contacts"]=F
            elif len(order)==2 and order[0] not in live_at[terminal[rel]]:axes["os_contacts"]=F
    # The route role of a press transfer is intentional, not inferred from physical contact ID.
    if linked and ready("ui") and "binding" in attested:
        known=[x for x in ui if x["contact"] in byui]
        observed_down={byui[x["contact"]]["role"] for x in known if x["kind"]=="down"}
        drag_for_look=any(x["kind"]=="drag" and byui[x["contact"]]["role"]=="look" for x in known)
        axes["unity_delivery"]=grade(set(scenario["roles"])<=observed_down and drag_for_look==scenario["drag"])
        if axes["unity_delivery"]==P and any(byui[x["contact"]]["os"] not in live_at[x["seq"]] for x in known if x["kind"] in ("down","drag")):
            axes["unity_delivery"]=A # delivery after physical interval; cannot prove coactivity
        unknown_route=any(x["contact"] not in byui for x in ui); wrong=False
        for x in known:
            expected_role=byui[x["contact"]]["role"]
            if r["scenario"]=="press_transfer" and x["kind"] in ("down","up"):
                expected_role="button"
            b=r.get("bindings",{}).get(expected_role)
            if not b or x.get("route") is None:unknown_route=True;continue
            if x["route"]!=b["receiver"] or x["receiver"]!=b["receiver"] or x["binding"]!=b["epoch"] or x["role"]!=expected_role:
                wrong=True
            if x["kind"]=="up":
                c=byui[x["contact"]]["os"]
                if c in live_at.get(x["seq"],set()):facts.append("UI PointerUp while correlated OS contact still active; not a physical lift")
        axes["recipient_binding"]=F if wrong else (U if unknown_route or not known else P)
        if r["scenario"]=="press_transfer":
            same=[x for x in known if x["contact"]==byrole["look"]["unity"]]
            c=byrole["look"]["os"]
            witnesses=[x for x in same if x["kind"]=="up" and x["role"]=="button" and c in live_at[x["seq"]] and any(y["kind"]=="down" and y["role"]=="button" and y["seq"]<x["seq"] for y in same) and any(y["kind"]=="drag" and y["role"]=="look" and y["seq"]>x["seq"] and c in live_at[y["seq"]] for y in same)]
            axes["press_transfer"]= P if witnesses else U
        look=byrole.get("look")
        if look and not any(x["contact"]==look["unity"] and x["kind"]=="end_drag" for x in known):
            facts.append("No look EndDrag in complete UI window; does not by itself prove erroneous release")
    # Termination is actual state at a specified later observed frame, not callback name.
    if linked and ready("widget") and "binding" in attested and scenario["release"] is not None:
        role=scenario["release"];c=byrole[role]["os"]
        b=r.get("bindings",{}).get(role)
        after=[x for x in widget if b and x["window"]=="terminal_settled" and x["role"]==role and x["receiver"]==b["receiver"] and x["binding"]==b["epoch"] and c in terminal and x["seq"]>terminal[c]]
        held={x["held"] for x in after if x["held"] is not None}
        axes["termination"]=A if len(held)>1 else (grade(not next(iter(held))) if held else U)
    # Consumer evidence is actual outcome under an observed demanded gesture, never guessed from
    # widget values. In a paired test, both must overlap at the 'both' sample in the OS trace.
    if linked and ready("consumer") and scenario["windows"]:
        states=[]
        for window,role in scenario["windows"]:
            vals=set()
            contact=byrole[role]["os"]
            for x in consumer:
                if x["window"]!=window or x["role"]!=role or x["demand"] is not True:continue
                at=live_at.get(x["seq"],set())
                if window=="both" and not all(byrole[k]["os"] in at for k in scenario["roles"]):continue
                if window=="remaining" and not (contact in at and byrole[scenario["release"]]["os"] in terminal and terminal[byrole[scenario["release"]]["os"]]<x["seq"]):continue
                if window=="drag" and contact not in at:continue
                if x["response"] is not None:vals.add(x["response"])
            states.append(A if len(vals)>1 else (grade(next(iter(vals))) if vals else U))
        axes["consumer"]=F if F in states else (A if A in states else (P if all(v==P for v in states) else U))
    if scenario["reset"] and linked and ready("lifecycle") and "binding" in attested and ready("widget"):
        b=r.get("bindings",{}).get("look")
        transitions=[x for x in life if b and x.get("kind")=="deactivate" and x.get("receiver")==b["receiver"] and x.get("binding")==b["epoch"] and x.get("completed") is True]
        if len(transitions)==1:
            tr=transitions[0]
            before=[x for x in widget if x["role"]=="look" and x["receiver"]==b["receiver"] and x["binding"]==b["epoch"] and x["seq"]<tr["seq"] and x["window"]=="before_reset" and x["held"] is True]
            states={x["held"] for x in widget if x["role"]=="look" and x["receiver"]==b["receiver"] and x["binding"]==b["epoch"] and x["seq"]>tr["seq"] and x["window"]=="terminal_settled" and byrole["look"]["os"] in live_at[x["seq"]] and byrole["look"]["os"] in live_at[tr["seq"]] and x["held"] is not None}
            axes["scope_reset"]=A if len(states)>1 else grade(not next(iter(states))) if states and before else U
    required=["os_contacts","unity_delivery","recipient_binding"]
    if scenario["release"] is not None:required+=["termination"]
    if scenario["windows"]:required+=["consumer"]
    if scenario["reset"]:required+=["scope_reset"]
    if r["scenario"]=="press_transfer":required+=["press_transfer"]
    # Only scenario-scoped conclusion; actual producer attestation is out of band.
    statuses=[axes[k] for k in required]
    verdict="FAIL" if F in statuses else "PASS" if all(v==P for v in statuses) else ("UNEXERCISED" if not rows else "INCONCLUSIVE")
    return {"status":verdict,"axes":axes,"facts":sorted(set(facts)),"required":required,"qualification":"synthetic_fixture_not_actual_game" if evidence=="synthetic_fixture" else "source_attestation_required"}

AUTH={"scope","order","os","ui","widget","consumer","lifecycle","binding","correlation"}
def fixture(scenario="drag"):
    roles=SCENARIOS[scenario]["roles"]; scene="s1"; trial="synthetic-01"
    r={"schema":"cf-touch-observation-v1","evidence_class":"synthetic_fixture","scenario":scenario,
       "scope":{"build":"fixture-not-a-real-APK","mode":"TDM-fixture","map":"fixture-map","rule":"fixture","scene_epoch":scene,"round_epoch":"r1","trial":trial},
       "coverage":{k:"complete" for k in STAGES},
       "bindings":{k:{"receiver":k+"-receiver","epoch":"b1"} for k in ("look","joystick","button")},
       "links":[{"os":"os:"+k,"unity":"ui:"+k,"role":k} for k in roles],"observations":[]}
    def add(stage,**fields):
        r["observations"].append({"seq":len(r["observations"])+1,"record_id":"fixture-"+str(len(r["observations"])+1),"trial":trial,"scene":scene,"stage":stage,**fields})
    def os(role,kind):add("os",contact="os:"+role,kind=kind)
    def ui(role,kind,target=None):
        dest=target or role
        add("ui",contact="ui:"+role,kind=kind,role=dest,route=dest+"-receiver",receiver=dest+"-receiver",binding="b1",**({"press_target":"button"} if target=="button" else {}))
    def widget(role,held):add("widget",role=role,receiver=role+"-receiver",binding="b1",window="terminal_settled",held=held)
    def consumer(window,role,ok=True):add("consumer",window=window,role=role,demand=True,response=ok)
    first=roles[0];os(first,"down");ui(first,"down", "button" if scenario=="press_transfer" else None)
    if len(roles)==2:
        second=roles[1];os(second,"down");ui(second,"down")
    if scenario!="tap":
        os("look","move")
        if scenario=="press_transfer":ui("look","up","button")
        ui("look","drag")
    if len(roles)==2:
        consumer("both","joystick");consumer("both","look")
    elif scenario in ("drag","press_transfer"):consumer("drag","look")
    if scenario=="deactivation":
        add("widget",role="look",receiver="look-receiver",binding="b1",window="before_reset",held=True)
        add("lifecycle",kind="deactivate",receiver="look-receiver",binding="b1",completed=True)
        widget("look",False)
    else:
        rel=SCENARIOS[scenario]["release"];os(rel,"up")
        if rel=="look" and scenario!="tap":ui(rel,"end_drag")
        elif rel!="look":ui(rel,"up")
        widget(rel,False)
        if len(roles)==2:
            consumer("remaining",first)
            os(first,"up");ui(first,"end_drag" if first=="look" else "up")
            widget(first,False)
    return r

def tests():
    suite=[]
    def case(name,r,status,axis=None,want=None,attested=AUTH,fact=None):
        v=evaluate(r,attested)
        assert v["status"]==status,(name,v)
        if axis:assert v["axes"][axis]==want,(name,v)
        if fact:assert any(fact in x for x in v["facts"]),(name,v)
        suite.append({"name":name,"result":v})
    for name in SCENARIOS:case("ordinary_"+name,fixture(name),P)
    r=fixture("tap");r["observations"][-1]["held"]=True;case("no_drag_latch_stuck",r,F,"termination",F)
    r=fixture("tap");r["observations"]=[x for x in r["observations"] if x["stage"]!="widget"];r["coverage"]["widget"]="partial";case("no_drag_callback_absence_not_a_failure",r,"INCONCLUSIVE","termination",U)
    case("transfer_up_is_not_physical_terminal",fixture("press_transfer"),P,fact="still active")
    r=fixture("drag");next(x for x in r["observations"] if x["stage"]=="ui" and x["kind"]=="drag")["receiver"]="wrong-widget";case("wrong_widget",r,F,"recipient_binding",F)
    r=fixture("drag");next(x for x in r["observations"] if x["stage"]=="ui")["binding"]="old-binding";case("stale_binding",r,F,"recipient_binding",F)
    r=fixture("drag");next(x for x in r["observations"] if x["stage"]=="ui")["route"]=None;case("route_authority_missing",r,"INCONCLUSIVE","recipient_binding",U)
    r=fixture("drag");r["coverage"]["ui"]="partial";case("partial_UI_log",r,"INCONCLUSIVE","unity_delivery",U)
    r=fixture("deactivation");next(x for x in r["observations"] if x["stage"]=="lifecycle")["completed"]=False;case("deactivation_requested_not_completed",r,"INCONCLUSIVE","scope_reset",U)
    r=fixture("deactivation");r["observations"][-1]["held"]=True;case("deactivation_stale_capture",r,F,"scope_reset",F)
    r=fixture("joystick_first");next(x for x in r["observations"] if x["stage"]=="consumer" and x["window"]=="both" and x["role"]=="look")["response"]=False;case("both_contacts_but_camera_stops",r,F,"consumer",F)
    r=fixture("joystick_first");case("no_correlated_ids",r,"INCONCLUSIVE","unity_delivery",U,AUTH-{"correlation"})
    r=fixture("joystick_first");case("OS_only",r,"INCONCLUSIVE","os_contacts",P,{"scope","order","os"})
    r=fixture("drag");r["evidence_class"]="runtime_trace";case("self_declared_runtime_not_attested",r,"INCONCLUSIVE",attested=set())
    r=fixture("drag");r["evidence_class"]="owner_visual";case("owner_visual_not_native",r,"INCONCLUSIVE","recipient_binding",U)
    r=fixture("drag");r["observations"][1]["seq"]=r["observations"][0]["seq"];case("duplicate_sample",r,"INVALID")
    r=fixture("drag");r["observations"][0]["seq"]=1000;case("reordered_rows",r,"INVALID")
    r=fixture("drag");r["observations"][-1]["scene"]="old";case("stale_scene",r,"INVALID")
    r=fixture("joystick_first");r["links"][1]["unity"]=r["links"][0]["unity"];case("ambiguous_contact_link",r,"INVALID")
    r=fixture("drag");r["scope"]["build"]="?";case("unknown_build",r,"INCONCLUSIVE","os_contacts",U)
    r=fixture("tap");r["observations"]=[];r["coverage"]={k:"not_observed" for k in STAGES};case("no_trial",r,"UNEXERCISED")
    r=fixture("drag");r["observations"][-1]["held"]=True;z=copy.deepcopy(r["observations"][-1]);z["seq"]+=1;z["record_id"]="distinct-later-snapshot";z["held"]=False;r["observations"].append(z);case("conflicting_settled_snapshots",r,"INCONCLUSIVE","termination",A)
    r=fixture("deactivation");r["observations"]=[x for x in r["observations"] if not (x["stage"]=="widget" and x["window"]=="before_reset")];case("reset_without_observed_preexisting_capture",r,"INCONCLUSIVE","scope_reset",U)
    r=fixture("drag");r["observations"][-1]["held"]=1;case("numeric_boolean_invalid",r,"INVALID")
    r=fixture("drag");r["bindings"]["look"].pop("epoch");case("incomplete_binding_shape",r,"INVALID")
    r=fixture("drag");r["observations"][1]["record_id"]=r["observations"][0]["record_id"];r["observations"][1]["stage"]="os";case("duplicate_source_record",r,"INVALID")
    r=fixture("drag");z=next(x for x in r["observations"] if x["stage"]=="ui" and x["kind"]=="drag");r["observations"].remove(z);z["seq"]=100;r["observations"].append(z);case("late_drag_not_coactive",r,"INCONCLUSIVE","unity_delivery",A)
    r=fixture("press_transfer");r["observations"]=[x for x in r["observations"] if not (x["stage"]=="ui" and x["kind"]=="up")];case("unobserved_press_transfer_not_pass",r,"INCONCLUSIVE","press_transfer",U)
    r=fixture("deactivation");z=next(x for x in r["observations"] if x["stage"]=="lifecycle");i=r["observations"].index(z);r["observations"].insert(i,dict(z,stage="os",kind="up",contact="os:look",record_id="lift-first"));[(x.update(seq=k+1)) for k,x in enumerate(r["observations"])];case("reset_after_lift_not_discriminating",r,"INCONCLUSIVE","scope_reset",U)
    return {"count":len(suite),"passed_all_expectations":True,"cases":suite}
if __name__=="__main__":print(json.dumps(tests(),indent=2,sort_keys=True))
```
