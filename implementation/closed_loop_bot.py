"""Original synthetic one-actor policy. Never imports engine, player truth or APK data."""
from dataclasses import dataclass
from typing import NamedTuple

FRESH = 250
HINT_TTL = 1500
TRACE_TTL = 4500
REACTION = 220
MIN_HOLD = 300
MARGIN = 10
PERSIST = 120
STALL = 1800
ACK_BY = 450
DEADLINE = 4000
COOLDOWN = 400

class Scope(NamedTuple):
    scene: str
    round: int
    actor: int
    birth: int
    ownership: int

class Track(NamedTuple):
    scene: str
    round: int
    slot: int
    birth: int

class Cue(NamedTuple):
    name: str
    surface: str

@dataclass(frozen=True)
class Sight:
    sequence: int
    at: int
    kind: str                 # seen / missed / unchecked
    target: Track | None = None
    cue: Cue | None = None
    observer: Scope | None = None  # mandatory exact observer stamp

@dataclass(frozen=True)
class Hint:
    origin: Scope
    sequence: int
    at: int
    cue: Cue

@dataclass(frozen=True)
class Snapshot:
    now: int
    sight: Sight | None
    hints: tuple[Hint, ...] = ()
    # Adapter grants are explicit, scoped fixture routes; this policy does not infer connectivity.
    routes: frozenset[Cue] = frozenset()
    urgent: bool = False

class Token(NamedTuple):
    owner: Scope
    serial: int
    channel: str

class Goal(NamedTuple):
    kind: str
    cue: Cue | None = None

class Evidence(NamedTuple):
    source: str
    origin: Scope
    sequence: int
    at: int
    cue: Cue

@dataclass(frozen=True)
class Offer:
    token: Token
    goal: Goal
    at: int
    evidence: Evidence | None = None
    encounter: int | None = None

@dataclass(frozen=True)
class Receipt:
    token: Token
    kind: str                 # accepted / progress / done / failed / released
    at: int
    route: Cue | None = None  # owner-attested current route, including surface
    along: int | None = None  # monotone completed route progress, millimeters
    empty: bool = False       # adapter explicitly inspected this cue, not mere absence
    quiet: bool = False       # independent confirmation actuator/callback ownership ended

@dataclass
class Lease:
    offer: Offer
    claim: object
    phase: str = 'pending'
    progress_at: int = 0
    best: int = 0
    last_receipt_at: int = -1

class Executor:
    """One persistent scene/round/slot port; adapter supplies the trusted clock and receipts."""
    def __init__(self, owner):
        self.owner = owner
        self.slot = owner[:3]  # immutable scene, round and actor slot boundary
        self.now = 0          # survives controller death/ownership replacement
        self.lease = None
        self.counter = 0
        self.stock = False
        self.dead = False
        self.claim = None
        self.stop_requests = []
    def advance(self, now):
        """Advance independent serialized adapter time, even with no live policy."""
        if type(now) is not int or now < self.now:
            return False
        self.now = now
        return True
    def register(self, owner):
        if owner != self.owner or self.dead or self.stock or self.claim is not None:
            return None
        self.claim = object()
        return self.claim
    def authoritative(self, claim):
        return claim is not None and claim is self.claim and not self.dead and not self.stock
    def bind(self, expected, new):
        if (self.owner != expected or new[:3] != self.slot or
                new.ownership <= expected.ownership or self.stock):
            return False
        if new.birth < expected.birth or self.dead and new.birth == expected.birth:
            return False
        self.owner = new
        self.claim = None
        self.dead = False
        if self.lease:
            self._drain()
        return True
    def offer(self, owner, goal, now, claim=None, evidence=None, encounter=None):
        if owner != self.owner or self.lease or not self.authoritative(claim) or not self.advance(now):
            return None
        self.counter += 1
        offer = Offer(Token(owner, self.counter, 'intent'), goal, now,evidence,encounter)
        self.lease = Lease(offer, claim, progress_at=now)
        return offer
    def _drain(self):
        lease=self.lease
        if lease is None or lease.phase=='draining':
            return False
        lease.phase='draining'
        self.stop_requests.append(lease.offer.token)
        self.stop_requests=self.stop_requests[-256:]
        return True
    def stop(self, token, claim=None):
        l=self.lease
        return (self.authoritative(claim) and l is not None and l.claim is claim
                and l.offer.token==token and self._drain())
    def end(self, claim):
        if not self.authoritative(claim):
            return False
        self.dead=True
        self._drain()
        return True
    def take_stock(self, owner, permitted, claim=None):
        if owner != self.owner or not permitted or self.lease or not self.authoritative(claim):
            return False
        self.stock=True
        return True
    def receipt(self, r):
        lease = self.lease
        if (lease is None or lease.offer.token != r.token or type(r.at) is not int or
                r.at < max(lease.offer.at,lease.last_receipt_at)):
            return 'ignored'
        # Never let the receipt's claimed timestamp advance its own arrival horizon.
        if r.at > self.now:
            return 'future'
        was_running = lease.phase == 'running' and self.owner == r.token.owner and not self.dead
        if r.kind == 'accepted' and lease.phase == 'pending' and self.owner == r.token.owner and not self.dead:
            lease.phase = 'running'
            lease.progress_at = r.at
            lease.last_receipt_at = r.at
            return 'accepted'
        if r.kind == 'progress' and was_running:
            if lease.offer.goal.kind not in ('inspect', 'roam') or r.route != lease.offer.goal.cue:
                return 'ignored'
            if r.at <= lease.progress_at or r.along is None or r.along < lease.best + 50:
                return 'ignored'
            lease.best = r.along
            lease.progress_at = r.at
            lease.last_receipt_at = r.at
            return 'progress'
        if r.kind not in ('done','failed','released'):
            return 'ignored'
        outcome = r.kind if was_running and r.kind != 'released' else 'obsolete'
        if outcome=='done' and lease.offer.goal.kind in ('inspect','roam') and r.route!=lease.offer.goal.cue:
            outcome='failed'
        if r.kind=='released' and lease.phase!='draining':
            outcome='failed'
        lease.phase = 'draining'
        lease.last_receipt_at = r.at
        if r.quiet:
            self.lease = None
        return outcome

class Belief:
    def __init__(self, scope):
        self.scope=scope
        self.sequence=-1
        self.envelope_at=-1
        self.sight_at=-1
        self.visible=None
        self.last=None
        self.last_track=None
        self.last_at=-1
        self.last_miss_at=-1
        self.encounter_revision=0
        self.last_evidence=None
        self.episode_at=-1
        self.track_birth={}
        self.returns={}       # (track,cue) -> count, source observation
        self.inspected={}
        self.hints={}
        self.total_episodes=0
    def update(self,snap):
        if self.visible is not None and snap.now-self.sight_at>FRESH:
            self.visible=None
        obs=snap.sight
        if (obs and obs.observer==self.scope and obs.sequence>self.sequence
                and self.envelope_at<obs.at<=snap.now and snap.now-obs.at<=FRESH
                and obs.kind in ('seen','missed','unchecked')):
            # A sample envelope cannot renew sight or generate two transitions at one timestamp.
            self.sequence=obs.sequence
            self.envelope_at=obs.at
            if obs.kind=='missed':
                self.visible=None
                self.last_miss_at=obs.at
                self.sight_at=obs.at
            elif obs.kind=='seen' and isinstance(obs.target,Track) and isinstance(obs.cue,Cue):
                t=obs.target
                allowed=(t.scene,t.round)==(self.scope.scene,self.scope.round)
                prior=self.track_birth.get(t.slot,-1)
                if allowed and t.birth>=prior and (t.slot in self.track_birth or len(self.track_birth)<32):
                    self.track_birth[t.slot]=t.birth
                    e=Evidence('sight',self.scope,obs.sequence,obs.at,obs.cue)
                    if self.visible!=t:
                        # Retry eligibility changes only on observed identity change or a verified separated return.
                        if t.birth>prior or (self.last_miss_at>self.last_at and obs.at-self.last_at>=FRESH):
                            self.encounter_revision+=1
                        self.total_episodes+=1
                        self.episode_at=obs.at
                        key=(t,obs.cue)
                        count,_=self.returns.get(key,(0,e))
                        if key not in self.returns and len(self.returns)>=32:
                            oldest=min(self.returns,key=lambda k:(self.returns[k][1].at,k))
                            del self.returns[oldest]
                        self.returns[key]=(min(8,count+1),e)
                    elif (t,obs.cue) in self.returns:
                        count,_=self.returns[t,obs.cue]
                        self.returns[t,obs.cue]=(count,e)
                    self.visible=t
                    self.sight_at=obs.at
                    self.last=obs.cue
                    self.last_at=obs.at
                    self.last_track=t
                    self.last_evidence=e
        for hint in sorted(snap.hints[:32],key=lambda h:(h.at,h.origin,h.sequence,h.cue)):
            if (hint.origin.scene,hint.origin.round)!=(self.scope.scene,self.scope.round):
                continue
            if not 0<=snap.now-hint.at<=HINT_TTL:
                continue
            other=[o for o in self.hints if o.actor==hint.origin.actor]
            if other and any((o.birth,o.ownership)>(hint.origin.birth,hint.origin.ownership) for o in other):
                continue
            prev=self.hints.get(hint.origin)
            if prev and (hint.sequence<=prev.sequence or hint.at<=prev.at):
                continue
            for o in other:
                if o!=hint.origin:
                    self.hints.pop(o)
            if hint.origin in self.hints or len(self.hints)<16:
                self.hints[hint.origin]=hint
    def reaction_ready(self,now):
        return self.visible is not None and 0<=now-self.sight_at<=FRESH and now-self.episode_at>=REACTION
    def estimate_evidence(self,now):
        if self.last_evidence and 0<=now-self.last_at<=TRACE_TTL:
            valid=[(count,e) for (t,_),(count,e) in self.returns.items()
                   if t==self.last_track and count>1 and 0<=now-e.at<=TRACE_TTL
                   and self.inspected.get(e.cue,-1)<e.at]
            if valid:
                return sorted(valid,key=lambda x:(-x[0],x[1].cue))[0][1]
            if self.inspected.get(self.last,-1)<self.last_at:
                return self.last_evidence
        guesses=[h for h in self.hints.values()
                 if 0<=now-h.at<=HINT_TTL and self.inspected.get(h.cue,-1)<h.at]
        if guesses:
            h=max(guesses,key=lambda h:(h.at,h.cue,h.origin,h.sequence))
            return Evidence('hint',h.origin,h.sequence,h.at,h.cue)
        return None
    def estimate(self,now):
        e=self.estimate_evidence(now)
        return e.cue if e else None
    def mark_empty(self,cue,now):
        if cue is None:
            return
        if cue not in self.inspected and len(self.inspected)>=32:
            del self.inspected[min(self.inspected,key=lambda c:(self.inspected[c],c))]
        self.inspected[cue]=max(self.inspected.get(cue,-1),now)

class Policy:
    def __init__(self,scope,executor):
        self.scope=scope
        self.executor=executor
        self.claim=executor.register(scope)
        self.belief=Belief(scope)
        self.now=0
        self.life=True
        self.handoff=False
        self.status='ready' if self.claim is not None else 'not_owner'
        self.challenger=None
        self.last_loss=None
        self.watch_cue=None
        self.watch_since=None
        self.urgent=False
        self.failed={}
        self.retry={}
        self.last_outcome=[]
        self.visited={}
        self.roam_cursor=None
        self.completed_revision={}
        self.response_revision=0
    def active(self):
        return self.life and not self.handoff and self.executor.authoritative(self.claim)
    def receive(self,r):
        l=self.executor.lease
        if l is None or l.offer.token!=r.token or l.claim is not self.claim or type(r.at) is not int:
            return 'ignored'
        if self.active():
            # Live fixture policy can relay its observed clock. Only the surviving executor's
            # adapter clock is authoritative once this policy loses ownership.
            if r.at>self.now:
                return 'future'
            if self.now>=self.executor.now:
                self.executor.advance(self.now)
        g=l.offer.goal
        result=self.executor.receipt(r)
        if not self.active() or (g.kind in ('notice','respond') and l.offer.encounter!=self.belief.encounter_revision):
            return result
        if result=='done' and g.kind=='inspect' and r.route==g.cue and r.empty:
            self.belief.mark_empty(g.cue,r.at)
        if result=='done' and g.kind in ('inspect','roam') and r.route==g.cue:
            if g.cue not in self.visited and len(self.visited)>=32:
                del self.visited[min(self.visited,key=lambda c:(self.visited[c],c))]
            self.visited[g.cue]=r.at
            if g.kind=='roam':
                self.roam_cursor=g.cue
            if g.kind=='inspect' and l.offer.evidence is not None:
                if g.cue not in self.completed_revision and len(self.completed_revision)>=32:
                    del self.completed_revision[min(self.completed_revision,key=lambda c:(self.completed_revision[c].at,c))]
                self.completed_revision[g.cue]=l.offer.evidence
            if g in self.retry or len(self.retry)<64:
                self.retry[g]=self.now+600
        if result=='failed':
            self.fail(g)
        if result in ('done','failed','obsolete'):
            self.last_outcome.append((r.token,g,result,r.quiet))
            self.last_outcome=self.last_outcome[-256:]
        return result
    def fail(self,g):
        if g in self.failed or len(self.failed)<64:
            self.failed[g]=self.failed.get(g,0)+1
            if g in self.retry or len(self.retry)<64:
                self.retry[g]=self.now+COOLDOWN
    def stop(self,fail=False):
        l=self.executor.lease
        if l and self.executor.stop(l.offer.token,self.claim):
            if fail:
                self.fail(l.offer.goal)
            self.challenger=None
    def end(self):
        if self.executor.end(self.claim):
            self.life=False
            self.status='dead'
    def request_stock(self,permitted):
        if not permitted or not self.life or not self.executor.authoritative(self.claim):
            return False
        self.stop()
        self.handoff=True
        self.status='handoff_pending'
        if self.executor.take_stock(self.scope,True,self.claim):
            self.status='stock'
            return True
        return False
    def eligible(self,g):
        return (self.failed.get(g,0)<2 and self.retry.get(g,0)<=self.now
                and (g in self.failed or len(self.failed)<64 or g.kind=='observe'))
    def choices(self,snap,evidence):
        b=self.belief
        if snap.urgent:
            recovery=Goal('recover')
            if self.failed.get(recovery,0)>=2:
                self.status='blocked_urgent'
                return [(1,Goal('observe'))]
            return [(100,recovery)]
        if b.visible is not None:
            g=Goal('respond' if b.reaction_ready(snap.now) else 'notice',b.last)
            if self.failed.get(g,0)>=2:
                self.status='blocked_encounter'
            return [(90,g),(1,Goal('observe'))]
        rows=[]
        if evidence is not None:
            guess=evidence.cue
            if self.watch_since is not None and snap.now-self.watch_since<600:
                rows.append((85,Goal('watch',guess)))
            prev=self.completed_revision.get(guess)
            if guess in snap.routes and (prev is None or evidence.at>prev.at):
                rows.append((75,Goal('inspect',guess)))
        # Rotor retains progress even with bounded recent-visit cache. Stable semantic identity,
        # no alternative fabricated when none is granted; skip known exhausted candidates.
        ordered=sorted(snap.routes)
        if self.roam_cursor is not None:
            ordered=[c for c in ordered if c>self.roam_cursor]+[c for c in ordered if c<=self.roam_cursor]
        selected=[c for c in ordered if self.eligible(Goal('roam',c))][:8]
        for rank,c in enumerate(selected):
            rows.append((30-rank,Goal('roam',c)))
        rows.append((1,Goal('observe')))
        return rows
    def tick(self,snap):
        if not self.active():
            return None
        if type(snap.now) is not int or snap.now<self.now or not self.executor.advance(snap.now):
            self.stop()
            self.status='blocked_clock'
            return None
        self.now=snap.now
        self.status='ready'
        if self.urgent and not snap.urgent:
            self.failed.pop(Goal('recover'),None)
            self.retry.pop(Goal('recover'),None)
        self.urgent=snap.urgent
        old=self.belief.visible
        self.belief.update(snap)
        if self.belief.encounter_revision!=self.response_revision:
            self.response_revision=self.belief.encounter_revision
            # An unrelated older failure does not prohibit a new verified encounter. No continuous
            # sight update, no-check gap, resend or timeout can renew this budget.
            for g in tuple(self.failed):
                if g.kind in ('notice','respond'):
                    self.failed.pop(g)
            for g in tuple(self.retry):
                if g.kind in ('notice','respond'):
                    self.retry.pop(g)
        if old is not None and self.belief.visible is None:
            self.last_loss=self.now
        if self.belief.visible is not None:
            self.last_loss=None
        evidence=self.belief.estimate_evidence(self.now) if self.belief.visible is None else None
        guess=evidence.cue if evidence else None
        if guess!=self.watch_cue:
            self.watch_cue=guess
            self.watch_since=(self.last_loss if self.last_loss is not None else evidence.at) if evidence else None
        rows=[(score,g) for score,g in self.choices(snap,evidence) if self.eligible(g)]
        rows.sort(key=lambda row:(-row[0],row[1].kind,row[1].cue or Cue('','')))
        best=rows[0] if rows else None
        l=self.executor.lease
        if l:
            if l.claim is not self.claim or l.phase=='draining':
                return None
            g=l.offer.goal
            current=next((score for score,choice in rows if choice==g),None)
            if current is None or (g.kind in ('notice','respond') and l.offer.encounter!=self.response_revision):
                self.stop()
            elif self.now-l.offer.at>=DEADLINE:
                self.stop(fail=True)
            elif l.phase=='pending' and self.now-l.offer.at>=ACK_BY:
                self.stop(fail=True)
            elif (l.phase=='running' and g.kind in ('roam','inspect')
                  and self.now-l.progress_at>=STALL):
                self.stop(fail=True)
            elif best[1]!=g and best[0]>=current+MARGIN:
                c=self.challenger
                if not c or c[0]!=best[1] or self.now-c[2]>FRESH:
                    self.challenger=(best[1],self.now,self.now)
                else:
                    self.challenger=(c[0],c[1],self.now)
                    if self.now-c[1]>=PERSIST and self.now-l.offer.at>=MIN_HOLD:
                        self.stop()
            else:
                self.challenger=None
            return None
        if best:
            self.challenger=None
            return self.executor.offer(self.scope,best[1],self.now,self.claim,evidence if best[1].kind=='inspect' else None,
                                       self.response_revision if best[1].kind in ('notice','respond') else None)
        if self.status=='ready':
            self.status='blocked_no_eligible'
        return None
