#!/usr/bin/env python3
"""Run with: python3 -B implementation/touch_lifecycle/verify.py
No downloads, game files, dependencies or device required; read-only.
"""
import hashlib
import itertools
import json
from pathlib import Path
import re
import sys
import types
from lifecycle import Binding, BoundInput


BASE_PATH = "knowledge-system/evidence/diagnostics/PLAYER_POINTER_OWNERSHIP_CONTRACT_2026-12-31.md"
PY_SHA256 = "e0186d53ef3b5908a45e9e07e6749e2922b47f29898205a269a603d6e9b10183"


def load_baseline():
    source = (Path(__file__).resolve().parents[2] / BASE_PATH).read_text(encoding="utf-8")
    m = re.findall(r"^```python\n([\s\S]*?)\n```[ \t]*$", source, flags=re.M)
    if len(m) != 1 or hashlib.sha256(m[0].encode()).hexdigest() != PY_SHA256:
        raise RuntimeError("pinned authored baseline fixture does not match")
    mod = types.ModuleType("pinned_pointer_fixture")
    sys.modules[mod.__name__] = mod
    exec(compile(m[0], BASE_PATH, "exec"), mod.__dict__)
    return mod


def check(value, msg):
    if not value:
        raise AssertionError(msg)


def run():
    m = load_baseline()
    Core = m.Capture
    roles = m.W
    old_run = m.run("lease")
    check(old_run["total"] == old_run["passed_total"] == 2391, "historical control changed")

    def b(n, gen, scene=1): return Binding(scene, n, gen)
    def fixture():
        core = Core("lease")
        return core, BoundInput(core, [b(d,1) for d in roles])
    def send(ctl, kind, pid, seq, name, *, inc=1, life=1, scene=1, pos=(0,0), evidence="qualified_contact"):
        return ctl.route(m.make(kind,pid,seq,name,pos,gen=life,scene=scene,binding=inc),evidence=evidence)

    # The old suite itself is unchanged. It requests synchronous lifecycle
    # actions by widget name. Only THIS fixture producer resolves names into
    # acquisition-time bindings; the revised public API has no unqualified close.
    class SynchronousFixture:
        def __init__(self, kind):
            check(kind == "lease","only this reference is revised")
            self.core, self.a = fixture()
            self.w = self.core.w
            self.sc = 1
            self.issued = {n:b(n,1) for n in roles}
        def event(self,e): self.a.route(e,evidence="qualified_contact")
        def consume(self,n): return self.core.consume(n)
        def snapshot(self,scene,seq,tokens,complete=True):
            self.a.reconcile(scene,seq,tokens,complete=complete)
        def disable(self,n): check(self.a.close_widget(self.issued[n]),"fresh disable")
        def enable(self,n):
            old=self.issued[n]
            new=b(n,old.generation+1,self.sc)
            check(self.a.reopen_widget(old,new),"genuine reopen")
            self.issued[n]=new
        def scene_reset(self):
            check(self.a.transition_scene(self.sc,self.sc+1),"genuine transition")
            self.sc+=1
            for n,old in self.issued.items():
                new=b(n,old.generation+1,self.sc)
                check(self.a.bind_scene_widget(new),"genuine new-scene binding")
                self.issued[n]=new
    m.Capture = SynchronousFixture
    try:
        revised_run = m.run("lease")
    finally:
        m.Capture = Core
    check(revised_run == old_run,"revised adapter regressed a historical history")

    # Reproduce the actual old bug for all three controls before testing the fix.
    old_cleared=0
    for name in roles:
        c=Core("lease")
        c.event(m.make("down",7,1,name))
        c.disable(name);c.enable(name)
        c.event(m.make("down",7,2,name,(20,30),gen=2,binding=2))
        check(c.w[name].held,"old comparator did not reach fresh capture")
        c.disable(name)  # delayed duplicate from generation 1 (no parameter for origin)
        check(not c.w[name].held,"historical counterexample did not reproduce")
        old_cleared+=1

    counts = {"stale_lifecycle_permutations":0, "scene_rebind_histories":0,
              "raw_vs_contact_terminal_histories":0, "unobservable_origin_controls":0}
    for name,other in itertools.permutations(roles,2):
        for order in itertools.permutations(("duplicate_close","duplicate_open","old_up","wrong_widget_open")):
            c,ctl=fixture()
            send(ctl,"down",7,1,name)
            send(ctl,"down",8,2,other,pos=(90,90))
            check(ctl.close_widget(b(name,1)),"old close was denied")
            check(not c.w[name].held and c.w[other].held,"old close isolation")
            check(not ctl.bind_scene_widget(b(name,2)),"reopened without predecessor")
            check(ctl.reopen_widget(b(name,1),b(name,2)),"legitimate reopen denied")
            send(ctl,"down",7,3,name,life=2,inc=2,pos=(20,20))
            for action in order:
                if action=="duplicate_close": check(not ctl.close_widget(b(name,1)),action)
                if action=="duplicate_open": check(not ctl.reopen_widget(b(name,1),b(name,2)),action)
                if action=="old_up": check(send(ctl,"up",7,2,name) == "out_of_scope",action)
                if action=="wrong_widget_open": check(not ctl.reopen_widget(b(name,1),b(other,2)),action)
                check(c.w[name].held and c.w[other].held and c.w[name].pos==(20,20),
                      "stale intake interrupted valid held state")
            # Positive progress on BOTH, actual captured movement and proper termination.
            send(ctl,"move",7,4,name,life=2,inc=2,pos=(23,21))
            send(ctl,"move",8,5,other,pos=(91,92))
            check(c.w[name].pos==(23,21) and c.w[other].pos==(91,92),"positive motion")
            send(ctl,"up",7,6,name,life=2,inc=2)
            check(not c.w[name].held and c.w[other].held,"new release isolation")
            send(ctl,"up",8,7,other)
            check(not c.w[other].held,"other release")
            counts["stale_lifecycle_permutations"]+=1

        c,ctl=fixture()
        send(ctl,"down",7,1,name);send(ctl,"down",8,2,other)
        check(ctl.transition_scene(1,2),"valid scene transition")
        check(not c.w[name].held and not c.w[other].held,"scene close failed")
        check(send(ctl,"down",7,1,name,scene=2,inc=2)=="out_of_scope","implicit rebind")
        check(ctl.bind_scene_widget(b(name,2,2)),"explicit fresh bind")
        check(not ctl.bind_scene_widget(b(name,2,2)),"duplicate initial bind")
        send(ctl,"down",7,1,name,scene=2,inc=2)
        check(c.w[name].held,"fresh scene positive control")
        check(not ctl.transition_scene(1,2),"old scene close accepted")
        check(not ctl.close_widget(b(name,1)),"old widget close accepted")
        check(not ctl.reopen_widget(b(name,1),b(name,2)),"old reopen accepted")
        check(not ctl.transition_scene(2,4),"skipped scene accepted")
        check(c.w[name].held and ctl.bind_scene_widget(b(other,2,2)),"valid work blocked")
        send(ctl,"down",8,2,other,scene=2,inc=2)
        send(ctl,"up",7,3,name,scene=2,inc=2)
        check(c.w[other].held,"new scene sibling lost")
        send(ctl,"up",8,4,other,scene=2,inc=2)
        check(not c.w[other].held,"new scene terminal lost")
        counts["scene_rebind_histories"]+=1

        for callback in ("PointerUp", "EndDrag"):
            for true_end in ("up","cancel"):
                c,ctl=fixture()
                send(ctl,"down",7,1,name);send(ctl,"down",8,2,other)
                # Raw recipient notification can be real even mid-contact. Only
                # test no FALSE contact end; no transfer is synthesized/dropped in Unity.
                check(send(ctl,callback,7,3,name,evidence="unity_callback")=="stock_callback_only","raw callback relabel")
                check(c.w[name].held and c.w[other].held,"raw callback ended contact")
                send(ctl,"move",7,4,name,pos=(12,10))
                check(c.w[name].pos==(12,10),"still-live source motion")
                send(ctl,true_end,7,5,name)
                check(not c.w[name].held and c.w[other].held,"independent terminal")
                send(ctl,"up",8,6,other)
                check(not c.w[other].held,"other terminal")
                counts["raw_vs_contact_terminal_histories"]+=1

    # A provenance boundary, not a passing game outcome: falsely re-stamping
    # old disable as CURRENT makes it indistinguishable from the legitimate close.
    for name in roles:
        c,ctl=fixture()
        check(ctl.close_widget(b(name,1)) and ctl.reopen_widget(b(name,1),b(name,2)),"setup")
        send(ctl,"down",7,1,name,life=2,inc=2)
        check(c.w[name].held and ctl.close_widget(b(name,2)) and not c.w[name].held,
              "scope alone should NOT authenticate the producer")
        counts["unobservable_origin_controls"]+=1

    return {"evidence":"authored_python_host_only","archived_reference":{"histories":2391,"matched_after_revision":2391},
            "old_stale_close_cleared_fresh_capture":old_cleared, "new_histories":counts,
            "android_input_observed":False,"game_modified":False}


if __name__ == "__main__":
    print(json.dumps(run(),indent=2,sort_keys=True))
