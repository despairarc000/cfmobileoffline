"""Actual authored A32 guard host test, entirely fabricated actor/manager memory.
Only the original stock setter-call semantics are reconstructed; no game file.
"""
import itertools,json,struct
from functools import lru_cache
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_PROT_READ,UC_PROT_WRITE,UC_PROT_EXEC,UC_HOOK_CODE,UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
from unicorn import arm_const as A
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from stationary_guard import generate,branch,BASE,SITE,STOCK_SETTER,RETURN
K=Ks(KS_ARCH_ARM,KS_MODE_ARM)
GP=[getattr(A,"UC_ARM_REG_R"+str(i)) for i in range(13)]+[A.UC_ARM_REG_SP,A.UC_ARM_REG_LR]
FP=[getattr(A,"UC_ARM_REG_D"+str(i)) for i in range(32)]
CONTROL=[A.UC_ARM_REG_CPSR,A.UC_ARM_REG_FPSCR,A.UC_ARM_REG_FPEXC]
MASK=0xf80f0000
SPEEDS=(0,0x40400000,0x40c00000,0x40800000,0x3f000000,0x3f800000,0x41200000,0xc0400000,0x80000000,0x7fc00000,0x7f800000,1)
AUTHORIZED={0x40400000,0x40c00000}
CASES=("valid","metadata_nonzero","r4_null","r4_unaligned","agent_null","agent_unaligned","agent_mismatch","r0_null",
       "fdis_null","fdis_unaligned","aihp_null","aihp_unaligned","hp_zero","hp_negative","over_true","owned_fdis_mismatch",
       "owned_td_null","owned_td_unaligned","owned_td_mismatch","td_init_off","td_got_null","td_got_unaligned","td_class_null","td_class_unaligned","td_static_null","td_static_unaligned","td_instance_null","td_instance_unaligned","td_jm","td_qings","td_jiess","stt_init_off","stt_got_null","stt_got_unaligned","stt_class_null","stt_class_unaligned","stt_static_null","stt_static_unaligned","stt_instance_null","stt_instance_unaligned","stt_jm","stt_elimination","stt_other","stt_invalid")
def wv(x):return struct.pack("<I",x&0xffffffff)
def snapshot(u):
    return ([u.reg_read(x) for x in GP],[u.reg_read(x) for x in FP],[u.reg_read(x) for x in CONTROL])
@lru_cache
def code(bias):return generate(bias=bias)[0]
def trial(bias,side,speed,flags,case,guard):
    u=Uc(UC_ARCH_ARM,UC_MODE_ARM);maps={}
    def pg(a):return a&~4095
    def map_page(a,perm):
        q=pg(a)
        if q not in maps:u.mem_map(q,4096,UC_PROT_READ|UC_PROT_WRITE);maps[q]=perm
        else:assert maps[q]==perm
    def load(a,b,perm):
        map_page(a,perm);assert pg(a)==pg(a+len(b)-1);u.mem_write(a,b)
    entry,wrapper,setter,ret=(SITE+bias,BASE+bias,STOCK_SETTER+bias,RETURN+bias)
    rx=UC_PROT_READ|UC_PROT_EXEC;rw=UC_PROT_READ|UC_PROT_WRITE
    load(entry,branch(entry,wrapper if guard else setter,True),rx)
    load(wrapper,code(bias),rx)
    load(setter,bytes(K.asm("bx lr",setter)[0]),rx)
    load(ret,bytes(K.asm("nop",ret)[0]),rx)
    heap=0x30000000+side*0x10000;stack=0x50000000;sp=stack+0x2000+(side*8)
    u.mem_map(heap,0x8000,rw);u.mem_map(stack,0x3000,rw);u.mem_write(stack,b"\xa5"*0x3000)
    bot,agent,fdis,aihp,td,stt,t0,tc,ts,s0,sc,ss=[heap+x for x in (0x100,0x300,0x500,0x700,0x1000,0x1200,0x1400,0x1500,0x1600,0x1700,0x1800,0x1900)]
    ti,tg,si,sg=[x+bias for x in (0x1001500,0xff09fc,0x1001e32,0xff2068)]
    for a in (ti,tg,si,sg):map_page(a,rw)
    def put(a,n):u.mem_write(a,wv(n))
    def byte(a,n):u.mem_write(a,bytes([n]))
    for a,n in ((bot+12,agent),(bot+76,fdis),(bot+80,aihp),(aihp+12,100),(aihp+48,fdis),(aihp+32,td),
                (tg,t0),(t0,tc),(tc+92,ts),(ts,td),(sg,s0),(s0,sc),(sc+92,ss),(ss,stt),(stt+16,1)):put(a,n)
    byte(ti,1);byte(si,1)
    r4=bot;r0=agent;r2=0
    if case=="metadata_nonzero":r2=1
    elif case=="r4_null":r4=0
    elif case=="r4_unaligned":r4=bot+1
    elif case=="agent_null":put(bot+12,0)
    elif case=="agent_unaligned":put(bot+12,agent+1)
    elif case=="agent_mismatch":r0=agent+8
    elif case=="r0_null":r0=0
    elif case=="fdis_null":put(bot+76,0)
    elif case=="fdis_unaligned":put(bot+76,fdis+1)
    elif case=="aihp_null":put(bot+80,0)
    elif case=="aihp_unaligned":put(bot+80,aihp+1)
    elif case=="hp_zero":put(aihp+12,0)
    elif case=="hp_negative":put(aihp+12,-1)
    elif case=="over_true":byte(aihp+16,1)
    elif case=="owned_fdis_mismatch":put(aihp+48,fdis+8)
    elif case=="owned_td_null":put(aihp+32,0)
    elif case=="owned_td_unaligned":put(aihp+32,td+1)
    elif case=="owned_td_mismatch":put(aihp+32,td+8)
    elif case=="td_init_off":byte(ti,0)
    elif case=="stt_init_off":byte(si,0)
    elif case=="td_jm":byte(td+164,1)
    elif case=="td_qings":byte(td+187,1)
    elif case=="td_jiess":byte(td+185,1)
    elif case=="stt_jm":byte(stt+12,1)
    elif case=="stt_elimination":put(stt+16,7)
    elif case=="stt_other":put(stt+16,8)
    elif case=="stt_invalid":put(stt+16,-1)
    elif case!="valid":
        slots={"td_got":(tg,t0),"td_class":(t0,tc),"td_static":(tc+92,ts),"td_instance":(ts,td),
               "stt_got":(sg,s0),"stt_class":(s0,sc),"stt_static":(sc+92,ss),"stt_instance":(ss,stt)}
        if case.endswith("_null"):a,n=slots[case[:-5]];put(a,0)
        elif case.endswith("_unaligned"):a,n=slots[case[:-10]];put(a,n+1)
        else:raise ValueError(case)
    for p,perm in maps.items():u.mem_protect(p,4096,perm)
    u.reg_write(A.UC_ARM_REG_CPSR,0x10|flags);u.reg_write(A.UC_ARM_REG_C1_C0_2,0xf<<20);u.reg_write(A.UC_ARM_REG_FPEXC,1<<30);u.reg_write(A.UC_ARM_REG_FPSCR,0x03c00000)
    for j,r in enumerate(GP[:-2]):u.reg_write(r,(0x11123456^(j*0x9e3779b9)^side^speed)&0xffffffff)
    for j,r in enumerate(FP):u.reg_write(r,(0x1122334455667788^(j*0x12345678)^speed)&0xffffffffffffffff)
    u.reg_write(A.UC_ARM_REG_R0,r0);u.reg_write(A.UC_ARM_REG_R1,speed);u.reg_write(A.UC_ARM_REG_R2,r2);u.reg_write(A.UC_ARM_REG_R4,r4)
    u.reg_write(A.UC_ARM_REG_SP,sp);u.reg_write(A.UC_ARM_REG_LR,0x60000000)
    at_setter=[];writes=[];reads=[]
    def hook(v,a,size,_):
        if a==setter:
            at_setter.append(snapshot(v))
            assert v.reg_read(A.UC_ARM_REG_SP)==sp and v.reg_read(A.UC_ARM_REG_LR)==ret
            # Actual BX LR returns after a modeled ordinary caller-scratch clobber.
            for j,r in enumerate(GP[:4]+[GP[12]]):v.reg_write(r,0xdead0000+j)
            for j in list(range(8))+list(range(16,32)):v.reg_write(FP[j],0xfedcba9876540000+j)
            v.reg_write(A.UC_ARM_REG_CPSR,(v.reg_read(A.UC_ARM_REG_CPSR)&~MASK)|0x98050000)
            v.reg_write(A.UC_ARM_REG_FPSCR,0x01800000)
    def read_hook(v,a,at,size,val,_):reads.append((at,size))
    def write_hook(v,a,at,size,val,_):writes.append((at,size,val))
    u.hook_add(UC_HOOK_CODE,hook);u.hook_add(UC_HOOK_MEM_READ,read_hook);u.hook_add(UC_HOOK_MEM_WRITE,write_hook)
    u.emu_start(entry,ret,count=1500)
    assert u.reg_read(A.UC_ARM_REG_PC)==ret and len(at_setter)==1 and u.reg_read(A.UC_ARM_REG_SP)==sp
    assert all(sp-32<=at and at+size<=sp for at,size,val in writes)
    assert bytes(u.mem_read(stack,sp-32-stack))==b"\xa5"*(sp-32-stack)
    assert bytes(u.mem_read(sp,stack+0x3000-sp))==b"\xa5"*(stack+0x3000-sp)
    game_reads=sum(not sp-32<=at<sp for at,size in reads)
    return at_setter[0],snapshot(u),len(writes),game_reads
def paired(bias,side,speed,flags,case):
    a=trial(bias,side,speed,flags,case,False);b=trial(bias,side,speed,flags,case,True)
    expected=case=="valid" and speed in AUTHORIZED
    g,fp,f=a[0];g2=g.copy();g2[1]=0 if expected else g2[1]
    assert b[0]==(g2,fp,f),(bias,side,speed,flags,case)
    assert a[1]==b[1],(bias,side,speed,flags,case,"continuation")
    assert a[2]==0
    if speed not in AUTHORIZED:assert b[3]==0
    return expected
def main():
    n=changed=0;negative_no_reads=0
    for bias,side,speed,nz in itertools.product((0,0x40000000),(0,1),SPEEDS,range(16)):
        flags=(nz<<28)|(0x08050000 if nz&1 else 0)
        changed+=paired(bias,side,speed,flags,"valid");n+=1
        if speed not in AUTHORIZED:negative_no_reads+=1
    for bias,side,speed,flags,case in itertools.product((0,0x40000000),(0,1),(0x40400000,0x40c00000),(0,0x98050000,0x680a0000),CASES[1:]):
        assert not paired(bias,side,speed,flags,case);n+=1
    print(json.dumps({"pairs":n,"authorized_speed_stops":changed,"unchanged":n-changed,"invalid_scope_cases":len(CASES)-1,"unknown_speed_no_game_reads":negative_no_reads,"stock_setter_invoked_once":True,"original_call_return_abi_verified":True,"actual_game_body":False,"actual_Unity_setter":False,"actual_Android":False,"gameplay_or_APK_modified":False},sort_keys=True))
if __name__=="__main__":main()
