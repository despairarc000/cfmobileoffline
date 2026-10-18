# E1 experiment contract audit

**Subject:** E1 experiment contract only — bounded `grAI` non-arrival stationary recovery  
**Repository/branch:** `/tmp/cfmobileoffline-version3`, `version3/implementation3`  
**Audit date:** 2026-10-18  
**Scope:** `TECHNICAL_PLAN.md`, `knowledge-system/decisions/GRAI_RECOVERY_E1.md`, `knowledge-system/experiments/GRAI_RECOVERY_E1_RESULTS.md`, `implementation/native/grai_recovery_e1.json`, directly related README/instruction files, the reviewed ARM source, host test code, diagnostic replay and the E1 evidence receipt.  
**Explicit exclusions:** I did not read or modify `source-evidence/raw/`; I did not patch, build or install an APK; I did not modify implementation files. Host results below are treated as documented host evidence, not as Android runtime evidence.

## Executive verdict

**Overall conclusion — HIGH confidence within static/host scope:** The E1 contract is substantially internally consistent. It specifies a small native insertion that runs only on the original controller's non-arrival, non-pending fall-through, watches for an exactly zero NavMesh velocity while the bot is outside action/reload/off-mesh states, and periodically calls the original destination-selection routine. The documented implementation, byte guards, ARM source, host tests and evidence receipt agree on that bounded behavior.

**Overall acceptance conclusion — HIGH confidence:** The records consistently distinguish three different claims: (1) confirmed-static control-flow/byte facts, (2) host ARM replay and packaging checks with mocked Unity calls, and (3) still-pending Android/in-game acceptance. No document reviewed presents the host result or a signed archive as confirmed runtime gameplay. This is the most important contract property and is explicitly stated in `TECHNICAL_PLAN.md:5,42-58`, the decision record at `GRAI_RECOVERY_E1.md:4,32-35`, the results record at `GRAI_RECOVERY_E1_RESULTS.md:5-7,20-34`, and `implementation/native/README.md:1-7`.

**Contract-quality caveat — MEDIUM confidence:** The predicate is correct as an *insertion-point contract*, but it is not self-contained in the payload: `pathPending=false` and `remainingDistance>stoppingDistance` are guaranteed by the original control-flow path that reaches the hook, not re-tested by the payload. The documents should say this explicitly wherever they call the predicate “the E1 predicate.” The ARM source itself supports the remaining terms, while the original control-flow record supports the upstream terms.

**Acceptance-quality caveat — MEDIUM confidence:** The acceptance gate is directionally consistent but underspecified for a falsifiable runtime decision. “Resume useful movement,” “no major performance regression,” “another independent bot,” and comparable obstruction are named but not given numeric/operational thresholds. This does not contradict the experiment’s intent, but it leaves room for two reviewers to classify the same phone observation differently.

## Evidence register and interpretation rules

| Evidence path | Relevant identifiers | Evidence class used in this audit |
|---|---:|---|
| `TECHNICAL_PLAN.md` | `:5`, `:23-29`, `:31-40`, `:42-58` | Branch contract, scope, byte ranges, host gate and pending phone gate |
| `knowledge-system/decisions/GRAI_RECOVERY_E1.md` | `:4-10`, `:12-24`, `:26-35` | Decision rationale, alternatives, rollback and acceptance framing |
| `knowledge-system/experiments/GRAI_RECOVERY_E1_RESULTS.md` | `:5-18`, `:20-35` | Host result record and planned phone protocol |
| `implementation/native/grai_recovery_e1.json` | `:1-24` | Exact offsets, expected/replacement bytes, watchdog and hashes |
| `implementation/native/grai_recovery_e1.s` | `:1-67` | Reviewed ARM payload behavior; direct instruction-level predicate/effects |
| `implementation/native/README.md` | `:1-29` | Plain-language contract and implementation limits |
| `implementation/tests/test_grai_recovery.py` | `:15-30`, `:32-79`, `:81-130` | What host tests actually exercise; no game emulation |
| `implementation/tests/README.md` and `implementation/tests/AGENTS.md` | README `:1-11`; AGENTS `:1-3` | Host-test scope and explicit mocked-Unity limitations |
| `knowledge-system/evidence/diagnostics/replay_grai_movement_gate.py` | `:1-3`, `:10-18`, `:37-61` | Eight-case original replay model and its non-runtime boundary |
| `knowledge-system/experiments/GRAI_RECOVERY_E1_EVIDENCE.json` | `:6-24`, `:1247-1300` | Build identity, host replay counts, package metadata and `phone_tested=false` |
| `knowledge-system/findings/GRAI_ORIGINAL_APK_CONTROL_FLOW.md` | `:15-27`, `:29-43`, `:49-57` | Original gate ownership, generated-name caution, serialized values and boundaries |
| `knowledge-system/experiments/EXPERIMENTS_AND_ACCEPTANCE.md` | `:1-3`, `:14-34` | General evidence labels and acceptance-gate semantics |
| `implementation/termux/README.md` | `:1-3`, `:15-23` | Complete-APK/signing distinction; installation and gameplay still untested |
| `knowledge-system/NATIVE_IL2CPP_PROJECT_CONTRACT.md` | `:1-13` | Native IL2CPP, exact-build and runtime-evidence discipline |

Generated/native names such as `grAI`, `dao`, `nextfire`, `act`, `se`, `ammee`, `oves`, `kii1` and `rell` are treated as metadata labels, not original source-level truth. The stronger evidence paths are field offsets, instruction effects, resolved call sites, control-flow placement and the documented hashes. This is required by the repository rule in `AGENTS.md:37-40` and the boundary statement in `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:43-47`.

## What E1 changes

### 1. It changes one control-flow point and adds one bounded ARM payload — **HIGH**

**Derivation:** `grai_recovery_e1.json:4-24` identifies the exact original native hash, hook offset `13407528` (`0xCC9528`), 4-byte expected/replacement sequences, a 240-byte payload at `16121920` (`0xF60040`), RX-size edits at ELF offsets `100` (`0x64`) and `0x68`, and the candidate native hash. `TECHNICAL_PLAN.md:33-40` and `GRAI_RECOVERY_E1.md:12-24` restate the same hashes, ranges and rollback guards. `implementation/native/README.md:14-19` says only the hook, 240-byte padding payload and first executable LOAD sizes change.

The wording “a four-byte branch” in `TECHNICAL_PLAN.md:36` is slightly imprecise: the original bytes at the hook are `0c509ae5`, which are the displaced 4-byte load; the replacement is the branch (`c45a0aea`). The intended byte-level operation is nevertheless unambiguous from the JSON and source-reassembly test. **This is a wording defect, not a behavioral contradiction.**

### 2. It extends the original non-arrival movement fall-through; it does not create a second controller — **HIGH**

**Derivation:** The original-control-flow finding says `pathPending`, `remainingDistance`, `stoppingDistance`, `hasPath` and `velocity` are read in the original update, and that the hasPath/velocity path is behind the arrival-distance gate (`GRAI_ORIGINAL_APK_CONTROL_FLOW.md:17-19`). The decision record selects “a 240-byte ARM augmentation at the existing non-arrival branch, not a second controller” (`GRAI_RECOVERY_E1.md:6-10`). The source comment says the payload enters from `grAI.Update+0x438` with the original frame intact (`grai_recovery_e1.s:1-3`).

The payload returns to the original update at `graI.Update+0x43c` after replaying the displaced load (`grai_recovery_e1.s:61-67`). Therefore the insertion is an augmentation of the original controller, not a parallel managed controller or replacement update loop.

### 3. The operative predicate is: upstream non-pending/non-arrival, then local state gates, then exact zero velocity — **HIGH for static semantics; MEDIUM for live reachability**

The contract in `TECHNICAL_PLAN.md:25-29` and `GRAI_RECOVERY_E1.md:8-10` names:

- `pathPending=false`;
- `remainingDistance > stoppingDistance`;
- `act=false`;
- `se=false`;
- `ammee=true`;
- not traversing an off-mesh link;
- exactly zero velocity.

**Local payload derivation:** `grai_recovery_e1.s:9-17` resets the watch for `act` at `+0x24`, `se` at `+0x25`, or `ammee` false at `+0x3c`. Lines `18-21` call the off-mesh-link getter and reset for a nonzero result. Lines `23-35` fetch the velocity vector, calculate the squared magnitude, and reset unless the result compares equal to zero. This is an exact-zero test, not a tolerance/slow-drift test.

**Upstream derivation:** The payload does not itself call a path-pending getter or compare remaining/stopping distance. Those terms are supplied by the original branch location: `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:17-19` and `:23-24` state that the candidate insertion is after the non-pending, not-arrived condition. The host tests exercise pending and arrival controls (`test_grai_recovery.py:65-74`), while the diagnostic model identifies its original replay range and mocked getter map (`replay_grai_movement_gate.py:10-18`).

**Contract implication:** “Predicate” should be read as a composite control-flow predicate: **the original path must first reach the hook**, then the payload applies its local tests. Calling it a self-contained payload predicate would be inaccurate. A matched disassembly/control-flow check should remain a prerequisite whenever the hook is ported to another build.

### 4. On the first qualifying stationary frame, E1 arms a two-second deadline; after expiry it invokes original `NewDestination` and arms the next deadline — **HIGH**

**Derivation:** In `grai_recovery_e1.s:36-57`, the payload reads `Time.time`, checks the existing per-instance byte at `+0x15`, and if not armed stores `time + 2.0` at `+0x18` and sets the byte. If armed and `time <= deadline`, it returns without retry (`:39-49`). Once time is strictly beyond the deadline, it calls the original destination routine at `:47-49`, then resets the deadline to `time + 2.0` and leaves the watch armed at `:50-57`. The JSON declares `watchdog_seconds: 2.0` (`grai_recovery_e1.json:17-24`).

The host replay receipt records retry times `2.016666...` and `4.016666...` in a 5.983333-second mocked run (`GRAI_RECOVERY_E1_EVIDENCE.json:1247-1266`), matching the strict-greater-than behavior at 60 Hz. The test asserts two retries and at least two seconds between them (`test_grai_recovery.py:57-64`). The result record’s “six-second” description (`GRAI_RECOVERY_E1_RESULTS.md:13`) is a rounded description; the receipt gives the exact simulated duration.

### 5. Motion clears the watch; the retry is not a promise of path completion or movement — **HIGH**

**Derivation:** Any nonzero velocity reaches `reset_watch` in `grai_recovery_e1.s:33-35`; that path clears `dao` at `:58-60`. The motion-reset test supplies velocity for frames 90–149 and expects only one later retry (`test_grai_recovery.py:76-79`). The README explicitly says motion clears the watch and that `NewDestination` samples once without guaranteeing a complete route (`implementation/native/README.md:5-7`). The same limit appears in `TECHNICAL_PLAN.md:27-29` and `GRAI_RECOVERY_E1.md:8-10`.

Thus “retry request” and “useful movement” are intentionally different predicates. A successful host call proves only that the call was issued at the planned interval; it does not prove `SetDestination` success, path validity, displacement, or live recovery.

### 6. It reuses two existing per-bot fields and does not add persistent managed/global state — **HIGH static; MEDIUM semantic naming**

**Derivation:** The source reads/writes `+0x15` and `+0x18` (`grai_recovery_e1.s:39-56`), and the records identify these as the existing per-bot wander scheduler (`TECHNICAL_PLAN.md:27`; `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:31-43`). The source comment says no managed allocation or new object fields (`grai_recovery_e1.s:1-3`). The decision explicitly rejects a global side table and a second controller (`GRAI_RECOVERY_E1.md:26-30`).

The field labels `dao` and `nextfire` are generated/native metadata labels; the conclusion rests on observed offsets, writes and mapped ownership rather than names. The remaining semantic risk is documented: timer age can survive pending/death transitions and cause an immediate first retry after return to roaming (`GRAI_RECOVERY_E1.md:30`).

## What E1 does not change

### Directly excluded behaviors — **HIGH static scope**

1. **No complete NavMesh/path-recovery algorithm.** E1 calls the original `NewDestination`; it does not validate a complete path, inspect `SetDestination`’s result, search alternate destinations or recover pending timeouts (`TECHNICAL_PLAN.md:27-29`; `GRAI_RECOVERY_E1.md:8-10`).
2. **No slow-drift recovery.** The payload requires exact zero squared velocity (`grai_recovery_e1.s:23-35`); slow nonzero drift resets the watch.
3. **No retry during pending, arrival, action, shooting/reload, or off-mesh traversal.** Pending/arrival are upstream controls; `act`, `se`, `ammee` and off-mesh exclusions are in `grai_recovery_e1.s:9-21`. The host controls cover action, reload-ready, off-link, pending and arrival cases (`test_grai_recovery.py:65-74`).
4. **No target memory, cover, tactical choice, personality, teamwork, search, or target-loss policy.** The plan explicitly defers these (`TECHNICAL_PLAN.md:25-29,60-64`; `GRAI_RECOVERY_E1.md:8-10,28-35`).
5. **No new weapon cadence, damage, death, respawn, aiming, or direct animation implementation.** E1’s payload only gates movement recovery and calls the existing destination routine. The control-flow findings map shot/reload/death owners separately and say E1 excludes or preserves them (`GRAI_ORIGINAL_APK_CONTROL_FLOW.md:21-24,31-43`).
6. **No asset/prefab edit.** The native JSON has only native hook/payload/ELF-size edits (`grai_recovery_e1.json:5-24`); the plan says the three changed ranges are the only native changes (`TECHNICAL_PLAN.md:36`).
7. **No loose-library installation.** A complete rebuilt/signed APK is the installable artifact; the native README and Termux README explicitly prohibit treating a loose `.so` as installable (`implementation/native/README.md:21-29`; `implementation/termux/README.md:15-23`).
8. **No claim of guaranteed movement.** A retry can produce no progress or an invalid/rejected route; the contract deliberately bounds retry frequency, not total attempts or eventual movement (`TECHNICAL_PLAN.md:27-29`; `GRAI_RECOVERY_E1_RESULTS.md:30-34`).

### Runtime invariants that are intended, but not yet established — **MEDIUM/HIGH distinction**

The exact changed-byte scope and register/stack preservation are high-confidence static/host properties: `TECHNICAL_PLAN.md:36-40`, `implementation/native/README.md:17-19`, and `test_grai_recovery.py:96-125`. However, “combat, damage, aiming, weapons, animation and ordinary movement are preserved” is only a **candidate invariant**, not a confirmed runtime result. The payload’s direct code scope supports the intention; an actual device run is required to establish no indirect effects through the reused timer, destination routine, transition state, or engine behavior.

The absence of an ARM unwind entry is explicitly a device risk (`TECHNICAL_PLAN.md:38-40`; `GRAI_RECOVERY_E1.md:20-22`). Therefore exception/unwind safety is not part of what E1 has proven not to change.

## Host evidence versus Android acceptance

### What the host gate establishes — **HIGH within host scope**

The documented host suite has 11 passed tests (`GRAI_RECOVERY_E1_RESULTS.md:9-18`; `GRAI_RECOVERY_E1_EVIDENCE.json:1268-1272`). The test code shows the scope precisely:

- exact input hash, byte guards, refusal and rollback (`test_grai_recovery.py:15-36`);
- exact source-to-payload assembly (`:38-45`);
- RX segment coverage and no overlap (`:46-55`);
- original-versus-candidate stationary-far replay and timing (`:57-64`);
- action/path/link exclusions and unchanged arrival/pending controls (`:65-74`);
- motion reset (`:76-79`);
- APK input/output refusal (`:81-94`);
- register/VFP/stack preservation under mocked callee clobbering (`:96-125`);
- bounded distant-no-path behavior (`:127-130`).

The evidence receipt reports two candidate retries in the mocked stationary-far scenario and zero original retries (`GRAI_RECOVERY_E1_RESULTS.md:11-13`; `GRAI_RECOVERY_E1_EVIDENCE.json:1247-1266`). These are real ARM-byte/control-flow and tooling results with mocked calls, not a NavMesh, Android, physics or complete-game simulation. That boundary is explicit in `implementation/tests/AGENTS.md:1-3`, `implementation/tests/README.md:9-11`, and `replay_grai_movement_gate.py:1-3`.

### What has not been accepted — **HIGH**

No Android install, live `grAI` trace, in-game movement improvement, frame-time measurement, crash/respawn test or phone acceptance is recorded (`GRAI_RECOVERY_E1_RESULTS.md:20-22`). The unsigned and signed archives are packaging smoke tests only; both receipt entries have `phone_tested:false` and `install_action:"none"` (`GRAI_RECOVERY_E1_EVIDENCE.json:1273-1300`). The signed smoke test used a local verification-only key, while the phone workflow requires the user’s existing compatible key (`GRAI_RECOVERY_E1_RESULTS.md:24-32`; `implementation/termux/README.md:13-23`). This is consistent, not a hidden acceptance claim.

## Internal consistency audit

### Consistent elements — **HIGH**

1. **Predicate and source agree when control-flow context is included.** The plan/decision predicate’s local terms exactly match the payload checks; upstream pending/non-arrival terms match the documented original insertion path.
2. **Timing claims agree.** The declared 2.0 seconds, ARM `time + 2.0` logic, test assertions and receipt times agree. The first observed retry is one 60-Hz frame after 2 seconds because the comparison is strict; no contradiction is present.
3. **Exclusion claims agree.** Source gates, host controls, README prose and phone protocol all exclude action/reload/pending/off-mesh cases from recovery and retain them as regression controls.
4. **“No route guarantee” agrees with acceptance requiring movement.** E1 is allowed to issue a retry without claiming success; the phone gate correctly asks whether the retry results in useful movement and says to reject if it does not (`GRAI_RECOVERY_E1_RESULTS.md:30-34`).
5. **Host-versus-runtime labels agree everywhere.** Technical plan, decision, results, native README, tests README and evidence JSON all state that Android acceptance is pending.
6. **Byte contract agrees.** JSON offsets/hashes, plan ranges, source assembly hash and host source-reassembly test all describe the same candidate (`grai_recovery_e1.json:3-24`; `test_grai_recovery.py:38-45`).

### Contradictions or contract weaknesses

#### A. Predicate terms are partly implicit — **MEDIUM**

The plan and decision list `pathPending=false` and `remainingDistance>stoppingDistance` as if they were payload conditions (`TECHNICAL_PLAN.md:27`; `GRAI_RECOVERY_E1.md:8`). The source payload does not read either property (`grai_recovery_e1.s:1-67`); they are inherited from the original branch location. This is not a behavioral contradiction for the verified build, because the original control-flow evidence places the hook on that fall-through (`GRAI_ORIGINAL_APK_CONTROL_FLOW.md:17-19,23-24`) and host tests cover pending/arrival controls (`test_grai_recovery.py:65-74`). It is a portability/auditability weakness: a future hook relocation could silently invalidate those two terms unless the upstream proof is repeated.

**Recommended contract wording:** “E1 enters only from the original `pathPending=false` and `remainingDistance>stoppingDistance` fall-through; within that path, the payload additionally requires …”

#### B. Acceptance is not operationally thresholded — **MEDIUM**

The phone protocol asks whether the bot “resume[s] useful movement” and requires no “major performance regression” (`TECHNICAL_PLAN.md:54-58`; `GRAI_RECOVERY_E1_RESULTS.md:28-34`) but does not define a minimum displacement, number of repeated runs, maximum retry flood, frame-time delta, or observation window beyond “fixed duration.” The records do provide a qualitative falsifier list and require repeated runs/negative controls, so this is an underspecification rather than a logical contradiction.

#### C. Recovery versus non-regression controls should be explicitly separated — **MEDIUM**

The acceptance list includes combat, reload, target loss and death/respawn (`TECHNICAL_PLAN.md:56`; `GRAI_RECOVERY_E1_RESULTS.md:31`). E1 intentionally does **not** recover during active combat/reload/off-mesh states. The coherent reading is: recovery is tested in the stationary non-combat roaming scenario; these other states are regression/transition controls. The documents imply this, but a table labeling each as “recovery target” or “non-regression control” would remove ambiguity.

#### D. Runtime preservation is asserted as an expectation, not an achieved result — **HIGH that status is documented; MEDIUM for the invariant**

The plan says combat/reload/death and ordinary movement must remain normal, but the results explicitly say no phone test exists. Therefore the acceptance criterion is pending, not satisfied. Any sentence read as “preserved” must be interpreted as “not directly changed by the patch design,” not “observed unchanged in the game.”

#### E. The field role is an inference bounded by ownership mapping — **MEDIUM**

The records call `+0x15/+0x18` a wander scheduler and say they are not fire cooldown fields (`GRAI_ORIGINAL_APK_CONTROL_FLOW.md:31-43`; `implementation/native/README.md:7`). This is supported by mapped native writes/coroutines, but generated names are not source semantics and external references have not been exhaustively eliminated (`GRAI_ORIGINAL_APK_CONTROL_FLOW.md:43`). Transition tests are therefore required, especially death/respawn and target loss. This is a known boundary, not a direct contradiction.

## Explicit unknowns

1. Whether the selected offline mode creates live `grAI` instances and reaches this exact update path; serialized prefab/manager references are static evidence, not a live instance trace (`GRAI_ORIGINAL_APK_CONTROL_FLOW.md:26-27`).
2. Whether the observed user stall is actually an exactly-zero-velocity, non-arrived, non-pending state rather than deliberate stopping, a pending path, slow drift, off-mesh traversal, or another controller.
3. Whether each `NewDestination` call produces a valid, complete, reachable route and whether `SetDestination` succeeds; E1 does not inspect the result.
4. Whether the reused deadline is stale after pending, target-loss, death or respawn transitions and whether that causes an undesirable immediate retry; the decision explicitly flags this risk (`GRAI_RECOVERY_E1.md:30`).
5. Actual device crash/unwind behavior for the padding payload, including any exception/unwind interaction (`GRAI_RECOVERY_E1.md:20-22`).
6. Actual frame-time, allocation and battery/performance impact on the target Android device.
7. Whether non-E1 movement, animation, body/muzzle alignment, combat, reload, damage and respawn remain behaviorally unchanged in the selected mode.
8. Whether a retry improves displacement rather than merely increasing destination requests; host mocks cannot answer this.
9. Whether the local verification-only signing key is installation-compatible; the workflow says it is not the phone deliverable.
10. The semantics of any unusual floating-point values (NaN/infinity) or engine-specific velocity/path states not covered by the documented controls. The diagnostic includes an infinity/unknown-distance case, but that remains mocked branch evidence (`replay_grai_movement_gate.py:46-61`; receipt around `GRAI_RECOVERY_E1_EVIDENCE.json:1230-1245`).

## Falsifiable next tests

Each test below has an observable pass/fail outcome and stays within the documented E1 scope.

1. **Matched baseline and candidate stationary-far test — HIGH priority.** In the same mode/map/weapon/difficulty/bot-count and comparable spawn/obstruction, record the original for a fixed window, then run the complete signed candidate through a signing-compatible, data-preserving path. Select a bot that is visibly roaming, short of its goal, outside attack/reload/link traversal. Pass only if repeated candidate runs show a new destination followed by measurable useful displacement/progress, while the original baseline does not. A retry with no movement is a failure, exactly as `GRAI_RECOVERY_E1_RESULTS.md:28-34` requires.
2. **Repeatability and bounded cadence — HIGH priority.** Run at least three comparable candidate trials and record retry timestamps if telemetry is available; otherwise record video plus event times. Falsify E1 if retries occur more often than the intended approximately two-second minimum, flood the update loop, or vary unpredictably in equivalent conditions. The host prediction is one request just after each two-second deadline, not a promise of movement.
3. **Predicate negative controls — HIGH priority.** Separately observe pending path, arrived bot, nonzero/slow-drift velocity, off-mesh traversal, active `act`, active `se`, and `ammee=false`. Pass only if E1 does not issue its recovery request in each excluded state and does not suppress the original behavior. The host controls already predict this, but only a device run can detect wrapper/ABI/runtime divergence.
4. **Transition/field-reuse test — HIGH priority.** Exercise target loss, return to roaming, death, respawn and reload before/after a stationary stall. Record whether the first post-transition retry is immediate, delayed, duplicated or stuck. Reject/revise E1 if aged `dao/nextfire` state causes wrong-mode requests, repeated invalid destinations, or a persistent stall. This directly tests the known risk in `GRAI_RECOVERY_E1.md:30`.
5. **Route-result test — HIGH priority.** For each candidate retry, correlate the request with actual path status, `hasPath`, remaining distance and velocity/progress. Falsify the stronger interpretation “E1 recovers navigation” if requests are issued but no valid path or movement follows. The contract should then remain described as bounded reselection, not path recovery.
6. **Unrelated-behavior regression test — HIGH priority.** Compare normal unobstructed movement, an independent second bot, active combat, reload, target loss and death/respawn under original and candidate. Pass only with no material behavior regression; these are non-regression controls, not E1 recovery targets. Include a wrong-mode/no-live-`grAI` check.
7. **Crash and performance test — HIGH priority.** Exercise a complete match or fixed-duration comparable sample and record crashes, load failures, frame-time/performance and bot-count behavior. Reject on crash, native-load failure, unacceptable frame-time regression or visible flooding, consistent with `TECHNICAL_PLAN.md:56-58`.
8. **Rollback test — HIGH priority.** Preserve the original complete APK and a signing-compatible known-good path; if any phone criterion fails, restore without uninstalling or overwriting the original. Verify the restored APK/native identity. This tests the operational acceptance/rollback contract, not gameplay.

## Final audit determination

**E1 changes:** one guarded native hook plus a 240-byte ARM payload and RX-segment-size metadata; behaviorally, a two-second, exact-zero-velocity pre-arrival destination retry on the original `grAI.Update` fall-through, using existing per-bot timer storage and original `NewDestination`.

**E1 does not change by design:** the original action/combat/reload/death ownership, weapon cadence, direct damage/aiming/animation logic, asset payloads, complete-path selection, target memory, tactics, personality, teamwork or a parallel controller. These are design/static-scope conclusions, not all runtime-proven invariants.

**Predicate consistency:** **YES, with one documentation clarification.** The local predicate matches the ARM payload; pending and non-arrival are positional preconditions inherited from the original branch and should be labeled as such.

**Acceptance consistency:** **YES as a staged contract, not yet satisfied.** Host results satisfy only the host gate. Android acceptance remains pending and is correctly marked so. The acceptance language should be made more operational (minimum useful displacement/progress, repetitions, cadence/flood threshold and performance threshold) before a device result is adjudicated.

**Bottom line:** The experiment is a coherent, bounded host-verified laboratory candidate. It is not evidence of live adaptive AI or confirmed in-game recovery until the matched phone tests above pass and are recorded with build identity, scenario controls, observed results and rollback status.
