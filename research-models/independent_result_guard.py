"""Independent same-Update result scope tests with original ARM host callbacks."""
import argparse, collections, hashlib, itertools, json, pathlib, sys, types
from unicorn import UC_HOOK_CODE
H="ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e"
PINS={"result_guard":"45dee91ad7d22dff01a98da5c5de346560174891a5a671aebacc05ec6b90ce63",
      "test_result_guard":"951c488e531d74f3f9368cd1f0e2135f58f2fe6a844363e4e9c4b27fdb5a7a66",
      "team_result_reentry":"23fc9857c74023a6c060b5d4eda34bef6438918d929dd81d2ac806db16b718ae",
      "lethal_hit_guard":"a3b9ca2b971e9deb0149ffbaff559d04379d779bb4e4a752718bda00ff113537",
      "test_lethal_hit_guard":"748697ad7f8539e7ce046ff4e39dadd91f3d4e7f451053fb23576ef8ca84fa43"}
def sha(b):return hashlib.sha256(b).hexdigest()
def run(raw,sources):
    if not __debug__ or len(raw)!=16776768 or sha(raw)!=H:raise ValueError("exact native or assertions missing")
    if set(sources)!=set(PINS) or any(sha(sources[n])!=d for n,d in PINS.items()):raise ValueError("pinned source mismatch")
    def mod(name):
        if name in sys.modules:raise ValueError("require fresh process: "+name)
        m=types.ModuleType(name);sys.modules[name]=m;exec(compile(sources[name],name+".py","exec"),m.__dict__);return m
    g=mod("lethal_hit_guard");h=mod("test_lethal_hit_guard")
    guard=mod("result_guard");test=mod("test_result_guard")
    Base=test.fixture(raw,sources["team_result_reentry"],g,h)
    for b in (0,0x40000000):assert sha(guard.generate("same_update",b))=="b4b2587fc14f7393037559e351a981b6cfb5b54dc8163a009a205ae94bfcacf3"
    class Probe(Base):
        def __init__(self,bias,side,pref,scenario,patched):
            super().__init__(bias,side,pref,(150,149),9999)
            self.scenario=scenario;self.attempts=0;self.entries=0
            self.iargs=tuple(0x35044000+0x1000*i for i in range(8))
            if patched:
                self.put(guard.TIMER+bias,guard.entry("same_update"))
                self.put(guard.SLOT+bias,guard.generate("same_update",bias))
                self.u.hook_add(UC_HOOK_CODE,self.wrapper_seen)
            if scenario in ("stable_mode7","stable_mode8","mode8_to1"):self.W(self.stt+16,7 if scenario=="stable_mode7" else 8)
            if scenario=="foreign_to_current":self.W(self.statblk,self.td+0x400)
        def wrapper_seen(self,u,ad,n,d):
            if ad==guard.SLOT+self.b:self.entries+=1
        def hook(self,u,ad,n,data):
            if self.stage=="result" and self.mocks.get(ad)=="coroutine":
                self.attempts+=1
                if self.attempts==1:
                    if self.scenario=="mode8_to1":self.W(self.stt+16,1)
                    if self.scenario=="foreign_to_current":self.W(self.statblk,self.td)
                    if self.scenario=="first_engine_request_rejected":
                        # Synthetic engine response: original method reaches its
                        # request call, returns normally without accepting it.
                        # Do not infer actual Unity behavior.
                        u.reg_write(h.GP[0],0);self.log.append(("mock-request-rejected",));return
            super().hook(u,ad,n,data)
    scenarios=("active_control","stable_mode7","stable_mode8","mode8_to1","foreign_to_current","first_engine_request_rejected")
    counts=collections.Counter();examples={}
    for bias,side,pref,scenario in itertools.product((0,0x40000000),(0,1),(0,1),scenarios):
        pair=[]
        for patched in (False,True):
            w=Probe(bias,side,pref,scenario,patched)
            assert w.byte(w.td+0x9c)==0
            w.manager();after=w.snap()
            assert after[4:12]==w.before[4:12] and after[13]==w.before[13]
            assert w.byte(w.td+0x9c)==1 and w.entries==int(patched)
            pair.append((w.attempts,len(w.iters),[e for e in w.log if e[0] in ("sprite","audio")]))
        old,new=pair
        assert old[0]==2
        if scenario.startswith("stable_mode"):
            assert new==old and old[1]==2
        elif scenario=="first_engine_request_rejected":
            assert old[:2]==(2,1) and new[:2]==(1,0)
            assert new[2]==old[2][:len(new[2])]
        else:
            assert old[:2]==(2,2) and new[:2]==(1,1)
            assert new[2]==old[2][:len(new[2])]
        counts[scenario]+=1
        if bias==0 and side==0 and pref==0:examples[scenario]={"stock":old[:2],"candidate":new[:2]}
    return {"schema":"cf-td-result-same-update-independent-host-adversary-v1","source_sha256":H,
       "counts":dict(counts),"paired_histories":sum(counts.values()),"examples_attempted_accepted_mock":examples,
       "original_arm_replay":True,"callback_scope_changes_and_rejection_are_fixture_hypotheses":True,"actual_android":False,
       "deployment_admitted":False}
if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("native",type=pathlib.Path)
    for n in PINS:ap.add_argument("--"+n,type=pathlib.Path,required=True)
    a=ap.parse_args();print(json.dumps(run(a.native.read_bytes(),{n:getattr(a,n).read_bytes() for n in PINS}),indent=2,sort_keys=True))
