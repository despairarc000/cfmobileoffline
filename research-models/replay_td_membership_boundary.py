#!/usr/bin/env python3
"""Read-only bounded original ARM32 membership/retirement receipt; engine outcomes supplied."""
import argparse, hashlib, json, struct
from pathlib import Path
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_MODE_LITTLE_ENDIAN, UC_HOOK_CODE
from unicorn.arm_const import *
ORIGINAL="ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e"
PINS={
 (0x9fd778,0x9fda94):"a6b2aa613904d74a82e951907849ed9dbd1f276806ad55a6d4329b4cb7fc26e9",
 (0xcd930c,0xcd9540):"2d48e5d663374bf6beae274ffb1eadf98294d608f6c31505a6a5e55a24244ba5",
 (0x59e3b8,0x59e7ec):"8db42496a94dac373c05b9ac363b64ce75dab9e9c8a787c9b34976a56792104f",
 (0x574ba8,0x574bf8):"bf6629e7cac109ea7a9576604c31b9df5e415069ebc7d71dd1e489042aa9166b",
 (0x584b84,0x584be0):"d3a209bf92b8440328b8efb71422035755a2de35446a5ebbe7e56a39d0e5f071",
 (0x585410,0x585518):"fb2eb96a8372b15206210e9189d14b9f53dd372efd855fc330df4b4341f7fa38",
 (0x65fef4,0x65ff10):"b3b43c5227d643a016c66f22c00698d1307e834d531a35ef301c748628b66f02",
 (0x4f9b68,0x4fa21c):"322750dd60770f0b584a7ebaab61848b7e3dfb83f7053de4a6a4661a1779a0a5",
 (0x4fb550,0x4fb774):"79d0d17dd7e78cae7417100147e01462e0e492055290fb2ad3f3f81671ba0404",
 (0x4fb774,0x4fb998):"6198a22c1fc6a03180176bf4f5826a595051b967f454aef04e4d200a5304a0f7",
}
def sha(x):return hashlib.sha256(x).hexdigest()
def require(a,msg):
    if not a: raise AssertionError(msg)
def image(full):
    require(len(full)==16776768 and sha(full)==ORIGINAL,"wrong original ELF")
    require(full[:6]==b"\x7fELF\x01\x01" and struct.unpack_from("<H",full,18)[0]==40,"ELF identity")
    off=struct.unpack_from("<I",full,28)[0]; size,count=struct.unpack_from("<HH",full,42)
    require(size==32 and 0<count<257 and off+size*count<=len(full),"ELF program headers")
    ph=[struct.unpack_from("<8I",full,off+i*size) for i in range(count)]
    out={}
    for lo,hi in PINS:
        owners=[p for p in ph if p[0]==1 and p[6]&1 and p[2]<=lo<hi<=p[2]+p[4] and p[1]+p[4]<=len(full)]
        require(len(owners)==1,"ambiguous source window")
        p=owners[0]; at=p[1]+lo-p[2];out[(lo,hi)]=full[at:at+hi-lo]
    return out
def replay(ranges):
    require(set(ranges)==set(PINS),"unexpected windows")
    for k,b in ranges.items():require(len(b)==k[1]-k[0] and sha(b)==PINS[k],"source window digest")
    results=[]; assertions=0
    for bias in (0,0x40000000):
        u=Uc(UC_ARCH_ARM,UC_MODE_ARM|UC_MODE_LITTLE_ENDIAN); pages=set()
        def map_at(addr,n):
            for page in range(addr&~4095,(addr+n+4095)&~4095,4096):
                if page not in pages:u.mem_map(page,4096);pages.add(page)
        def write(addr,val):map_at(addr,len(val));u.mem_write(addr,val)
        def w(addr,val):write(addr,struct.pack("<I",val&0xffffffff))
        def rd(addr):return struct.unpack("<I",bytes(u.mem_read(addr,4)))[0]
        def reg(n,val=None):
            if val is None:return u.reg_read(n)
            u.reg_write(n,val)
        def reloc(rva):return bias+rva
        for (lo,_),blob in ranges.items():write(reloc(lo),blob)
        F=reloc(0x20000000);stop=F+0x10000;sp=F+0xf000;find=F+0x10100;destroy=F+0x10200
        map_at(F,0x12000)
        td,fd,old,new,tag,cache,arr,pref,markers,rowarr,rowobj,klass,metaclass=(F+i*0x100 for i in range(1,14))
        # Exact native wrappers in warmed metadata state; external engines are mocked.
        def global_slot(site,lit):return (reloc(site+8)+rd(reloc(lit)))&0xffffffff
        w(global_slot(0x574bb8,0x574bec),find)
        write(global_slot(0x585478,0x585500),b"\x01")
        w(global_slot(0x5854a0,0x585508),metaclass);w(metaclass,klass);write(klass+0xbb,b"\0")
        w(global_slot(0x5854c8,0x58550c),destroy)
        write(global_slot(0x584b94,0x584bd8),b"\x01")
        current={"array":0};events=[]
        def cb(machine,addr,size,user):
            if addr==find:
                require(reg(UC_ARM_REG_R0)==tag,"wrong engine tag argument")
                events.append("engine_tag_query");reg(UC_ARM_REG_R0,current["array"]);reg(UC_ARM_REG_PC,reg(UC_ARM_REG_LR))
            elif addr==destroy:
                require(reg(UC_ARM_REG_R0)==old and reg(UC_ARM_REG_R1)==0,"wrong Destroy request")
                events.append("engine_destroy_request");reg(UC_ARM_REG_PC,reg(UC_ARM_REG_LR))
        u.hook_add(UC_HOOK_CODE,cb)
        def run(lo,hi):
            reg(UC_ARM_REG_SP,sp);reg(UC_ARM_REG_LR,stop)
            u.emu_start(reloc(lo),reloc(hi),timeout=200000,count=400)
            require(reg(UC_ARM_REG_PC)==reloc(hi),"original slice did not terminate")
        def check(v,m):
            nonlocal assertions
            require(v,m);assertions+=1
        # Real original prefab array lookup on all four side/entry variants.
        chosen=F+0x2200;w(pref+0x14,chosen);w(td+0x24,markers);w(td+0x28,markers)
        for name,lo,end,arrayreg,indexreg,stackoff in (
            ("initial_gr",0x4f9cb4,0x4f9cc8,UC_ARM_REG_R7,UC_ARM_REG_R4,0x34),
            ("initial_bl",0x4f9f60,0x4f9f74,UC_ARM_REG_R6,UC_ARM_REG_R4,0x2c),
            ("replacement_gr",0x4fb5ec,0x4fb600,UC_ARM_REG_R4,UC_ARM_REG_R6,0x18),
            ("replacement_bl",0x4fb810,0x4fb824,UC_ARM_REG_R4,UC_ARM_REG_R6,0x18)):
            reg(arrayreg,pref);reg(indexreg,1);reg(UC_ARM_REG_R10,td);reg(UC_ARM_REG_R5,td);run(lo,end)
            check(rd(sp+stackoff)==chosen,name+": wrong prefab");check(rd(pref+0x14)==chosen,name+": array changed")
        # Original scoreboard row commit writes a UI component, not a live root.
        reg(UC_ARM_REG_R4,rowarr);reg(UC_ARM_REG_R8,1);reg(UC_ARM_REG_R5,rowobj);run(0xcd951c,0xcd9524)
        check(rd(rowarr+0x14)==rowobj,"wrong scoreboard row");check(rowobj!=old and rowobj!=new,"row conflated with actor")
        fixtures=[
          ("both_present_old_native_alive",[old,new],True,True),
          ("old_absent_native_alive",[new],True,True),
          ("old_absent_native_gone",[new],False,True),
          ("old_present_native_gone_mock",[old,new],False,True),
          ("both_absent_native_alive",[],True,True),
          ("old_only_new_alive",[old],True,True),
          ("duplicate_old_pointer",[old,old,new],True,True),
          ("null_snapshot_unusable",None,True,True),
          ("old_and_new_cached_native_gone_mock",[old,new],False,False)]
        for name,items,old_alive,new_alive in fixtures:
            events.clear();w(old+8,0x123400 if old_alive else 0);w(new+8,0x223400 if new_alive else 0)
            w(fd+0x18,tag);w(fd+0x14,cache);w(cache+0xc,1);w(cache+0x10,old)
            if items is not None:
                w(arr+0xc,len(items))
                for j,obj in enumerate(items):w(arr+0x10+4*j,obj)
            current["array"]=arr if items is not None else 0
            # Actual old-root Destroy request call from retirement iterator, native
            # closure deliberately supplies only a request return, never destruction.
            reg(UC_ARM_REG_R7,old);run(0x59e610,0x59e61c)
            check(events==["engine_destroy_request"],name+": wrong retirement boundary")
            reg(UC_ARM_REG_R4,fd);run(0x9fd898,0x9fd8a8)
            returned=rd(fd+0x14)
            check(returned==current["array"] and events[-1]=="engine_tag_query",name+": cache not fresh helper return")
            observed=None if returned==0 else [rd(returned+0x10+4*j) for j in range(rd(returned+0xc))]
            check(observed==items,name+": wrong snapshot")
            for ptr,expected in ((old,old_alive),(new,new_alive)):
                reg(UC_ARM_REG_R0,ptr);reg(UC_ARM_REG_SP,sp);reg(UC_ARM_REG_LR,stop)
                u.emu_start(reloc(0x584b84),stop,timeout=200000,count=100)
                check(reg(UC_ARM_REG_PC)==stop and reg(UC_ARM_REG_R0)==int(expected),name+": native cached-pointer predicate mismatch")
            check(rd(rowarr+0x14)==rowobj,name+": UI row must not identify live root")
            results.append({"bias":hex(bias),"scenario":name,"tag_snapshot_available":items is not None,"old_tag_entries":None if items is None else items.count(old),"new_tag_entries":None if items is None else items.count(new),"old_cached_native_alive":old_alive,"new_cached_native_alive":new_alive,"destroy_request_returned":True,"actual_removal_confirmed":False,"manager_membership_confirmed":False})
    return {"evidence":"original narrow ARM instructions; external engine outcomes supplied, no Android","assertions":assertions,"scenario_histories":len(results),"biases":["0x0","0x40000000"],"source_range_count":len(ranges),"rows":results}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("original",type=Path);a=p.parse_args();print(json.dumps(replay(image(a.original.read_bytes())),indent=2))
if __name__=="__main__":main()
