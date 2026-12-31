"""Authored TDM summary-policy comparison, NOT native fields or engine admission.

Supplied trusted identities and acknowledgments are assumptions of this model.
"""
from dataclasses import dataclass
import itertools,json

@dataclass(frozen=True)
class Snapshot:
    result:tuple
    outcome_counter:tuple
    score:int
    destination:str

class Match:
    def __init__(self,epoch,policy):
        self.epoch=epoch
        self.policy=policy
        self.live_score=9999
        self.live_sides=[149,149]
        self.credits=set()
        self.current=None
        self.admitted=None
        self.attempt_snapshot=None
        self.summary=None
        self.delayed_presentation=False
        self.requested=set()
    def settle(self,epoch,identity,side,points):
        # Not a proposal to ignore or deduplicate stock callbacks by a guessed slot.
        # A trusted unique originating credit identity is given by the fixture.
        if epoch!=self.epoch or identity in self.credits:return False
        self.credits.add(identity);self.live_score+=points;self.live_sides[side]+=1
        return True
    def begin(self,epoch,ticket):
        if epoch!=self.epoch or self.current is not None:return False
        self.current=(epoch,ticket);self.attempt_snapshot=None
        return True
    def failed_before_request(self,result):
        if result!=self.current or self.admitted is not None:return False
        self.current=None;self.attempt_snapshot=None
        return True
    def admitted_request(self,result):
        if result!=self.current or self.admitted is not None:return False
        self.admitted=self.current
        self.attempt_snapshot=(tuple(self.live_sides),self.live_score)
        return True
    def present(self,result):
        if self.admitted!=result or self.delayed_presentation:return False
        self.delayed_presentation=True
        return True
    def publish(self,result,settlement_closure):
        if (self.admitted!=result or self.summary is not None or
            not self.delayed_presentation or not settlement_closure):return None
        # Separate faction-based original presentation from personal summary.
        sides,admission_score=self.attempt_snapshot
        score=admission_score if self.policy=="first_admission_score" else self.live_score
        self.summary=Snapshot(result,sides,score,"msui" if score<10000 else "msui2")
        return self.summary
    def consume(self,result,channel):
        # Only one model request per already published result and consumer channel.
        if self.summary is None or self.summary.result!=result or channel in self.requested:return None
        if channel not in ("derived_xp","derived_gz"):return None
        self.requested.add(channel)
        return self.summary.score

def exercise():
    histories=[]
    for policy,late,partial in itertools.product(("first_admission_score","settled_publication_score"),(False,True),(False,True)):
        m=Match("round-A",policy);key=("round-A","first")
        assert m.begin(*key)
        assert not m.begin("round-A","repeat") # unknown attempt cannot be duplicated
        assert m.publish(key,True) is None
        if partial:
            assert m.failed_before_request(key)
            key=("round-A","recovered")
            assert m.begin(*key)
        assert m.admitted_request(key)
        assert not m.failed_before_request(key)
        assert not m.admitted_request(key)
        assert not m.begin("round-A","threshold_repeat")
        assert not m.present(("round-B",key[1]))
        if late:
            assert m.settle("round-A","legitimate_late",0,1)
            assert not m.settle("round-A","legitimate_late",0,1)
        assert m.present(key) and not m.present(key)
        assert m.publish(key,False) is None
        r=m.publish(key,True)
        assert r and r.outcome_counter==(149,149)
        assert r.score==(10000 if late and policy=="settled_publication_score" else 9999)
        assert m.publish(key,True) is None
        assert m.settle("round-A","legitimate_post_publication",1,5)
        assert not m.settle("round-B","other_round",1,9)
        assert m.live_score==(10005 if late else 10004)
        assert m.summary==r
        assert m.consume(("round-B",key[1]),"derived_xp") is None
        for channel in ("derived_xp","derived_gz"):
            assert m.consume(key,channel)==r.score
            assert m.consume(key,channel) is None
        histories.append({"policy":policy,"late_credit_before_publication":late,"failed_first_no_request":partial,
                          "published_score":r.score,"destination":r.destination,"live_score_after_all_credit":m.live_score})
    # No trusted terminal/closure evidence => no proposed publication. Timeout or
    # mere TD.kes cannot stand in for an authenticated completion.
    m=Match("round-A","settled_publication_score")
    assert m.begin("round-A","pending")
    assert not m.begin("round-A","retry")
    assert m.publish(("round-A","pending"),True) is None
    # Credit after attempted entry but before qualified actual admission must
    # be reflected in the supplied admission observation, not a failed attempt.
    m=Match("round-A","first_admission_score");key=("round-A","late-confirmed-admission")
    assert m.begin(*key) and m.settle("round-A","pre_admission_credit",0,1)
    assert m.admitted_request(key) and m.present(key)
    control=m.publish(key,True)
    assert control and control.score==10000 and control.outcome_counter==(150,149)
    return {"evidence":"authored_contract_with_supplied_authority","histories":histories,
            "credit_before_admission_control":True,
            "unqualified_pending_attempt_remains_unpublished":True,"production_binding":None}
if __name__=="__main__":
    print(json.dumps(exercise(),indent=2))
