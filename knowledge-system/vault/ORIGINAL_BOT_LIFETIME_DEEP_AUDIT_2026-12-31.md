# Original bot lifetime deep audit — retained actors and contact/rebirth boundaries

**Analysis only; no game modifications, no new APK, no actual Android trial.** This extends the [match/lifecycle atlas](ORIGINAL_MATCH_LIFECYCLE_ATLAS_2026-12-31.md) and [controller atlas](ORIGINAL_CONTROLLER_MECHANICS_2026-12-31.md). It does not re-run the previous team guard candidate experiments or claim that they fix melee/FFA. User asked to analyze AI; the actual death/respawn candidates remain held at their separate commits.

## Source and evidence boundaries

Original owner build: APK SHA-256 `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`; native `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`; metadata `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`. Archived original [b2a9ec0][base] ARM32; full input identity established by earlier evidence, new work fetches only bounded RX ranges in the owner's authorized repository. Generated metadata is not original C#. Names/offsets only when supported by [catalog][cat] and actual instructions.

- **CS**: static original instruction/field/control flow. **H**: bounded original-code execution with explicit fixture engine stubs. **U**: user observation. **?**: unknown/unexercised or alternative hypothesis. No measured prevalence or real collision/callback/scheduler semantics asserted.
- User reported unchanged signed control playable and later explicitly reported **“The zero speed worked”** for the temporary stationary diagnostic. This is the sole conspicuous later movement confirmation, not a death, spawn, cleanup, timing, or cross-mode validation. The stationary diagnostic intentionally changed movement and cannot serve as an unchanged baseline for these questions.
- Previous team death candidate [c342c3e][death] is **HOLD**: [independent QA][qa] identified ended/unknown TD.kes scope discrepancy in 12/12 cases. Team spawn guard [f3e94fe][spawn] remains held, no combined package, no device proof. Its prior 624 paired host results and QA are not counted here. Original team's cleanup request followed by remaining ordinary path inside GRais.Updates, possible skipped qings window, provisional witness ABI/reuse defect and prior synthetic late-round counterexamples are already documented and were not repeated.

## 1. New FFA finding — final marker excluded at initial and replacement selection

**CS:** In FFA, GR.Start populates each grAI.root+0x70 from GR.roots+0x14 (0xd15eac); it selects spawn index using `Random.Range(0, roots.Count-1)` at 0xd15c60–70, but uses `Random.Range(0, rl.Length)` for original character prefab choice at 0xd15c88–94. Root marker selection and prefab selection are separate. The grAI.oves **state 1** branch at 0xceb124–134 reads grAI.root's count, subtracts one, and passes the result as the exclusive integer upper bound. It indexes the selected list entry at 0xceb15c–164. For positive list size >=2, this makes the last marker unreachable through that stock draw. Count=1 supplies (0,0); zero size, stale/malformed list and real marker registry identities are not exercised.

**H (new 32 histories)**: executed original oves state 1 then state 2 at two load biases, sweeping complete deterministic return support for integer RNG contract (Unity integer overload max exclusive, equal bounds return same value). The original marker-selection index was read through original Transform getter/setter-shaped calls after its list lookup. The RNG engine itself is mocked; exact argument bounds and resultant selected position are tested. Distinct actor remains byte-identical.

| Valid root list size | Selected indices under all possible returns | Excluded index |
|---:|---|---:|
| 1 | 0 | none |
| 2 | 0 | 1 |
| 3 | 0,1 | 2 |
| 10 | 0–8 | 9 |

**Meaning:** Static+host evidence establishes an original **coverage error in the FFA spawn-selection range**, not demonstrated Android spawn fairness, observed population loss or absence of other selection routes. The startup code has the same off-by-one static expression (no separate GR.Start replay here), independent of how many actors it actually creates. Team TD uses different side marker/slot logic and this must not be applied to it.

## 2. New FFA finding — retained-object revival is partial reset

**CS + H:** FFA grAI.oves owns a same-object lifecycle; original state1 clears `zhu+0x54`, `act+0x24`, requests relocation, yields ~0.1s (0xceb0d8/dc and 0xceb278), then state2 requests re-enable of agent/animation/collider, sets `over+0x26=0`, HP+0x44=100 (0xceb08c/98). It does **not** reset every controller field. Both states were executed in each of the 32 histories. The fixture seeded prior values for `se+0x25`, `ammee+0x3c`, `amme+0x2c`, `was+0x55`, `tou+0x27`, `sde+0x40`, `enemy+0x60`; all stayed as supplied through both original revival states, while act/zhu cleared and HP/over reinitialized. Do not infer that retained values are automatically wrong; game deliberately retains this object and some fields may be preserved by design.

The genuinely separate problem is **old callback authority**. A supplied earlier grAI.rell iterator in state1 executed after same-pointer rebirth, without HP/life/mode checks in that continuation. It requested original animation completion, read current clone's item capacity, wrote `se=0`, `amme=capacity`, `ammee=1` (0xceb46c–478). Across 32 histories it modified the retained actor after its health reset, left HP unchanged, and did not modify a distinct second actor. No new action/weapon behavior or firing policy was executed or changed. Original scheduler may deliver the wait before revival in normal play; this experiment explicitly delivers it later to demonstrate dependency on cancellation/ordering. No proof that a stale completion occurs on Android or that a particular visual bug arises from it. A canceled or unavailable completion is not quiescence proof. A valid alternate retained-object lifecycle can keep state, but old work must not be silently promoted to current-life authority.

**Attribution boundary:** Original grsethp.shp at 0xccadec reads current grAI.hp and returns without ordinary hit accounting if nonpositive (0xccae40–48); for admitted live hits it writes was+0x55 and other attribution info, then stores attacker object (0xccae5c–ccaeef0). Thus a later **ordinary admitted** hit can replace preserved old metadata. The alternate grAI.shp writes without the same gate but has no verified original caller in the filtered catalog. Retained `was` alone is not proof of wrong next-life credited death. One must identify the actual final damage/reaction route, actor life and score event rather than clear all data arbitrarily.

## 3. New melee finding — overlapping contact callbacks have no life ownership

This is **sa4 only**, dai + AIHPs float health, not the previous team AIHP integer health/TD replacement system.

**CS:** dai.OnTriggerEnter (0x9f2fcc) compares a tag (`dus` literal in C) and clears du+0x55 on a match at 0x9f3068. OnTriggerStay 0x9f3084 uses matching tag and du==0 to set du=1 and request dus at 0x9f3170–80. It does not inspect HP, fus/death latch, round or mode in that admission. dus.MoveNext 0xce6b48 first yields 1.5 scaled seconds; on state1 it reads current dai.hp pointer+0x30, subtracts 15.0 from AIHPs.hp+0xC, and clears du (0xce6c10–20). Neither admission nor resume preserves an authenticated life, original contact epoch or old health-object identity. Names and callbacks are source-mapped; actual live environmental trigger objects and contact delivery still require scene evidence.

### Eight original-code overlap histories (H)

Both health 0 and 100, fus clear or set, both biases. Mismatching tags do not start callback or release du; same-contact Stay while du set is correctly blocked. Matching Enter repeated during an outstanding callback resets du, next Stay admits another. The first pending callback's completion unconditionally clears du while the second still waits. A third Stay can then admit another. With all three callbacks explicitly delivered, HP changes by the original three 15-point decrements; separate surviving actor's HP remains 100. This is a **re-entry/overlap counterexample in the stock admission/completion rule**, not measured frequency, a claim that all maps use the trigger, or proof real players experience triple damage.

### Eight each of before-rebirth, after-rebirth and canceled histories (H)

Original dai.fuset's initial stage (0xce6cb4) increments one of dz's side counters based on the original GRd comparator (0xce705c), requests presentation/component disable, clears run+0x36 (0xce7158), selects marker and yields 2.0 scaled seconds (0xce7198). State1 requests relocation and component re-enable, sets HP=100, clears fus+0x34 (0xce6fa8/b0), restores related presentation/effect objects. **The same actor and health owner remain. Initial and resumed stages actually executed** at both biases with matching/nonmatching GRd-comparator fixtures and hp 0/-10. Each had one original score increment through the fuset start/finish pair; surviving independent actor unchanged.

During a pending 2s retirement the original Stay path admits a matching contact even with HP<=0/fus==1. We explicitly deliver dus before revival or after revival (e.g. if a valid Stay arrives one second into a 2s retirement, its nominal 1.5s deadline is after revival; actual collision delivery remains unestablished). Outcomes:

| Supplied schedule | Final current-life HP | Other observations |
|---|---:|---|
| dus completion before original fuset state1 | 100 | Old decrement overwritten by original reset; score unchanged by revival |
| dus completion after original fuset state1 | 85 | Old contact effect acts on revived live HP; score unchanged |
| dus not delivered/canceled | 100 | du remains 1; three matching Stay probes blocked until a matching Enter releases it |

This is a conditional **same-object lifetime conflict** in the source-supported host schedule; not evidence of actual spawn HP on a phone. Real contact overlap after death, Unity cancellation, map triggers and effect intent remain unknown. Existing team death guard cannot fix or certify this independent path.

### Conditional corpse movement admission (H)

Separate dai.Update samples frameCount divisible by eight. It admits fuset once on HP<=0/fus clear, but after the death branch it uses run+0x36 to control voluntary movement regardless of already-set fus at 0x9f2004–90. Four supplied inconsistent (HP -1 or 0, fus1, run1, sampled frame) state checks enabled the agent and requested nonzero speed, even though the actor was latched dead. Twenty-eight controls (12 admitted frame, 16 skipped-frame) followed the exact run/frame branch. **Normal fuset entry actually clears run.** We did not establish the inconsistent state on a real phone, nor execute an action-side writer in these tests. Do not call this a commonly occurring stock bug or rewrite the movement state based on this alone.

## 4. Team spawn initialization and round survivor boundaries (CS only, no duplicate test)

The current [team architecture](TEAM_BOT_BEHAVIOR_2026-12-31.md) already documents qings sampling, Destroy request and continued original decision path. The old host candidate tested 624 original/candidate retirement scenarios. No additional replays of those cases here.

New read-only clarification on **actual birth authority**: TD.grss/blss bind AIHP.id+0x18 and tags, GRais.stag/lutag/roster id, fus/ites and related fields (0x4fb098, 0x4fb1b0/1dc; 0x4fb350,0x4fb468/494). AIHP.Start (0x77dcf0) separately locates the named TD object (0x77de0c) then stores its component in AIHP.td+0x20 (0x77de34), caches Animator/products (0x77de68, e9c, ed0), but neither that body nor its constructor 0x77e300 resets hp/over. Both reviewed binder bodies do not write those two fields on AIHP either. Initial state must be supplied by serialized prefab/default instance initialization or some other writer; no saved HP/over value census exists in audited controller defaults. This **does not** establish a broken initial spawn; it is why copying a retired actor or making a pool without proving original initialization is unsafe. Separate named scene-manager resolution and caller ownership must match actual new life. Existing binder provisional witness ABI issue was already identified; do not reuse its ledger.

## 5. Contract and next research directions

| Scope | Need to prove before considering a change |
|---|---|
| Team respawn/elimination | Exact mode/jm and manager identities; original fresh serialized health; retirement requests distinct from removal; survival and no old-life accounting across round reset; current result latch basis. Previous death candidate scope hold remains. |
| FFA retained rebirth | Owner exact root list and distinct marker/actor identities; initial and post-rebirth eligible marker set; lifetime-tagged async completions and actual old/reborn response/score owner. Don't treat persisted state alone as bug. |
| Melee retained rebirth | Actual scene trigger-tag/component joins; whether collider callbacks continue during death or after reactivation; ordered contact admission, pending effect, score, health reset, and observed motion; distinguish canceled and delivered waits. |
| Other modes | Region/actor ownership and original lifecycle per family; do not extrapolate dai/grAI fields, cues or controller assumptions to any of sa0/5/6/2/9/unreported3. |

The newly demonstrated stock FFA marker exclusion and melee contact/lifetime conflict are higher-priority focused questions than another repeat of team death guard tests. Verify original scene/marker identities, actual callback ordering and fresh life before proposing improvements; no artificial life history or pointer token accepted as observed evidence. Preserve nonaffected actors, stock scoring, lifecycle, mode rules and original owner-local control. No source behavior edited in this wave.

## 6. Reproducibility

[Read-only authored replay](https://github.com/despairarc000/cfmobileoffline/blob/acb9c517f85c1f8e3311b258a796f98cfb8fbe01/knowledge-system/evidence/diagnostics/replay_original_retained_lifetimes_2026_12_31.py) and [receipt](../evidence/manifests/ORIGINAL_RETAINED_LIFETIME_REPLAY_2026-12-31.json). In a local authorized environment with Python 3, Unicorn 2.1.x and Capstone 5.x, `python3 -B replay_original_retained_lifetimes_2026_12_31.py --elf /path/to/exact/authorized/libil2cpp.so`. Or supply exact pinned-window base64 JSON keyed by names from the embedded WINDOWS list with `--input-stdin`. Reads source only (full input option verifies native SHA/length by per-window check), no game/patch generation or system modifications. No original bytes committed.

The run used exact archive byte ranges and verified all seven window lengths and hashes. Initialized metadata literal cells, GameObject/component/transform identities, clock, RNG return contract, animator/UI, waits, coroutine request and scheduling were explicitly substituted. Contact and score field writes, state logic and iterator bodies are original A32. No physics computation, engine integration or callback delivery guaranteed. FFA state0 is not executed; retained-birth state1 and 2 are. Melee Update positive branch decision/presentation callbacks are call-boundary mocks, not tested AI actions. Starting new genuine logical lives is a model interpretation backed by original health reset, not a verified instance generation field. Counts: 96 distinct histories and controls, two load biases, deterministic second replay exactly matched; repeated replay is not extra unique evidence.

[base]: https://github.com/despairarc000/cfmobileoffline/tree/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f
[cat]: https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/vault/OFFLINE_AI_FUNCTION_CATALOG.json
[death]: https://github.com/despairarc000/cfmobileoffline/commit/c342c3e10d576f370d0757e0d8d750069b3e9f3e
[qa]: https://github.com/despairarc000/cfmobileoffline/commit/5d0a19a9c1b9dad053cc4f140f4e66fdf58daaa6
[spawn]: https://github.com/despairarc000/cfmobileoffline/commit/f3e94fe119c63a3f72dfd44dc4bb66cc9f342f49
