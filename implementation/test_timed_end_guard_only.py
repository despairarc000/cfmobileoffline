"""Source-only timed-end scope comparison for the prior lethal-credit wrapper.

Reuses the previous synthetic component fixture setup but executes only authored wrappers,
stops at the original continuation addresses, and does not load any original native
method or APK. Does not verify original receiver arithmetic, credit, score or runtime.
Full previous host harness remains separately available for the exact authorized native.
"""
import argparse, collections, hashlib, itertools, json, pathlib, struct
import capstone, keystone, unicorn
from unicorn import UC_HOOK_CODE
from lethal_hit_guard import (generate,recipe,GUARD,NEXT,RETURN,sha)
from test_lethal_hit_guard import F,GP,SP,LR,PC,PS,D,A,MMODE,word,faults
OLD_SOURCE_SHA="408f1b204c48a3088396c073ec971df42fb4ac805dd7f4ff343066c253f56317"
OLD_MANIFEST_SHA="4bfa171180f39db6d830c266535469db0cb9c5733037de12e32bae4f0776a290"
OLD_COMMIT="c342c3e10d576f370d0757e0d8d750069b3e9f3e"
def old_namespace(old_source,old_manifest):
    if sha(old_source.encode())!=OLD_SOURCE_SHA or sha(old_manifest.encode())!=OLD_MANIFEST_SHA:
        raise ValueError("Old authored source/manifest mismatch")
    old={"__name__":"historical_authored_recipe"}
    exec(compile(old_source,"<old authored generator>","exec"),old)
    if json.loads(json.dumps(old["recipe"]()))!=json.loads(old_manifest):raise ValueError("Old generator replay mismatch")
    return old
def bypass_end_check(data,n,bias):
    code=bytearray(data); ins=list(capstone.Cs(capstone.CS_ARCH_ARM,capstone.CS_MODE_ARM).disasm(data[:n],GUARD+bias))
    found=[i for i in range(2,len(ins)) if ins[i].mnemonic=="bne" and ins[i-1].mnemonic=="cmp"
           and ins[i-2].mnemonic=="ldrb" and ins[i-2].op_str.replace(" ","")=="r1,[r0,#0x9c]"]
    assert len(found)==1,"exact end predicate"
    off=ins[found[0]].address-(GUARD+bias)
    code[off:off+4]=word(0xe320f000) # authored synthetic mutation only
    return bytes(code)
def test_one(blob,bias,side,expected,kes,case="",hp=-1,amount=4,flags=MMODE):
    # Empty map of original method spans: only authored guard, synthetic data, and stopping stubs.
    f=F({},bias,False,side)
    f.put(GUARD+bias,b"\0"*1024);f.put(GUARD+bias,blob)
    for stop in (NEXT,RETURN):f.put(stop+bias,word(0xe320f000))
    f.setstate(hp,0,1,1,3);f.B(f.box+16,0);f.B(f.td+0x9c,kes)
    if case:faults(f,case)
    u=f.u
    for j,r in enumerate(GP):u.reg_write(r,0xa0800000+0x10101*j)
    u.reg_write(SP,f.sp);u.reg_write(LR,f.end);u.reg_write(PS,(u.reg_read(PS)&~MMODE)|(flags&MMODE))
    for j,v in {4:f.hp,5:f.box,7:2,8:1,9:amount&0xffffffff}.items():u.reg_write(GP[j],v)
    before=f.snap(); prior=f.state();f.writes=[]; reached=[]
    def stop(_,ad,n,user):
        if ad in (NEXT+bias,RETURN+bias):reached.append(ad-bias);u.emu_stop()
    u.hook_add(UC_HOOK_CODE,stop)
    u.emu_start(GUARD+bias,0,count=350)
    assert reached==[expected],(bias,side,kes,case,hp,amount,expected,reached)
    assert f.snap()==before,"wrapper register/vector/flag/stack contract"
    heapwrites=[(a,n,v) for a,n,v in f.writes if f.H<=a<f.H+0x4000]
    if expected==NEXT:
        assert heapwrites==[(f.hp+56,4,2)] and f.state()==(*prior[:-1],2),"stock transfer must replay only original displaced store"
    else:
        assert not heapwrites and f.state()==prior,"early exit must preserve old receiver state"
    assert all((f.H<=a and a+n<=f.H+0x4000) or (f.sp-24<=a and a+n<=f.sp) for a,n,v in f.writes),"write outside receiver/stack fixture"
    return {"continuation":"stock" if expected==NEXT else "old-credit-preserved","registers_restored":True,"fixture_heap_writes":len(heapwrites)}
def run(old_source,old_manifest):
    old=old_namespace(old_source,old_manifest)
    previous=old["recipe"]();current=recipe()
    for field in ["source_apk_sha256","source_native_sha256","source_metadata_sha256","source_native_bytes",
                  "owner_method","original_method_start","original_method_end","original_method_sha256","entry","displaced_sha256",
                  "branch_hex","branch_sha256","slot_rva","slot_offset","limit_exclusive","external_edges","new_calls","new_game_field_writes","new_unwind_coverage","actual_android"]:
        assert current[field]==previous[field],field
    old_asm=old["generate"]()[2].splitlines();new_asm=generate()[2].splitlines()
    k=old_asm.index("ldrb r1,[r0,#164]")
    added=["ldrb r1,[r0,#156]","cmp r1,#0","bne stock"]
    assert new_asm==old_asm[:k]+added+old_asm[k:],"unexpected scope delta"
    assert current["guard_len"]==previous["guard_len"]+12
    counts=collections.Counter();details=[]
    for bias,side in itertools.product((0,0x40000000),(0,1)):
        oldbytes=old["generate"](bias)[0]
        newbytes,n,_,edges=generate(bias)
        altered=bypass_end_check(newbytes,n,bias)
        flags=MMODE if side else 0
        for kes in (1,2,255):
            a=test_one(oldbytes,bias,side,RETURN,kes,flags=flags)
            b=test_one(newbytes,bias,side,NEXT,kes,flags=flags)
            m=test_one(altered,bias,side,RETURN,kes,flags=flags)
            counts["targeted_scope_pairs"]+=1;counts["prior_wrong_early_exit_reproduced"]+=1;counts["revised_stock_transfer"]+=1;counts["bypass_mutant_caught"]+=1
            details.append({"bias":hex(bias),"side":side,"kes":kes,"old":a,"revised":b,"bypass_mutant":m})
        # Exact matched active control plus unchanged first-positive-health and out-of-mode paths.
        for name,expected,case,hp,amount in (
            ("active_prior_nonpositive",RETURN,"",-1,4),
            ("living_first_hit",NEXT,"",8,8),
            ("zero_amount",NEXT,"",-1,0),
            ("elimination",NEXT,"mode7",-1,4),
            ("other_mode",NEXT,"mode8",-1,4),
            ("different_td",NEXT,"different_td",-1,4),
            ("cleanup",NEXT,"cleanup",-1,4)):
            a=test_one(oldbytes,bias,side,expected,0,case,hp,amount,flags)
            b=test_one(newbytes,bias,side,expected,0,case,hp,amount,flags)
            assert a==b
            counts["matched_control_pairs"]+=1;counts[name]+=1
    return {"schema":"authored-lethal-credit-timed-scope-wrapper-check-v1",
            "old_commit":OLD_COMMIT,"old_guard_sha256":previous["guard_sha256"],"new_guard_sha256":current["guard_sha256"],
            "old_bytes":previous["guard_len"],"new_bytes":current["guard_len"],
            "new_predicate_assembly_delta":added,
            "versions":{"unicorn":unicorn.__version__,"capstone":capstone.__version__,"keystone":keystone.__version__},
            "counts":dict(counts),"targeted_cases":details,
            "actual_original_instruction_replay":False,"actual_original_score_credit_presentation_verified":False,"actual_android":False,
            "scope":"Executable authored A32 wrapper only; original method spans empty, old and new stop before original continuation. No gameplay binaries, actual game or actual stock-score execution."}
if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("old_authored_source",type=pathlib.Path)
    ap.add_argument("old_authored_manifest",type=pathlib.Path)
    args=ap.parse_args()
    print(json.dumps(run(args.old_authored_source.read_text(),args.old_authored_manifest.read_text()),indent=2,sort_keys=True))
