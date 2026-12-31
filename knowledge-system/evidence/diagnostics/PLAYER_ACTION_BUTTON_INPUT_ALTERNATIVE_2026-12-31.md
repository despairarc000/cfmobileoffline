# Reproduction: admitted action button and independently held joystick

Requires the existing authorized local original ARM32 library, Unicorn 2.1.4, and the earlier authored [widget replay helper](ORIGINAL_PLAYER_MULTITOUCH_OWNERSHIP_2026-12-31.md). Save its Python block, remove its final main block and append this block. It verifies exact native SHA-256 and runs read-only slices. Three action getter tails below are newly added; the prior button and joystick callbacks are admitted as fixtures. Each role's getter is sampled separately from a fixture button corresponding to that role; this does not imply a game button simultaneously maps to all three. No OS/UI dispatch, geometry or controller. Expected six paired histories / twelve individual histories / sixty scalar samples and continued joystick held/offset. Exact outputs in [manifest](../manifests/PLAYER_ACTION_BUTTON_INPUT_ALTERNATIVE_2026-12-31.json).

```python
SLICES += ((0xd10b48,0xd10b58),(0xd10d48,0xd10d58),(0xd10c7c,0xd10c8c))
def compare_action_permission(read):
    cases={}
    for bias in (0x200000,0x500000):
        w=Widget(bias,read)
        for role,sl in (("run",10),("jump",11),("crouch",12)):
            expected=[0,1,0,1,0] if role!="crouch" else [0,1,1,0,0]
            paired=[]
            for interactable in (0,1):
                w.clear()
                w.u.mem_write(w.btn+0x18,bytes([interactable]))
                w.event_at("J+",0,(24,12));w.event_at("J>",0,(28,14))
                seq=[]
                def sample():
                    w.ec(sl,regs=((R4,w.btn),))
                    seq.append(w.u.reg_read(R0))
                    assert w.flags()[0]==1 and w.vec(w.j+0x3c)==(28.,14.)
                    assert w.u.mem_read(w.btn+0x18,1)[0]==interactable
                sample()
                for event in ("B+","B-","B+","B-"):
                    w.event_at(event,1,(300,200))
                    sample()
                assert seq==expected
                w.event_at("J-",0);assert w.flags()[0]==0
                paired.append(seq)
            assert paired[0]==paired[1]
            cases[f"{hex(bias)}:{role}"]={"interactable_false":paired[0],"interactable_true":paired[1]}
    return {"paired_histories":len(cases),"individual_histories":len(cases)*2,
            "action_facade_samples":len(cases)*2*5,"cases":cases}
if __name__=="__main__":
    native=open(sys.argv[1],"rb").read()
    if hashlib.sha256(native).hexdigest()!="ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e":
        raise SystemExit("wrong original native input")
    print(json.dumps(compare_action_permission(lambda a,b:native[a:b]),sort_keys=True))
```
