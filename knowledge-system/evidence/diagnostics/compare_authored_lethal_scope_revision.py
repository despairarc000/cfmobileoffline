# Compare two authored guard manifests, not game code.
import json
def words(m):
    b=bytes.fromhex(m["guard_hex"])
    assert len(b)==m["guard_len"] and __import__("hashlib").sha256(b).hexdigest()==m["guard_sha256"]
    return [int.from_bytes(b[i:i+4],"little") for i in range(0,len(b),4)]
def bt(at,w):
    if w>>25&7!=5:return None
    n=w&0xffffff
    if n&0x800000:n-=0x1000000
    return (w>>28,(w>>24)&1,at+8+4*n)
def compare(old,new):
    o=words(old);n=words(new)
    assert new["slot_rva"]==old["slot_rva"] and new["instruction_bytes"]==old["instruction_bytes"]+12
    assert new["guard_len"]==old["guard_len"]+12
    base=old["slot_rva"];oldcode=old["instruction_bytes"]//4;newcode=new["instruction_bytes"]//4
    # The existing following field read anchors the ordered insertion point.
    anchor=0xe5d010a4
    ix=o[:oldcode].index(anchor)
    assert n[ix]==0xe5d0109c and n[ix+1]==0xe3510000 and n[ix+3]==anchor
    # Check new nonzero branch goes to unchanged stock fallback block.
    terminal=bt(base+(ix+2)*4,n[ix+2]);assert terminal and terminal[0:2]==(1,0)
    # Existing original jm condition next is the same stock target.
    assert terminal[2]==bt(base+(ix+5)*4,n[ix+5])[2]
    def shift(addr):
        if base<=addr<base+old["guard_len"] and addr>=base+ix*4:return addr+12
        return addr
    reloc=0;same=0;lits=[]
    for i,w in enumerate(o[:oldcode]):
        j=i+(3 if i>=ix else 0);a=base+i*4;b=base+j*4;v=n[j]
        bo=bt(a,w);bn=bt(b,v)
        if bo:
            assert bn and bo[:2]==bn[:2] and shift(bo[2])==bn[2]
            reloc+=1
        elif w>>12==0xe59f1:
            assert v>>12==0xe59f1
            oldaddr=a+8+(w&4095);newaddr=b+8+(v&4095)
            assert shift(oldaddr)==newaddr
            # Literal is resolved by following ADD r1,pc,r1.
            origLit=o[(oldaddr-base)//4];newLit=n[(newaddr-base)//4]
            assert (origLit+a+12)&0xffffffff==(newLit+b+12)&0xffffffff
            lits.append((origLit+a+12)&0xffffffff)
        else:
            assert w==v,(i,hex(w),hex(v));same+=1
    assert len(lits)==4
    return {"old_instruction_words":oldcode,"new_instruction_words":newcode,
        "inserted_gate_offset":ix*4,"old_literal_targets":lits,"old_branch_targets_preserved":reloc,"old_unchanged_words":same}

import sys,ast,hashlib
raw=json.load(sys.stdin)
def gb(s):
 b=s.encode();return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
assert [gb(x) for x in raw]==["d794ccd472929001cbab83b1811e5056d04e0bdf","caf274e52f282fa1c02ac47ac4344fa5f4e9978a","5401e64b91a0cbaec83460adffa451eca993dc8f","9f67d78f7cee142bc7639138c26c3ce0bfc7d0d7","7a35b1f62e6341f95e39ece0edb8f2080f699262"]
oldsrc,oldman,newsrc,newman,receipt=raw
old=json.loads(oldman);new=json.loads(newman);r=json.loads(receipt)
critical=["source_apk_sha256","source_native_sha256","source_native_bytes","source_metadata_sha256","owner_method","original_method_start","original_method_end","original_method_sha256","entry","displaced_sha256","branch_hex","branch_sha256","slot_rva","slot_offset","limit_exclusive","external_edges","new_calls","new_game_field_writes","new_unwind_coverage","actual_android"]
assert all(old.get(k)==new.get(k) for k in critical),[(k,old.get(k),new.get(k)) for k in critical if old.get(k)!=new.get(k)]
def fn_ast(src,name):return ast.dump(next(x for x in ast.parse(src).body if isinstance(x,ast.FunctionDef) and x.name==name),include_attributes=False)
expected=oldsrc.replace("for off in (164,185,187):","for off in (156,164,185,187):")
assert expected!=oldsrc and fn_ast(expected,"generate")==fn_ast(newsrc,"generate"),"more than one executable generator delta"
out=compare(old,new)
assert r["new_guard_sha256"]==new["guard_sha256"] and r["old_guard_sha256"]==old["guard_sha256"]
assert r["counts"]["targeted_scope_pairs"]==r["counts"]["revised_stock_transfer"]==12 and r["counts"]["matched_control_pairs"]==28
out.update({"source_generate_ast_exact_delta":True,"all_critical_manifest_keys_equal":True,"old_new_guard_length":[old["guard_len"],new["guard_len"]],"sibling_wrapper_receipt_counts":r["counts"],"new_native_executions":0,"new_device_executions":0})
print(json.dumps(out,indent=2))
