#!/usr/bin/env python3
"""Optional CPU-only replay: use the pinned published fixture and installed Zig/Unicorn."""
import argparse, hashlib, json, os, shutil, struct, subprocess, sys, tempfile
from pathlib import Path
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_MODE_LITTLE_ENDIAN, UC_PROT_READ, UC_PROT_EXEC
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_PC, UC_ARM_REG_SP, UC_ARM_REG_LR
from elftools.elf.elffile import ELFFile
ROOT=Path(__file__).resolve().parent

def check_scope(out,baseline):
    def load(uc,path,symbol,bias,readonly):
        with path.open("rb") as f:
            elf=ELFFile(f)
            if elf.elfclass!=32 or elf["e_machine"]!="EM_ARM" or elf["e_type"]!=("ET_DYN" if readonly else "ET_EXEC"):
                raise ValueError("not the required authored ARM image")
            syms=elf.get_section_by_name(".symtab").get_symbol_by_name(symbol)
            if not syms or len(syms)!=1: raise ValueError("entry symbol missing")
            segs=[(int(s["p_vaddr"]),int(s["p_memsz"]),s.data()) for s in elf.iter_segments() if s["p_type"]=="PT_LOAD"]
            lo=min(bias+a for a,n,b in segs)&~4095;hi=(max(bias+a+n for a,n,b in segs)+4095)&~4095
            if not 0<hi-lo<0x400000:raise ValueError("invalid image")
            uc.mem_map(lo,hi-lo)
            for a,n,b in segs:
                if b:uc.mem_write(bias+a,b)
            if readonly:uc.mem_protect(lo,hi-lo,UC_PROT_READ|UC_PROT_EXEC)
            return bias+syms[0]["st_value"]
    for bias in (0x900000,0x1400000):
        uc=Uc(UC_ARCH_ARM,UC_MODE_ARM|UC_MODE_LITTLE_ENDIAN)
        api=load(uc,out/"phase4_callable.so","p4_call_v1",bias,True)
        caller=load(uc,out/"scope_caller.elf","scope_entry",0,False)
        data,stop,sp=0x200000,0x500000,0x320000-16
        uc.mem_map(data,4096);uc.mem_map(stop,4096);uc.mem_map(0x300000,0x20000)
        guard=b"\xa7"*16;uc.mem_write(data,guard);uc.mem_write(data+40,guard)
        for reg,val in ((UC_ARM_REG_R0,api),(UC_ARM_REG_R1,data+16),(UC_ARM_REG_SP,sp),(UC_ARM_REG_LR,stop)):uc.reg_write(reg,val)
        uc.emu_start(caller,stop,timeout=45000000,count=500000000)
        exp=(160,140,9,0,553,193) if baseline else (160,0,9,0,553,553)
        actual=struct.unpack("<6I",bytes(uc.mem_read(data+16,24)))
        if (uc.reg_read(UC_ARM_REG_PC)!=stop or uc.reg_read(UC_ARM_REG_SP)!=sp or uc.reg_read(UC_ARM_REG_R0)!=0
            or bytes(uc.mem_read(data,16))!=guard or bytes(uc.mem_read(data+40,16))!=guard or actual!=exp):
            raise RuntimeError(("scope matrix mismatch",hex(bias),actual,exp))
        print("baseline" if baseline else "candidate","A32 ownership",hex(bias),actual,flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for n in ["upstream","adapter","zig"]:parser.add_argument("--"+n,required=True,type=Path)
    args=parser.parse_args(); orig=args.upstream.resolve();adapter=args.adapter.resolve();zig=args.zig.resolve()
    for n,pin in json.loads((ROOT/"upstream_pins.json").read_text()).items():
        if hashlib.sha256((adapter if n=="original_scan_adapter.js" else orig/n).read_bytes()).hexdigest()!=pin:
            raise ValueError("wrong archived source: "+n)
    with tempfile.TemporaryDirectory(prefix="cf-policy-scope-arm-") as td:
        out=Path(td)/"fixture"
        subprocess.run([sys.executable,"-B",str(orig/"build_callable_fixture.py"),"--zig",str(zig),"--adapter",str(adapter),"--out",str(out)],check=True)
        env={**os.environ,"ZIG_GLOBAL_CACHE_DIR":str(out/"cache-global"),"ZIG_LOCAL_CACHE_DIR":str(out/"cache-local")}
        def cc(*opts):subprocess.run([str(zig),"cc",*opts],cwd=out,env=env,check=True)
        target=["-target","arm-freestanding-eabi","-mcpu=cortex_a9","-marm","-mfloat-abi=soft"]
        strict=["-mno-unaligned-access","-ffreestanding","-fno-builtin","-fno-stack-protector","-fno-unwind-tables","-fno-asynchronous-unwind-tables","-ffunction-sections","-fdata-sections","-Os","-std=c11","-Wall","-Wextra","-Wpedantic","-Werror","-I","freestanding"]
        shutil.copyfile(ROOT/"ownership_fixture.c",out/"ownership_fixture.c")
        cc(*target,*strict,"-fno-pic","-fno-pie","-DSCOPE_FREESTANDING","-c","ownership_fixture.c","-o","scope.o")
        cc(*target,"-nostdlib","-Wl,--gc-sections","-Wl,-T,caller.ld","-Wl,-e,scope_entry","scope.o","freestanding_support.o","-o","scope_caller.elf")
        check_scope(out,True)
        for n in ["phase4_policy","phase4_observation_bridge","phase4_callable_abi"]:
            for suffix in [".c",".h"]:shutil.copyfile(ROOT/(n+suffix),out/(n+suffix))
        for n in ["phase4_policy","phase4_observation_bridge","phase4_callable_abi"]:
            cc(*target,*strict,"-fPIC","-fvisibility=hidden","-c",n+".c","-o",n+".o")
        cc("-target","arm-linux-gnueabi","-mcpu=cortex_a9","-marm","-mfloat-abi=soft","-shared","-nostdlib","-Wl,--gc-sections","-Wl,-Bsymbolic","-Wl,--no-undefined","-Wl,--version-script=exports.map",
           "phase4_policy.o","phase4_observation_bridge.o","freestanding_support.o","phase4_callable_abi.o","-o","phase4_callable.so")
        check_scope(out,False)
        # Unchanged independently compiled legacy caller: both biases, 128 output
        # words, archived decision trace, register preservation and dispatch layout.
        subprocess.run([sys.executable,"-B",str(out/"run_callable.py")],check=True)
if __name__=="__main__":main()
