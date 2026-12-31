#!/usr/bin/env python3
"""Read-only, exact-original visual request window replay. No Unity runtime,
no game modifications, no integration or effect/rendering claims.
Requires Unicorn Python on host, and the authorized original libil2cpp.so
OR an exact-source set of window bytes passed programmatically to run().
"""
import argparse, hashlib, json, struct
from pathlib import Path
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
import unicorn.arm_const as arm

SOURCE_SHA = "ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e"
SOURCE_LEN = 16776768
# id, recovered method, original raw file offset/RVA range, base register,
# object field offset, expected active argument (None is legacy helper gate), SHA256
SPECS = [["team_player","GRais.<kii1>d__38.MoveNext",13597748,13597780,"r6",16,1,"8a7d23ec48dd54a007de26e6df3ce39b75b660c67fce3ee017fbef448225c785"],["team_other","GRais.<kii2>d__39.MoveNext",13598424,13598456,"r6",16,1,"d2eaeb67502a3348e4c7ff8ff745a9d2df7bf631ad0facdec1ee49c24426ee8e"],["ffa","grAI.<kii1>d__40.MoveNext",13544536,13544568,"r6",16,1,"2d762e69a406c74a6798a113e5b97606ddc40deefc01cf4c8fbe77eef3ccbe2a"],["legacy_cte","cte.<kii>d__38.MoveNext",13523268,13523304,"r5",124,1,"f3f4e97721bd1b5fe44fedcc80ba5576b25b3e65e8877ed7fcfb47e3b603abec"],["legacy_ctee","ctee.<kii>d__46.MoveNext",13524852,13524888,"r5",132,1,"df93a9572e83439fb20485535434d7fe907e208a2512ea19c12035bb828c3c27"],["legacy_bot1a","bot1.<kii>d__48.MoveNext",13517496,13517532,"r5",88,1,"68daa1517ad93c634f9d729e905c1030cabb788996d662c424490cc75b4b7dee"],["legacy_bot1b","bot1.<kii1>d__49.MoveNext",13516976,13517012,"r5",88,1,"164b6d7a025df2b9f6f93770ad8bcd43ef897e1239973c6271603bad41afdb21"],["third_person","we3p.s1",5859504,5859536,"r4",12,1,"6d8825cf687e6d6c204513addb4bd163e4be930a84a6ec7ebfc5c30fb5952b43"],["huohua_resume","huohua.<Reload>d__4.MoveNext",13550508,13550544,"r6",12,0,"0ad454aa906877dceda8cdb0a17b758f3d69e1a83e3189b3e29234b6019c909a"],["huoguang_resume","huoguang.<Reload>d__9.MoveNext",13550156,13550192,"r5",36,0,"832c69056ed1524187864ede7f084833858c317d4ccc49243d2390b9507dbd7e"],["huohua_active_gate","huohua.Update",13424168,13424204,"r4",12,None,"148fbff64766c8352cb22c45ac892043ab16a1cfbb262a7b3f3ae41eed37352a"]]
NULL_HELPER = 0x25da5c
SET_ACTIVE = 0x574a08
GET_ACTIVE = 0x5749b8
PARENT = 0x10000
STACK = 0x12000
RETURN = 0x14000
A = 0x20000
B = 0x30000
REG = {f"r{i}": getattr(arm, f"UC_ARM_REG_R{i}") for i in range(13)}
PAGE = 4096

def execute(spec, window, pointer, bias=0, active=False):
    name, method, start, stop, basereg, offset, expected, digest = spec
    if len(window) != stop-start or hashlib.sha256(window).hexdigest()!=digest:
        raise ValueError("wrong exact-source visual instruction window: "+name)
    u=Uc(UC_ARCH_ARM, UC_MODE_ARM)
    pages=set()
    def page(addr):
        base=addr & -PAGE
        if base not in pages:
            u.mem_map(base, PAGE); pages.add(base)
    for va in (start+bias, stop-1+bias, NULL_HELPER+bias,
               SET_ACTIVE+bias, GET_ACTIVE+bias, PARENT, STACK, RETURN):
        page(va)
    u.mem_write(start+bias, window)
    u.mem_write(PARENT+offset, struct.pack("<I",pointer))
    # huohua.Update's prefix is intentionally not replayed; seed its epilogue
    # frame as if the original saved registers were already on the stack.
    u.mem_write(STACK,struct.pack("<4I",0x77777777,0x66666666,0x55555555,RETURN))
    u.reg_write(arm.UC_ARM_REG_SP,STACK)
    u.reg_write(arm.UC_ARM_REG_LR,RETURN)
    u.reg_write(REG[basereg],PARENT)
    seen=[]
    def hook(uc,adr,size,ignored):
        if adr==NULL_HELPER+bias:
            seen.append(("null_helper",)); uc.emu_stop()
        elif adr==SET_ACTIVE+bias:
            seen.append(("setactive",uc.reg_read(REG["r0"]),uc.reg_read(REG["r1"]),uc.reg_read(REG["r2"])))
            uc.emu_stop()
        elif adr==GET_ACTIVE+bias:
            seen.append(("getactive",uc.reg_read(REG["r0"]),uc.reg_read(REG["r1"])))
            uc.reg_write(REG["r0"],int(active))
            uc.reg_write(arm.UC_ARM_REG_PC,uc.reg_read(arm.UC_ARM_REG_LR))
        elif adr==RETURN:
            seen.append(("inactive_return",)); uc.emu_stop()
    u.hook_add(UC_HOOK_CODE,hook)
    u.emu_start(start+bias,stop+bias,count=40)
    if expected is None and pointer and active:
        assert u.reg_read(arm.UC_ARM_REG_PC)==stop+bias
        seen.append(("active_dispatch_block",))
    if not pointer:
        assert seen==[("null_helper",)],(name,seen)
    elif expected is None:
        assert seen==[("getactive",pointer,0),
                      ("active_dispatch_block",) if active else ("inactive_return",)],(name,seen)
    else:
        assert seen==[("setactive",pointer,expected,0)],(name,seen)
    return seen

def run(windows):
    if not __debug__:
        raise RuntimeError("Run without -O; replay assertions must be enabled")
    total=missing=enable=disable=gates=0
    for spec in SPECS:
        for bias in (0,0x30000000):
            for ptr in (0,A,B):
                for active in (False,True):
                    execute(spec,windows[spec[0]],ptr,bias,active)
                    total+=1
                    if ptr==0: missing+=1
                    elif spec[6] is None: gates+=1
                    elif spec[6]: enable+=1
                    else: disable+=1
    # Two source-integrity negative controls (one-bit mutation and truncation).
    exemplar=SPECS[0]; pristine=windows[exemplar[0]]
    for bad in (bytes([pristine[0]^1])+pristine[1:],pristine[:-1]):
        try: execute(exemplar,bad,A)
        except ValueError: pass
        else: raise AssertionError("invalid original instruction window admitted")
    # Context model, not Unity. Interpret actual calls as a mock boolean flag.
    # An activation request never creates a new object or toggles off/on in the
    # sliced window; model "new transition" only if the same fake target was off.
    by = {s[0]:s for s in SPECS}
    starts=transitions=0
    for name in (s[0] for s in SPECS if s[6]==1):
        active=False
        for _ in range(3):
            e=execute(by[name],windows[name],A)[0]; starts+=1
            assert e==("setactive",A,1,0)
            if not active: transitions+=1
            active=True
    assert starts==24 and transitions==8
    # Verify the legacy huohua gate asks dispatch on EVERY supplied active
    # helper Update, and the original resume slice dereferences its CURRENT
    # field, not a captured effect pointer. Actual coroutine dispatch and survival
    # after deactivation depend on engine/object ownership, deliberately not modeled.
    gate=by["huohua_active_gate"];resume=by["huohua_resume"]
    requests=0
    for active in (False,True,True,True,False):
        requests+=execute(gate,windows[gate[0]],A,active=active)[-1]==("active_dispatch_block",)
    assert requests==3
    # Hypothetical independent helper remains scheduled across later pulses:
    # old delayed resume will send a deactivation to the CURRENT effect
    # reference B if the host field changed or new life occurred. This is a
    # counterexample to assuming generation-aware cleanup, not proof of reuse.
    for name in ("huohua_resume","huoguang_resume"):
        s=by[name]
        assert execute(s,windows[name],A)==[("setactive",A,0,0)]
        assert execute(s,windows[name],B)==[("setactive",B,0,0)]
    return dict(schema="cf-original-visual-effect-window-replay-v1", source_sha256=SOURCE_SHA,
        exact_window_replays=total, source_identity_refusals=2, null_helper_stops=missing,
        valid_activation_requests=enable, valid_deactivation_requests=disable,
        valid_active_gate_cases=gates, repeated_active_requests=starts,
        mock_false_to_true_transitions=transitions, active_update_dispatch_blocks=requests,
        independent_current_field_deactivation_cases=4,
        explicit_scope="bounded original A32 instruction windows; synthetic object addresses and API stubs. No Unity renderer, lifecycle, animation, audio, gameplay, damage or APK validation.", actual_android=False)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("native",type=Path,help="authorized exact original ELF; read only")
    a=p.parse_args()
    data=a.native.read_bytes()
    if len(data)!=SOURCE_LEN or hashlib.sha256(data).hexdigest()!=SOURCE_SHA:
        p.error("exact original native size/hash required")
    print(json.dumps(run({s[0]:data[s[2]:s[3]] for s in SPECS}),indent=2))
if __name__=="__main__":
    main()
