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

class Cue(NamedTuple):
    name: str
    surface: str

@dataclass(frozen=True)
class Sight:
    sequence: int
    at: int
    kind: str                 # seen / missed / unchecked
    target: str | None = None
    cue: Cue | None = None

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

@dataclass(frozen=True)
class Offer:
    token: Token
    goal: Goal
    at: int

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
    phase: str = 'pending'
    progress_at: int = 0
    best: int = 0
    last_receipt_at: int = -1

class Executor:
    """Single serialized fixture port, shared across ownership epochs; not threadsafe by design."""
    def __init__(self, owner):
        self.owner = owner
        self.lease = None
        self.counter = 0
        self.stock = False
        self.stop_requests = []
    def bind(self, expected, new):
        # Monotonic owner stamps are supplied externally, never inferred from slot.
        if self.owner != expected or new.ownership <= expected.ownership or self.stock:
            return False
        self.owner = new
        if self.lease:
            self.stop(self.lease.offer.token)
        return True
    def offer(self, owner, goal, now):
        if owner != self.owner or self.lease or self.stock:
            return None
        self.counter += 1
        offer = Offer(Token(owner, self.counter, 'intent'), goal, now)
        self.lease = Lease(offer, progress_at=now)
        return offer
    def stop(self, token):
        lease = self.lease
        if lease is None or lease.offer.token != token or lease.phase == 'draining':
            return False
        lease.phase = 'draining'
        self.stop_requests.append(token)
        self.stop_requests = self.stop_requests[-256:]
        return True
    def take_stock(self, owner, permitted):
        if owner != self.owner or not permitted or self.lease or self.stock:
            return False
        self.stock = True
        return True
    def receipt(self, r):
        lease = self.lease
        if lease is None or lease.offer.token != r.token or r.at < max(lease.offer.at,lease.last_receipt_at):
            return 'ignored'
        was_running = lease.phase == 'running' and self.owner == r.token.owner
        if r.kind == 'accepted' and lease.phase == 'pending' and self.owner == r.token.owner:
            lease.phase = 'running'
            lease.progress_at = r.at
            lease.last_receipt_at = r.at
            return 'accepted'
        if r.kind == 'progress' and was_running:
            if lease.offer.goal.kind not in ('inspect', 'roam') or r.route != lease.offer.goal.cue:
                return 'ignored'
            if r.at < lease.progress_at or r.along is None or r.along < lease.best + 50:
                return 'ignored'
            lease.best = r.along
            lease.progress_at = r.at
            lease.last_receipt_at = r.at
            return 'progress'
        if r.kind not in ('done','failed','released'):
            return 'ignored'
        # Outcome and quiescence are different. Never restore an obsolete outcome.
        outcome = r.kind if was_running and r.kind != 'released' else 'obsolete'
        lease.phase = 'draining'
        lease.last_receipt_at = r.at
        if r.quiet:
            self.lease = None
        return outcome

class Belief:
    def __init__(self, scope):
        self.scope = scope
        self.sequence = -1
        self.sight_at = -1
        self.visible = None
        self.last = None
        self.last_at = -1
        self.episode_at = -1
        self.returns = {}    # bounded cue -> distinct episodes
        self.inspected = {}  # cue -> explicit negative observation time
        self.hints = {}      # origin -> latest hint; source sequence never reset on receipt
        self.total_episodes = 0
    def update(self, snap):
        if self.visible is not None and snap.now-self.sight_at > FRESH:
            self.visible = None
        obs = snap.sight
        if (obs and obs.sequence > self.sequence and self.sight_at <= obs.at <= snap.now
                and snap.now-obs.at <= FRESH and obs.kind in ('seen','missed','unchecked')):
            self.sequence = obs.sequence
            if obs.kind != 'unchecked':
                self.sight_at = obs.at
            if obs.kind == 'missed':
                self.visible = None
            elif obs.kind == 'seen' and obs.target and obs.cue:
                if self.visible != obs.target:
                    self.total_episodes += 1
                    self.episode_at = obs.at
                    if obs.cue in self.returns or len(self.returns) < 32:
                        count, _ = self.returns.get(obs.cue, (0,-1))
                        self.returns[obs.cue] = (min(8,count+1), obs.at)
                self.visible = obs.target
                self.last = obs.cue
                self.last_at = obs.at
        for origin, hint in tuple(self.hints.items()):
            # Keep a bounded watermark even after the report ceases to be actionable.
            if origin.scene != self.scope.scene or origin.round != self.scope.round:
                self.hints.pop(origin)
        for hint in sorted(snap.hints[:32], key=lambda h: (h.at,h.origin,h.sequence,h.cue)):
            if hint.origin.scene != self.scope.scene or hint.origin.round != self.scope.round:
                continue
            if not 0 <= snap.now-hint.at <= HINT_TTL:
                continue
            other = [o for o in self.hints if o.actor==hint.origin.actor]
            if other and any((o.birth,o.ownership) > (hint.origin.birth,hint.origin.ownership) for o in other):
                continue
            prev=self.hints.get(hint.origin)
            if prev and (hint.sequence <= prev.sequence or hint.at < prev.at):
                continue
            for o in other:
                if o != hint.origin:
                    self.hints.pop(o)
            if hint.origin in self.hints or len(self.hints)<16:
                self.hints[hint.origin] = hint
    def reaction_ready(self, now):
        return self.visible is not None and now-self.sight_at <= FRESH and now-self.episode_at >= REACTION
    def estimate(self, now):
        # Estimates are only previously seen landmarks or reported coarse cues, never hidden target state.
        if self.last is not None and now-self.last_at <= TRACE_TTL:
            valid = [(count,cue) for cue,(count,at) in self.returns.items()
                     if count>1 and now-at <= TRACE_TTL and self.inspected.get(cue,-1)<at]
            if valid:
                return sorted(valid,key=lambda x:(-x[0],x[1]))[0][1]
            if self.inspected.get(self.last,-1)<self.last_at:
                return self.last
        guesses = [h for h in self.hints.values()
                   if now-h.at <= HINT_TTL and self.inspected.get(h.cue,-1)<h.at]
        return max(guesses,key=lambda h:(h.at,h.cue)).cue if guesses else None
    def mark_empty(self, cue, now):
        if cue is not None and (cue in self.inspected or len(self.inspected)<32):
            self.inspected[cue]=now

class Policy:
    def __init__(self, scope, executor):
        self.scope=scope
        self.executor=executor
        self.belief=Belief(scope)
        self.now=0
        self.life=True
        self.handoff=False
        self.challenger=None
        self.last_loss=None
        self.failed={}
        self.retry={}
        self.last_outcome=[]
        self.visited={}
        self.completed_revision={}
    def receive(self,r):
        if r.at > self.now:
            return 'future'
        l=self.executor.lease
        if l is None or l.offer.token != r.token:
            return 'ignored'
        g=l.offer.goal
        result=self.executor.receipt(r)
        if r.token.owner!=self.scope or not self.life or self.handoff:
            return result
        if result=='done' and g.kind=='inspect' and r.route==g.cue and r.empty:
            self.belief.mark_empty(g.cue,r.at)
        if result=='done' and g.kind in ('inspect','roam') and r.route==g.cue:
            if g.cue in self.visited or len(self.visited)<32:
                self.visited[g.cue]=r.at
            if g.kind=='inspect' and (g.cue in self.completed_revision or len(self.completed_revision)<32):
                self.completed_revision[g.cue]=self.belief.last_at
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
            self.failed[g] = self.failed.get(g,0)+1
            self.retry[g]=self.now+COOLDOWN
    def stop(self,fail=False):
        l=self.executor.lease
        if l and l.offer.token.owner==self.scope and self.executor.stop(l.offer.token):
            if fail:
                self.fail(l.offer.goal)
            self.challenger=None
    def end(self):
        self.life=False
        self.stop()
    def request_stock(self,permitted):
        self.handoff=True
        self.stop()
        return self.executor.take_stock(self.scope,permitted)
    def choices(self,snap):
        b=self.belief
        if snap.urgent:
            return [(100,Goal('recover'))]
        if b.visible is not None:
            return [(90,Goal('respond' if b.reaction_ready(snap.now) else 'notice',b.last))]
        guess=b.estimate(snap.now)
        rows=[]
        if guess is not None:
            since=self.last_loss if self.last_loss is not None else snap.now
            if snap.now-since<600:
                rows.append((85,Goal('watch',guess)))
            if guess in snap.routes and (guess not in self.completed_revision or self.completed_revision[guess]<b.last_at):
                rows.append((75,Goal('inspect',guess)))
        for rank,c in enumerate(sorted(snap.routes,key=lambda c:(self.visited.get(c,-1),c))[:8]):
            rows.append((30-rank,Goal('roam',c)))
        rows.append((1,Goal('observe')))
        return rows
    def tick(self,snap):
        if snap.now < self.now:
            self.stop()
            return None
        self.now=snap.now
        if not self.life or self.handoff or self.scope!=self.executor.owner:
            return None
        old=self.belief.visible
        self.belief.update(snap)
        if old is not None and self.belief.visible is None:
            self.last_loss=self.now
        if self.belief.visible is not None:
            self.last_loss=None
        rows=[(score,g) for score,g in self.choices(snap)
              if self.failed.get(g,0)<2 and self.retry.get(g,0)<=self.now and (g in self.failed or len(self.failed)<64 or g.kind=='observe')]
        rows.sort(key=lambda row:(-row[0],row[1].kind,row[1].cue or Cue('','')))
        best=rows[0] if rows else None
        l=self.executor.lease
        if l:
            if l.offer.token.owner!=self.scope or l.phase=='draining':
                return None
            g=l.offer.goal
            current=next((score for score,choice in rows if choice==g),None)
            if current is None or snap.urgent and g.kind!='recover':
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
            return self.executor.offer(self.scope,best[1],self.now)
        return None
