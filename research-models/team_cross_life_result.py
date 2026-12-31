"""Two actor original callback interaction, using exact previous host replay modules.
No original file writes or Android. See report for scope and injected ordering.
"""
import argparse,hashlib,itertools,json,struct,sys,types,pathlib
from collections import Counter
from unicorn import arm_const as A
def digest(b):return hashlib.sha256(b).hexdigest()
PINNED={"lethal_hit_guard":"a3b9ca2b971e9deb0149ffbaff559d04379d779bb4e4a752718bda00ff113537","test_lethal_hit_guard":"748697ad7f8539e7ce046ff4e39dadd91f3d4e7f451053fb23576ef8ca84fa43","replay_full_retirement":"c5f71b145fe154316d530a2c5453450eef4719ae9b365ecc682caee0c3cbbc0b"}
def loadmods(reader):
    modules=[]
    for name in ('lethal_hit_guard','test_lethal_hit_guard','replay_full_retirement'):
        data=reader(name+'.py')
        if digest(data)!=PINNED[name]:raise ValueError('wrong authored module '+name)
        m=types.ModuleType(name);sys.modules[name]=m
        exec(compile(data,name+'.py','exec'),m.__dict__);modules.append(m)
    return modules
# Exact original windows, preserved by digest before mapping.
RET=(0x59e3b8,0x59e7ec,'8db42496a94dac373c05b9ac363b64ce75dab9e9c8a787c9b34976a56792104f')
LATCH=(0x4fab6c,0x4fab74,'bee15bd5f6c0668fb4f7502ac0d11d22f7ea68a0fc3b4a7f2e9b54ed839345b5')
def run(raw,spawns,mods):
    if not __debug__:raise ValueError('assertions disabled')
    g,h,r=mods
    if digest(spawns)!=r.MAN:raise ValueError('wrong spawn manifest')
    for a,z,d in (*h.SPANS,RET,LATCH):
        if digest(raw[a:z])!=d:raise ValueError('wrong original window '+hex(a))
    assert digest(raw[g.SITE:g.SITE+4])==g.SOURCE_WORD
    spawn_m=json.loads(spawns)
    class World(r.Fixture):
        def __init__(self,bias,patched_credit,patched_spawn,first_side):
            super().__init__(raw,spawn_m,bias,first_side,patched_spawn)
            self.log=[];self.frame=21;self.current=0
            self.actors=[]
            for a,z,d in (h.SPANS[0],*h.SPANS[1:4]):
                self.put(a+bias,raw[a:z])
            self.put(g.GUARD+bias,g.generate(bias)[0])
            if patched_credit:self.put(g.SITE+bias,g.branch(g.SITE,g.GUARD))
            self.put(0x1002816+bias,b'\1\1')
            for offset,obj in ((0xff09f0,0x38001000),(0xff2048,0x38002000),(0xff0a58,self.tag0),(0xff0a5c,self.tag1)):
                self.got(offset+bias,obj)
            # Cached native handle used by authored receiver predicate.
            self.putw(self.td+8,11)
            # Two disjoint live objects, each with its own HP, hitbox, controller,
            # death iterator, presentation and GameObject; same TD & arrays.
            for k in (0,1):
                base=0x39000000+0x10000*k
                names=('iterator','hp','controller','go','box','fdis','anim','show','effect','wait')
                actor={n:base+i*0x1000 for i,n in enumerate(names)}
                self.actors.append(actor)
                v=actor.get
                side=first_side^k
                for a,x in ((v('iterator')+8,0),(v('iterator')+16,v('hp')),
                            (v('hp')+8,9),(v('hp')+12,3),(v('hp')+0x10,0),
                            (v('hp')+0x14,v('anim')),(v('hp')+0x18,7+k),
                            (v('hp')+0x20,self.td),(v('hp')+0x24,(self.tag0,self.tag1)[side]),
                            (v('hp')+0x28,v('show')),(v('hp')+0x2c,v('effect')),
                            (v('hp')+0x30,v('fdis')),(v('hp')+0x38,999),
                            (v('fdis')+0x18,(self.tag0,self.tag1)[side]),
                            (v('box')+8,7),(v('box')+12,v('hp')),
                            (v('controller')+0x88,3+k),(v('controller')+0x58,5+k)):
                    self.putw(a,x)
                self.put(v('show'),bytes(0x40)) # original code writes presentation byte
            for a,k in ((0x431678,'frame'),(0xcae6c0,'anim'),(0x972180,'presentation'),(0x583ea0,'coroutine')):
                self.mock[a]=k;self.put(a+bias,r.word(0xe12fff1e))
            self.choose_actor(0)
        def choose_actor(self,k):
            self.current=k
            for name,value in self.actors[k].items():setattr(self,name,value)
        def hook(self,u,pc,n,data):
            kind=self.mock.get(pc-self.b)
            if kind=='frame':self.wr(0,self.frame)
            elif kind in ('anim','presentation','coroutine'):
                expected={'anim':self.anim,'presentation':self.effect,'coroutine':self.hp}[kind]
                assert self.r(0)==expected,(kind,self.r(0),expected)
                self.log.append((self.current,kind,self.r(1) if kind=='presentation' else 0))
            else:
                before=len(self.events)
                super().hook(u,pc,n,data)
                if len(self.events)>before:
                    self.log.extend((self.current,*e) for e in self.events[before:])
        def check_untouched(self,k,fn):
            self.choose_actor(k)
            actor=self.actors[1-k]
            pages=[actor[n] for n in ('hp','box','iterator','controller','show')]
            snap=[bytes(self.mu.mem_read(p,0x100)) for p in pages]
            v=fn()
            assert snap==[bytes(self.mu.mem_read(p,0x100)) for p in pages]
            return v
        def hit(self,k,amount,head,did):
            def invoke():
                self.put(self.box+16,bytes([head]))
                _,pc=self.call(g.RECEIVER,{0:self.box,1:amount,2:1,3:did})
                assert pc==self.stop
                return (self.get(self.hp+12),self.get(self.hp+0x38))
            return self.check_untouched(k,invoke)
        def death(self,k,frame):
            def invoke():
                self.frame=frame
                _,pc=self.call(h.UPDATE[0],{0:self.hp})
                assert pc==self.stop
                return self.get(self.hp+16)&255
            return self.check_untouched(k,invoke)
        def iterator_step(self,k):
            return self.check_untouched(k,self.step)
        def summary(self):
            return dict(score=[self.get(self.td+off) for off in (0x4c,0x50,0x58)],
                credit=[self.get(self.credit+16+4*j) for j in range(8)],
                deaths=[self.get(self.deaths+16+4*j) for j in range(8)],
                result=self.get(self.td+0x9c)&255,
                states=[self.get(a['iterator']+8) for a in self.actors],
                trace=self.log)
    counts=Counter();detail={}
    for bias,side,schedule in itertools.product((0,0x40000000),(0,1),('split_resume','second_repeat_after_latch','second_death_after_latch')):
        results={}
        for cp,sp in itertools.product((False,True),repeat=2):
            w=World(bias,cp,sp,side)
            def first(k):
                assert w.hit(k,3,0,1+2*k)==(0,1+2*k)
                assert w.death(k,21)==0
            def repeat(k,post):
                v=w.hit(k,1,1,2+2*k)
                assert v==((0,1+2*k) if cp and not post else (0xfffffffa,2+2*k))
            def publish(k):
                assert w.death(k,22)==1
                assert w.iterator_step(k)==1
                assert w.death(k,24)==1
            first(0);repeat(0,False);publish(0)
            first(1)
            if schedule=='split_resume':
                repeat(1,False);publish(1);assert w.iterator_step(0)==0;w.latch()
            elif schedule=='second_repeat_after_latch':
                w.latch();repeat(1,True);publish(1);assert w.iterator_step(0)==0
            else:
                repeat(1,False);assert w.iterator_step(0)==0;w.latch()
                score_at_result=[w.get(w.td+x) for x in (0x4c,0x50)]
                assert sum(score_at_result)==1
                publish(1)
                assert sum(w.get(w.td+x) for x in (0x4c,0x50))==2
            assert w.iterator_step(1)==0
            completed=w.summary()
            # Terminal resume and a duplicate even callback on both actors must
            # not produce new ledger, damage-credit, destroy or spawn requests.
            for k in (0,1):assert w.iterator_step(k)==0 and w.death(k,26)==1
            assert w.summary()==completed
            assert completed['states']==[0xffffffff]*2 and completed['score'][:2]==[1,1]
            assert completed['deaths'][3:5]==[1,1] and sum(completed['deaths'])==2
            wanted_credit=[0]*8
            wanted_credit[1 if cp else 2]=1
            wanted_credit[3 if cp and schedule!='second_repeat_after_latch' else 4]=1
            assert completed['credit']==wanted_credit
            assert completed['score'][2]==(2 if cp and schedule!='second_repeat_after_latch' else 3 if cp else 4)
            destroy=[v[0] for v in w.log if v[1]=='destroy-request']
            replace=[v[0] for v in w.log if v[1].endswith('replacement')]
            assert destroy==[0,1]
            wanted_replacements=[] if sp and schedule=='second_repeat_after_latch' else [0] if sp else [0,1]
            assert replace==wanted_replacements
            results[(cp,sp)]=completed
            counts['histories']+=1
            if schedule!='split_resume':counts['second_death_awarded_after_result_latch']+=1
        def without_replacement(v):return {**v,'trace':[e for e in v['trace'] if not e[1].endswith('replacement')]}
        for cp in (False,True):
            assert without_replacement(results[(cp,False)])==without_replacement(results[(cp,True)])
            counts['spawn_only_comparisons']+=1
        counts['scenario_groups']+=1
        if bias==side==0:
            detail[schedule]={str(k):dict(score=v['score'],credit=v['credit'],deaths=v['deaths'],
                       replacement_owners=[e[0] for e in v['trace'] if e[1].endswith('replacement')]) for k,v in results.items()}
    return dict(counts=counts,scenarios=detail,evidence='original_ARM_with_mocked_engine_and_order',actual_android=False)
def main():
    p=argparse.ArgumentParser();p.add_argument('native',type=pathlib.Path);p.add_argument('spawn_manifest',type=pathlib.Path);p.add_argument('prior_credit_dir',type=pathlib.Path);p.add_argument('prior_retirement',type=pathlib.Path)
    a=p.parse_args();raw=a.native.read_bytes()
    if len(raw)!=16776768 or digest(raw)!='ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e':raise ValueError('wrong native')
    mods=loadmods(lambda n:(a.prior_retirement if n=='replay_full_retirement.py' else a.prior_credit_dir/n).read_bytes())
    print(json.dumps(run(raw,a.spawn_manifest.read_bytes(),mods),sort_keys=True))
if __name__=='__main__':main()
