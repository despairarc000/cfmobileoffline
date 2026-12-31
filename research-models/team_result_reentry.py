"""Read-only original timed result re-entry and persistence replay."""
import argparse,hashlib,json,struct,sys,types,pathlib,itertools
from unicorn.arm_const import UC_ARM_REG_FPEXC
JO=(0x4fab14,0x4fae50,'f42a691037efbd99e7041615ef3a75effff012fd06f547d47aca0bf342367d29')
IT=(0xcff8c0,0xcffa8c,'39a1e18896c347a72a83b413c39c507da5b61048c9fb9506de4adf3dfcd73d49')
UP=(0x4fa21c,0x4fa7f4,'533ee014354739fd47c8d2d42ac353ff815a6c9ca920da39edc6d56565ec521a')
def sha(data):return hashlib.sha256(data).hexdigest()
def loadmods(directory):
    mods=[]
    for name,pin in (('lethal_hit_guard','a3b9ca2b971e9deb0149ffbaff559d04379d779bb4e4a752718bda00ff113537'),('test_lethal_hit_guard','748697ad7f8539e7ce046ff4e39dadd91f3d4e7f451053fb23576ef8ca84fa43')):
        data=(directory/(name+'.py')).read_bytes()
        if sha(data)!=pin:raise ValueError('wrong prior module')
        m=types.ModuleType(name);sys.modules[name]=m;exec(compile(data,name+'.py','exec'),m.__dict__);mods.append(m)
    return mods
def run(raw,g,h):
    for a,z,d in (JO,IT,UP,*h.SPANS):
        if sha(raw[a:z])!=d:raise ValueError('wrong source window')
    spans={a:raw[a:z] for a,z,d in h.SPANS}
    class Result(h.F):
        def __init__(self,bias,side,preference,score,fens):
            super().__init__(spans,bias,False,side)
            self.log=[];self.prefs=preference;self.iters=[];self.stage='result'
            self.sprites=(0x35010000,0x35011000);self.audio=[0x35020000+i*0x1000 for i in range(4)]
            self.sprite_obj=0x35030000;self.audio_arr=0x35031000
            self.wins=0x35032000;self.timer=0x35033000;self.wait=0x35034000
            self.result_meta=0x35040000;self.key=0x35041000;self.scene1=0x35042000;self.scene2=0x35043000
            self.iargs=(0x35044000,0x35045000)
            for a,z,d in (JO,IT,UP):self.put(a+bias,raw[a:z])
            def literal(ins):
                w=struct.unpack_from('<I',raw,ins)[0]
                assert w&0xff7f0000==0xe51f0000
                return struct.unpack_from('<I',raw,ins+8+(w&4095)*(1 if w&(1<<23) else -1))[0]
            def init(ins,add):self.B((literal(ins)+add+bias)&0xffffffff,1)
            init(0x4fab1c,0x4fab2c);init(0xcff8c8,0xcff8d8);init(0x4fa224,0x4fa234)
            # PC-relative GOT slots point to holders; mock literals occupy distinct data.
            mappings=[(0x4fab74,0x4fab80,self.result_meta),(0x4fab9c,0x4fabac,0x35046000),
                      (0x4fabbc,0x4fabc8,0x35047000),(0x4fad5c,0x4fad6c,0x35048000),
                      (0xcff978,0xcff984,0x35049000),(0xcff9bc,0xcff9cc,self.key),
                      (0xcff9e0,0xcff9f0,self.result_meta),(0xcffa1c,0xcffa28,self.scene1),
                      (0xcffa40,0xcffa4c,self.scene2)]
            # Compute PC of LDR [pc, offset-register] rather than of nearby load.
            from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
            md=Cs(CS_ARCH_ARM,CS_MODE_ARM)
            for i,(ins,_,obj) in enumerate(mappings):
                # first PC-indexed load follows the immediate literal load, possibly after one MOV
                ops=list(md.disasm(raw[ins:ins+16],ins))
                indirect=[o.address for o in ops[1:] if '[pc, r' in o.op_str]
                assert indirect
                slot=(literal(ins)+indirect[0]+8+bias)&0xffffffff
                holder=0x35050000+4*i
                # Reused slot must retain previous holder/object (metadata same).
                if slot in getattr(self,'mapped_slots',{}):
                    assert self.mapped_slots[slot]==obj;continue
                if not hasattr(self,'mapped_slots'):self.mapped_slots={}
                self.mapped_slots[slot]=obj;self.W(slot,holder);self.W(holder,obj)
                self.W(obj,0)
            self.put(self.result_meta,bytes(0xc0))
            for a,v in ((self.td+0x4c,score[0]),(self.td+0x50,score[1]),(self.td+0x58,fens),
                        (self.td+0x84,self.timer),(self.timer+0x20,0),(self.td+0x88,self.wins),
                        (self.td+0x8c,self.sprite_obj),(self.td+0x90,self.sprites[0]),(self.td+0x94,self.sprites[1]),
                        (self.td+0x98,self.audio_arr),(self.audio_arr+0xc,4)):
                self.W(a,v)
            for i,a in enumerate(self.audio):self.W(self.audio_arr+0x10+i*4,a)
            for a,label in ((0x5720ac,'reset'),(0x41de98,'pref'),(0xb42e20,'sprite'),(0xcc0ec0,'audio'),
                            (0x574a08,'activate'),(0x25da54,'alloc'),(0x439994,'wait'),(0x41dd10,'persist'),(0x42910c,'scene')):
                self.mocks[a+bias]=label;self.put(a+bias,h.word(0xe12fff1e))
            self.u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
            self.setstate(3,0,0,0,999)
        def hook(self,u,ad,n,data):
            kind=self.mocks.get(ad)
            if kind=='coroutine' and self.stage=='result':
                assert self.reg(0)==self.td
                ptr=self.iargs[len(self.iters)];self.iters.append(ptr)
                self.W(ptr+8,0);self.W(ptr+0x10,self.td);self.log.append(('result-request',len(self.iters)))
                return
            if kind=='pref':u.reg_write(h.GP[0],self.prefs);return
            if kind=='sprite':assert self.reg(0)==self.sprite_obj;self.log.append(('sprite',self.sprites.index(self.reg(1))));return
            if kind=='audio':self.log.append(('audio',self.audio.index(self.reg(0))));return
            if kind=='activate':assert self.reg(0)==self.wins and self.reg(1)==1;self.log.append(('activate',));return
            if kind=='alloc':u.reg_write(h.GP[0],self.wait);return
            if kind=='wait':assert self.reg(0)==self.wait and self.reg(1)==0x40a00000;self.log.append(('wait-five',));return
            if kind=='persist':assert self.reg(0)==self.key;self.log.append(('persist',self.reg(1)));return
            if kind=='scene':self.log.append(('scene',(self.scene1,self.scene2).index(self.reg(0))));return
            if kind=='reset':return
            super().hook(u,ad,n,data)
        def manager(self):
            self.stage='result';self.frame=21;self.start(UP[0],[self.td])
            assert self.u.reg_read(h.PC)==self.end
        def coroutine(self,index,expected):
            self.stage='result';self.start(IT[0],[self.iters[index]])
            assert self.u.reg_read(h.PC)==self.end and self.reg(0)==expected
        def scoring(self):
            self.hit(3,0,1,999)
            d=self.death(22);assert d[0]==1
    results={};histories=0
    for bias,side,pref,scenario in itertools.product((0,0x40000000),(0,1),(0,1),('no_late','late_below_threshold','late_threshold')):
        score=(149,149) if scenario=='late_threshold' else (5,5)
        w=Result(bias,side,pref,score,9999)
        w.manager();assert w.byte(w.td+0x9c)==1 and len(w.iters)==1
        assert [e[1] for e in w.log if e[0]=='sprite']==[1 if pref else 0]
        w.coroutine(0,1)
        if scenario!='no_late':w.scoring()
        w.manager()
        again=scenario=='late_threshold' and side==0
        assert len(w.iters)==(2 if again else 1)
        sprites=[e[1] for e in w.log if e[0]=='sprite']
        assert sprites==([1 if pref else 0,0 if pref else 1] if again else [1 if pref else 0])
        # Emulate delivering both pending requests sequentially if duplicate occurred,
        # not evidence that Unity delivers both across scene replacement.
        if again:w.coroutine(1,1)
        for i in range(len(w.iters)):
            w.coroutine(i,0);before=tuple(w.log);w.coroutine(i,0);assert tuple(w.log)==before
        fens=9999+(scenario!='no_late')
        assert [e[1] for e in w.log if e[0]=='persist']==[fens]*len(w.iters)
        assert [e[1] for e in w.log if e[0]=='scene']==[int(fens>=10000)]*len(w.iters)
        histories+=1
        if bias==0:results[f'{scenario}:{side}:{pref}']={'trace':w.log,'final_fens':fens,'requests':len(w.iters)}
    return dict(histories=histories,results=results,actual_engine_or_android=False,score_receipt_is_mock=True)
def main():
    p=argparse.ArgumentParser();p.add_argument('native',type=pathlib.Path);p.add_argument('prior',type=pathlib.Path);a=p.parse_args()
    raw=a.native.read_bytes()
    if len(raw)!=16776768 or sha(raw)!='ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e':raise ValueError('wrong native')
    if not __debug__:raise ValueError('assertions disabled')
    print(json.dumps(run(raw,*loadmods(a.prior)),sort_keys=True))
if __name__=='__main__':main()
