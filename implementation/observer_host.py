"""Original host-only A32 ABI fixture. No game files, APKs, vendor bytes or addresses."""
import itertools, struct, json, hashlib, functools
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_PROT_READ, UC_PROT_WRITE, UC_PROT_EXEC, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn import arm_const as A
from keystone import Ks, KS_ARCH_ARM, KS_MODE_ARM
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM
K=Ks(KS_ARCH_ARM,KS_MODE_ARM)
D=Cs(CS_ARCH_ARM,CS_MODE_ARM)
G=[getattr(A,'UC_ARM_REG_R'+str(i)) for i in range(13)]+[A.UC_ARM_REG_SP,A.UC_ARM_REG_LR]
FP=[getattr(A,'UC_ARM_REG_D'+str(i)) for i in range(32)]
STATUS_MASK=0xf80f0000
TAG='HostObserver'
MSG='entry-v1'
PROLOGUE='push {r4,r5,r6,r10,r11,lr}'  # reproduced decoded stack-save semantics, not vendor file
EPILOGUE='pop {r4,r5,r6,r10,r11,pc}'
@functools.lru_cache(maxsize=64)
def assemble(text,addr):
 return bytes(K.asm(text,addr)[0])
@functools.lru_cache(maxsize=32)
def wrapper(base,lanes,force_failure=False):
 extpush='vpush {d16-d31}' if lanes==32 else ''
 extpop='vpop {d16-d31}' if lanes==32 else ''
 text=f"""
 start:
 push {{r0-r12,lr}}
 mrs r0, apsr
 vmrs r1, fpscr
 push {{r0,r1}}
 vpush {{d0-d15}}
 {extpush}
 adr r4,start
 add r4,r4,#0x4000
 ldrex r5,[r4]
 cmp r5,#0
 bne occupied
 mov r5,#1
 {'clrex' if force_failure else ''}
 strex r6,r5,[r4]
 cmp r6,#0
 bne restore
 mov r0,#4
 adr r1,tag
 adr r2,msg
 bl {base+0x3000:#x}
 b restore
 occupied:
 clrex
 restore:
 {extpop}
 vpop {{d0-d15}}
 pop {{r0,r1}}
 vmsr fpscr,r1
 msr APSR_nzcvqg,r0
 pop {{r0-r12,lr}}
 {PROLOGUE}
 b {base+0x1004:#x}
 .align 2
 tag: .asciz "{TAG}"
 .align 2
 msg: .asciz "{MSG}"
 """
 return assemble(text,base),text
def word(n): return struct.pack('<I',n&0xffffffff)
def readword(u,at):return struct.unpack('<I',u.mem_read(at,4))[0]
def view(u,sp):
 return {'gpr':[u.reg_read(x) for x in G], 'fp':[u.reg_read(x) for x in FP],
         'status':u.reg_read(A.UC_ARM_REG_CPSR)&STATUS_MASK,'fpscr':u.reg_read(A.UC_ARM_REG_FPSCR),
         'frame':bytes(u.mem_read(sp-24,24))}
def run(base,lanes,seed,flags,fpscr,state,kind,observed):
 u=Uc(UC_ARCH_ARM,UC_MODE_ARM);state_at=base+0x4000
 u.mem_map(base,0x4000);u.mem_map(state_at,0x1000,UC_PROT_READ|UC_PROT_WRITE)
 stack=0x51000000;u.mem_map(stack,0x3000,UC_PROT_READ|UC_PROT_WRITE)
 sp=stack+0x2000+(8 if seed&1 else 0)
 u.mem_write(stack,b'\xa5'*0x3000);u.mem_write(state_at,b'\xca'*0x1000);u.mem_write(state_at,word(state))
 stock=assemble(PROLOGUE+'\n'+EPILOGUE,base+0x1000)
 payload,_=wrapper(base,lanes,kind=='strex_fail')
 u.mem_write(base,payload);u.mem_write(base+0x1000,stock)
 u.mem_write(base+0x3000,assemble('bx lr',base+0x3000))
 u.mem_protect(base,0x4000,UC_PROT_READ|UC_PROT_EXEC)
 u.reg_write(A.UC_ARM_REG_CPSR,0x10|flags)
 u.reg_write(A.UC_ARM_REG_C1_C0_2,0xf<<20);u.reg_write(A.UC_ARM_REG_FPEXC,1<<30)
 u.reg_write(A.UC_ARM_REG_FPSCR,fpscr)
 for i,r in enumerate(G[:-2]):u.reg_write(r,(0x12345678^((i+1)*0x9e3779b9)^seed)&0xffffffff)
 for i,r in enumerate(FP):u.reg_write(r,(0x1122334455667788^((i+1)*0x987654321)^seed)&0xffffffffffffffff)
 u.reg_write(A.UC_ARM_REG_SP,sp);u.reg_write(A.UC_ARM_REG_LR,base+0x2000)
 start_view=view(u,sp)
 hits=[];writes=[];outer=[];nested=[];pending=[]
 caller_scratch=G[:4]+G[12:13]
 def mock_return(uu,ret):
  for j,r in enumerate(caller_scratch):uu.reg_write(r,(0xdeadbeef-j)&0xffffffff)
  for j in list(range(8))+(list(range(16,32)) if lanes==32 else []):uu.reg_write(FP[j],0x87654321abcdef00+j)
  uu.reg_write(A.UC_ARM_REG_CPSR,(uu.reg_read(A.UC_ARM_REG_CPSR)&~STATUS_MASK)|0x98050000)
  uu.reg_write(A.UC_ARM_REG_FPSCR,0x01800000)
  uu.reg_write(A.UC_ARM_REG_R0,0xffffffff if kind=='log_error' else 1)
  uu.reg_write(A.UC_ARM_REG_PC,ret)
 def hook(uu,at,size,_):
  if at==base+0x1004:
   (nested if pending else outer).append(view(uu,uu.reg_read(A.UC_ARM_REG_SP)+24))
  elif at==base+0x3000:
   assert uu.reg_read(A.UC_ARM_REG_SP)%8==0
   assert uu.reg_read(A.UC_ARM_REG_R0)==4
   def cstr(r):
    return bytes(uu.mem_read(uu.reg_read(r),32)).split(b'\0',1)[0].decode()
   assert cstr(A.UC_ARM_REG_R1)==TAG and cstr(A.UC_ARM_REG_R2)==MSG
   hits.append(1);ret=uu.reg_read(A.UC_ARM_REG_LR)
   if kind=='reentrant':
    assert not pending,'reentrant logger was called recursively'
    pending.append(ret)
    uu.reg_write(A.UC_ARM_REG_LR,base+0x2100);uu.reg_write(A.UC_ARM_REG_PC,base)
   else:mock_return(uu,ret)
  elif at==base+0x2100:
   assert len(pending)==1 and len(nested)==1,'nested path failed'
   ret=pending.pop();mock_return(uu,ret)
  elif at==base+0x2000:uu.emu_stop()
 def write_hook(uu,access,at,size,value,_):writes.append((at,size,value))
 u.hook_add(UC_HOOK_CODE,hook);u.hook_add(UC_HOOK_MEM_WRITE,write_hook)
 u.emu_start(base if observed else base+0x1000,base+0x2004,count=10000)
 assert u.reg_read(A.UC_ARM_REG_PC)==base+0x2000
 assert not pending and len(outer)==1
 after=view(u,sp)
 assert u.reg_read(A.UC_ARM_REG_SP)==sp
 # All writes must be either private one-shot flag or bounded stack scratch.
 for at,size,val in writes:
  assert (at==state_at and size==4) or (sp-1024<=at and at+size<=sp),(hex(at),size)
 assert bytes(u.mem_read(stack,sp-1024-stack))==b'\xa5'*(sp-1024-stack)
 assert bytes(u.mem_read(sp,stack+0x3000-sp))==b'\xa5'*(stack+0x3000-sp)
 assert bytes(u.mem_read(state_at+4,4092))==b'\xca'*4092
 # Caller-stack snapshots: the original six saved words must match at actual resume.
 return outer[0],after,readword(u,state_at),len(hits),len(nested),start_view['status'],len(writes)
def main():
 report={'pairs':0,'actual_arm_wrapper':True,'stock_prologue_semantics_only':True,'mock_logger':True,
         'gameplay_tested':False,'actual_Android_linked_logger':False,'native_original_body_executed':False,
         'case_counts':{},'distinct_status':set(),'write_counts':set(),'original_prologue_comparison':'exact decoded semantics'}
 for base,lanes,seed,nz,qge,fpscr,state,kind in itertools.product(
  (0x100000,0x40000000),(16,32),(0,1),range(16),(0,0x08050000),(0,0x03c00000),(0,1,0xffffffff),('normal','log_error','reentrant','strex_fail')):
  flags=(nz<<28)|qge
  baseline=run(base,lanes,seed,flags,fpscr,state,kind,False)
  cand=run(base,lanes,seed,flags,fpscr,state,kind,True)
  assert baseline[:2]==cand[:2],(hex(base),lanes,seed,hex(flags),hex(fpscr),state,kind)
  logged=state==0 and kind!='strex_fail'
  assert cand[2]==(1 if logged else state)
  assert cand[3]==int(logged)
  assert cand[4]==int(logged and kind=='reentrant')
  assert baseline[5]==cand[5]
  report['pairs']+=1
  report['distinct_status'].add(cand[5])
  report['write_counts'].add(cand[6])
  report['case_counts'][kind]=report['case_counts'].get(kind,0)+1
 report['distinct_status']=len(report['distinct_status']);report['write_counts']=sorted(report['write_counts'])
 print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
