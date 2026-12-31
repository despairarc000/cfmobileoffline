# Team bot navigation, motor/animation and pending-wait order

**Analysis only; original owner game, no new patch.** This lane asks why a living ordinary team bot can look as if it is running, stopping or jumping without those states agreeing with the engine movement request. It extends earlier [original movement findings](TEAM_BOT_BEHAVIOR_2026-12-31.md#4-movement-and-animation), [8,833-case source evidence](TEAM_BOT_EVIDENCE_2026-12-31.md), [map architecture](ORIGINAL_MAP_ARCHITECTURE_2026-12-31.md) and [cross-mode controller inventory](ORIGINAL_CONTROLLER_MECHANICS_2026-12-31.md). Prior scalar speed overwrite and missed-path-return tests are not new discoveries. This wave newly checks **persistent, ordered callback histories with distinct Animator parameter writes, match motion hold and near/far wait boundaries**, rather than another parameter matrix.

## Scope and evidence

Owner native SHA-256 `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`, original owner APK `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`. Exact archived native Git blob `2401fc1c29241fdfddc91938141e3197adf004a2` at [pinned source](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/evidence/manifests/MANIFEST.json). Bounded original RX bytes `0xd185fc..0xd18f38` (exclusive; 2,364 bytes), SHA-256 `d189cdfa041762ed1c517ea8131b12d6adc15e3980c5e963516e1fbdbd47f4c8`; three original methods: `GRais.jump` 0xd185fc, `Updates` 0xd187b0, `lus` 0xd18a84. No owner APK or vendor bytes are exported. [Reproduction](../evidence/diagnostics/TEAM_NAVIGATION_MOTOR_REPLAY_2026-12-31.md) · [Machine receipt](../evidence/manifests/TEAM_NAVIGATION_MOTOR_RECEIPT_2026-12-31.json).

**S confirmed-static:** actual A32 branch/order, named native API calls with synthetic object data. **H bounded original-code host replay:** Unicorn 2.1.4, two image biases (0 and +0x02000000), live registers/stack/real branches. Engine boundaries substituted: component/transform access, vector distance (3D Euclidean over supplied coordinates), frame count, agent enable and offmesh result, Animator bool setter, speed/destination requests, coroutine scheduling, look helper, random choice, initialized metadata. Equivalent call parameters are recorded; no actual navigation, collision, physical displacements, animation playback or scheduling simulated. Scope: living state-0 team actor and a non-null well-formed single fixture roster. No aim/action, observed death, malformed pointers, other modes or concurrent actor lifetime claims.

The owner reported the Phase3 stationary diagnostic worked; this is **U user-observation** of the visible temporary zero-speed behavior only. It does not prove actual ordinary ground/offmesh movement, any causal path outcome or the present audit's scenarios. Normal movement remains the stock baseline. No new phone run or APK build.

## 1. Exact original ordering (S)

| Stage | Instruction/owner | Implication |
|---|---|---|
| Admission | Updates 0xd187f8 frame query → 0xd18818 admits divisible by five; 0xd188a4 health gate | A skipped frame has no motor/anim request here. Lifetime/round cleanup belongs to separate research. |
| Preliminary speed and animation | 0xd188b4 calls jump. At 0xd18660 get-enabled; if false jumps to return. 0xd18684 queries link. Link branch writes 4 at 0xd186a0 and uses one key with true at 0xd18780. Ground branch reads TD.airun +0xba; writes 6 (true) or 0 (false). With false, two distinct Animator keys are cleared at 0xd18754 and 0xd18780. | Enabled-first gate means re-enabling later can use stale state this callback. Link path bypasses airun. Key resolution: shared original indirection slot 0xff9bf0 is jump, 0xff09e8 is run, consistent with earlier named string evidence. One jump write does not clear the other key. No direct independent physical jump command. |
| Commit | 0xd188d4 sets agent enabled; 0xd188f8 sets agent speed from stored field +0x34 before route/decision | This is the engine-speed request, not actual velocity or distance. |
| Geometric route | lus at 0xd18b94/0xd18bdc obtains actor/marker transforms; 0xd18bfc distance call; 0xd18c10 branches at <=1.8 | Geometric nearby even with an obstructed/partial route is not a nav arrival receipt. |
| Far branch | 0xd18c14 checks isjump +0x10; if false 0xd18c30 stores 6, 0xd18c54 sets run=true; 0xd18cf4 submits SetDestination | No confirmed path query in executed far scope; a route request carries no completion proof. On a supplied link, branch skips run rewrite and retains existing bool state. |
| Near branch | 0xd18d2c stores 0; 0xd18e94 sets run=false; 0xd18e98 checks inGSS wait flag +0x40; 0xd18eac latches it and 0xd18f00 schedules s1 when it was clear | This does **not** send agent.speed=0 or cancel the existing path in the executed branch. isWaiting only guards *new scheduling at near*, not far destination requests. |
| Look branch | 0xd18d64 checks kes +0x41 then picks random array index; later calls reuse index zero when flag remains true; 0xd18e68 calls look helper | Prior wrong-look index finding reproduced as part of histories, not counted as new discovery. |

## 2. Ordered host results (H)

All counted callbacks return to expected LR, retain stack and callee-saved GPRs across both biases. There are **92 evaluated callback observations**, not 92 Android trials or unique complete-match scenarios. Setup/priming callbacks are additional uncounted steps. Mock path-status substitutions below are not path solver tests.

| History / supplied conditions | Evaluated callbacks | Actual executed result and new scope |
|---|---:|---|
| Four admitted callbacks far from marker, TD.airun false, already enabled ordinary ground agent | 8 total | Each sets jump=false then run=false, sets speed=0, then sets run=true and stored speed=6 while requesting the same route. End-of-callback run bool true / engine speed request zero persists across all four; this is a **render-intent contradiction within match hold**, not just field disagreement. |
| Ground far → on-link far, then airun false while still on link | 6 | Every evaluated link callback sets jump=true and requests 4. Existing run=true remains untouched (no run setter). Two airun-false link samples per bias still request 4. Both animation flags true may be legitimate in some Animator controllers; actual blend not established. |
| Near selected marker with a retained route and wait not resumed | 10 | Five consecutive callbacks per bias request speed6, store 0, end run=false, waiting=true; no new destination/cancel request. Only first begins s1. This is a **motor-vs-wait contradiction if continued path exists**. If Unity already ended the path, motion may be absent; don't report a proven slide. |
| Exact same near/far fixture with synthetic path state permutations (hasPath, pending, outcome complete/partial/invalid) | 48 | Traces match across all 12 assigned combinations per proximity/bias. These are deliberately external labels never returned to original code; confirm executed path doesn't sample those states, not how Unity would resolve any of them. |
| Disable agent after ordinary far travel → supplied link with airun false → next admitted callback | 4 | First callback skips link query/animation, enables agent and requests prior 6; second requests 4 and sets jump=true. A one-admission stale motor window can occur if such a disabled→enabled owner situation is reached. |
| Ordinary far, one skipped callback at frame6 after changing link/hold, next admission frame10 | 6 | Skipped callback has no requests; next applies link speed4. Prior frame cadence is established; this demonstrates affected output order with stateful presentation, not timing in seconds. |
| Near → far → near → far → near, one wait remains unresumed | 10 | waiting remains 1 and original goal index remains 1 throughout. First near starts s1, later near samples do not. Yet both far callbacks send a movement request with run=true; near callbacks retain request6 and turn run=false. Thus **wait is not a movement ownership lock**; position/external displacement can alternate movement presentation before the old wait resolves. |

Representative one-bias five-callback wait history, where the marker is 2 units away from supplied x=0 and 1.5 units from x=.5:

| Frame | Supplied x | Engine speed request | Stored speed | run | wait | New destination? | New wait? |
|---:|---:|---:|---:|---:|---:|---|---|
| 10 | 0.5 | 6 | 0 | false | 1 | no | yes |
| 15 | 0 | 6 | 6 | true | 1 | yes | no |
| 20 | 0.5 | 6 | 0 | false | 1 | no | no |
| 25 | 0 | 6 | 6 | true | 1 | yes | no |
| 30 | 0.5 | 6 | 0 | false | 1 | no | no |

The displacement sequence is **supplied**, not a discovered autonomous oscillation. It shows absence of an ownership barrier, not an Android prevalence claim. The prior s1 coroutine lifetime records remain a separate issue: completion would need matched old wait/current action/lifetime identity. This replay intentionally did not resume it.

## 3. What this means for future repair design (no patch authorized)

- A policy that modifies only a speed field will not reliably change movement: commit happens before later planning writes and preliminary jump logic can overwrite them. A real movement design needs one explicit chosen action/motor authority per accepted callback; animation must derive from actual movement/ground/link state or explicitly ordered intent rather than conflicting setters.
- Treat hold, path waiting, near arrival, detour, offmesh traversal and retirement as distinct states; don't forcibly freeze a legitimate link without checking engine ownership and safe completion. Link entry may retain run by original design; check actual Animator state/controller.
- A single pending wait flag isn't a cancellation or motion lock. Coordinate with the decision/lifetime lane before using it to gate requests. Clear/replacement of stored references does not prove completion of already-owned work.
- Real map evidence is still absent: owner-node readability, markers and agent settings do not establish connectivity, path status, complete links or geometry. Do not repair route topology or assume all paths complete based on these host tests.
- The highest-value future runtime comparison is one **identified stock/normal-speed** TDM map and controller lifetime, sampled at original admitted callbacks. Correlate actual path request/result, engine velocity/displacement, stored speed, wait generation, airun, link status, Animator parameter & actual visual state. Include ordinary initial hold, known flat route, reachable near arrival, one obstacle/detour, legitimate offmesh crossing and a displaced actor while a wait remains pending. Missing capability should be reported unknown, not supplied synthetically as a runtime value. Maintain separate death/respawn/score evidence. No new phone request during this analysis phase.

**Conclusion:** the strongest additional findings concern inconsistent motor/visual admission and lack of exclusive waiting ownership, not proven defective pathfinding or a redesigned bot. Preserve the previous route-stall and target-loss findings as separate causes; do not infer all bots' stationary behavior from any single speed or animation flag.
