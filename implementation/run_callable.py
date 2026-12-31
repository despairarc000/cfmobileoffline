"""Load an ordinary authored shared ELF at independent synthetic biases, no game."""
import json,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_MODE_LITTLE_ENDIAN,UC_PROT_READ,UC_PROT_EXEC,UC_PROT_ALL,UC_HOOK_CODE
from unicorn.arm_const import (UC_ARM_REG_R0,UC_ARM_REG_R4,UC_ARM_REG_R5,UC_ARM_REG_R6,UC_ARM_REG_R7,
    UC_ARM_REG_R8,UC_ARM_REG_R9,UC_ARM_REG_R10,UC_ARM_REG_R11,UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_PC,UC_ARM_REG_CPSR)
p=Path(__file__).resolve().parent
def image(path,symbol,shared):
    with path.open('rb') as f:
        elf=ELFFile(f)
        assert elf.elfclass==32 and elf.little_endian and elf['e_machine']=='EM_ARM'
        assert elf['e_type']==('ET_DYN' if shared else 'ET_EXEC')
        sym=elf.get_section_by_name('.symtab').get_symbol_by_name(symbol)[0]
        entry=int(sym['st_value']);assert entry and entry%4==0
        for sec in elf.iter_sections():
            if isinstance(sec,RelocationSection):assert sec.num_relocations()==0,(path.name,sec.name)
        if shared:
            for seg in elf.iter_segments():assert seg['p_type']!='PT_INTERP'
            tags={tag.entry.d_tag for tag in elf.get_section_by_name('.dynamic').iter_tags()}
            assert not tags.intersection({'DT_NEEDED','DT_REL','DT_RELA','DT_JMPREL','DT_TEXTREL'}),tags
            exports=[s.name for s in elf.get_section_by_name('.dynsym').iter_symbols() if s.name and s['st_shndx']!='SHN_UNDEF']
            assert exports==[symbol],exports
        segs=[(int(s['p_vaddr']),int(s['p_memsz']),s.data()) for s in elf.iter_segments() if s['p_type']=='PT_LOAD']
    return entry,segs
artifact_entry,artifact=image(p/'phase4_callable.so','p4_call_v1',True)
caller_entry,caller=image(p/'callable_caller.elf','arm_callable_probe',False)
def load_image(uc,segs,bias,immutable):
    page=4096;lo=min((bias+a)//page*page for a,_,_ in segs);hi=max((bias+a+n+page-1)//page*page for a,n,_ in segs)
    assert 0<hi-lo<0x400000
    uc.mem_map(lo,hi-lo,UC_PROT_ALL)
    for at,n,data in segs:
        assert len(data)<=n
        if data:uc.mem_write(bias+at,data)
    if immutable:uc.mem_protect(lo,hi-lo,UC_PROT_READ|UC_PROT_EXEC)
    return lo,hi
names=['idle','notice','respond','watch','inspect','roam','recover','observe'];cues={0:None,1:'amber',2:'blue',3:'green'}
reference=json.loads((p/'python_reference_trace.json').read_text())
keys=['visible_episode_count','first_inspected_empty_ms','revealed_cue_ms','first_response_ms','completed_fixture_actions','same_observations_different_truth_samples','paired_decision_differences']
preserved=[UC_ARM_REG_R4,UC_ARM_REG_R5,UC_ARM_REG_R6,UC_ARM_REG_R7,UC_ARM_REG_R8,UC_ARM_REG_R9,UC_ARM_REG_R10,UC_ARM_REG_R11]
def test(bias):
    uc=Uc(UC_ARCH_ARM,UC_MODE_ARM|UC_MODE_LITTLE_ENDIAN)
    load_image(uc,caller,0,False)
    lo,hi=load_image(uc,artifact,bias,True);entry=bias+artifact_entry
    artifact_bytes=[bytes(uc.mem_read(bias+at,n)) for at,n,_ in artifact]
    buf=0x200000;stack=0x300000;stop=0x500000
    uc.mem_map(buf,0x10000);uc.mem_map(stack,0x20000);uc.mem_map(stop,0x1000)
    streams=[]
    for offset,name,size in [(0,'shown.bin',60*112),(0x2000,'hidden.bin',60*112),(0x4000,'mixed.bin',8*112)]:
        b=(p/name).read_bytes();assert len(b)==size;uc.mem_write(buf+offset,b);streams.append((buf+offset,b))
    out=buf+0x5010;guard=b'\xA7'*16;uc.mem_write(out-16,guard);uc.mem_write(out+512,guard)
    args=buf+0x5400
    uc.mem_write(args,struct.pack('<5I',entry,buf,buf+0x2000,buf+0x4000,out))
    sp=stack+0x20000-16
    canary=[0x48110000+17*i for i in range(len(preserved))]
    for reg,val in zip(preserved,canary):uc.reg_write(reg,val)
    uc.reg_write(UC_ARM_REG_R0,args);uc.reg_write(UC_ARM_REG_SP,sp);uc.reg_write(UC_ARM_REG_LR,stop)
    calls=[];total=0;max_nested=0;inside_instructions=0
    def hook(machine,address,size,_):
        nonlocal total,max_nested,inside_instructions
        if calls and address==calls[-1][0]:
            ret,original_sp,regs,min_sp=calls.pop()
            assert machine.reg_read(UC_ARM_REG_SP)==original_sp
            assert [machine.reg_read(x) for x in preserved]==regs
            max_nested=max(max_nested,original_sp-min_sp)
            total+=1
        if address==entry:
            assert not calls,'unexpected nested external call'
            esp=machine.reg_read(UC_ARM_REG_SP)
            assert esp%8==0 and not machine.reg_read(UC_ARM_REG_CPSR)&0x20
            calls.append([machine.reg_read(UC_ARM_REG_LR)&~1,esp,[machine.reg_read(x) for x in preserved],esp])
        if calls:
            calls[-1][3]=min(calls[-1][3],machine.reg_read(UC_ARM_REG_SP))
            if lo<=address<hi:
                inside_instructions+=1
                assert not machine.reg_read(UC_ARM_REG_CPSR)&0x20
    uc.hook_add(UC_HOOK_CODE,hook)
    uc.emu_start(caller_entry,stop,timeout=45000000,count=50000000)
    assert uc.reg_read(UC_ARM_REG_PC)==stop and uc.reg_read(UC_ARM_REG_R0)==0 and not calls
    assert uc.reg_read(UC_ARM_REG_SP)==sp and [uc.reg_read(x) for x in preserved]==canary
    assert bytes(uc.mem_read(out-16,16))==guard==bytes(uc.mem_read(out+512,16))
    for addr,b in streams:assert bytes(uc.mem_read(addr,len(b)))==b
    for (at,n,_),expected in zip(artifact,artifact_bytes):assert bytes(uc.mem_read(bias+at,n))==expected
    v=struct.unpack('<128I',uc.mem_read(out,512))
    assert v[0]==0x41524d31 and v[2]==0 and v[14:16]==(1,1)
    assert v[120:123]==(1,0,0),v[120:125]
    events=[[v[32+3*i],names[v[33+3*i]],cues[v[34+3*i]]] for i in range(v[4])]
    summary=list(v[5:12]);assert events==reference['decisions'] and summary==[reference[k] for k in keys]
    info={'bias':hex(bias),'entry':hex(entry),'api_calls_preserved':total,'max_nested_api_stack_observed':max_nested,
        'artifact_a32_instructions':inside_instructions,'request_size':v[123],'response_size':v[124],'fixture_checks':v[1]}
    return v,info
a,ar=test(0x900000);b,br=test(0x1400000)
assert a==b and ar['api_calls_preserved']==br['api_calls_preserved'] and ar['artifact_a32_instructions']==br['artifact_a32_instructions']
print(json.dumps({'evidence':'actual A32 ordinary ELF CPU fixture; no relocated bytes, vendor or device',
   'runs':[ar,br],'all_fixture_words_identical':True,'offer_events':a[4],
   'summary':dict(zip(keys,a[5:12])),'death_and_mixed_passed':True,'guard_checks_passed':True},indent=2))
