#!/usr/bin/env python3
"""Optional read-only independent decode of authored wrapper (LLVM19 and Node).
Does not access original game, write a payload, alter a file or launch a game.
"""
import ctypes as c
import hashlib
import json
import pathlib
import subprocess
ROOT=pathlib.Path(__file__).resolve().parent
manifest=json.loads((ROOT/"context-manifest.json").read_text())
out=subprocess.check_output(["node","-e","const g=require('./generate_context.js').buildContext();process.stdout.write(JSON.stringify({hex:g.block.hex,base:g.RX,codeBytes:g.block.instructionBytes}))"],cwd=ROOT,text=True)
i=json.loads(out);p=bytes.fromhex(i["hex"])
assert hashlib.sha256(p).hexdigest()==manifest["wrapper_sha256"]
assert len(p)==manifest["wrapper_bytes"] and i["codeBytes"]==manifest["wrapper_instruction_bytes"]
L=c.CDLL("libLLVM.so.19.1")
for x in ["TargetInfo","Target","TargetMC","Disassembler","AsmPrinter"]:getattr(L,"LLVMInitializeARM"+x)()
L.LLVMCreateDisasmCPUFeatures.restype=c.c_void_p
L.LLVMCreateDisasmCPUFeatures.argtypes=[c.c_char_p,c.c_char_p,c.c_char_p,c.c_void_p,c.c_int,c.c_void_p,c.c_void_p]
ctx=L.LLVMCreateDisasmCPUFeatures(b"armv7a-linux-androideabi",b"cortex-a9",b"+vfp3,+neon",None,0,None,None)
assert ctx
L.LLVMDisasmInstruction.argtypes=[c.c_void_p,c.c_void_p,c.c_uint64,c.c_uint64,c.c_char_p,c.c_size_t]
L.LLVMDisasmInstruction.restype=c.c_size_t
for off in range(0,i["codeBytes"],4):
    z=c.create_string_buffer(p[off:off+4]);o=c.create_string_buffer(256)
    assert L.LLVMDisasmInstruction(ctx,z,4,i["base"]+off,o,256)==4,hex(i["base"]+off)
print(json.dumps({"decoded_instructions":i["codeBytes"]//4,"authored_bytes":len(p),"wrapper_sha256":manifest["wrapper_sha256"]}))
