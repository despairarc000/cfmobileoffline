#!/usr/bin/env python3
"""Read-only, bounded original ARM replay. Requires Python and unicorn 2.x.
The owner file stays local. No transformation or original instruction bytes in source.
"""
import argparse,base64,hashlib,json,struct,sys
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_R8,UC_ARM_REG_R9,UC_ARM_REG_R11,UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_PC
A,E=0xd15bc0,0xd15fb0
WINDOW='a39c204a8375222efe3e2496d9da7ee312a8cc7a2ab31fcca06a548e53f80d19'
NATIVE='ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e'
REG=(UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3)
def digest(b):return hashlib.sha256(b).hexdigest()
def mock_pos(m):return (float(100+m),2.,3.)
def mock_rot(m):return ((0.,0.,0.,1.),(1.,0.,0.,0.),(0.,1.,0.,0.),(0.,0.,1.,0.),
                  (.5,.5,.5,.5),(.5,-.5,.5,.5),(.5,.5,-.5,.5),(-.5,.5,.5,.5))[m]
def run(data,bias,case):
    assert len(data)==E-A and digest(data)==WINDOW
    u=Uc(UC_ARCH_ARM,UC_MODE_ARM); mapped=set()
    def page(x):
        p=x&~4095
        if p not in mapped:u.mem_map(p,4096);mapped.add(p)
    def wr(x,v):page(x);u.mem_write(x,struct.pack('<I',v & 0xffffffff))
    def rd(x):return struct.unpack('<I',bytes(u.mem_read(x,4)))[0]
    def r(i):return u.reg_read(REG[i])
    def ret(v):u.reg_write(REG[0],v);u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
    def ptr(off):return 0x10000000+off
    man,L0,L1,B0,B1,pref,cl,mi,stack,fp=[ptr(x) for x in (0,0x1000,0x2000,0x3000,0x4000,0x5000,0x6000,0x7000,0xa100,0xa300)]
    markers=[ptr(0x10000+i*0x1000) for i in range(8)]
    for p in range((A+bias)&~4095,E+bias+4096,4096):page(p)
    u.mem_write(A+bias,data)
    api=(0x41f964,0x5748c0,0x432328,0x4326f0,0x769c94,0x25da5c)
    for a in api:page(a+bias)
    n=3;idx=1;prefab_index=3
    wr(man+0x14,L0);wr(man+0x0c,pref);wr(pref+0xc,4)
    for i in range(4):wr(pref+0x10+i*4,ptr(0xbe00+i*4))
    for l,back,off in ((L0,B0,0),(L1,B1,3)):
        wr(l+8,back);wr(l+0xc,n)
        for i in range(n):wr(back+0x10+i*4,markers[off+i])
    # Two original generic-metadata slots reached on valid route. Keep class init
    # unnecessary in the mock; no runtime initialization or Instantiate performed.
    for ins,lit,target in ((0xd15dc4,0xd15f98,cl),(0xd15df4,0xd15f9c,mi)):
        disp=struct.unpack_from('<I',data,lit-A)[0]
        wr((bias+ins+8+disp)&0xffffffff,target)
        wr(target,target+0x100);wr(target+0x100+0xb8,0)
    for a in (stack,fp):page(a)
    u.reg_write(UC_ARM_REG_SP,stack);u.reg_write(UC_ARM_REG_R11,fp);u.reg_write(UC_ARM_REG_R8,man);u.reg_write(UC_ARM_REG_R9,stack+0x20)
    log={'ranges':[],'positions':[],'rotations':[]}
    def move():
        if case=='root-rebound-equal':wr(man+0x14,L1)
        elif case=='same-list-replaced-equal':wr(B0+0x10+idx*4,markers[6])
        elif case=='different-unused-element':wr(B0+0x10,markers[6])
        elif case=='lookup-shrunk':wr(L0+0xc,1)
        elif case=='selected-null':wr(B0+0x10+idx*4,0)
    getp,getq=mock_pos,mock_rot
    def cb(uc,address,size,userdata):
        pc=address-bias
        if pc==0x41f964:
            args=(r(0),r(1));log['ranges'].append(args)
            v=idx if len(log['ranges'])==1 else prefab_index
            assert args[0]<=v<args[1];ret(v)
        elif pc==0x5748c0:assert r(0) in markers;ret(r(0)+0x40)
        elif pc in (0x432328,0x4326f0):
            no=markers.index(r(1)-0x40);out=r(0)
            if pc==0x432328:
                log['positions'].append(no);uc.mem_write(out,struct.pack('<3f',*getp(no)));move()
            else:
                log['rotations'].append(no);uc.mem_write(out,struct.pack('<4f',*getq(no)))
            ret(out)
        elif pc in (0x769c94,0x25da5c):
            log['stop']='bounds-entry' if pc==0x769c94 else 'null-entry';uc.emu_stop()
        elif pc==0xd15e10:
            log['stop']='instantiate-boundary'
            pos=struct.unpack('<3f',struct.pack('<3I',r(1),r(2),r(3)))
            quat=struct.unpack('<4f',bytes(uc.mem_read(stack,16)))
            assert pos==getp(log['positions'][0]) and quat==getq(log['rotations'][0])
            assert r(0)==ptr(0xbe00+prefab_index*4)
            uc.emu_stop()
    u.hook_add(UC_HOOK_CODE,cb)
    # Independently exercise original zero/init and increment/test for the loop
    # ordinal. Stop before body; set two positive slots via the real counter path.
    wr(man+0x28,3);wr(fp-0x20,0xffffffff)
    u.emu_start(0xd15c34+bias,0xd15c50+bias,count=20);assert rd(fp-0x20)==0
    u.emu_start(0xd15f5c+bias,0xd15c50+bias,count=20);assert rd(fp-0x20)==1
    u.emu_start(0xd15c50+bias,0xd15f74+bias,count=250)
    assert rd(fp-0x20)==1 and log['ranges']==[(0,2),(0,4)] and log['positions']==[1]
    expected={'stable':('instantiate-boundary',[1]),'root-rebound-equal':('instantiate-boundary',[4]),
        'same-list-replaced-equal':('instantiate-boundary',[6]),'different-unused-element':('instantiate-boundary',[1]),
        'lookup-shrunk':('bounds-entry',[]),'selected-null':('null-entry',[])}
    assert (log['stop'],log['rotations'])==expected[case],(case,log)
    return log
def attach_policy(cases):
    from ffa_initial_marker_rotation import Scope,Capture,Pose,Stock,select
    base=Scope(1,2,3,4);changed=Scope(1,2,4,5)
    table=tuple(Pose('m'+str(i),mock_pos(i),mock_rot(i)) for i in range(3))
    out={}
    for name,row in cases.items():
        ok=row['stop']=='instantiate-boundary'
        i=row['positions'][0];j=row['rotations'][0] if ok else None
        p=Pose('m'+str(i),mock_pos(i),mock_rot(j)) if ok else None
        # These scope generations are synthetic fixture knowledge, not recovered telemetry.
        scopes=(base,)*4 if name=='stable' else (base,base,changed,changed)
        event=Stock('ffa.initial',ok,1,3,1,scopes,'m'+str(i),'m'+str(j),p)
        got,reason=select(event,Capture(base,table))
        if name=='stable':assert got is table[-1] and reason=='alternate-final'
        else:assert got is p and reason!='alternate-final'
        out[name]=reason
    return out
def test(raw,linked=False):
    cases=('stable','root-rebound-equal','same-list-replaced-equal','different-unused-element','lookup-shrunk','selected-null')
    results={c:run(raw,0,c) for c in cases}
    for c in cases: assert run(raw,0x2000000,c)==results[c]
    result=dict(evidence='original_ARM_instructions_with_stubbed_engine',paired_load_biases=[0,33554432],
                original_histories=12,source_window_sha256=WINDOW,cases=results,
                native_engine_or_android=False,stock_mutations_are_injected=True)
    if linked:result['authored_policy_link_given_fixture_scopes']=attach_policy(results)
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--native');g.add_argument('--window-stdin',action='store_true',
        help='read base64 of exact published bounded window, NOT a whole-file identity proof')
    p.add_argument('--linked-policy',action='store_true',help='feed actual bounded replay outcomes to authored policy with explicitly synthetic scopes')
    args=p.parse_args()
    if args.native:
        with open(args.native,'rb') as f:
            h=hashlib.sha256()
            for chunk in iter(lambda:f.read(1<<20),b''):h.update(chunk)
            if h.hexdigest()!=NATIVE:sys.exit('wrong native file')
            f.seek(A);raw=f.read(E-A)
    else:raw=base64.b64decode(sys.stdin.readline().strip(),validate=True)
    if len(raw)!=E-A or digest(raw)!=WINDOW:sys.exit('wrong source window')
    print(json.dumps(test(raw,args.linked_policy),sort_keys=True))
