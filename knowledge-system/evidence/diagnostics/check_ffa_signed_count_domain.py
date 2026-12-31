# Pure independent arithmetic check. No instructions/patch emission or original game data.
import json, random
MASK=(1<<32)-1
def signed(x):
    x &= MASK
    return x-(1<<32) if x>>31 else x
def sub_flags(a,b):
    a &= MASK; b &= MASK; r=(a-b)&MASK
    N=(r>>31)&1; Z=int(r==0)
    V=((a^b)&(a^r))>>31
    C=int(a>=b)
    return r,N,Z,C,V
def run():
    vals=list(range(-2048,2049))+[-(1<<31),-(1<<31)+1,(1<<31)-2,(1<<31)-1]
    rng=random.Random(960099); vals+=[signed(rng.getrandbits(32)) for _ in range(10001)]
    vals=list(dict.fromkeys(vals))
    preserved=changed=0
    for count in vals:
        raw,N,Z,C,V=sub_flags(count,1)
        gt=(not Z and N==V)
        proposed=count if gt else signed(raw)
        expected=count if count>1 else signed(raw)
        assert gt==(count>1) and proposed==expected
        if count<=1:assert proposed==signed(count-1);preserved+=1
        else:assert proposed==count;changed+=1
    # In an independently held stable collection Count==2, newly legal index
    # 1 is a valid element. If a *different later read* derives Count==1,
    # the exact same new index triggers its original bounds outcome, while
    # original count-minus-one index 0 still fits. This is hypothetical only.
    pairs=[(2,2),(2,1),(3,2),(10,9)]
    witness=[{"count_snapshot":old,"use_count":use,"stock_last":old-2,"revised_last":old-1,
      "stock_valid":old-2<use,"revised_valid":old-1<use} for old,use in pairs]
    assert witness[0]["revised_valid"] and all(x["stock_valid"] and not x["revised_valid"] for x in witness[1:])
    print(json.dumps({"distinct_int32_values":len(vals),"signed_count_le_1_preserved":preserved,
      "signed_count_gt_1_expanded":changed,"collection_identity_counterfactual":witness,
      "claim":"synthetic math and hypothetical changed-collection witness; no original wrapper execution"},indent=2))
if __name__=="__main__":run()
