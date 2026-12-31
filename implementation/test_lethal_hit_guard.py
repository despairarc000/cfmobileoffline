"""Replay original game code and the additive guard against fabricated component state.
Requires Unicorn + Keystone + Capstone and the owner-provided exact native file.
All engine calls are bounded stand-ins; never uses the game or a connected device.
"""
import argparse, collections, hashlib, itertools, json, pathlib, struct
from functools import lru_cache
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn import arm_const as A
from lethal_hit_guard import (branch,generate,recipe,RECEIVER,SITE,NEXT,RETURN,END,GUARD,
    TUS,STAT,SOURCE_NATIVE,SOURCE_METHOD,SOURCE_WORD,LITERAL_TARGETS,sha)
UPDATE=(0x77df24,0x77e004,"2d5ad229c53785d88c76656b01c918a6905286f5505ac2b716720a194f47896d")
ZES=(0x77e004,0x77e108,"7f6aa24d3e2bcda6e4d563971787960c4721aa24fcf9488c1cff97dd760090c5")
HIT=(RECEIVER,END,SOURCE_METHOD)
SPANS=(HIT,UPDATE,ZES,TUS,STAT)
def u32(n):return n&0xffffffff
def s32(n):return (n+2**31)%(2**32)-2**31
def word(n):return struct.pack("<I",u32(n))
GP=[getattr(A,"UC_ARM_REG_R"+str(i)) for i in range(13)]
SP,LR,PC,PS=A.UC_ARM_REG_SP,A.UC_ARM_REG_LR,A.UC_ARM_REG_PC,A.UC_ARM_REG_CPSR
D=[getattr(A,"UC_ARM_REG_D"+str(i)) for i in range(32)]
MMODE=0xf80f0000
@lru_cache
def assembled(bias):return generate(bias)[0]
def extract(data):
    if len(data)!=16776768 or sha(data)!=SOURCE_NATIVE:raise ValueError("Unsupported owner native")
    return {a:data[a:z] for a,z,h in SPANS}
def check(spans):
    for a,z,h in SPANS:
        if len(spans[a])!=z-a or sha(spans[a])!=h:raise ValueError("Source receipt mismatch")
    if sha(spans[RECEIVER][SITE-RECEIVER:SITE-RECEIVER+4])!=SOURCE_WORD:raise ValueError("Original site mismatch")
def packed_blobs(mem,addresses):return [bytes(mem.mem_read(a,n)) for a,n in addresses]
class F:
    def __init__(self,spans,bias,patch,side=0,mut=None):
        self.b=bias;self.u=u=Uc(UC_ARCH_ARM,UC_MODE_ARM);self.pages=set()
        self.H=h=0x30000000+0x10000*side; self.Z=z=0x51000000
        self.box,self.hp,self.td,self.stt,self.fdis,self.anim,self.show,self.effect,self.lists,self.stats,self.klass,self.statblk,self.klass2,self.statblk2,self.type1,self.type2=(h+v for v in (0x100,0x400,0x800,0xc00,0x1000,0x1200,0x1300,0x1400,0x1600,0x1800,0x2000,0x2100,0x2200,0x2300,0x2400,0x2500))
        self.end=0x50000000;self.sp=z+0x20f0;self.events=[];self.stage="";self.snaps={};self.writes=[]
        self.side=side;self.frame=0
        for base,buf in spans.items():self.put(base+bias,buf)
        g=assembled(bias)
        if mut:
            code=bytearray(g)
            # Tests must fail when HP class, selector, or exact-zero timed end check is ineffective.
            from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
            ins=list(Cs(CS_ARCH_ARM,CS_MODE_ARM).disasm(g[:len(g)-16],GUARD+bias))
            opts=[ix for ix,op in enumerate(ins) if (mut=="live" and op.mnemonic=="bgt") or
                       (mut=="mode" and ix and op.mnemonic=="bne" and ins[ix-1].mnemonic=="cmp" and ins[ix-1].op_str=="r2, #1") or
                       (mut=="end_latch" and ix>=2 and op.mnemonic=="bne" and ins[ix-2].mnemonic=="ldrb" and ins[ix-2].op_str.replace(" ","")=="r1,[r0,#0x9c]")]
            assert opts; offset=ins[opts[-1] if mut=="mode" else opts[0]].address-(GUARD+bias)
            code[offset:offset+4]=word(0xe320f000);g=bytes(code)
        self.put(GUARD+bias,g)
        if patch:self.put(SITE+bias,branch(SITE,GUARD))
        for p in range(h,h+0x4000,4096):self.pg(p)
        for p in range(z,z+0x3000,4096):self.pg(p)
        self.pg(self.end)
        self.put(self.sp-0x300,b"\x5c"*0x340)
        ti,tg,si,sg=(v+bias for v in LITERAL_TARGETS)
        self.ti,self.tg,self.si,self.sg=ti,tg,si,sg
        for a,v in ((ti,b"\1"),(si,b"\1"),(tg,word(self.type1)),(sg,word(self.type2))):self.put(a,v)
        for a,v in ((self.type1,self.klass),(self.klass+92,self.statblk),(self.statblk,self.td),(self.type2,self.klass2),(self.klass2+92,self.statblk2),(self.statblk2,self.stt),(self.stt+16,1),(self.box+8,7),(self.hp+8,9),(self.td+8,11),(self.box+12,self.hp),(self.hp+32,self.td),(self.hp+48,self.fdis),(self.hp+20,self.anim),(self.hp+40,self.show),(self.hp+44,self.effect),(self.td+92,self.lists),(self.lists+28,self.stats),(self.stats+12,5)):
            self.W(a,v)
        self.strings=[]
        for i,got in enumerate((0xff09f0,0xff2048,0xff0a58,0xff0a5c)):
            holder=h+0x2800+i*8;string=h+0x2900+16*i;self.put(got+bias,word(holder));self.W(holder,string);self.strings.append(string)
        self.W(self.fdis+24,self.strings[2+side]);self.put(0x1002816+bias,b"\1\1")
        self.mocks={a+bias:key for a,key in ((0x431678,"frame"),(0x9a87f8,"tag-equals"),(0xcae6c0,"death-animation"),(0x972180,"presentation"),(0x583ea0,"coroutine"),(0x25da5c,"null"),(0x25da80,"bounds"),(0x25da30,"throw"),(0x25d980,"unexpected-metadata"))}
        for address in self.mocks:self.put(address,word(0xe12fff1e))
        self.put(STAT[1]+bias,word(0xe320f000)) # separate original-slice stop, never executed
        u.hook_add(UC_HOOK_CODE,self.hook)
        u.hook_add(UC_HOOK_MEM_WRITE,lambda _,a,ad,n,v,user:self.writes.append((ad,n,v)))
        for j,x in enumerate(D):u.reg_write(x,0x7060504030201000+j)
    def pg(self,a):
        p=a&~4095
        if p not in self.pages:self.u.mem_map(p,4096);self.pages.add(p)
    def put(self,a,b):
        if b:
            for p in range(a&~4095,(a+len(b)-1&~4095)+4096,4096):self.pg(p)
            self.u.mem_write(a,b)
    def W(self,a,v):self.put(a,word(v))
    def B(self,a,v):self.put(a,bytes([v&255]))
    def rd(self,a):return struct.unpack("<I",self.u.mem_read(a,4))[0]
    def byte(self,a):return self.u.mem_read(a,1)[0]
    def reg(self,i):return self.u.reg_read(GP[i])
    def snap(self):
        return tuple(self.u.reg_read(r) for r in GP+[SP,LR,PS]+D+[A.UC_ARM_REG_FPSCR,A.UC_ARM_REG_FPEXC])
    def hook(self,u,ad,n,user):
        if ad==self.end or ad==STAT[1]+self.b and self.stage=="credit":u.emu_stop();return
        if self.stage=="hit" and ad in {SITE+self.b,NEXT+self.b,RETURN+self.b}:
            self.snaps.setdefault(ad-self.b,self.snap())
        if ad in self.mocks:
            what=self.mocks[ad]
            if what in ("null","bounds","throw","unexpected-metadata"):
                self.events.append(what);u.emu_stop();return
            if what=="frame":u.reg_write(GP[0],self.frame)
            elif what=="tag-equals":u.reg_write(GP[0],int(self.reg(0)==self.reg(1)))
            elif what=="presentation":self.events.append((what,self.reg(1)))
            else:self.events.append(what)
            # Dummy BX LR instruction supplies a normal return.
    def start(self,addr,regs=(),special=None,flags=0):
        u=self.u
        for j,r in enumerate(GP):u.reg_write(r,0xa0800000+0x10101*j)
        u.reg_write(SP,self.sp);u.reg_write(LR,self.end);u.reg_write(PS,(u.reg_read(PS)&~MMODE)|(flags&MMODE))
        for i,v in enumerate(regs):u.reg_write(GP[i],u32(v))
        for i,v in (special or {}).items():u.reg_write(GP[i],u32(v))
        self.before=self.snap()
        try:u.emu_start(addr+self.b,0,count=650)
        except Exception as ex:raise Exception((self.stage,hex(u.reg_read(PC)),[(hex(self.reg(j))) for j in range(13)],self.events)) from ex
        assert u.reg_read(PC) in {self.end,STAT[1]+self.b} or self.events and self.events[-1] in ("null","bounds","throw","unexpected-metadata"),"runaway"
    def state(self):
        return (s32(self.rd(self.hp+12)),self.byte(self.hp+16),self.byte(self.hp+17),self.byte(self.hp+18),s32(self.rd(self.hp+56)))
    def setstate(self,hp,over,head,byplayer,did):
        self.W(self.hp+12,hp);self.B(self.hp+16,over);self.B(self.hp+17,head);self.B(self.hp+18,byplayer);self.W(self.hp+56,did)
    def hit(self,amount,head,byplayer,did,flags=0):
        self.stage="hit";self.B(self.box+16,head);self.snaps={};self.writes=[]
        self.start(RECEIVER,[self.box,amount,byplayer,did],flags=flags)
        assert self.u.reg_read(SP)==self.sp and self.u.reg_read(LR)==self.end
        after=self.snap()
        assert after[4:12]==self.before[4:12] and after[16:]==self.before[16:]
        assert all((self.sp-56<=a and a+n<=self.sp) or (self.H<=a and a+n<=self.H+0x4000) for a,n,v in self.writes),"write out of allowed memory"
        return self.state()
    def death(self,frame):
        self.frame=frame;self.stage="update";self.start(UPDATE[0],[self.hp,0])
        return (self.byte(self.hp+16),self.rd(self.td+0x4c),self.rd(self.td+0x50),self.rd(self.td+0x58),tuple(self.events))
    def credit(self):
        self.stage="credit";self.start(STAT[0],special={5:self.hp})
        return tuple(self.rd(self.stats+16+4*i) for i in range(5))
def faults(f,name):
    zeros={"td_init":f.ti,"stt_init":f.si,"td_elim":f.td+164,"ending":f.td+185,"cleanup":f.td+187,"stt_elim":f.stt+12}
    if name in zeros:f.B(zeros[name],0 if name.endswith("init") else 1)
    single={"box_handle":f.box+8,"hp_handle":f.hp+8,"td_handle":f.td+8,"hp_td":f.hp+32,
        "td_slot":f.tg,"td_class":f.type1,"td_static":f.klass+92,"td_current":f.statblk,
        "stt_slot":f.sg,"stt_class":f.type2,"stt_static":f.klass2+92,"stt_current":f.statblk2,
        "lists":f.td+92,"indices":f.lists+28,"no_indices":f.stats+12,"mode_zero":f.stt+16}
    if name in single:f.W(single[name],0)
    if name in ("timed_end_1","timed_end_2","timed_end_255"):f.B(f.td+0x9c,int(name.rsplit("_",1)[1]))
    if name=="mode7":f.W(f.stt+16,7)
    if name=="mode8":f.W(f.stt+16,8)
    if name=="different_td":f.W(f.statblk,f.td+0x100)
    if name=="unaligned_td":f.W(f.hp+32,f.td+1)
    if name=="unaligned_lists":f.W(f.td+92,f.lists+1)
    if name=="unaligned_indices":f.W(f.lists+28,f.stats+2)
FAULTS=("td_init","stt_init","td_elim","ending","cleanup","stt_elim","box_handle","hp_handle","td_handle","hp_td",
    "td_slot","td_class","td_static","td_current","stt_slot","stt_class","stt_static","stt_current",
    "lists","indices","no_indices","mode_zero","mode7","mode8","different_td","unaligned_td","unaligned_lists","unaligned_indices")
def oracle(before,amount,head,byplayer,did,admit):
    if admit:return before
    hp,over,_,_,_=before
    return s32(hp-amount*(6 if head else 1)),over,int(bool(head)),byplayer&255,s32(did)
def pair(spans,bias,side,before,hit,fault="",mask=0,mut=None):
    fs=[F(spans,bias,p,side,mut if p else None) for p in (False,True)]
    amount,head,player,did=hit
    admission=((not fault or fault in ("lists","indices","no_indices","unaligned_lists","unaligned_indices") and before[4]==did==999) and before[0]<=0 and before[1] in (0,1) and before[2] in (0,1) and before[3] in (0,1)
               and head in (0,1) and player in (0,1) and amount>0 and before[4] in (0,1,2,3,4,999) and did in (0,1,2,3,4,999))
    states=[];heaps=[];gamewrites=[]
    for patched,f in enumerate(fs):
        f.setstate(*before);faults(f,fault)
        states.append(f.hit(*hit,flags=mask))
        heaps.append(bytes(f.u.mem_read(f.H,0x4000)))
        gamewrites.append([(a-f.H,n,v) for a,n,v in f.writes if f.H<=a<f.H+0x4000])
        assert states[-1]==oracle(before,*hit,admission and bool(patched)),(before,hit,fault,admission,states)
    if admission:
        assert not gamewrites[1] and len(gamewrites[0])==4
        assert fs[1].snaps[RETURN]==fs[1].snaps[SITE]
    else:
        assert heaps[0]==heaps[1] and gamewrites[0]==gamewrites[1]
        assert fs[0].snaps[NEXT]==fs[1].snaps[NEXT] and fs[0].snap()==fs[1].snap()
    return int(admission)
def run(spans):
    check(spans);result=collections.Counter()
    for bias,side in itertools.product((0,0x40000000),(0,1)):
        for hp,over,prev,hit in itertools.product((8,0,-7,-2147483648),(0,1),(3,999),((1,0,1,999),(3,1,1,2),(0,1,0,3),(-2,0,1,4))):
            a=pair(spans,bias,side,(hp,over,1,1,prev),hit,mask=(u32(hp*0x11111111+prev)<<4)&MMODE)
            result['receiver_pairs']+=1;result['admitted' if a else 'preserved']+=1
        for fault in FAULTS:
            assert not pair(spans,bias,side,(-1,0,1,1,3),(4,0,1,2),fault,MMODE)
            result['receiver_pairs']+=1;result['preserved']+=1
        # 3 exact nonzero/unknown timed-end encodings x 2 sides x 2 biases = 12 original-vs-revised receiver pairs.
        for fault in ("timed_end_1","timed_end_2","timed_end_255"):
            assert not pair(spans,bias,side,(-1,0,1,1,3),(4,0,1,2),fault,MMODE)
            result["receiver_pairs"]+=1;result["preserved"]+=1;result["timed_end_negatives"]+=1
        # Matched active timed scope, all other inputs equal.
        assert pair(spans,bias,side,(-1,0,1,1,3),(4,0,1,2),"",MMODE)
        result["receiver_pairs"]+=1;result["admitted"]+=1;result["timed_end_active_controls"]+=1
        for before,hit in [((-1,2,1,1,3),(4,0,1,2)),((-1,0,2,1,3),(4,0,1,2)),((-1,0,1,2,3),(4,0,1,2)),((-1,0,1,1,3),(4,2,1,2)),((-1,0,1,1,3),(4,0,2,2)),((-1,0,1,1,-1),(4,0,1,2)),((-1,0,1,1,5),(4,0,1,2)),((-1,0,1,1,3),(4,0,1,-1)),((-1,0,1,1,3),(4,0,1,5))]:
            assert not pair(spans,bias,side,before,hit)
            result['receiver_pairs']+=1;result['preserved']+=1
        for name,before,hit,fault in [('live',(8,0,0,0,3),(4,0,1,2),''),('mode',(-1,0,0,1,3),(4,1,1,2),'mode7'),('end_latch',(-1,0,1,1,3),(4,0,1,2),'timed_end_1')]:
            try:pair(spans,bias,side,before,hit,fault,mut=name)
            except AssertionError:result['mutant_rejections']+=1
            else:raise AssertionError('mutant escaped: '+name)
        # Sentinel is not an array index: both sentinel IDs may safely skip even with no roster.
        for case in ("lists","indices","no_indices","unaligned_lists","unaligned_indices"):
            assert pair(spans,bias,side,(-2,1,0,1,999),(10,1,1,999),case,MMODE)
            result["receiver_pairs"]+=1;result["admitted"]+=1;result["both_sentinel_no_array"]+=1
        # Vary carry/overflow/saturation and DSP flags; full register snapshots checked at boundaries.
        for bits in range(128):
            flags=(bits<<27)&0xf8000000 | (((bits>>3)+side*2+(bias!=0))&15)<<16
            hp=7 if bits&1 else -1
            a=pair(spans,bias,side,(hp,0,1,1,3),(1,0,1,2),mask=flags)
            result["receiver_pairs"]+=1;result["admitted" if a else "preserved"]+=1
        for firsthead,firstid,lateid in itertools.product((0,1),(1,999),(2,999)):
            result['ordered_pairs']+=1
            for patched in (False,True):
                f=F(spans,bias,patched,side);f.setstate(3,0,0,0,999)
                # Both callbacks delivered before actual even-frame death processing.
                a=f.hit(3,firsthead,1,firstid)
                assert a[0]<=0 and a[-1]==firstid and a[2]==firsthead
                assert f.death(21)==(0,0,0,0,())
                latehead=1-firsthead;b=f.hit(1,latehead,1,lateid)
                selected=firsthead if patched else latehead;who=firstid if patched else lateid
                assert b[2]==selected and b[-1]==who
                expected_events=("death-animation",("presentation",selected),"coroutine")
                expected_score=(1,0) if side==0 else (0,1)
                out=f.death(22)
                assert out==(1,*expected_score,1+selected,expected_events),out
                assert f.death(24)==out,"duplicate death or score"
                credits=f.credit();assert credits==tuple(int(i==who) for i in range(5))
                # A post-latch hit cannot undo output that has been emitted already.
                f.hit(4,latehead,1,lateid)
                assert f.death(26)==out and tuple(f.rd(f.stats+16+4*i) for i in range(5))==credits
                # A newly healthy distinct hitbox/owner may use the same manager.
                f.box+=0x40;f.hp+=0x40;f.W(f.box+8,1);f.W(f.hp+8,1);f.W(f.box+12,f.hp);f.W(f.hp+32,f.td)
                f.setstate(70,0,0,0,999);assert f.hit(7,0,1,999)==(63,0,0,1,999)
                result['controlled_trajectories']+=1
    return dict(result)
if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("native",type=pathlib.Path)
    ns=ap.parse_args();print(json.dumps(run(extract(ns.native.read_bytes())),indent=2,sort_keys=True))
