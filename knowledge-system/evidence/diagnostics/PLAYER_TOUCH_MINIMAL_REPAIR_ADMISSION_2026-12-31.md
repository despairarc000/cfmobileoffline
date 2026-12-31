# Reproduce the original pressed-only comparison (read-only)

Requires the existing authorized local original library, Unicorn 2.1.4 and the authored fixture from [original widget replay](ORIGINAL_PLAYER_MULTITOUCH_OWNERSHIP_2026-12-31.md). Save the prior Python block locally. Remove only its final `if __name__=="__main__":` block and append the block below. Original source verification uses exact SHA-256 before any read-only host slice execution. This does not modify the library, run Android, call the original camera, or build anything. Ten earlier fixture slices are available through the helper; this test exercises the original Update plus newly admitted facade tail only. Expected 8 matched pairs / 32 Update+facade sample pairs. No binary content is included.

```python
SLICES += ((0xd0e36c,0xd0e390),)
def compare_pressed(read):
    cases={}
    for bias in (0x200000,0x500000):
        w=Widget(bias,read)
        for name,old,new in (("rest",(10,8),(10,8)),("ordinary_drag",(10,8),(13,9)),
                             ("large_drag",(110,68),(13,9)),("release_residual",(300,200),(310,195))):
            results=[]
            for held in (0,1):
                w.clear()
                w.u.mem_write(w.l+0x14,xy(*old));w.u.mem_write(w.l+0x1c,xy(*new))
                w.u.mem_write(w.l+0x24,bytes([held]))
                w.ec(6,"return",((R0,w.l),))
                w.ec(10,regs=((R4,w.result),(R5,w.l)))
                first=w.vec(w.result)
                w.ec(6,"return",((R0,w.l),))
                w.ec(10,regs=((R4,w.result),(R5,w.l)))
                second=w.vec(w.result)
                assert w.flags()[1]==held
                results.append((first,second))
            expected=(tuple(b-a for a,b in zip(old,new)),(0.,0.))
            assert results==[expected,expected]
            cases[f"{hex(bias)}:{name}"]={"pressed_false":results[0],"pressed_true":results[1]}
    return {"matched_pairs":len(cases),"original_widget_update_and_input_facade_runs":len(cases)*4,"cases":cases}
if __name__=="__main__":
    native=open(sys.argv[1],"rb").read()
    if hashlib.sha256(native).hexdigest()!="ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e":
        raise SystemExit("wrong native input")
    print(json.dumps(compare_pressed(lambda a,b:native[a:b]),sort_keys=True))
```

Compare output with [manifest](../manifests/PLAYER_TOUCH_MINIMAL_REPAIR_ADMISSION_2026-12-31.json) `results`.
