"""Synthetic fixture only. No original assets, engine methods or Android."""
import unittest
from closed_loop_bot import (
    ACK_BY, REACTION, Cue, Executor, Goal, Hint, Policy, Receipt, Scope, Sight, Snapshot, Track, Belief,
)

S=Scope('test-scene',1,0,1,1)
A=Cue('blue','ground')
B=Cue('amber','ground')
C=Cue('green','ground')
UP=Cue('blue','upper')
ROUTES=frozenset((A,B,C))
T=Track(S.scene,S.round,1,1)
def event(seq,at,kind,target=None,cue=None,observer=S):
    return Sight(seq,at,kind,T if target=='avatar' else target,cue,observer)
class World:
    """Private fixture state never appears in Snapshot; movement evolves only from accepted offers."""
    def __init__(self,hidden=B,sticky=False):
        self.policy=Policy(S,Executor(S))
        self.hidden=hidden
        self.hidden_path=[]
        self.motion=0
        self.arrived=[]
        self.receipts=[]
        self.trace=[]
        self.empty=False
        self.sticky=sticky
        self.hidden_samples=[]
        self.completed=0
    def step(self,now,sight,hidden=False):
        truth=(sight.cue if sight and sight.kind=='seen' else
               self.hidden if now//200%2==0 else (B if self.hidden==C else C))
        self.hidden_path.append(truth)
        p=self.policy
        offer=p.tick(Snapshot(now,sight,routes=ROUTES))
        if offer:
            self.motion=0
            ack=Receipt(offer.token,'accepted',now)
            self.receipts.append(ack)
            p.receive(ack)
        l=p.executor.lease
        if l:
            g=l.offer.goal
            if l.phase=='draining':
                receipt=Receipt(l.offer.token,'released',now,quiet=True)
                p.receive(receipt)
                self.receipts.append(receipt)
            elif l.phase=='running':
                if g.kind in ('inspect','roam') and not self.sticky:
                    self.motion+=100
                    receipt=Receipt(l.offer.token,'progress',now,g.cue,self.motion)
                    self.receipts.append(receipt)
                    p.receive(receipt)
                    if self.motion>=300:
                        self.arrived.append(g.cue)
                        checked=g.kind=='inspect' and truth!=g.cue
                        self.empty|=checked
                        receipt=Receipt(l.offer.token,'done',now,g.cue,empty=checked,quiet=True)
                        self.receipts.append(receipt)
                        p.receive(receipt)
                        self.completed+=1
                elif g.kind in ('notice','respond','watch','observe','recover'):
                    # Fixture animation owns its own completion, not the policy.
                    if now-l.offer.at>=300:
                        receipt=Receipt(l.offer.token,'done',now,quiet=True)
                        self.receipts.append(receipt)
                        p.receive(receipt)
                        self.completed+=1
        state=(p.belief.visible,p.belief.total_episodes,p.belief.estimate(now),offer.goal if offer else None,
               p.executor.lease.offer.goal if p.executor.lease else None,
               p.belief.reaction_ready(now))
        self.trace.append((now,state))
        if hidden:
            self.hidden_samples.append((now,state))
        return offer

def run_world(hidden=B, reveal=True):
    w=World(hidden)
    revealed_at=None
    response_at=None
    for now in range(0,6000,100):
        # Three separate observable appearances at the same cue.
        if 0<=now<=400 or 800<=now<=1200 or 1600<=now<=2000:
            obs=event(now//100,now,'seen','avatar',A)
        elif now<2100:
            obs=event(now//100,now,'missed')
        elif reveal and w.empty:
            if revealed_at is None:
                revealed_at=now
            obs=event(now//100,now,'seen','avatar',hidden) if now<revealed_at+500 else event(now//100,now,'missed')
        else:
            obs=event(now//100,now,'missed')
        offer=w.step(now,obs,hidden=now>=2100 and revealed_at is None)
        if revealed_at is not None and offer and offer.goal.kind=='respond' and offer.goal.cue==hidden and response_at is None:
            response_at=now
    return w,revealed_at,response_at

class Cases(unittest.TestCase):
    def setUp(self):
        self.port=Executor(S)
        self.p=Policy(S,self.port)
    def tick(self,now,sight=None,**kwargs):
        return self.p.tick(Snapshot(now,sight,**kwargs))
    def ack(self,offer,kind='accepted',**kwargs):
        return self.p.receive(Receipt(offer.token,kind,self.p.now,**kwargs))
    def test_closed_loop(self):
        w,reveal,response=run_world(B)
        self.assertEqual(w.policy.belief.total_episodes,4)
        self.assertIn(A,w.arrived)
        self.assertTrue(w.empty)
        self.assertIsNotNone(reveal)
        self.assertGreaterEqual(response-reveal,REACTION)
        self.assertTrue(any(t>=reveal+500 and (s[3] and s[3].kind in ('watch','inspect','roam','observe')) for t,s in w.trace))
        self.assertEqual(w.trace,run_world(B)[0].trace)
    def test_same_observations_different_hidden_routes(self):
        a,ta,_=run_world(B,False)
        b,tb,_=run_world(C,False)
        self.assertEqual(a.trace,b.trace)
        self.assertNotEqual(a.hidden_path,b.hidden_path)
        self.assertIsNone(ta)
        self.assertIsNone(tb)
        self.assertEqual(a.arrived,b.arrived)
        # Isolate first reveal boundary in two independent genuine observations.
        a,ta,_=run_world(B)
        b,tb,_=run_world(C)
        self.assertEqual(ta,tb)
        self.assertEqual([x for x in a.trace if x[0]<ta],[x for x in b.trace if x[0]<tb])
        self.assertNotEqual(a.trace,b.trace)
    def test_continuous_and_distinct_episodes(self):
        b=self.p.belief
        for i in range(21):
            b.update(Snapshot(i*100,event(i,i*100,'seen','avatar',A)))
        self.assertEqual(b.total_episodes,1)
        b.update(Snapshot(2100,event(21,2100,'unchecked')))
        self.assertEqual(b.visible,T)
        b.update(Snapshot(2300,event(22,2300,'missed')))
        b.update(Snapshot(2400,event(23,2400,'seen','avatar',A)))
        self.assertEqual(b.total_episodes,2)
        self.assertFalse(b.reaction_ready(2400))
        self.assertEqual(b.estimate(2400),A)
    def test_old_and_duplicate_report(self):
        orig=S._replace(actor=1)
        h=Hint(orig,4,0,B)
        b=self.p.belief
        for now in (0,100,500,1499):
            b.update(Snapshot(now,None,(h,)))
            self.assertEqual(b.estimate(now),B)
            self.assertIsNone(b.visible)
        b.update(Snapshot(1501,None,(h,)))
        self.assertIsNone(b.estimate(1501))
        replacement=Hint(orig._replace(birth=2,ownership=2),1,1501,C)
        b.update(Snapshot(1501,None,(replacement,)))
        b.update(Snapshot(1510,None,(Hint(orig,5,1509,A),)))
        self.assertEqual(b.estimate(1510),C)
    def test_late_old_life_and_toggle(self):
        a=self.tick(0,routes=ROUTES)
        self.ack(a)
        new=S._replace(ownership=2)
        self.assertTrue(self.port.bind(S,new))
        nextp=Policy(new,self.port)
        self.assertIsNone(nextp.tick(Snapshot(100,None,routes=ROUTES)))
        self.assertEqual(self.port.receipt(Receipt(a.token,'done',100,quiet=False)),'obsolete')
        self.assertIsNone(nextp.tick(Snapshot(200,None,routes=ROUTES)))
        self.assertEqual(self.port.receipt(Receipt(a.token,'released',200,quiet=True)),'obsolete')
        b=nextp.tick(Snapshot(201,None,routes=ROUTES))
        self.assertNotEqual(a.token,b.token)
        self.assertEqual(self.port.receipt(Receipt(a.token,'released',202,quiet=True)),'ignored')
        self.assertEqual(self.port.lease.offer.token,b.token)
        self.assertTrue(self.port.bind(new,new._replace(birth=2,ownership=3)))
        self.assertIsNone(Policy(self.port.owner,self.port).tick(Snapshot(300,None,routes=ROUTES)))
    def test_two_claimants(self):
        other=Policy(S,self.port)
        a=self.tick(0,routes=ROUTES)
        self.assertIsNotNone(a)
        self.assertIsNone(other.tick(Snapshot(0,None,routes=ROUTES)))
        self.assertFalse(other.request_stock(True))
        self.assertFalse(self.port.stock)
        self.p.receive(Receipt(a.token,'released',0,quiet=True))
        self.assertFalse(other.request_stock(True))
        self.assertTrue(self.p.request_stock(True))
        self.assertIsNone(self.tick(1,routes=ROUTES))
    def test_stuck_bounded(self):
        key=Goal('roam',A)
        offers=[]
        for now in range(0,12000,100):
            a=self.tick(now,routes=frozenset((A,)))
            if a:
                offers.append(a)
                self.ack(a)
            l=self.port.lease
            if l and l.phase=='draining':
                self.p.receive(Receipt(l.offer.token,'released',now,quiet=True))
        self.assertEqual([o.goal for o in offers].count(key),2)
        self.assertEqual(self.p.failed[key],2)
        self.assertEqual(self.port.stop_requests[0],offers[0].token)
        self.assertTrue(any(o.goal.kind=='observe' for o in offers))
    def test_pause_no_timeout(self):
        a=self.tick(0,routes=ROUTES)
        self.ack(a)
        for _ in range(100):
            self.tick(0,routes=ROUTES)
        self.assertEqual(self.port.lease.phase,'running')
        self.tick(1799,routes=ROUTES)
        self.assertEqual(self.port.lease.phase,'running')
        self.tick(1800,routes=ROUTES)
        self.assertEqual(self.port.lease.phase,'draining')
    def test_cumulative_progress_receipt(self):
        for step in (20,33,100,200):
            with self.subTest(step=step):
                ex=Executor(S);p=Policy(S,ex)
                a=p.tick(Snapshot(0,None,routes=frozenset((A,))))
                p.receive(Receipt(a.token,'accepted',0))
                for t in range(step,3500,step):
                    p.tick(Snapshot(t,None,routes=frozenset((A,))))
                    # Exactly same low path rate, despite varying sample sizes.
                    p.receive(Receipt(a.token,'progress',t,A,t*7//10))
                self.assertEqual(ex.lease.phase,'running')
        a=self.tick(0,routes=frozenset((A,)))
        self.ack(a)
        self.tick(100,routes=frozenset((A,)))
        self.assertEqual(self.ack(a,'progress',route=UP,along=10000),'ignored')
        self.tick(1801,routes=frozenset((A,)))
        self.assertEqual(self.port.lease.phase,'draining')
    def test_stuck_cannot_fake_progress(self):
        a=self.tick(0,routes=ROUTES)
        self.ack(a)
        for now in range(100,2500,100):
            self.tick(now,routes=ROUTES)
            self.p.receive(Receipt(a.token,'progress',now,a.goal.cue,0))
        self.assertEqual(self.port.lease.phase,'draining')
    def test_missing_release_blocks(self):
        a=self.tick(0,routes=ROUTES)
        for now in range(100,9000,100):
            self.assertIsNone(self.tick(now,routes=ROUTES))
        self.assertEqual(self.port.stop_requests,[a.token])
        self.assertFalse(self.p.request_stock(True))
        self.assertEqual(self.p.receive(Receipt(a.token,'released',self.p.now,quiet=False)),'obsolete')
        self.assertFalse(self.p.request_stock(True))
        self.p.receive(Receipt(a.token,'released',self.p.now,quiet=True))
        self.assertTrue(self.p.request_stock(True))
    def test_fresh_sight_reappearance(self):
        self.tick(0,event(0,0,'seen','avatar',A))
        self.p.belief.update(Snapshot(100,event(1,100,'missed')))
        self.tick(3900,event(2,3900,'seen','avatar',B))
        self.assertFalse(self.p.belief.reaction_ready(3900))
        self.p.belief.update(Snapshot(4100,event(3,4100,'seen','avatar',B)))
        self.p.belief.update(Snapshot(4200,event(4,4200,'seen','avatar',B)))
        self.assertTrue(self.p.belief.reaction_ready(4200))
    def test_unchecked_does_not_extend_freshness(self):
        b=self.p.belief
        b.update(Snapshot(0,event(0,0,'seen','avatar',A)))
        b.update(Snapshot(100,event(1,100,'unchecked')))
        b.update(Snapshot(300,event(2,300,'unchecked')))
        self.assertIsNone(b.visible)
        self.assertEqual(b.estimate(300),A)
        b.update(Snapshot(301,event(1,301,'seen','avatar',B)))
        self.assertIsNone(b.visible)
    def test_successful_roam_cannot_repeat_forever(self):
        w=World()
        for now in range(0,4000,100):
            w.step(now,event(now//100,now,'missed'))
        self.assertGreaterEqual(len(w.arrived),3)
        self.assertEqual(set(w.arrived[:3]),set(ROUTES))
        self.assertTrue(all(a!=b for a,b in zip(w.arrived,w.arrived[1:])))
    def test_completion_not_arrival_guarantee(self):
        b=self.p.belief
        b.update(Snapshot(0,event(0,0,'seen','avatar',A)))
        b.update(Snapshot(100,event(1,100,'missed')))
        a=self.port.offer(S,Goal('inspect',A),100,self.p.claim,b.estimate_evidence(100))
        self.p.now=100
        self.ack(a)
        self.ack(a,'done',route=UP,empty=True,quiet=True)
        self.assertEqual(b.estimate(100),A)
        self.assertNotIn(A,b.inspected)
    def test_death_and_unknown_route(self):
        a=self.tick(0)
        self.assertEqual(a.goal.kind,'observe')
        self.ack(a)
        self.p.end()
        self.assertIsNone(self.tick(500,urgent=True))
        self.assertEqual(self.port.lease.phase,'draining')
        self.assertEqual(self.ack(a,'done',quiet=True),'obsolete')

    def test_redteam_malformed_seen_cannot_refresh(self):
        b=self.p.belief
        b.update(Snapshot(0,event(0,0,'seen',T,A)))
        for n,t in enumerate((200,400,600,800,1000),1):
            b.update(Snapshot(t,event(n,t,'seen',None,None)))
        self.assertIsNone(b.visible)
        self.assertEqual(b.sight_at,0)
        self.assertEqual(b.last_at,0)
        self.assertFalse(b.reaction_ready(1000))
    def test_redteam_duplicate_policy_cannot_drain_or_receive(self):
        p=self.p; q=Policy(S,self.port)
        o=self.tick(0,event(0,0,'seen',T,A),routes=ROUTES)
        self.ack(o)
        q.tick(Snapshot(1,None,routes=ROUTES))
        self.assertIsNone(q.claim)
        self.assertEqual(self.port.lease.phase,'running')
        self.assertEqual(q.receive(Receipt(o.token,'released',0,quiet=True)),'ignored')
        q.end()
        self.assertFalse(self.port.dead)
        self.assertEqual(self.port.lease.phase,'running')
    def test_redteam_dead_scope_cannot_reacquire(self):
        o=self.tick(0,routes=ROUTES); self.ack(o)
        self.p.end()
        self.p.receive(Receipt(o.token,'released',0,quiet=True))
        self.assertIsNone(Policy(S,self.port).tick(Snapshot(1,None,routes=ROUTES)))
        self.assertFalse(self.port.bind(S,S._replace(ownership=2)))
        new=S._replace(ownership=2,birth=2)
        self.assertTrue(self.port.bind(S,new))
        self.assertIsNotNone(Policy(new,self.port).tick(Snapshot(1,None,routes=ROUTES)))
    def test_redteam_denied_stock_is_pure(self):
        o=self.tick(0,routes=ROUTES);self.ack(o)
        self.assertFalse(self.p.request_stock(False))
        self.assertFalse(self.p.handoff)
        self.assertEqual(self.port.lease.phase,'running')
        self.assertEqual(self.port.stop_requests,[])
    def test_redteam_wrong_surface_counts_failure(self):
        offers=[]
        for t in range(0,3600,300):
            o=self.tick(t,routes=frozenset((A,)))
            if o:
                self.ack(o)
                if o.goal.kind=='roam':
                    offers.append(o)
                    self.assertEqual(self.ack(o,'done',route=UP,quiet=True),'failed')
                else:
                    self.ack(o,'done',quiet=True)
        self.assertEqual(len(offers),2)
        self.assertEqual(self.p.failed[Goal('roam',A)],2)
        self.assertNotIn(A,self.p.visited)
    def test_redteam_recovery_exhaustion_is_explicit_and_recoverable(self):
        outcomes=[]
        for t in range(0,10000,100):
            o=self.tick(t,urgent=True,routes=ROUTES)
            if o:
                outcomes.append(o.goal.kind)
                self.ack(o)
                self.ack(o,'failed' if o.goal.kind=='recover' else 'done',quiet=True)
        self.assertEqual(outcomes.count('recover'),2)
        self.assertIn('observe',outcomes)
        self.assertEqual(self.p.status,'blocked_urgent')
        o=self.tick(10000,urgent=False,routes=ROUTES)
        self.assertEqual(o.goal.kind,'roam')
        self.ack(o);self.ack(o,'done',route=o.goal.cue,quiet=True)
        o=self.tick(10100,urgent=True,routes=ROUTES)
        self.assertEqual(o.goal.kind,'recover')
    def test_redteam_hint_horizon_not_refreshed_by_stream(self):
        orig=S._replace(actor=1)
        offers=[]
        for t in range(0,12000,100):
            o=self.tick(t,hints=(Hint(orig,t//100,t,B),),routes=ROUTES)
            if o:
                offers.append((t,o.goal.kind))
                self.ack(o)
                self.ack(o,'done',route=o.goal.cue,quiet=True)
        self.assertIn('inspect',[g for _,g in offers])
        self.assertTrue(all(t<600 for t,g in offers if g=='watch'))
    def test_redteam_large_route_rotation(self):
        routes=frozenset(Cue('c%02d'%i,'ground') for i in range(40))
        arrived=[]
        for t in range(0,90000,600):
            o=self.tick(t,routes=routes)
            self.assertIsNotNone(o)
            self.ack(o)
            self.ack(o,'done',route=o.goal.cue,quiet=True)
            arrived.append(o.goal.cue)
        self.assertEqual(set(arrived[:40]),routes)
        self.assertEqual(len(set(arrived[-20:])),20)
        self.assertLessEqual(len(self.p.visited),32)
    def test_redteam_zero_time_and_observer_generation(self):
        b=self.p.belief
        for i in range(16):
            b.update(Snapshot(0,event(i,0,'seen' if i%2==0 else 'missed',T,A)))
        self.assertEqual(b.total_episodes,1)
        b.update(Snapshot(100,event(16,100,'missed',observer=S._replace(ownership=0))))
        self.assertEqual(b.visible,T)
        b.update(Snapshot(110,event(17,110,'seen',T._replace(birth=2),B)))
        self.assertEqual(b.visible,T._replace(birth=2))
        b.update(Snapshot(120,event(18,120,'seen',T,A)))
        self.assertEqual(b.visible,T._replace(birth=2))
        self.assertEqual(b.last,B)
    def test_redteam_delayed_inspection_does_not_consume_new_revision(self):
        b=self.p.belief
        b.update(Snapshot(0,event(0,0,'seen',T,A)))
        b.update(Snapshot(100,event(1,100,'missed')))
        o=self.port.offer(S,Goal('inspect',A),100,self.p.claim,b.estimate_evidence(100))
        self.p.now=100;self.ack(o)
        # Observation changed after offer; old completion delivery is delayed until 700ms.
        b.update(Snapshot(500,event(2,500,'seen',T,A)))
        b.update(Snapshot(600,event(3,600,'missed')))
        self.p.now=700
        self.assertEqual(self.p.receive(Receipt(o.token,'done',400,route=A,empty=True,quiet=True)),'done')
        self.assertEqual(self.p.completed_revision[A].at,0)
        self.assertEqual(b.estimate(1250),A)
        self.assertIn(Goal('inspect',A),[g for _,g in self.p.choices(Snapshot(1400,None,routes=ROUTES),b.estimate_evidence(1400))])
    def test_redteam_new_hint_revision_allows_reinspection(self):
        orig=S._replace(actor=1); h=Hint(orig,1,0,B)
        b=self.p.belief;b.update(Snapshot(0,None,(h,)))
        first=self.port.offer(S,Goal('inspect',B),0,self.p.claim,b.estimate_evidence(0))
        self.ack(first);self.p.now=200
        self.ack(first,'done',route=B,empty=True,quiet=True)
        h2=Hint(orig,2,900,B)
        b.update(Snapshot(900,None,(h2,)))
        self.assertEqual(b.estimate(900),B)
        self.assertIn(Goal('inspect',B),[g for _,g in self.p.choices(Snapshot(900,None,(h2,),ROUTES),b.estimate_evidence(900))])
    def test_redteam_new_tracks_do_not_inherit_pattern(self):
        b=self.p.belief
        for i,t in enumerate((0,400,800)):
            b.update(Snapshot(t,event(i*2,t,'seen',T,A)))
            b.update(Snapshot(t+100,event(i*2+1,t+100,'missed')))
        self.assertEqual(b.estimate(900),A)
        other=T._replace(birth=2)
        b.update(Snapshot(1000,event(6,1000,'seen',other,B)))
        b.update(Snapshot(1100,event(7,1100,'missed')))
        self.assertEqual(b.estimate(1100),B)
    def test_redteam_observer_stamp_required_and_non_sight_freshness(self):
        b=self.p.belief
        b.update(Snapshot(0,Sight(1,0,'seen',T,A)))
        self.assertIsNone(b.visible)
        b.update(Snapshot(100,event(2,100,'seen',T,A)))
        b.update(Snapshot(200,event(3,200,'unchecked')))
        self.assertEqual(b.sight_at,100)
        b.update(Snapshot(500,event(4,500,'unchecked')))
        self.assertIsNone(b.visible)

    def test_redteam_transient_failure_does_not_poison_new_lifetime(self):
        offers=[]
        failed_at=[]
        statuses=[]
        new=T._replace(birth=2)
        for now in range(0,11000,100):
            sight=event(now//100,now,'seen',T,A) if now<2000 else (
                event(now//100,now,'missed') if now<2600 else event(now//100,now,'seen',new,A))
            o=self.tick(now,sight,routes=frozenset((A,)))
            statuses.append((now,self.p.status))
            if o:
                offers.append((now,o.goal.kind,o.encounter))
                self.ack(o)
                if o.goal.kind=='respond' and len(failed_at)<2:
                    failed_at.append(now)
                    self.assertEqual(self.ack(o,'failed',quiet=True),'failed')
                else:
                    self.ack(o,'done',route=o.goal.cue,quiet=True)
        self.assertEqual(failed_at,[300,700])
        self.assertFalse(any(700<t<2000 and kind=='respond' for t,kind,_ in offers))
        self.assertTrue(any(800<=t<2000 and st=='blocked_encounter' for t,st in statuses))
        self.assertTrue(any(t>=2600 and kind=='respond' and rev==2 for t,kind,rev in offers))
        self.assertTrue(self.p.belief.reaction_ready(10900))
        self.assertNotEqual(self.p.status,'blocked_encounter')
    def test_retry_budget_needs_actual_verified_separation_not_no_check(self):
        offers=[]
        for now in range(0,5000,100):
            kind='unchecked' if 2000<=now<2600 else 'missed' if 3600<=now<4200 else 'seen'
            o=self.tick(now,event(now//100,now,kind,T if kind=='seen' else None,A if kind=='seen' else None),routes=ROUTES)
            if o:
                self.ack(o)
                offers.append((now,o.goal.kind,o.encounter))
                self.ack(o,'failed' if o.goal.kind=='respond' else 'done',route=o.goal.cue,quiet=True)
        self.assertEqual([t for t,g,_ in offers if g=='respond' and t<4200],[300,700])
        self.assertTrue(any(t>=4200 and g=='respond' and rev==2 for t,g,rev in offers))
    def test_previous_encounter_lease_drains_before_retry(self):
        self.tick(0,event(0,0,'seen',T,A),routes=ROUTES)
        first=self.port.lease.offer
        self.ack(first)
        # Hold old owner through a new observed track. No new admission before matching release.
        self.assertIsNone(self.tick(100,event(1,100,'seen',T._replace(birth=2),A),routes=ROUTES))
        self.assertEqual(self.port.lease.phase,'draining')
        self.assertIsNone(self.tick(200,event(2,200,'seen',T._replace(birth=2),A),routes=ROUTES))
        self.assertEqual(self.p.receive(Receipt(first.token,'failed',200,quiet=True)),'obsolete')
        o=self.tick(201,event(3,201,'seen',T._replace(birth=2),A),routes=ROUTES)
        self.assertIsNotNone(o)
        self.assertNotEqual(o.token,first.token)
        self.assertEqual(o.encounter,2)
        self.assertEqual(self.p.failed,{})
        self.assertEqual(self.p.receive(Receipt(first.token,'released',201,quiet=True)),'ignored')
        self.assertEqual(self.port.lease.offer.token,o.token)

    def test_death_adapter_receipt_drains_without_live_policy(self):
        p=self.p; ex=self.port
        o=self.tick(0,routes=ROUTES);self.ack(o)
        self.tick(100,routes=ROUTES)
        p.end()
        self.assertEqual(p.status,'dead')
        self.assertEqual(ex.lease.phase,'draining')
        self.assertIsNone(p.tick(Snapshot(300,None,routes=ROUTES)))
        self.assertEqual(p.now,100)
        late=Receipt(o.token,'released',300,quiet=True)
        self.assertEqual(ex.receipt(late),'future')
        self.assertEqual(p.receive(late),'future')
        self.assertEqual(ex.now,100)
        self.assertTrue(ex.advance(300))
        self.assertEqual(ex.receipt(late),'obsolete')
        self.assertIsNone(ex.lease)
        self.assertEqual(p.now,100)
        self.assertEqual(p.status,'dead')
        self.assertIsNone(Policy(S,ex).tick(Snapshot(301,None,routes=ROUTES)))
    def test_death_receipt_horizon_and_relay_are_independent(self):
        p=self.p;ex=self.port
        o=self.tick(0,routes=ROUTES);self.ack(o)
        self.tick(100,routes=ROUTES);p.end()
        self.assertTrue(ex.advance(300))
        foreign=o.token._replace(serial=o.token.serial+1)
        self.assertEqual(ex.receipt(Receipt(foreign,'released',300,quiet=True)),'ignored')
        self.assertEqual(ex.receipt(Receipt(o.token,'released',301,quiet=True)),'future')
        self.assertEqual(ex.receipt(Receipt(o.token,'released',float('nan'),quiet=True)),'ignored')
        self.assertFalse(ex.advance(299))
        self.assertFalse(ex.advance(True))
        self.assertEqual(ex.now,300)
        self.assertEqual(ex.receipt(Receipt(o.token,'done',300,quiet=False)),'obsolete')
        self.assertEqual(ex.lease.phase,'draining')
        self.assertTrue(ex.advance(350))
        self.assertEqual(ex.receipt(Receipt(o.token,'released',299,quiet=True)),'ignored')
        # A legacy relay may forward an exact receipt after authoritative time advances;
        # the dead policy is not the authority and does not revive its own state.
        self.assertEqual(p.receive(Receipt(o.token,'released',350,quiet=True)),'obsolete')
        self.assertEqual(p.now,100)
        self.assertIsNone(ex.lease)
        self.assertEqual(p.failed,{})
        self.assertEqual(p.visited,{})
    def test_dead_birth_cannot_escape_through_other_slot(self):
        p=self.p;ex=self.port
        o=self.tick(0,routes=ROUTES);self.ack(o)
        self.tick(100,routes=ROUTES);p.end()
        other=S._replace(actor=12,ownership=2)
        self.assertFalse(ex.bind(S,other))
        self.assertFalse(ex.bind(other,S._replace(ownership=3)))
        self.assertFalse(ex.bind(S,S._replace(ownership=3)))
        self.assertTrue(ex.dead)
        self.assertEqual(ex.lease.offer.token,o.token)
        replacement=S._replace(birth=2,ownership=2)
        self.assertTrue(ex.bind(S,replacement))
        new=Policy(replacement,ex)
        self.assertIsNone(new.tick(Snapshot(200,None,routes=ROUTES)))
        self.assertEqual(ex.stop_requests,[o.token])
        self.assertTrue(ex.advance(300))
        self.assertEqual(ex.receipt(Receipt(o.token,'released',300,quiet=True)),'obsolete')
        self.assertFalse(ex.bind(replacement,S._replace(ownership=3)))
        newer=new.tick(Snapshot(301,None,routes=ROUTES))
        self.assertIsNotNone(newer)
        self.assertEqual(ex.receipt(Receipt(o.token,'released',300,quiet=True)),'ignored')
        self.assertEqual(ex.lease.offer.token,newer.token)
    def test_executor_cannot_cross_scene_round_or_regress_time(self):
        p=self.p; ex=self.port
        o=self.tick(100,routes=ROUTES);self.ack(o)
        for different in (S._replace(scene='other',ownership=2),S._replace(round=2,ownership=2),S._replace(actor=1,ownership=2)):
            self.assertFalse(ex.bind(S,different))
        self.assertEqual(ex.lease.offer.token,o.token)
        p.end()
        self.assertTrue(ex.advance(200))
        self.assertEqual(ex.receipt(Receipt(o.token,'released',200,quiet=True)),'obsolete')
        new_scope=S._replace(birth=2,ownership=2)
        self.assertTrue(ex.bind(S,new_scope))
        nextp=Policy(new_scope,ex)
        self.assertIsNone(nextp.tick(Snapshot(199,None,routes=ROUTES)))
        self.assertEqual(nextp.status,'blocked_clock')
        self.assertEqual(ex.now,200)
        self.assertIsNotNone(nextp.tick(Snapshot(200,None,routes=ROUTES)))

def demonstration():
    import json
    w,reveal,response=run_world(B)
    a,_,_=run_world(B,False)
    b,_,_=run_world(C,False)
    return {
        'evidence': 'synthetic host fixture only',
        'visible_episode_count': w.policy.belief.total_episodes,
        'first_inspected_empty_ms': next(r.at for r in w.receipts if r.empty),
        'revealed_cue_ms': reveal,
        'first_response_ms': response,
        'reaction_ms': response-reveal,
        'completed_fixture_actions': w.completed,
        'failed_goals': sum(w.policy.failed.values()),
        'deaths': 0,
        'unexercised': ['actual engine ownership', 'Android runtime', 'human playtest'],
        'same_observations_different_truth_samples': sum(x!=y for x,y in zip(a.hidden_path,b.hidden_path)),
        'paired_decision_differences': sum(x!=y for x,y in zip(a.trace,b.trace)),
        'decisions': [(t,g.kind,g.cue.name if g.cue else None) for t,s in w.trace if (g:=s[3])],
    }

if __name__=='__main__':
    import sys
    if '--trace' in sys.argv:
        import json
        print(json.dumps(demonstration(),indent=2))
    else:
        unittest.main(argv=['synthetic'],verbosity=2)
