#!/usr/bin/env python3
"""Authored host policy only: no Unity, RNG, I/O or original game mutation."""
from dataclasses import dataclass, replace
from math import isfinite
from collections import Counter
import json

@dataclass(frozen=True)
class Pose:
    marker: str
    p: tuple
    q: tuple

@dataclass(frozen=True)
class Scope:
    scene_generation: int
    manager_generation: int
    list_generation: int
    placement_revision: int

@dataclass(frozen=True)
class Capture:
    # Supplied by a hypothetical, trusted coherent capture; never inferred
    # from matching pointers or counts. Such a game adapter is not available.
    scope: Scope
    table: tuple  # complete immutable marker order and coherent poses

@dataclass(frozen=True)
class Stock:
    path: str
    completed: bool
    index: int
    count: int
    ordinal: int
    # Scope at draw, both reads, and handoff, observed by a trusted producer.
    scopes: tuple
    position_marker: str
    rotation_marker: str
    placement: Pose | None

def valid_pose(p):
    return (type(p) is Pose and type(p.marker) is str and bool(p.marker)
            and type(p.p) is tuple and len(p.p)==3 and type(p.q) is tuple and len(p.q)==4
            and all(type(v) in (float,int) and -3.403e38<=v<=3.403e38 and isfinite(v) for v in p.p+p.q)
            and abs(sum(v*v for v in p.q)-1.0) < 0.001)

def select(s,cap):
    """Returns original placement verbatim unless one narrow promotion is admitted.
    Caller must not call original Range again, override failures or move the actor
    here. This is initial FFA only; do not use retained actor ID as a life ordinal.
    """
    def old(reason): return s.placement,reason
    if s.path!='ffa.initial' or s.completed is not True or not valid_pose(s.placement):
        return old('not-completed-in-scope')
    if (type(s.count) is not int or not 2<=s.count<=2147483647
        or type(s.index) is not int or not 0<=s.index<s.count-1
        or type(s.ordinal) is not int or not 0<=s.ordinal<=2147483647):
        return old('unknown-stock-domain')
    if s.ordinal%s.count != s.index: return old('original-index')
    if (type(cap) is not Capture or type(cap.scope) is not Scope
        or not all(type(v) is int and v>0 for v in vars(cap.scope).values())
        or type(cap.table) is not tuple or len(cap.table)!=s.count
        or s.scopes != (cap.scope,)*4): return old('no-coherent-capture')
    original,final=cap.table[s.index],cap.table[-1]
    if not valid_pose(original) or not valid_pose(final): return old('invalid-marker')
    if (original != s.placement or s.position_marker != original.marker
        or s.rotation_marker != original.marker): return old('stock-pose-mismatch')
    if original.marker==final.marker: return old('same-marker')
    return final,'alternate-final'

def self_test():
    entries=promotions=fallbacks=0
    scope=Scope(1,2,3,4)
    def marker(i):return Pose('m'+str(i),(float(i),2.,3.),(0.,0.,0.,1.))
    for n in (2,3,4,5,7,10,16,31):
        table=tuple(map(marker,range(n)));cap=Capture(scope,table);counts=Counter()
        for k in range(n):
            by_actor=set()
            for i in range(n-1):
                s=Stock('ffa.initial',True,i,n,k,(scope,)*4,table[i].marker,table[i].marker,table[i])
                p,why=select(s,cap); counts[p.marker]+=1; by_actor.add(p.marker);entries+=1
                if i==k: assert why=='alternate-final' and p is table[-1]; promotions+=1
                else: assert p is s.placement; fallbacks+=1
            assert len(by_actor)==n-1 and table[k].marker not in by_actor
        assert set(counts)=={p.marker for p in table} and set(counts.values())=={n-1}
    t=(marker(0),marker(1))
    s=Stock('ffa.initial',True,0,2,0,(scope,)*4,'m0','m0',t[0]); cap=Capture(scope,t)
    neg=[(replace(s,path=p),cap) for p in ('ffa.retained','tdm.initial','unknown')]
    neg += [(replace(s,completed=False,placement=None),cap),(s,None)]
    neg += [(replace(s,**{key:v}),cap) for key,vs in [('ordinal',[-1,True,2**31]),('count',[-1,0,1,True,2**31]),('index',[-1,1,True])] for v in vs]
    neg += [(s,replace(cap,table=(t[0],))),(s,replace(cap,table=(t[1],t[0]))),
            (s,replace(cap,table=(t[0],t[0]))),(s,replace(cap,table=(t[0],None))),
            (replace(s,position_marker='other'),cap),(replace(s,rotation_marker='other'),cap),
            (replace(s,placement=replace(t[0],p=(22.,2.,3.))),cap),
            (s,replace(cap,table=(t[0],replace(t[1],p=(float('nan'),0.,0.))))),
            (s,replace(cap,table=(t[0],replace(t[1],q=(0.,0.,0.,0.))))),
            (s,replace(cap,table=(t[0],replace(t[1],p=(10**1000,0,0)))))]
    for key in ('scene_generation','manager_generation','list_generation','placement_revision'):
        bad=replace(scope,**{key:getattr(scope,key)+5})
        for i in range(4):
            neg.append((replace(s,scopes=tuple(bad if j==i else scope for j in range(4))),cap))
    for x,c in neg:
        got,why=select(x,c)
        assert got is x.placement and why!='alternate-final',why
    return dict(evidence='authored_policy_only',cohort_fixtures=entries,
                alternate_selected=promotions,original_selected=fallbacks,
                adverse_fixtures_preserving_original=len(neg),
                complete_cohort_sizes=[2,3,4,5,7,10,16,31],engine_rng_calls_by_policy=0,
                android_tested=False)
if __name__=='__main__': print(json.dumps(self_test(),sort_keys=True))
