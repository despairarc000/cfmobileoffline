"""Execute only the authored freestanding ARM32 synthetic harness under Unicorn."""
import json,struct,sys
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_MODE_LITTLE_ENDIAN,UC_PROT_ALL,UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_PC,UC_ARM_REG_CPSR
p=Path(__file__).resolve().parent
image=p/'arm_probe.elf'
with image.open('rb') as file:
    elf=ELFFile(file)
    assert elf.elfclass==32 and elf.little_endian and elf['e_machine']=='EM_ARM'
    symtab=elf.get_section_by_name('.symtab')
    monitored={int(symtab.get_symbol_by_name(name)[0]['st_value']):name for name in ['pco_step','pc_policy_tick','pc_policy_receipt','pc_port_receipt']}
    symbol=symtab.get_symbol_by_name('arm_probe')[0]
    entry=int(symbol['st_value'])
    assert entry and entry%4==0,hex(entry)
    segments=[(int(s['p_vaddr']),int(s['p_memsz']),s.data()) for s in elf.iter_segments() if s['p_type']=='PT_LOAD']
assert segments
page=4096; low=min(a//page*page for a,_,_ in segments)
high=max((a+n+page-1)//page*page for a,n,_ in segments)
assert 0<high-low<4*1024*1024
uc=Uc(UC_ARCH_ARM,UC_MODE_ARM|UC_MODE_LITTLE_ENDIAN)
uc.mem_map(low,high-low,UC_PROT_ALL)
for at,n,data in segments:
    assert len(data)<=n
    uc.mem_write(at,data)
# Independent fixture storage; not a real game mapping or device address.
buffer=0x200000;stack=0x300000;stop=0x500000
assert high<buffer
uc.mem_map(buffer,0x10000);uc.mem_map(stack,0x10000);uc.mem_map(stop,0x1000)
for offset,name,size in [(0,'shown.bin',60*112),(0x2000,'hidden.bin',60*112),(0x4000,'mixed.bin',8*112)]:
    data=(p/name).read_bytes();assert len(data)==size;uc.mem_write(buffer+offset,data)
out=buffer+0x5000
for reg,val in [(UC_ARM_REG_R0,buffer),(UC_ARM_REG_R1,buffer+0x2000),(UC_ARM_REG_R2,buffer+0x4000),(UC_ARM_REG_R3,out),
                (UC_ARM_REG_SP,stack+0x10000-16),(UC_ARM_REG_LR,stop)]:uc.reg_write(reg,val)
stack_top=stack+0x10000-16
active=[]
stack_peaks={}
stats={'instructions':0,'thumb_instructions':0,'minimum_sp':stack_top}
def track(machine,address,size,_):
    sp=machine.reg_read(UC_ARM_REG_SP)
    stats['instructions']+=1
    stats['minimum_sp']=min(stats['minimum_sp'],sp)
    if machine.reg_read(UC_ARM_REG_CPSR)&0x20:stats['thumb_instructions']+=1
    while active and address==active[-1][1]:
        name,ret,entered,minimum=active.pop()
        stack_peaks[name]=max(stack_peaks.get(name,0),entered-minimum)
    if address in monitored:
        active.append([monitored[address],machine.reg_read(UC_ARM_REG_LR)&~1,sp,sp])
    for frame in active:frame[3]=min(frame[3],sp)
uc.hook_add(UC_HOOK_CODE,track)
uc.emu_start(entry,stop,timeout=30000000,count=50000000)
assert not active,active
print('Observed synthetic instruction/stack counters:',stats['instructions'], 'thumb=',stats['thumb_instructions'],'fixtureStack=',stack_top-stats['minimum_sp'],'selectedNestedStack=',stack_peaks,file=sys.stderr)
assert uc.reg_read(UC_ARM_REG_PC)==stop,hex(uc.reg_read(UC_ARM_REG_PC))
v=struct.unpack('<128I',uc.mem_read(out,512))
assert v[0]==0x41524d31 and v[2]==0 and uc.reg_read(UC_ARM_REG_R0)==0,(v[:32],uc.reg_read(UC_ARM_REG_R0))
assert v[14]==1 and v[15]==1
names=['idle','notice','respond','watch','inspect','roam','recover','observe']
cues={0:None,1:'amber',2:'blue',3:'green'}
events=[[v[32+3*i],names[v[33+3*i]],cues[v[34+3*i]]] for i in range(v[4])]
base=json.loads((p/'python_reference_trace.json').read_text())
summary=list(v[5:12])
assert events==base['decisions'],(events,base['decisions'])
keys=['visible_episode_count','first_inspected_empty_ms','revealed_cue_ms','first_response_ms','completed_fixture_actions','same_observations_different_truth_samples','paired_decision_differences']
assert summary==[base[k] for k in keys],(summary,base)
layout={}
for i,name in enumerate(['policy','port','snapshot','receipt','bridge','offer','route_view','pointer']):
    layout[name]={'size':v[16+2*i],'align':v[17+2*i]}
assert layout['pointer']['size']==4
print(json.dumps({'evidence':'actual ARM32 instruction emulation of original synthetic host fixture, no game', 'entry':hex(entry),
    'checks':v[1],'failures':v[2],'offer_events':len(events),'summary':dict(zip(keys,summary)),
    'positive_negative':list(v[12:14]),'death_and_invalid':bool(v[14]),'mixed':bool(v[15]),
    'layout':layout,'events':events},indent=2))
