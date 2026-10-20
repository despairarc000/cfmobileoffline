#!/usr/bin/env python3
"""Reproduce guarded E3 append-segment specification from original native + Zig 0.13.
Host research tool only. Original native input is never modified.
"""
import argparse,hashlib,json,struct,subprocess,tempfile
from pathlib import Path
from elftools.elf.elffile import ELFFile
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
ORIGINAL='ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e'
CODE_RVA=0x1090200
SEGMENT_RVA=0x1090000

def build(zig,native,output):
    here=Path(__file__).resolve().parent
    data=native.read_bytes()
    if hashlib.sha256(data).hexdigest()!=ORIGINAL:raise ValueError('Unsupported original native SHA-256')
    if output.exists():raise FileExistsError(output)
    if subprocess.check_output([str(zig),'version'],text=True).strip()!='0.13.0':raise ValueError('Use Zig 0.13.0')
    names=['team_melee_chase_e3.c','team_melee_chase_e3_stubs.s','team_melee_chase_e3.ld']
    with tempfile.TemporaryDirectory(prefix='team-e3-build-') as tmp:
        tmp=Path(tmp);obj=tmp/'policy.o';stub=tmp/'stubs.o';elf=tmp/'payload.elf'
        flags=['-target','arm-freestanding-eabi','-mcpu=cortex_a8','-marm']
        subprocess.run([str(zig),'cc',*flags,'-mfloat-abi=softfp','-mfpu=vfpv3','-Oz','-fPIC','-fno-builtin','-fno-stack-protector','-fno-unwind-tables','-fno-asynchronous-unwind-tables','-ffreestanding','-c',str(here/names[0]),'-o',str(obj)],check=True)
        subprocess.run([str(zig),'cc',*flags,'-c',str(here/names[1]),'-o',str(stub)],check=True)
        subprocess.run([str(zig),'ld.lld','-T',str(here/names[2]),'--build-id=none','-o',str(elf),str(stub),str(obj)],check=True)
        with elf.open('rb') as f:
            e=ELFFile(f);s=e.get_section_by_name('.payload');payload=s.data()
            if s['sh_addr']!=CODE_RVA:raise ValueError('Unexpected payload RVA')
            symbols={x.name:x['st_value'] for x in e.get_section_by_name('.symtab').iter_symbols()}
            if any(x.name and x['st_shndx']=='SHN_UNDEF' for x in e.get_section_by_name('.symtab').iter_symbols()):raise ValueError('Unresolved symbol')
            if any(x['sh_type'] in ('SHT_REL','SHT_RELA') and x['sh_size'] for x in e.iter_sections()):raise ValueError('Unapplied relocation')
        if len(payload)>0x10000:raise ValueError('Unexpectedly large diagnostic payload')
        original_size=len(data);segment_offset=(original_size+0xfff)&~0xfff
        phoff=struct.unpack_from('<I',data,28)[0]
        phsize,phnum=struct.unpack_from('<HH',data,42)
        if (phoff,phsize,phnum)!=(52,32,8):raise ValueError('Unexpected original ELF program headers')
        headers=[list(struct.unpack_from('<8I',data,phoff+i*32)) for i in range(phnum)]
        if headers[0][0]!=6 or headers[2][0]!=1 or headers[2][4]!=649244 or headers[2][5]!=1169968:raise ValueError('Unexpected original ELF geometry')
        headers[0][1:6]=[segment_offset,SEGMENT_RVA,SEGMENT_RVA,9*32,9*32]
        headers[2][5]+=8192
        new_size=0x200+len(payload)
        if headers[2][2]+headers[2][5]>SEGMENT_RVA:raise ValueError('BSS overlaps new RX segment')
        headers.append([1,segment_offset,SEGMENT_RVA,SEGMENT_RVA,new_size,new_size,5,0x1000])
        table=b''.join(struct.pack('<8I',*h) for h in headers)
        added=b'\0'*(segment_offset-original_size)+table+b'\0'*(0x200-len(table))+payload
        k=Ks(KS_ARCH_ARM,KS_MODE_ARM)
        patches=[]
        def edit(offset,after,label):patches.append({'offset':offset,'expected':data[offset:offset+len(after)].hex(),'replacement':after.hex(),'label':label})
        def hook(site,label,link=False):edit(site,bytes(k.asm(('bl ' if link else 'b ')+hex(symbols[label]),addr=site)[0]),label)
        hook(0x95e318,'e3_mode_pre_entry');hook(0x96064c,'e3_mode_post_entry')
        hook(0xd1858c,'e3_start_entry');hook(0xd187b0,'e3_intercept_entry')
        hook(0xa49354,'e3_frame_entry');hook(0x4fa21c,'e3_hud_entry')
        hook(0x4f9c84,'e3_pick_entry',True);hook(0x4fb5bc,'e3_pick_entry',True)
        edit(28,struct.pack('<I',segment_offset),'ELF e_phoff: mapped relocated table')
        edit(44,struct.pack('<H',9),'ELF e_phnum')
        patched=bytearray(data)
        for p in patches:
            at=p['offset'];after=bytes.fromhex(p['replacement']);patched[at:at+len(after)]=after
        patched.extend(added)
        spec={'format':'cf-team-e3-append-v1','name':'team_melee_chase_e3','status':'host laboratory candidate; Android untested; GR-only knife and height-offset hops; no melee damage',
              'original_native_sha256':ORIGINAL,'original_size':original_size,'patched_native_sha256':hashlib.sha256(patched).hexdigest(),'patched_size':len(patched),'patches':patches,
              'append':{'offset':original_size,'hex':added.hex(),'sha256':hashlib.sha256(added).hexdigest()},
              'elf':{'segment_offset':segment_offset,'segment_rva':SEGMENT_RVA,'code_rva':CODE_RVA,'code_size':len(payload),'program_headers':9,'owned_bss_rva':0x107f900,'owned_bss_bytes':8192,'new_load_flags':'RX','unwind_coverage':'not added'},
              'parameters':{'team':'GR','character_registry_index':4,'knife_group':'dz.knif2[0]','melee_character_registry':'dz.grs[7]','hop_height_metres':.8,'hop_duration_seconds':.65,'hop_interval_seconds':1.6,'chase_interval_seconds':.35,'capacity':64},
              'symbols':{n:v for n,v in symbols.items() if n.startswith('e3_')},'source_sha256':{n:hashlib.sha256((here/n).read_bytes()).hexdigest() for n in names},
              'compiler':'Zig 0.13.0; Cortex-A8 ARM softfp -Oz -fPIC; no libc; static relative calls'}
        with output.open('x') as f:json.dump(spec,f,indent=2);f.write('\n')
        return spec

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('zig',type=Path);p.add_argument('original',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    s=build(a.zig,a.original,a.output);print(json.dumps({'native_sha256':s['patched_native_sha256'],'elf':s['elf'],'symbols':s['symbols']},indent=2))
