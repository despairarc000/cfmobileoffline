#!/usr/bin/env python3
"""Synthetic-only cross-component acceptance fixtures. No game code/assets.

Each result says what a proposed interface could prove, not what old Android does.
The fixture labels grant authoritative epochs/tokens and terminal receipts; no
real-world producer is implemented. Explicitly *model* ledger policy: a proved
archived ledger can settle accepted work after authority closes without mutating
the new owner. This is one option for bookkeeping, not a stock semantic claim.
"""
from dataclasses import dataclass
from itertools import permutations
import json

@dataclass(frozen=True)
class Scope:
    domain: str
    storage: str
    epoch: int

def scope(dom, storage, epoch):
    return Scope(dom, storage, epoch)

def grant(s, **kw): return ("grant",s,kw)
def close(s, **kw): return ("close",s,kw)
def start(s, i, **kw): return ("start",s,{"id":i,**kw})
def event(s, i, **kw): return ("event",s,{"id":i,**kw})
def finish(s, i, **kw): return ("finish",s,{"id":i,**kw})
def proof(s, i, **kw): return finish(s,i,**kw)  # explicitly authenticated unless marked unknown

class AbstractContract:
    def __init__(self, mutant=""):
        self.active={}; self.high={}; self.work={}; self.physical={}; self.latest={}
        self.delivered=set(); self.sequences={}; self.effects=[]; self.mutant=mutant
    def key(self,s): return (s.domain,s.storage)
    def tid(self,s,i):
        # Distinct event producers may legitimately use identical ordinals.
        return (s,i) if self.mutant!="ordinal_only" else i
    def step(self,e):
        op,s,a=e
        k=self.key(s); i=a.get("id"); token=self.tid(s,i)
        authenticated=a.get("authenticated",True)
        if op=="grant":
            if not authenticated: return "unknown"
            if self.mutant!="reopen_scope" and s.epoch<=self.high.get(k,-1): return "reject"
            if k in self.active: return "reject"
            self.high[k]=max(s.epoch,self.high.get(k,-1)); self.active[k]=s
            return "grant"
        current=self.active.get(k)==s
        if op=="close":
            if not authenticated: return "unknown"
            if not current: return "reject"
            del self.active[k]
            if self.mutant=="close_frees_physical":
                self.physical={p:t for p,t in self.physical.items() if t not in self.work or self.work[t]["scope"]!=s}
            return "close"
        if op=="start":
            if not authenticated: return "unknown"
            if not current or token in self.work or token in self.delivered: return "reject"
            p=a.get("physical")
            if p is not None and p in self.physical: return "blocked"
            if p is not None: self.physical[p]=token
            self.work[token]={"scope":s,**a}
            if a.get("latest"): self.latest[k]=token
            return "admit"
        # Do not consume a correct operation's terminal proof on a bad or unproved receipt.
        w=self.work.get(token)
        if w is None or w["scope"]!=s: return "reject"
        if not authenticated: return "unknown"
        if a.get("receiver",w.get("receiver"))!=w.get("receiver"):
            if self.mutant!="wrong_receiver_consumes": return "reject"
        if op=="event":
            seq=a["seq"]
            if not current or seq<=self.sequences.get(token,-1): return "reject"
            self.sequences[token]=seq; self.effects.append((s,i,seq,"change"))
            return "change"
        if op!="finish": raise ValueError(op)
        ledger=w.get("ledger",False)
        if ledger and not current:
            if self.mutant=="drop_old_ledger": return "reject"
            if not a.get("old_ledger_proved"): return "unknown"
        p=w.get("physical")
        if p is not None and self.physical.get(p)==token: del self.physical[p]
        del self.work[token]; self.delivered.add(token)
        if ledger:
            self.effects.append((s,i,"ledger"))
            return "ledger"
        should_effect=current and (not w.get("latest") or self.latest.get(k)==token)
        if self.mutant=="old_completion_effect": should_effect=True
        if not should_effect: return "settle_only"
        self.effects.append((s,i,"finish"))
        return "effect"
    def run(self,events): return tuple(self.step(e) for e in events)

# Explicit manual outcome vectors: route/wait, archived ledger, input receiver,
# presentation owner, new epoch and duplicate identities. No vectors are generated
# from AbstractContract's reducer.
W0,W1=scope("wait","slot7",0),scope("wait","slot7",1)
A0,A1=scope("life","slot7",0),scope("life","slot7",1)
B=scope("wait","slot8",0)
L0,L1=scope("score","old-round-ledger",0),scope("score","old-round-ledger",1)
J0,J1=scope("input","joystick",0),scope("input","joystick",1)
K=scope("input","look",0)
V0,V1=scope("visual","target",0),scope("visual","target",1)
cases={}
def case(name,events,expected):
    cases[name]=(events,tuple(expected.split()))
case("route_generation_not_physical_release",
 [grant(W0),start(W0,1,physical="w7"),close(W0),grant(W1),start(W1,1,physical="w7"),
  proof(W0,1,authenticated=False),proof(W0,1),start(W1,1,physical="w7"),proof(W0,1),proof(W1,1)],
 "grant admit close grant blocked unknown settle_only admit reject effect")
case("foreign_scope_proof_not_terminal",
 [grant(W0),grant(B),start(W0,7,physical="w7"),proof(B,7),proof(W0,7),start(B,7,physical="w8"),proof(B,7)],
 "grant grant admit reject effect admit effect")
case("closed_epoch_cannot_be_reopened",
 [grant(A0),start(A0,1),close(A0),proof(A0,1),grant(A0),grant(A1),start(A1,1),proof(A0,1),proof(A1,1)],
 "grant admit close settle_only reject grant admit reject effect")
case("late_proof_old_ledger_not_new_round",
 [grant(L0),start(L0,1,ledger=True),close(L0),grant(L1),start(L1,1,ledger=True),
  proof(L0,1),proof(L1,1),proof(L0,1,old_ledger_proved=True),proof(L0,1,old_ledger_proved=True)],
 "grant admit close grant admit unknown ledger ledger reject")
case("different_pointers_and_producer_ids_do_not_alias",
 [grant(J0),grant(K),start(J0,1,receiver="stick"),start(K,1,receiver="view"),
  event(J0,1,receiver="view",seq=4),event(J0,1,receiver="stick",seq=4),
  event(J0,1,receiver="stick",seq=3),event(K,1,receiver="view",seq=4),
  proof(J0,1,receiver="stick"),event(K,1,receiver="view",seq=5),proof(K,1,receiver="view")],
 "grant grant admit admit reject change reject change effect change effect")
case("late_up_cannot_release_reused_pointer_receiver",
 [grant(J0),start(J0,7,receiver="stick"),close(J0),proof(J0,7,receiver="view"),
  grant(J1),start(J1,7,receiver="stick"),proof(J0,7,receiver="stick"),
  event(J1,7,receiver="stick",seq=1),proof(J1,7,receiver="stick")],
 "grant admit close reject grant admit settle_only change effect")
case("latest_visual_refresh_stale_finish_no_effect",
 [grant(V0),start(V0,1,latest=True),start(V0,2,latest=True),proof(V0,1),proof(V0,1),
  proof(V0,2),start(V0,3,latest=True),proof(V0,3)],
 "grant admit admit settle_only reject effect admit effect")
case("visual_binding_reuse_and_ordinary_new_finish",
 [grant(V0),start(V0,1,latest=True),close(V0),grant(V1),
  start(V1,1,latest=True),proof(V0,1),proof(V1,1)],
 "grant admit close grant admit settle_only effect")
case("independent_authority_not_global_close",
 [grant(A0),grant(B),grant(J0),grant(V0),start(A0,1),start(B,1,physical="w8"),
  start(J0,1,receiver="stick"),start(V0,1,latest=True),close(A0),
  proof(A0,1),event(J0,1,receiver="stick",seq=1),proof(B,1),proof(V0,1),proof(J0,1,receiver="stick")],
 "grant grant grant grant admit admit admit admit close settle_only change effect effect effect")
case("terminal_receipt_must_be_typed",
 [grant(W0),grant(V0),start(W0,1,physical="w7"),start(V0,1,latest=True),
  proof(scope("input","joystick",0),1),proof(V0,1),proof(W0,1)],
 "grant grant admit admit reject effect effect")
case("unknown_binding_cannot_admit_or_consume",
 [grant(A0,authenticated=False),start(A0,1),grant(A0),start(A0,1),proof(A0,1,authenticated=False),proof(A0,1)],
 "unknown reject grant admit unknown effect")

def independent_interleaving_matrix():
    # Explicitly disjoint owners; closure of old actor not permission to drop
    # unrelated UI or visual receipts. Expected event *set*, not total order.
    prefix=[grant(A0),grant(W0),grant(L0),grant(J0),grant(V0),start(A0,9),
            start(W0,9,physical="w7"),start(L0,9,ledger=True),
            start(J0,9,receiver="stick"),start(V0,9,latest=True),
            close(A0),close(W0),close(L0),grant(A1),grant(W1),grant(L1),
            start(A1,9)]
    completion=[proof(A0,9),proof(W0,9),proof(L0,9,old_ledger_proved=True),proof(J0,9,receiver="stick"),proof(V0,9)]
    suffix=[start(W1,9,physical="w7"),proof(A1,9),proof(W1,9)]
    expected={
        (L0,9,"ledger"),(J0,9,"finish"),(V0,9,"finish"),
        (A1,9,"finish"),(W1,9,"finish")}
    n=0
    for order in permutations(completion):
        m=AbstractContract()
        m.run(prefix)
        observed=m.run(order)
        assert sorted(observed)==["effect","effect","ledger","settle_only","settle_only"]
        assert m.run(suffix)==("admit","effect","effect")
        assert set(m.effects)==expected and len(m.effects)==5 and not m.physical and not m.work
        n+=1
    return n

def main():
    good=[]
    for k,(events,expected) in cases.items():
        actual=AbstractContract().run(events)
        assert actual==expected,(k,expected,actual)
        good.append(k)
    mutants=("ordinal_only","reopen_scope","close_frees_physical","wrong_receiver_consumes","drop_old_ledger","old_completion_effect")
    killed={}
    for m in mutants:
        failed=[k for k,(events,expected) in cases.items() if AbstractContract(m).run(events)!=expected]
        assert failed,m
        killed[m]=failed
    print(json.dumps({"schema":"cross-component-synthetic-witness-v1","explicit_vectors":len(good),"scenario_names":good,
      "reference_event_rows":sum(len(e) for e,_ in cases.values()),
      "disjoint_completion_interleavings":independent_interleaving_matrix(),
      "intentionally_weakened_models":killed,
      "runtime_claim":"none; fixture authorities and old-ledger proof are requirements, not produced by this model"},indent=2,sort_keys=True))
if __name__=="__main__":
    main()
