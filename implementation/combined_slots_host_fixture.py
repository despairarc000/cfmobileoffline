"""Original host-only A32 ABI fixture. No game files, APKs, vendor bytes or addresses."""
import itertools, struct, json, hashlib, functools
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_PROT_READ, UC_PROT_WRITE, UC_PROT_EXEC, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn import arm_const as A
from keystone import Ks, KS_ARCH_ARM, KS_MODE_ARM, KS_MODE_THUMB
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM
K=Ks(KS_ARCH_ARM,KS_MODE_ARM)
D=Cs(CS_ARCH_ARM,CS_MODE_ARM)
G=[getattr(A,'UC_ARM_REG_R'+str(i)) for i in range(13)]+[A.UC_ARM_REG_SP,A.UC_ARM_REG_LR]
FP=[getattr(A,'UC_ARM_REG_D'+str(i)) for i in range(32)]
STATUS_MASK=0xf80f0000
TAG='CFTeamNoMove'
MSG='entry-stationary-v1'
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
 bl {LOG_PLT_RVA+base-CODE_RVA:#x}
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
 b {ENTRY_RVA+base-CODE_RVA+4:#x}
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

CODE_RVA=17306112
ENTRY_RVA=13731760
LOG_PLT_RVA=1073304
LOG_GOT_RVA=16774940
PLT_IMMS=[14680064,1019904,1660]
RX_RVA=17305600
RW_RVA=17321984

# Candidate placement experiment only: no owner ELF, APK or patch output.
# The stock entry and PLT semantics are reconstructed in the emulator; the
# actual body and actual system logger are not executed.
from unicorn import UC_HOOK_MEM_READ, UC_MODE_THUMB, UcError
import transform_stationary_elf as combined
ALL_COMPONENTS = combined.authored_payloads(combined.manifest())
KT=Ks(KS_ARCH_ARM,KS_MODE_THUMB)
MARK='placement-host-only'
def page(a):return a&~4095
def install(uu,addr,blob,perm,maps):
 pg=page(addr)
 if pg not in maps:
  uu.mem_map(pg,4096,UC_PROT_READ|UC_PROT_WRITE);maps[pg]=perm
 assert maps[pg]==perm and addr+len(blob)<=pg+4096
 uu.mem_write(addr,blob)
def snapshot(uu,sp):
 o=view(uu,sp);o['cpsr_full']=uu.reg_read(A.UC_ARM_REG_CPSR);o['fpexc']=uu.reg_read(A.UC_ARM_REG_FPEXC);return o
def trial(bias, flags, fs, initial, thumb, case, observer):
 uu=Uc(UC_ARCH_ARM,UC_MODE_ARM);maps={}
 wr=bias+CODE_RVA;entry=bias+ENTRY_RVA;plt=bias+LOG_PLT_RVA;got=bias+LOG_GOT_RVA
 state=wr+0x4000;mock=0x60000000;stop=0x60001000;stack=0x51000000;sp=stack+0x2000
 payload,_=wrapper(wr,32,case=='reservation')
 assert wr+len(payload)<=bias+RX_RVA+4096 and page(state)==bias+RW_RVA
 install(uu,wr,payload,UC_PROT_READ|UC_PROT_EXEC,maps)
 for recipe,authored in ALL_COMPONENTS:
  if recipe["name"]=="observer":
   if case!="reservation":assert authored==payload
   continue
  install(uu,bias+recipe["slot_rva"],authored,UC_PROT_READ|UC_PROT_EXEC,maps)
 original=assemble(PROLOGUE+'\n'+EPILOGUE,entry)
 install(uu,entry,original,UC_PROT_READ|UC_PROT_EXEC,maps)
 if observer:install(uu,entry,assemble(f'b {wr:#x}',entry),UC_PROT_READ|UC_PROT_EXEC,maps)
 op='+' if PLT_IMMS[2]>=0 else '-';offset=abs(PLT_IMMS[2]);suffix='#'+('-' if op=='-' else '')+str(offset)
 plt_text=f'add ip,pc,#{PLT_IMMS[0]}\nadd ip,ip,#{PLT_IMMS[1]}\nldr pc,[ip,{suffix}]!'
 install(uu,plt,assemble(plt_text,plt),UC_PROT_READ|UC_PROT_EXEC,maps)
 dest=(mock|1) if thumb else mock
 if case=='unresolved':dest=0
 install(uu,got,word(dest),UC_PROT_READ|UC_PROT_WRITE,maps)
 install(uu,state,word(initial),UC_PROT_READ|UC_PROT_WRITE,maps)
 bx=bytes((KT if thumb else K).asm('bx lr',mock)[0])
 install(uu,mock,bx,UC_PROT_READ|UC_PROT_EXEC,maps);install(uu,mock+4,bx,UC_PROT_READ|UC_PROT_EXEC,maps)
 install(uu,stop,assemble('nop',stop),UC_PROT_READ|UC_PROT_EXEC,maps);install(uu,stop+4,assemble('nop',stop+4),UC_PROT_READ|UC_PROT_EXEC,maps)
 for pg,perm in maps.items():uu.mem_protect(pg,4096,perm)
 uu.mem_map(stack,0x3000,UC_PROT_READ|UC_PROT_WRITE);uu.mem_write(stack,b'\xa5'*0x3000)
 uu.reg_write(A.UC_ARM_REG_CPSR,0x10|flags);uu.reg_write(A.UC_ARM_REG_C1_C0_2,0xf<<20);uu.reg_write(A.UC_ARM_REG_FPEXC,1<<30);uu.reg_write(A.UC_ARM_REG_FPSCR,fs)
 for i,reg in enumerate(G[:-2]):uu.reg_write(reg,(0x13579bdf^(i*0x9e3779b9)^flags)&0xffffffff)
 for i,reg in enumerate(FP):uu.reg_write(reg,(0x123456789abcdef0^(i*0xabcdefff9)^fs)&0xffffffffffffffff)
 uu.reg_write(A.UC_ARM_REG_SP,sp);uu.reg_write(A.UC_ARM_REG_LR,stop)
 outer=[];nested=[];nest_expect=[];pending=[];hits=[];plts=[];gr=[];writes=[]
 def clobber(v):
  for j,reg in enumerate(G[:4]+G[12:13]):v.reg_write(reg,(0xfedcba98-j)&0xffffffff)
  for j in list(range(8))+list(range(16,32)):v.reg_write(FP[j],0x8888888899990000+j)
  v.reg_write(A.UC_ARM_REG_CPSR,(v.reg_read(A.UC_ARM_REG_CPSR)&~STATUS_MASK)|0x98050000)
  v.reg_write(A.UC_ARM_REG_FPSCR,0x01800000)
  v.reg_write(A.UC_ARM_REG_R0,0xffffffff if case=='error' else 1)
 def hook(v,at,size,_):
  t=bool(v.reg_read(A.UC_ARM_REG_CPSR)&32)
  if at==plt:
   assert not t
   plts.append(1)
  if at==entry+4:
   s=snapshot(v,v.reg_read(A.UC_ARM_REG_SP)+24)
   if pending:
    nested.append(s);assert s==nest_expect[-1],'nested resume'
   else:outer.append(s)
  elif at==mock:
   assert t==thumb and v.reg_read(A.UC_ARM_REG_SP)%8==0 and not pending
   assert v.reg_read(A.UC_ARM_REG_R0)==4
   assert bytes(v.mem_read(v.reg_read(A.UC_ARM_REG_R1),32)).split(b'\0',1)[0]==TAG.encode()
   assert bytes(v.mem_read(v.reg_read(A.UC_ARM_REG_R2),32)).split(b'\0',1)[0]==MSG.encode()
   hits.append(1)
   if case=='reentry':
    ret=v.reg_read(A.UC_ARM_REG_LR);pending.append(ret)
    v.reg_write(A.UC_ARM_REG_CPSR,v.reg_read(A.UC_ARM_REG_CPSR)&~32)
    v.reg_write(A.UC_ARM_REG_LR,stop+4)
    exp=snapshot(v,v.reg_read(A.UC_ARM_REG_SP));exp['frame']=b''.join(word(exp['gpr'][i]) for i in (4,5,6,10,11,14));exp['gpr'][13]-=24;nest_expect.append(exp)
    v.reg_write(A.UC_ARM_REG_PC,entry)
   else:clobber(v)  # let actual bx lr complete interworking
  elif at==stop+4:
   assert len(pending)==1 and len(nested)==1
   ret=pending.pop();clobber(v);v.reg_write(A.UC_ARM_REG_LR,ret)
   v.reg_write(A.UC_ARM_REG_PC,(mock+4)|int(thumb)) # executes actual ARM/Thumb bx lr
  elif at==stop:v.emu_stop()
 def read(v,a,at,s,val,_):
  if at==got:gr.append(1)
 def write(v,a,at,s,val,_):writes.append((at,s,val))
 uu.hook_add(UC_HOOK_CODE,hook);uu.hook_add(UC_HOOK_MEM_READ,read);uu.hook_add(UC_HOOK_MEM_WRITE,write)
 try:uu.emu_start(entry,stop+8,count=5000)
 except UcError:
  if observer and initial==0 and case=='unresolved':return {'unresolved_refused':True}
  raise
 assert case!='unresolved' or not observer or initial!=0
 assert uu.reg_read(A.UC_ARM_REG_PC)==stop and len(outer)==1 and not pending
 depth=(56+8+8*32)*(2 if nested else 1) if observer else 24
 assert all((at==state and s==4 and val==1) or (sp-depth<=at and at+s<=sp) for at,s,val in writes)
 assert bytes(uu.mem_read(stack,sp-depth-stack))==b'\xa5'*(sp-depth-stack)
 assert bytes(uu.mem_read(sp,stack+0x3000-sp))==b'\xa5'*(stack+0x3000-sp)
 assert readword(uu,got)==dest
 for recipe,authored in ALL_COMPONENTS:
  if recipe["name"]!="observer":assert bytes(uu.mem_read(bias+recipe["slot_rva"],len(authored)))==authored
 assert sum(at==state for at,_,_ in writes)==len(hits)
 assert len(hits)==len(plts)==len(gr)
 return {'outer':outer[0],'final':snapshot(uu,sp),'marker':readword(uu,state),'calls':len(hits),'nested':len(nested)}
def main2():
 # Candidate code assembled at both biases must be byte-invariant (PC-relative).
 assert wrapper(CODE_RVA,32)[0]==wrapper(CODE_RVA+0x40000000,32)[0]
 assert wrapper(CODE_RVA,32,True)[0]==wrapper(CODE_RVA+0x40000000,32,True)[0]
 checks=0;cases={}
 for bias,nz,fs,initial,thumb,mode in itertools.product((0,0x40000000),range(16),(0,0x03c00000),(0,1),(False,True),('normal','error','reentry','reservation')):
  flags=(nz<<28)|0x08050000
  a=trial(bias,flags,fs,initial,thumb,mode,False);b=trial(bias,flags,fs,initial,thumb,mode,True)
  assert a['outer']==b['outer'] and a['final']==b['final'],(bias,nz,fs,initial,thumb,mode)
  logged=initial==0 and mode!='reservation'
  assert b['marker']==(1 if logged else initial) and b['calls']==int(logged) and b['nested']==int(logged and mode=='reentry')
  checks+=1;cases[mode]=cases.get(mode,0)+1
 for bias in (0,0x40000000):
  assert trial(bias,0x28050000,0,0,False,'unresolved',True).get('unresolved_refused')
 print(json.dumps({'paired':checks,'case_counts':cases,'resolved_ARM_and_Thumb_mock_targets':True,'unresolved_GOT_host_fault_controls':2,'entry_stub_and_PLT_and_resume_executed':True,'actual_wrapper_placement_bytes_invariant':True,'actual_game_body':False,'all_four_slots_mapped':True,'other_guard_bytes_unchanged':True,'actual_Android_loader':False,'actual_logger':False,'gameplay_or_APK_modified':False,'wrapper_bytes':len(wrapper(CODE_RVA,32)[0])},sort_keys=True))
if __name__=='__main__':main2()
