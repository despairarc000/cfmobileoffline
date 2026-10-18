#!/usr/bin/env python3
"""Reproduce E2 source -> exact native spec with a supplied Zig 0.13.0 toolchain.
Requires pyelftools/keystone-engine on the research host, not on the phone.
An exact-hash local original native is required; it is never changed.
"""
import argparse,hashlib,json,struct,subprocess,tempfile
from pathlib import Path
from elftools.elf.elffile import ELFFile
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM

def build(zig,original,output):
    here=Path(__file__).resolve().parent
    original=original.read_bytes()
    expected='ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e'
    if hashlib.sha256(original).hexdigest()!=expected:raise ValueError('Unsupported original native')
    if subprocess.check_output([str(zig),'version'],text=True).strip()!='0.13.0':raise ValueError('Use recorded Zig 0.13.0')
    flags=['-target','arm-freestanding-eabi','-mcpu=cortex_a8']
    with tempfile.TemporaryDirectory(prefix='grai-e2-build-') as directory:
        directory=Path(directory);policy=directory/'policy.o';stubs=directory/'stubs.o';elf=directory/'payload.elf'
        subprocess.run([str(zig),'cc',*flags,'-mfloat-abi=softfp','-mfpu=vfpv3','-Oz','-fPIC','-fno-builtin','-fno-stack-protector','-fno-unwind-tables','-fno-asynchronous-unwind-tables','-ffreestanding','-c',str(here/'grai_shoot_reposition_e2.c'),'-o',str(policy)],check=True)
        subprocess.run([str(zig),'cc',*flags,'-c',str(here/'grai_shoot_reposition_e2_stubs.s'),'-o',str(stubs)],check=True)
        subprocess.run([str(zig),'ld.lld','-T',str(here/'grai_shoot_reposition_e2.ld'),'--build-id=none','-o',str(elf),str(stubs),str(policy)],check=True)
        with elf.open('rb') as f:
            e=ELFFile(f);section=e.get_section_by_name('.payload');payload=section.data()
            if section['sh_addr']!=0xf60040:raise ValueError('Unexpected payload address')
            symbols={s.name:s['st_value'] for s in e.get_section_by_name('.symtab').iter_symbols()}
            if any(s['st_shndx']=='SHN_UNDEF' and s.name for s in e.get_section_by_name('.symtab').iter_symbols()):raise ValueError('Unresolved native symbol')
            if any(s['sh_type'] in ('SHT_REL','SHT_RELA') and s['sh_size'] for s in e.iter_sections()):raise ValueError('Unapplied relocation')
        end=0xf60040+len(payload)
        if end>0xf60ed0:raise ValueError('Payload exceeds verified padding')
        k=Ks(KS_ARCH_ARM,KS_MODE_ARM)
        def edit(offset,after):return {'offset':offset,'expected':original[offset:offset+len(after)].hex(),'replacement':after.hex()}
        def branch(site,target):return bytes(k.asm('b '+hex(target),addr=site)[0])
        spec={'name':'grai_shoot_reposition_e2','status':'laboratory shoot/reposition; phone untested; no melee switch',
          'original_native_sha256':expected,
          'hook':edit(0xcc97d4,branch(0xcc97d4,symbols['e2_visible_entry'])),
          'payload':edit(0xf60040,payload),
          'rx_sizes':edit(0x64,struct.pack('<II',end,end)),
          'extra_patches':[edit(0xcc97f4,branch(0xcc97f4,symbols['e2_post_entry'])),edit(0xcc8b40,branch(0xcc8b40,symbols['e2_start_entry'])),edit(0x88,struct.pack('<I',1169968+4096))],
          'compiler':'Zig 0.13.0 / LLVM 18.1.6; ARM Cortex-A8 softfp; -Oz -fPIC; no libc',
          'state':{'rva':0x107f900,'entry_size':64,'capacity':64,'managed_references':False},
          'parameters':{'shots':2,'movement_seconds':2.5,'search_interval_seconds':4,'last_seen_seconds':3,'sample_radius':1.5,'area_mask':1,'max_candidates':4},
          'symbols':{name:addr for name,addr in symbols.items() if name.startswith('e2_')},
          'source_sha256':{name:hashlib.sha256((here/name).read_bytes()).hexdigest() for name in ('grai_shoot_reposition_e2.c','grai_shoot_reposition_e2_stubs.s','grai_shoot_reposition_e2.ld')}}
        spec['payload'].update(size=len(payload),sha256=hashlib.sha256(payload).hexdigest())
        if any(bytes.fromhex(spec['payload']['expected'])):raise ValueError('Padding is not zero')
        patched=bytearray(original)
        for p in [spec[key] for key in ('hook','payload','rx_sizes')]+spec['extra_patches']:
            start=p['offset'];after=bytes.fromhex(p['replacement']);patched[start:start+len(after)]=after
        spec['patched_native_sha256']=hashlib.sha256(patched).hexdigest()
        with output.open('x') as f:json.dump(spec,f,indent=2);f.write('\n')
        return spec

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('zig',type=Path);p.add_argument('original',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    s=build(a.zig,a.original,a.output);print(json.dumps({'native_sha256':s['patched_native_sha256'],'payload_size':s['payload']['size'],'symbols':s['symbols']},indent=2))
