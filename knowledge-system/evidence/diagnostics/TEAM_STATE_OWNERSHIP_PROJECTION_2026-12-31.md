# Reproduce the team state projection

This is a documentation-only independent reanalysis of an archived original-code replay, not an APK, game code, ART test, device exercise or a rerun of stock routines.

**Input**: `knowledge-system/evidence/manifests/TEAM_NAVIGATION_MOTOR_RECEIPT_2026-12-31.json`, pinned Git blob `54cd7ce28f7645fc32cbe152cbc03f14aec80289` on base `799caf58c498e0fdf1bf6576d270f7ef77ac6d8f`. Pass this path as the one argument to the Python 3 snippet. Uses the published detailed rows under `results.ordered` only. Time and frame are not post-state fields unless explicitly requested. Event presence ignores multiplicity and arguments for constructing the cheap signatures, but the *ground truth comparison* checks complete ordered traces including all arguments and repeated writes. Successive rows and pairs are not independent.

```python
import collections, itertools as it, json, sys
receipt = json.load(open(sys.argv[1], encoding="utf-8"))
rows = [r for group in receipt["results"]["ordered"].values() for r in group]
fields = ("agentRequest", "stored", "jump", "run", "waiting", "turn", "goal")
channels = sorted({e[0] for row in rows for e in row["trace"]})
def freeze(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"))
def state(r, phase):
    return tuple(r[k] for k in fields) + ((r["frame"] % 5,) if phase else ())
def presence(r, subset):
    seen = {e[0] for e in r["trace"]}
    return tuple(c in seen for c in subset)
def analyze(phase):
    allpairs = list(it.combinations(rows, 2))
    equal = [(a,b) for a,b in allpairs if state(a,phase) == state(b,phase)]
    diff = [(a,b) for a,b in equal if a["trace"] != b["trace"]]
    good = [ss for n in range(len(channels)+1) for ss in it.combinations(channels,n)
            if all(presence(a,ss) != presence(b,ss) for a,b in diff)]
    assert good
    minsets = [ss for ss in good if len(ss) == min(map(len, good))]
    return (len(rows), len({state(r,phase) for r in rows}),
            len({freeze(r["trace"]) for r in rows}), len(allpairs),len(equal),
            len(diff), minsets)
plain, phase = analyze(False), analyze(True)
assert plain[:6] == (22,5,7,231,48,15) and phase[:6] == (22,6,7,231,46,13)
assert plain[6] == [('coroutine','destination','jump'), ('coroutine','enabled','jump'),
                    ('coroutine','jump','run'), ('coroutine','jump','speed')]
assert phase[6] == [('coroutine','jump')]
print("post-state", plain)
print("post-state + fixture frame modulo five", phase)
```

## Revisit the static index without redistributing game code

The source archive and exact two Git blob identities for original game native and extracted declarations are in the [structured ledger](../manifests/TEAM_STATE_OWNERSHIP_2026-12-31.json). Only two bounded, authorized source windows were inspected: `[0xd17f88,0xd18fd0)` and `[0xcf8274,0xcf8360)`. Each of seven declared method ranges has its own SHA-256, bounds and static reachability count in that ledger. The previously published overlapping motor window hash `d189cdfa041762ed1c517ea8131b12d6adc15e3980c5e963516e1fbdbd47f4c8` was checked first. No bytes exported, original modified, or engine executed.

Method: decode A32 instructions little-endian, follow internal direct conditional/unconditional branches from each method entry, over-approximate callable returns except the four recognized non-returning guards; do not treat unconditional returns or literal pools as further instructions. All 1,005 candidate reachable sites decoded with LLVM 19. Read original argument/capture assignments; collect immediate-address LDR/STR/VLDR/VSTR-family reads/writes only when their base actually holds the mapped actor. Use R4 after alias setup for Start/jump/Updates/fds; R9 for lus; restrict qin R0 to the verified actor-entry interval; in iterator s1 validate the captured-owner R6 only at CF82E0, CF8320, CF8348 (not its separate yield-object usage or state writes). Decode original instruction widths, including 16-bit paired writes at D18AFC/D18FAC; record the site once then associate both covered field offsets. Cross-check field offsets/names against GRais TypeDef 3866 in the recovered declarations. A direct-base site is not a whole-engine attribution; computed addresses, calls/write barriers, ownership aliases, engine effects and actual callback scheduling remain out of scope. The source ledger records addresses/types/hashes only, not proprietary instruction streams.
