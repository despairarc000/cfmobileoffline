"""Source-only paired original ARM replay of the two candidate variants."""
import argparse,ast,hashlib,itertools,json,pathlib,sys,types
from collections import Counter
import result_guard as guard
def digest(x):return hashlib.sha256(x).hexdigest()
PRIOR='23fc9857c74023a6c060b5d4eda34bef6438918d929dd81d2ac806db16b718ae'
def fixture(raw,prior,g,h):
    if digest(prior)!=PRIOR:raise ValueError('wrong prior replay')
    ast0=ast.parse(prior)
    m=types.ModuleType('pinned_result_reentry')
    exec(compile(ast0,'team_result_reentry.py','exec'),m.__dict__)
    for a,z,d in (m.JO,m.IT,m.UP,*h.SPANS):
        assert digest(raw[a:z])==d
    for site,d in guard.SITES.values():assert digest(raw[site:site+4])==d
    run=next(i for i in ast0.body if isinstance(i,ast.FunctionDef) and i.name=='run')
    clazz=next(i for i in run.body if isinstance(i,ast.ClassDef) and i.name=='Result')
    # Reuse the exact authored class from the pinned parent rather than copy/fork
    # its engine stubs. Expose its closed-over original spans in this test only.
    env={**m.__dict__,'raw':raw,'g':g,'h':h,'spans':{a:raw[a:z] for a,z,d in h.SPANS}}
    exec(compile(ast.Module(body=[clazz],type_ignores=[]),'team_result_reentry.py','exec'),env)
    return env['Result']
def run(raw,prior,g,h):
    if not __debug__:raise ValueError('assertions disabled')
    Result=fixture(raw,prior,g,h);counts=Counter();outcomes={}
    def play(bias,side,pref,scenario,variant):
        score=(149,149) if scenario in ('late_threshold','late_flip') else (5,5)
        if scenario in ('same_update','first_score','partial_latch','unknown2','unknown255','mode7','mode8',
                        'owner_mismatch','metadata_missing','cleanup','round_end','dead_handle'):
            score=(150,149)
        w=Result(bias,side,pref,score,9999)
        w.iargs=tuple(0x35044000+0x1000*i for i in range(8))
        if variant!='stock':
            site=guard.SITES[variant][0]
            w.put(site+bias,guard.entry(variant))
            w.put(guard.SLOT+bias,guard.generate(variant,bias))
        if scenario=='first_score':w.W(w.timer+0x20,0x3f800000)
        if scenario in ('partial_latch','unknown2','unknown255','mode7','mode8','owner_mismatch','metadata_missing',
                        'cleanup','round_end','dead_handle'):
            w.B(w.td+0x9c,1)
            if scenario.startswith('unknown'):w.B(w.td+0x9c,int(scenario[7:]))
            if scenario.startswith('mode'):w.W(w.stt+16,int(scenario[4:]))
            if scenario=='owner_mismatch':w.W(w.statblk,w.td+0x400)
            if scenario=='metadata_missing':w.B(w.ti,0)
            if scenario=='cleanup':w.B(w.td+0xbb,1)
            if scenario=='round_end':w.B(w.td+0xb9,1)
            if scenario=='dead_handle':w.W(w.td+8,0)
        def manager():
            w.manager();after=w.snap()
            assert after[4:12]==w.before[4:12] and after[13]==w.before[13], 'callee-saved registers or stack changed'
        manager()
        if scenario.startswith('late_'):
            assert len(w.iters)==1
            w.coroutine(0,1);w.scoring();manager()
        # Deliver all newly requested original result iterators once in order;
        # some in engine may be canceled after first transition.
        if scenario.startswith('late_'):
            for i in range(1,len(w.iters)):w.coroutine(i,1)
        else:
            for i in range(len(w.iters)):w.coroutine(i,1)
        for i in range(len(w.iters)):
            w.coroutine(i,0);before=tuple(w.log);w.coroutine(i,0);assert tuple(w.log)==before
        return dict(trace=tuple(w.log), requests=len(w.iters),scores=tuple(w.rd(w.td+o) for o in (0x4c,0x50,0x58)),
                    result=w.byte(w.td+0x9c),actor=w.state())
    cases=('no_late','late_below','late_threshold','same_update','first_score','partial_latch','unknown2','unknown255',
           'mode7','mode8','owner_mismatch','metadata_missing','cleanup','round_end','dead_handle')
    for bias,side,pref,case in itertools.product((0,0x40000000),(0,1),(0,1),cases):
        rows={variant:play(bias,side,pref,case,variant) for variant in ('stock','tail','same_update')}
        a,b,c=rows['stock'],rows['tail'],rows['same_update']
        for got in (b,c):
            assert (got['scores'],got['result'],got['actor'])==(a['scores'],a['result'],a['actor'])
            counts['candidate_pairs']+=1
        expected_a=2 if case=='same_update' or case=='late_threshold' and side==0 else 1
        assert a['requests']==expected_a,(case,a)
        if case=='partial_latch':
            assert b['requests']==0 and c==a
            counts['tail_partial_admission_counterexamples']+=1
        elif case=='same_update':
            assert b['requests']==c['requests']==1
            assert b==c
            counts['same_update_omissions']+=1
        elif case=='late_threshold' and side==0:
            assert b['requests']==1 and c==a
            counts['tail_followup_omissions']+=1
        else:
            assert a==b==c,(case,rows)
            counts['unchanged_three_way_groups']+=1
        # Stock first legitimate request's sprite/audio and result fields preserved
        # wherever a qualified initial admission exists and the tail omits a duplicate.
        if case in ('same_update','late_threshold') and b['requests']<a['requests']:
            for k in ('sprite','audio','persist','scene'):
                old=[e for e in a['trace'] if e[0]==k]
                new=[e for e in b['trace'] if e[0]==k]
                assert len(old)==2 and len(new)==1 and new[0]==old[0],(case,k,rows)
        counts['histories']+=3
        if bias==0 and side==0 and pref==1:outcomes[case]={k:{'requests':v['requests'],'scores':v['scores'],'trace':v['trace']} for k,v in rows.items()}
    return dict(counts=counts,examples=outcomes,evidence='original_ARM_host_controlled_order',actual_android=False,
        deployment='HOLD: no authenticated result-request/round lifetime authority; same-update alternative does not suppress later updates')
def main():
    p=argparse.ArgumentParser();p.add_argument('native',type=pathlib.Path);p.add_argument('prior_credit_dir',type=pathlib.Path);p.add_argument('prior_result_replay',type=pathlib.Path);a=p.parse_args()
    raw=a.native.read_bytes()
    if len(raw)!=16776768 or digest(raw)!=guard.SOURCE_NATIVE:raise ValueError('wrong native')
    prior=a.prior_result_replay.read_bytes()
    if digest(prior)!=PRIOR:raise ValueError('wrong prior replay')
    m=types.ModuleType('prior_result');exec(compile(prior,'team_result_reentry.py','exec'),m.__dict__)
    print(json.dumps(run(raw,prior,*m.loadmods(a.prior_credit_dir)),sort_keys=True))
if __name__=='__main__':main()
