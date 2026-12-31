# Reproduce the synthetic pointer ownership comparison

This standalone authored Python model has **no game code, binary inputs, network or third-party dependencies**. Python 3.12.16 was used; 3.10+ required. Save the code below as `pointer_capture_model.py`, run `python3 pointer_capture_model.py`; compare the complete JSON with [receipt](../manifests/PLAYER_POINTER_OWNERSHIP_CONTRACT_2026-12-31.json)'s `results`. The suite's first 225 histories per alternative are directly comparable; only the candidate has additional 2,166 contract stress histories. This is a policy-model test, not original-code replay, actual UI dispatcher or device execution. The source fixture explicitly gives valid route/lifetime/scene/binding/sequence and complete-snapshot indicators; these do not come from the phone. Individual cases stop at first assertion failure, so isolated negative tests are included to prevent masking specific issues. No false claim of exhaustive behavior.

```python
"""Synthetic input ownership comparison; no game or device code. Python 3.10+ stdlib."""
from dataclasses import dataclass,field
from collections import Counter
from itertools import permutations,product
import json
W=("joystick","look","button")
@dataclass(frozen=True)
class Event:
    kind:str
    pid:int
    gen:int
    seq:int
    dest:str
    pos:tuple[int,int]=(0,0)
    scene:int=1
    binding:int=1
    route:str|None=None # authoritative routed widget, separate from observed callback
    @property
    def token(self):return (self.scene,self.pid,self.gen)
@dataclass
class Widget:
    epoch:int=1
    enabled:bool=True
    held:bool=False
    pos:tuple[int,int]=(0,0)
    delta:tuple[int,int]=(0,0)
    presses:int=0
    releases:int=0
    toggle:bool=False
    owner:tuple|None=None
@dataclass
class Entry:
    token:tuple
    dest:str
    binding:int
    seq:int
    status:str
class Capture:
    """First admitted Down owns a widget. No implicit handoff. The source provides trustworthy
    token generations, destination and sequence at acquisition; callbacks are serialized."""
    def __init__(self,kind="lease"):
        self.kind=kind
        self.scene=1
        self.w={n:Widget() for n in W}
        self.entries={}
        self.snap=-1
        self.present=set()
    def free(self,en,normal=False):
        if en.status!="held":return
        w=self.w[en.dest]
        if w.owner!=en.token:return # Never clear the wrong widget/lifetime.
        w.owner=None;w.held=False;w.pos=(0,0);w.delta=(0,0)
        if normal and en.dest=="button":w.releases+=1
        en.status="closed"
    def event(self,e):
        if self.kind=="global":return self._global(e)
        if self.kind=="shared":return self._shared(e)
        if self.kind=="id_only":return self._id(e)
        if self.kind=="reset_all":return self._reset_all(e)
        if e.scene!=self.scene or e.dest not in self.w or e.route!=e.dest:return
        w=self.w[e.dest]
        if not w.enabled or w.epoch!=e.binding:return
        if e.seq<=self.snap and e.token not in self.present:return
        prev=self.entries.get(e.pid)
        if prev and prev.token[2]>e.gen:return
        if not prev or prev.token!=e.token:
            if prev:self.free(prev) # authenticated newer lifetime makes old capture obsolete
            en=Entry(e.token,e.dest,e.binding,e.seq,"closed")
            self.entries[e.pid]=en
            if e.kind=="down" and w.owner is None and e.seq>self.snap:
                en.status="held";w.owner=e.token;w.held=True;w.pos=e.pos;w.delta=(0,0)
                if e.dest=="button":w.presses+=1;w.toggle=not w.toggle
            return
        en=prev
        if (en.dest,en.binding)!=(e.dest,e.binding):return # route frozen; no fallback / cross-widget
        if en.status!="held":return # duplicates / blocked contacts never become presses
        if e.kind in ("up","cancel"):
            self.free(en,normal=e.kind=="up");en.seq=max(en.seq,e.seq)
        elif e.kind=="move" and e.seq>en.seq:
            if e.dest=="look":
                w.delta=tuple(d+b-a for d,b,a in zip(w.delta,e.pos,w.pos))
            w.pos=e.pos;en.seq=e.seq
        # duplicate Down has no effect, including no new baseline or button toggle
    def consume(self,n):
        d=self.w[n].delta;self.w[n].delta=(0,0);return d
    def snapshot(self,scene,seq,tokens,complete=True):
        if self.kind!="lease" or not complete or scene!=self.scene or seq<=self.snap:return
        self.snap=seq;self.present=set(tokens)
        for en in self.entries.values():
            if en.status=="held" and en.seq<=seq and en.token not in self.present:self.free(en)
    def disable(self,dest):
        for en in self.entries.values():
            if en.dest==dest:self.free(en)
        w=self.w[dest];w.enabled=False;w.epoch+=1;w.toggle=False
        if self.kind!="lease":w.held=False;w.owner=None;w.pos=(0,0);w.delta=(0,0)
    def enable(self,dest):self.w[dest].enabled=True
    def scene_reset(self):
        for d in W:self.disable(d);self.enable(d)
        self.scene+=1;self.entries={};self.snap=-1;self.present=set()
    # Comparators: deliberately minimal alternatives; same motion/edge semantics.
    def _legacy_apply(self,e,key,guard,all_reset=False):
        if e.dest not in self.w:return
        w=self.w[e.dest]
        if not w.enabled:return
        if e.kind=="down":
            if guard and w.owner is not None:return
            w.owner=key;w.held=True;w.pos=e.pos;w.delta=(0,0)
            if e.dest=="button":w.presses+=1;w.toggle=not w.toggle
        elif e.kind=="move" and (not guard or w.owner==key):
            if e.dest=="look":w.delta=tuple(d+b-a for d,b,a in zip(w.delta,e.pos,w.pos))
            w.pos=e.pos
        elif e.kind in ("up","cancel") and (not guard or w.owner==key):
            for x in self.w.values() if all_reset else [w]:
                x.owner=None;x.held=False;x.pos=(0,0);x.delta=(0,0)
            if e.dest=="button" and e.kind=="up":w.releases+=1
    def _shared(self,e):self._legacy_apply(e,e.pid,False)
    def _id(self,e):self._legacy_apply(e,e.pid,True)
    def _reset_all(self,e):self._legacy_apply(e,e.pid,True,True)
    def _global(self,e):
        if e.kind=="down" and any(x.held for x in self.w.values()):return
        self._legacy_apply(e,e.pid,True)

def make(kind,pid,seq,dest,pos=(0,0),gen=1,scene=1,binding=1,route=None):
    return Event(kind,pid,gen,seq,dest,pos,scene,binding,route or dest)
def run(kind):
    ok=Counter();bad=Counter();examples={}
    def check(group,label,fn):
        try:fn(Capture(kind));ok[group]+=1
        except AssertionError as exc:
            bad[group]+=1;examples.setdefault(group,{"case":label,"assertion":str(exc)})
    def expect(b,why):assert b,why
    # Complete serial down/up and sample; compatibility target is observable intent, not Unity smoothing.
    for n,p in product(W,(0,9)):
        def single(c):
            w=c.w[n];c.event(make("down",p,1,n,(10,8)))
            expect(w.held,"single down")
            c.event(make("move",p,2,n,(13,9)))
            expect(w.pos==(13,9),"single movement")
            if n=="look":expect(c.consume(n)==(3,1),"single look");expect(c.consume(n)==(0,0),"no duplicate delta")
            c.event(make("up",p,3,n));expect(not w.held and w.pos==(0,0),"single release")
            if n=="button":expect((w.presses,w.releases,w.toggle)==(1,1,True),"one intended button edge")
        check("ordinary",repr((n,p)),single)
    for p,q in ((0,1),(9,2)):
      # Independent controls: every down/move/up ordering consistent with each finger's own stream.
      # 20 interleavings (choose 3 of 6); include multiple independent paired control types.
      for n,m in (("joystick","look"),("button","look"),("button","joystick")):
        a=[make("down",p,1,n,(10,8)),make("move",p,3,n,(13,9)),make("up",p,5,n)]
        b=[make("down",q,2,m,(110,68)),make("move",q,4,m,(112,67)),make("up",q,6,m)]
        for arrangement in sorted(set(permutations((0,0,0,1,1,1)))):
          def two(c):
            streams=[iter(a),iter(b)];active=set()
            for who in arrangement:
                e=next(streams[who]);c.event(e)
                if e.kind=="down":active.add(e.dest)
                if e.kind=="up":active.remove(e.dest)
                expect({d for d in W if c.w[d].held}==active,"independent active set changed")
                if e.dest=="look" and e.kind=="move":expect(c.consume("look") in ((3,1),(2,-1)),"look displacement changed")
          check("independent",repr((p,q,n,m,arrangement)),two)
      for n,down_order,release_order in product(W,(False,True),(False,True)):
        ids=(q,p) if down_order else (p,q);first,second=ids
        def same(c):
            w=c.w[n];c.event(make("down",first,1,n,(10,8)));c.event(make("down",second,2,n,(110,68)))
            c.event(make("move",first,3,n,(13,9)))
            expect(w.pos==(13,9),"second down replaced initial capture or movement")
            if n=="look":expect(c.consume(n)==(3,1),"cross-finger delta")
            c.event(make("move",second,4,n,(111,67)));expect(w.pos==(13,9),"nonowner drag admitted")
            a,z=(first,second) if release_order else (second,first)
            c.event(make("up",a,5,n));expect(w.held==(a!=first),"wrong finger released capture")
            c.event(make("move",z,6,n,(16,11)))
            if z==first:expect(w.held and w.pos==(16,11),"owner lost after foreign up")
            else:expect(not w.held and w.pos==(0,0),"implicit handoff")
            c.event(make("up",z,7,n));expect(not w.held,"owner not released")
            if n=="button":expect((w.presses,w.releases,w.toggle)==(1,1,True),"phantom button click/toggle")
        check("same_widget",(n,ids,release_order),same)
      for n in W:
        def stale(c):
            w=c.w[n]
            c.event(make("down",p,1,n,(10,8),gen=1));c.event(make("move",p,3,n,(15,10),gen=1))
            c.event(make("down",p,1,n,(100,80),gen=1));expect(w.pos==(15,10),"duplicate down reset baseline")
            c.event(make("move",p,2,n,(12,9),gen=1));expect(w.pos==(15,10),"old move went backward")
            c.event(make("up",p,4,n,gen=1));c.event(make("down",p,5,n,(30,20),gen=2))
            c.event(make("up",p,4,n,gen=1));expect(w.held and w.pos==(30,20),"late old up canceled reused ID")
            c.event(make("move",p,3,n,(90,90),gen=1));expect(w.pos==(30,20),"late old move changed new capture")
            c.event(make("up",p,7,n,gen=2));expect(not w.held,"new lifetime did not end")
            c.event(make("down",p,5,n,(30,20),gen=2));expect(not w.held,"duplicate old down reactivated")
            c.event(make("up",p,10,n,gen=3));c.event(make("down",p,8,n,(30,20),gen=3));expect(not w.held,"up-before-down resurrected ended life")
            if n=="button":expect((w.presses,w.releases)==(2,2),"duplicate edges")
        check("stale_out_of_order",(p,n),stale)
        def lost(c):
            w=c.w[n];c.event(make("down",p,1,n,(10,8)))
            c.snapshot(1,3,(),complete=False);expect(w.held,"incomplete snapshot canceled contact")
            c.snapshot(1,2,((1,p,1),));expect(w.held,"still-present stationary finger canceled")
            c.snapshot(1,1,());expect(w.held,"stale snapshot canceled valid owner")
            c.event(make("move",p,6,n,(13,9)))
            c.snapshot(1,4,());expect(w.held,"older snapshot canceled newer move")
            c.snapshot(1,8,());expect(not w.held and w.pos==(0,0),"lost release not repaired")
            c.event(make("move",p,7,n,(14,9)));expect(not w.held,"late move revived lost contact")
            c.event(make("down",q,7,n,(14,9)));expect(not w.held,"late unknown down revived expired contact")
            c.event(make("down",p,9,n,(20,20),gen=2));expect(w.held,"fresh press should work")
            if n=="button":expect((w.presses,w.releases)==(2,0),"snapshot must cancel, not invent release click")
        check("lost_release",(p,n),lost)
        def life(c):
            w=c.w[n];other=c.w["look" if n!="look" else "joystick"];z="look" if n!="look" else "joystick"
            c.event(make("down",p,1,n,(10,8)));c.event(make("down",q,2,z,(10,8)))
            c.disable(n);expect(not w.held and other.held,"disable leaked or cleared unrelated owner")
            c.enable(n);c.event(make("down",p,3,n,(20,20),gen=2,binding=1));expect(not w.held,"old widget binding reactivated")
            c.event(make("down",p,4,n,(30,20),gen=3,binding=2));expect(w.held,"new widget binding cannot acquire")
            c.scene_reset();expect(all(not x.held for x in c.w.values()),"scene left stale state")
            c.event(make("down",p,5,n,(20,20),gen=4,binding=2));expect(not w.held,"old scene acquired new widget")
            c.event(make("down",p,1,n,(40,20),gen=1,scene=2,binding=3));expect(w.held,"new scene cannot acquire reused ID")
            c.event(make("cancel",p,2,n,gen=1,scene=2,binding=3));expect(not w.held,"cancel left owner")
        check("lifecycle",(p,n),life)
      for n,m in permutations(W,2):
       for wrong_first in (False,True):
        def overlap(c):
            # Destination n is selected by the source on Down; the extra callback to m is erroneous.
            correct=make("down",p,1,n,(10,8));misrouted=make("down",p,1,m,(10,8),route=n)
            for e in ([misrouted,correct] if wrong_first else [correct,misrouted]):c.event(e)
            expect(c.w[n].held and not c.w[m].held,"same physical event activated multiple widgets")
            c.event(make("down",q,2,m,(20,12)));expect(c.w[m].held,"independent finger in other widget blocked")
            c.event(make("up",p,3,m,route=n));expect(c.w[m].held and c.w[n].held,"cross-routed release canceled action")
            c.event(make("up",p,3,n));expect(c.w[m].held and not c.w[n].held,"owner release affected other widget")
            c.event(make("up",q,4,m));expect(not c.w[m].held,"second release")
        check("overlap",(p,q,n,m,wrong_first),overlap)
    # Isolate failure mechanisms so a first failed assertion does not mask a later defect.
    for n,p in product(W,(0,9)):
        def reuse(c):
            w=c.w[n];c.event(make("down",p,1,n,(10,8)))
            c.event(make("up",p,2,n));c.event(make("down",p,3,n,(30,20),gen=2))
            c.event(make("up",p,2,n));expect(w.held,"old terminal destroyed a fresh pointer life")
        check("reused_id_terminal",(n,p),reuse)
        def rebind(c):
            w=c.w[n];c.event(make("down",p,1,n,(10,8)));c.disable(n);c.enable(n)
            c.event(make("down",p,1,n,(10,8)));expect(not w.held,"old binding admitted after re-enable")
        check("stale_binding",(n,p),rebind)
        def duplicate(c):
            w=c.w[n];c.event(make("down",p,1,n,(10,8)))
            c.event(make("move",p,2,n,(13,9)));c.event(make("down",p,1,n,(10,8)))
            expect(w.held and w.pos==(13,9),"duplicate Down reset the baseline")
            if n=="button":expect(w.presses==1 and w.toggle,"duplicate Down changed button edge")
        check("duplicate_down",(n,p),duplicate)
        def reordered(c):
            w=c.w[n];c.event(make("down",p,1,n,(10,8)))
            c.event(make("move",p,4,n,(15,11)));c.event(make("move",p,2,n,(11,8)))
            expect(w.pos==(15,11),"stale Move changed newer state")
        check("old_move",(n,p),reordered)
    # Termination policy: no pending look impulse after scoped cancellation, no
    # phantom normal-release action from a cancel, and no timeout on a known-live hold.
    for cancel in ("cancel","disable","scene"):
      for n in W:
       def termination(c):
        w=c.w[n];c.event(make("down",3,1,n,(10,8)));c.event(make("move",3,2,n,(14,8)))
        # Simulate idle by consuming repeatedly, while keeping the real contact present.
        for seq in range(3,8):
            c.snapshot(1,seq,((1,3,1),));expect(w.held,"known-present stationary contact lost")
        if cancel=="cancel":c.event(make("cancel",3,9,n))
        elif cancel=="disable":c.disable(n)
        else:c.scene_reset()
        expect(not w.held and w.pos==(0,0) and c.consume(n)==(0,0),"cancel left queued intent")
        if n=="button":expect(w.releases==0,"cancellation synthesized a release edge")
        if cancel!="cancel":expect(not w.toggle,"old temporary widget toggle survived rebind")
       check("termination",(cancel,n),termination)
    if kind=="lease":
        for n in W:
         def authority(c):
            w=c.w[n]
            c.event(Event("down",7,1,1,n,(10,8),route=None))
            expect(not w.held,"no authenticated route")
            c.event(make("down",7,2,n,(20,8),gen=2))
            expect(w.held,"qualified fresh source")
            c.snapshot(1,3,(),complete=False);expect(w.held,"guessed absence cleared contact")
            c.snapshot(1,4,((1,7,2),));expect(w.held,"present lifetime canceled")
            c.snapshot(1,5,());expect(not w.held,"complete absence not reconciled")
            c.event(make("down",7,4,n,(20,8),gen=2));expect(not w.held,"old source resurrected")
         check("missing_authority",n,authority)
        # Invariant check across all reorderings of 6 callbacks for two gestures sharing a
        # widget. Some Down events arrive after their own Up; they must not resurrect.
        # Invalid duplicate routing is also injected. Acquisition -> delivery is abstracted.
        for n in W:
         for arrangement in permutations(range(6)):
          def arbs(c):
            stream=[make("down",1,1,n,(10,8)),make("move",1,2,n,(13,9)),make("up",1,3,n),
                    make("down",2,4,n,(110,68)),make("move",2,5,n,(115,70)),make("up",2,6,n)]
            ended=set()
            for idx in arrangement:
                e=stream[idx]
                other="button" if n!="button" else "look"
                c.event(make(e.kind,e.pid,e.seq,other,e.pos,route=n))
                c.event(e)
                if e.kind=="up":ended.add(e.token)
                holders=[x for x in c.w.values() if x.held]
                expect(len(holders)<=1,"two owners for same widget")
                expect(all(x.owner not in ended for x in holders),"terminal lifetime revived")
                expect(not c.w[other].held,"wrong target acquired")
            expect(not c.w[n].held,"all terminal callbacks delivered, ownership stuck")
          check("arbitrary_delivery", (n,arrangement),arbs)
        # Deliberate safety/liveness limitation of out-of-order ingress: if no admitted Down
        # existed before Move/snapshot, do not invent an action from currently held state.
        for n in W:
         def quarantine(c):
            w=c.w[n]
            c.event(make("move",7,11,n,(20,20),gen=1))
            c.event(make("down",7,10,n,(15,15),gen=1));expect(not w.held,"late Down resurrected ambiguous ownership")
            c.event(make("up",7,12,n,gen=1));c.event(make("down",7,13,n,(15,15),gen=2))
            expect(w.held,"fresh lifetime denied")
            c.event(make("down",7,14,"button" if n!="button" else "look",(50,50),gen=3))
            expect(not w.held,"new authenticated lifetime didn't retire old owner")
         check("conservative_recovery",n,quarantine)
    return {"passed":dict(sorted(ok.items())),"failed":dict(sorted(bad.items())),"first_failed_example":examples,
            "total":sum(ok.values())+sum(bad.values()),"passed_total":sum(ok.values())}
if __name__=="__main__":
    out={k:run(k) for k in ("shared","global","reset_all","id_only","lease")}
    print(json.dumps(out,indent=2,sort_keys=True))
```
