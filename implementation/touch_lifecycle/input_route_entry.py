"""Narrow original A32 input dispatch entry test. Authorized owner library only.
Usage: PYTHONPATH=<unicorn> python3 input_route_entry.py /path/to/owner/libil2cpp.so
No game file modifications. All Unity object pointers, virtual getter values
and called body effects are explicitly supplied at fixture seams."""
import hashlib,sys,struct,itertools,json
from pathlib import Path
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_PC,UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_CPSR
NATIVE_SHA="ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e"
SLICES=((0xB61880,0xB618EC),(0xB5A588,0xB5A64C))
def require(b,m):
    if not b: raise AssertionError(m)
def run(raw):
    require(len(raw)==16776768 and hashlib.sha256(raw).hexdigest()==NATIVE_SHA,"wrong native owner identity")
    summary={}
    for bias in (0x200000,0x1400000):
        for case in ("legacy","standalone"):
            rows=[]
            combos=[(v,) for v in (0,1)] if case=="legacy" else list(itertools.product((0,1),repeat=5))
            for combo in combos:
                u=Uc(UC_ARCH_ARM,UC_MODE_ARM)
                for a,b in SLICES:
                    p=(bias+a)&~4095
                    u.mem_map(p,4096)
                    u.mem_write(bias+a,raw[a:b])
                # Called-address pages contain stubs only; do not copy Unity bodies.
                hooks=[0x525a70,0x25da5c,0xB618EC,0xB61A30,0xB5A64C,0xB5A7FC,0xB5BA84,0xB5AA08,0xB5ACA4]
                mapped={(bias+a)&~4095 for a,_ in SLICES}
                for a in hooks:
                    p=(bias+a)&~4095
                    if p not in mapped:
                        u.mem_map(p,4096);mapped.add(p)
                data=0x70000000; u.mem_map(data,0x10000)
                module=data+0x100; es=data+0x800; iface=data+0x1000; klass=data+0x1800
                vfunc=data+0x8000; end=data+0x9000
                u.mem_write(module+0x14,struct.pack("<I",es))
                u.mem_write(iface,struct.pack("<I",klass))
                u.mem_write(klass+0x19c,struct.pack("<I",vfunc))
                u.mem_write(klass+0x16c,struct.pack("<I",vfunc))
                log=[]
                if case=="legacy":
                    touch_supported=combo[0]; entry=0xB618BC
                else:
                    focus,touch_handled,mouse_present,update_handled,nav=combo
                    u.mem_write(es+0x24,bytes([focus])); u.mem_write(es+0x18,bytes([nav]));entry=0xB5A588
                def hook(u,addr,size,unused):
                    if addr==end:u.emu_stop();return
                    if addr==vfunc:
                        log.append("touchSupported" if case=="legacy" else "mousePresent")
                        u.reg_write(UC_ARM_REG_R0,touch_supported if case=="legacy" else mouse_present)
                        u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR));return
                    a=addr-bias
                    if a not in hooks:return
                    require(a!=0x25da5c,"unexpected failure")
                    name,ret={
                       0x525a70:("input",iface),0xB618EC:("fake",0),0xB61A30:("real",0),
                       0xB5A64C:("update",0 if case=="legacy" else update_handled),
                       0xB5A7FC:("touch",0 if case=="legacy" else touch_handled),
                       0xB5BA84:("mouse",0),0xB5AA08:("move",0),0xB5ACA4:("submit",0)
                    }[a]
                    log.append(name);u.reg_write(UC_ARM_REG_R0,ret);u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
                u.hook_add(UC_HOOK_CODE,hook)
                u.reg_write(UC_ARM_REG_R0,module);u.reg_write(UC_ARM_REG_SP,data+0xF000)
                u.reg_write(UC_ARM_REG_LR,end);u.reg_write(UC_ARM_REG_CPSR,0x10)
                # CPSR written before resetting user SP/LR, as these registers can be banked.
                u.reg_write(UC_ARM_REG_SP,data+0xF000);u.reg_write(UC_ARM_REG_LR,end)
                u.emu_start(bias+entry,end,count=300)
                require(u.reg_read(UC_ARM_REG_PC)==end,"didn't return")
                require(u.reg_read(UC_ARM_REG_SP)==data+0xF000,"stack changed")
                if case=="legacy":
                    expected=["input","touchSupported","real" if touch_supported else "fake"]
                else:
                    expected=[]
                    if focus:
                        expected=["update","touch"]
                        if not touch_handled:
                            expected+=["input","mousePresent"]
                            if mouse_present:expected+=["mouse"]
                        if not update_handled and nav:expected+=["move","submit"]
                require(log==expected,(case,combo,log,expected))
                rows.append({"inputs":combo,"calls":log})
            summary[f"{bias:#x}:{case}"]=len(rows)
    return {"owner_native_sha256":NATIVE_SHA,"scope":"two original dispatcher entry bodies, virtual getter and branch destinations substituted","counts":summary,"original_slice_sha256":[{"start":hex(a),"end_exclusive":hex(b),"sha256":hashlib.sha256(raw[a:b]).hexdigest()} for a,b in SLICES]}
if __name__=="__main__":print(json.dumps(run(Path(sys.argv[1]).read_bytes()),sort_keys=True,indent=2))
