# Round 2 synthesis — E1 recovery, control flow, assets, lifecycle, and next validation

**Repository:** `/tmp/cfmobileoffline-version3`  
**Branch/build context:** `version3/implementation3`, `CrossFire_Mobile_Offline_9.99_`  
**Date:** 2026-10-18  
**Status:** synthesis of all successful `round2-*.md` audits plus the current `TECHNICAL_PLAN.md`, E1 decision/results, native patch/build/test files, `manusresearch/README.md`, and the existing master report.

> **Bottom line:** E1 is a coherent, exact-build, host-verified ARM laboratory candidate. It is **not** Android acceptance, live gameplay evidence, or proof that a bot moved better. The next safe decision is a matched original-versus-candidate phone experiment only after artifact/signature preflight and a live-controller/baseline check.

## 1. Evidence vocabulary and scope

The synthesis keeps four evidence classes separate:

- **Confirmed-static:** bytes, hashes, instruction effects, generated metadata, archive structure, or documented repository facts. It proves what the artifact or analysis says, not what a live match does.
- **Host-verified:** execution of Python/Keystone/Unicorn/ELF/ZIP tooling or mocked ARM/Unity calls on the host. It proves the modeled/tool behavior only.
- **User-observation:** visible phone behavior or notes from a controlled run. The reviewed records contain no new phone observation.
- **Inferred/proposed:** a reasoned interpretation or future protocol/design. It is not an implementation or runtime result.

Confidence means confidence in the narrowly stated claim, not confidence that the game works as desired:

- **HIGH:** directly shown by bytes, source, hashes, or a narrow host assertion.
- **MEDIUM:** coherent cross-source derivation with generated-name, ABI, provenance, or runtime assumptions.
- **LOW/UNKNOWN:** missing runtime, loader, asset, lifecycle, or reproducibility evidence.

No reviewed document records an Android install, live trace, useful movement, performance measurement, crash test, or respawn acceptance. Therefore this report makes **no phone-gameplay success claim**.

## 2. What E1 actually proves

### 2.1 Exact native transformation

**Claim — HIGH, confirmed-static:** E1 changes exactly three non-overlapping native ranges in the pinned native build: the 4-byte hook at `0xCC9528`, the 240-byte payload at `0xF60040`, and the two 4-byte RX `PT_LOAD` size words represented by the 8-byte range at `0x64/0x68`.

**Derivation:** `grai_recovery_e1.json` declares the original hash `ed5b5105…5408e`, candidate hash `446fca22…71bdc`, offsets, expected/replacement bytes, and payload size 240. The patcher checks the complete input hash, direction-specific expected bytes, bounds, equal lengths, overlap, and complete output hash. Independent byte arithmetic in `round2-02` confirms the ranges fit the recorded 16,776,768-byte original and are pairwise disjoint.

**Wording correction — HIGH:** the plan’s phrase “a four-byte branch” is imprecise. The original hook bytes `0c509ae5` are the displaced `ldr r5,[sl,#0x0c]`; the replacement `c45a0aea` is the branch to the payload. This is a documentation defect, not a demonstrated behavioral contradiction.

### 2.2 ARM control flow and payload behavior

**Claim — HIGH, confirmed-static/host-verified:** the replacement branch reaches the payload, the payload performs the documented local gates and timer logic, replays the displaced load, and branches back to `0xCC952C`.

**Derivation:** decoded ARM branch arithmetic gives hook `0xCC9528 -> 0xF60040` and payload resume `0xF6012C -> 0xCC952C`. The checked-in assembly reassembles to the declared replacement bytes and has the declared assembly hash. The final instructions restore the frame, execute `ldr r5,[sl,#0x0c]`, and resume after the overwritten instruction. The Unicorn test reaches the resume address and checks modeled register/stack results under mocked callee clobbers.

**Claim — HIGH, confirmed-static:** E1’s complete predicate is composite, not wholly payload-local:

1. the original `Update` path must already have `pathPending=false` and `remainingDistance>stoppingDistance`;
2. the payload then requires `act=false`, `se=false`, `ammee=true`;
3. `isOnOffMeshLink` must be false;
4. velocity squared magnitude must compare exactly equal to zero;
5. an existing per-bot deadline is armed and, after strict expiry, original `NewDestination` is called; motion clears the watch.

**Derivation:** upstream arrival/pending control flow is in the original `Update` analysis; the ARM source directly checks the local state, off-mesh, velocity, timer, and `NewDestination` call. The host receipt reports candidate retries at approximately `2.0167s` and `4.0167s` in a 60-Hz, six-second mock.

**Claim — HIGH:** E1 is bounded destination reselection, not complete path recovery. It calls the original one-sample `NewDestination`; it does not inspect `SetDestination`’s result, `pathStatus`, route completeness, displacement, or progress. It also does not handle pending timeouts, slow drift, deliberate stops, memory/search, cover, tactics, personalities, teamwork, or asset edits.

**Derivation:** the source only calls the existing destination routine; the plan and native README explicitly state the no-route-guarantee boundary.

### 2.3 What host evidence proves

**Claim — HIGH, host-verified:** the 11 test methods establish a narrow host contract: exact-build apply/rollback/refusal, source-to-payload reassembly, limited RX containment, modeled ARM register/stack behavior, mocked original-versus-candidate branch behavior, timer spacing/reset, selected action/path/link exclusions, and APK input/output refusal.

**Derivation:** `test_grai_recovery.py` enumerates those assertions; the evidence receipt records 11 passed methods. The diagnostic explicitly flat-maps bytes and mocks Unity calls. The suite does not emulate an Android loader, NavMesh, scene, Animator, physics, real Unity wrappers, or route success.

**Claim — HIGH:** “11 tests passed” means 11 host test methods passed under the exact input; it does not mean 11 independent runtime safeguards passed. Retry-count tests overlap, pending controls overlap, and the ABI test uses deliberate mocks.

**Claim — HIGH:** the recorded complete APK build/sign result is host packaging evidence only. The signed smoke artifact used a local verification-only key, `phone_tested=false`, and `install_action=none`. `jarsigner` verification is not Android installer/update acceptance.

## 3. Safety, ABI, APK, and test weaknesses

### 3.1 Native patch guard weaknesses

**Claim — HIGH concern / MEDIUM practical impact:** the patcher is strongly exact-build guarded but is not a self-validating ELF patcher.

**Derivation:** it does not independently validate JSON schema/types, enforce `payload.size`, inspect ELF class/machine/program headers/permissions, validate section mappings, derive branch targets, or bind the assembly hash to the patch at transform time. The adjacent JSON is a trusted specification rather than a signed/independently cross-checked trust root.

**Claim — MEDIUM:** final output publication is not atomic. The patcher writes directly to the final exclusive path after transforming in memory; a write or `fsync` failure can leave a partial artifact, and it does not fsync the parent directory.

**Derivation:** `patch_grai_recovery.py` uses `open('xb')`, writes, flushes, and fsyncs without temporary-file publication or failure cleanup. The APK builder has a sibling temporary file and cleanup, but final publication still deserves failure-injection testing.

### 3.2 ARM ABI and loader weaknesses

**Claim — HIGH for explicit behavior, MEDIUM for ABI safety:** the payload explicitly saves `r0-r9`, `r12`, `lr`, and `d0-d7`, keeps the shown call boundaries 8-byte aligned, and leaves `r10/r11` untouched. It does **not** explicitly preserve `r10/sl`, `r11/fp`, `d8-d15`, APSR, or FPSCR.

**Derivation:** the assembly’s `push/vpush` set and `vcmp/vmrs` instructions are direct. AAPCS callee-saved assumptions make the design plausible, and the host harness clobbers selected caller-saved registers/VFP values, but it does not test all status/nonvolatile state or real Unity callees. The plan’s broad phrase “preserves general/VFP registers” must be narrowed to the explicit saved set plus ABI assumptions.

**Claim — MEDIUM:** observed call shapes are internally coherent for ARM32 soft-float: velocity uses a caller-provided buffer, `Time.time` returns through `r0`, and `NewDestination` receives the existing instance shape. The semantic identity of zero hidden IL2CPP/context arguments remains inferred.

**Derivation:** payload setup matches nearby original call sites and the reviewed method body, but no device trace or recovered source signature proves every wrapper contract.

**Claim — HIGH fact / LOW runtime risk:** no new ARM unwind entry is added for the out-of-line payload. Normal non-exceptional return may work, but exception propagation, signal handling, crash backtraces, and EHABI/libunwind behavior through `0xF60040..0xF60130` are untested.

**Derivation:** the absence of an unwind entry is explicit in the decision/native README; no host test throws or walks a fault through the payload, and no Android tombstone exists.

### 3.3 APK workflow weaknesses

**Claim — HIGH:** the builder is copy-only under normal operation and refuses a wrong source hash, same-path output, existing output, and existing receipt; it transforms a complete APK and never installs, uninstalls, or writes a loose `.so`.

**Derivation:** `build_grai_recovery.py` hashes the source before ZIP access, copies to a sibling temporary file, rewrites the native central-directory entry, performs readback/CRC checks, optionally signs, publishes exclusively, and cleans the temporary file.

**Claim — MEDIUM:** historical host packaging claims are useful but not independently reproducible from the current checkout. The source APK, output APKs, keystore, command transcript, tool versions, manifest dump, certificate dump, and per-entry hash manifest are not retained in the research directory.

**Derivation:** round2-04/05 reconcile the receipt with the code: the receipt records unsigned/signed outputs and preservation claims, while the checked-in positive builder path has no successful-source regression test.

**Claim — LOW/UNKNOWN:** Android update compatibility, certificate match, v2/v3/v4 signing, zipalign, package-parser acceptance, ABI load, and save continuity are all unknown.

**Derivation:** only local-key `jarsigner`/JAR-v1 verification is recorded; no installed certificate fingerprint, `apksigner verify`, target-device result, or data-preserving update exists.

**Claim — MEDIUM:** the known CRC repair is metadata-only and does not repair Unity data. The builder changes the demonstrated stale bundle CRC from `bdcc3e03` to `57863c9a` under the exact source hash, while retaining the payload.

**Derivation:** code and E1 receipt agree on the hard-coded local/central metadata repair and unchanged bundle payload hash. This does not make the damaged UnityFS graph valid.

### 3.4 Host-test weaknesses

**Claim — HIGH:** the positive APK builder path, malformed ZIP/spec handling, tool-version provenance, failure cleanup, complete ELF invariants, real ABI, unwind, loader, performance, lifecycle, and movement efficacy are not covered by the checked-in host suite.

**Derivation:** the only builder test is negative/refusal-only; the diagnostic uses flat memory and mocked returns; requirements pin Unicorn/Keystone/pyelftools but not Python/JDK/Android toolchain versions; the results contain no execution transcript or zero-skip assertion.

**Recommended host hardening — HIGH priority:** add schema/payload-size checks, independent ARM/ELF branch and PT_LOAD validation, disposable apply/rollback round trips, atomic publication/failure injection, positive APK/per-entry manifests, `apksigner`/zipalign checks where available, and a test record that proves the suite was not skipped.

## 4. Corrected understanding of original control flow

### 4.1 One strongest static owner, not proof of live attachment

**Claim — HIGH confirmed-static / MEDIUM live attachment:** reviewed native windows identify `grAI.Update` as the strongest demonstrated per-frame owner for movement intent/speed, candidate enumeration, path-state reads, timed destination reselection, target validation, physical `LookAt`, and action dispatch. This does not prove the selected offline mode instantiates `grAI` or that no controller co-owns the same visible bots.

**Derivation:** later native coverage supersedes earlier “missing window” reports for static coverage, while `AIBehaviour` and asset provenance leave live attachment unresolved.

### 4.2 Movement gate correction

**Claim — HIGH:** arrival is checked before the `hasPath`/velocity/reselection branch. A stationary bot at or within stopping distance is not the same state as a stationary, non-arrived bot. Existing `Update` reselection is a timer-gated request; it is not proof of robust stuck recovery.

**Derivation:** direct control-flow reading and the eight-case mocked replay agree. `NewDestination` itself samples one random point, calls `SamplePosition`, and submits one `SetDestination` without route-completion validation.

### 4.3 Physical rotation correction

**Claim — HIGH static:** the earlier animation-only conclusion was too broad. `checkTargetDirForMe`/`setAnim` write directional Animator values, but later coverage finds `Transform.LookAt(Vector3)` in `Update` after `raw` accepts a target.

**Claim — LOW/UNKNOWN runtime:** this does not prove muzzle/projectile alignment or that the body turns for every shot. `raw` still imposes raycast/hit-object equality and a front-hemisphere gate before `LookAt`.

**Derivation:** native call placement supports the first claim; no phone observation of body forward, weapon-child forward, muzzle, or projectile direction supports the second.

### 4.4 Action, target, and lifecycle ownership correction

**Claim — HIGH static role mapping:** `Update`/`kd` dispatch actions; `kii1.MoveNext` is the shot/cooldown candidate; `rell.MoveNext` is reload; `oves.MoveNext` is death/respawn. These are static role interpretations, not runtime cadence or hit-rate results.

**Derivation:** resolved strings plus direct effects: `kii1` sets action state, decrements ammo-like state, triggers `ki`, calls weapon/effect paths, waits fire interval; `rell` controls reload gates, waits, restores ammo; `oves` disables agent/collider-related state, clears lifecycle/target fields, relocates to a root, re-enables state, and writes `hp=100`.

**Claim — HIGH static / MEDIUM semantic distinction:** `sde` (accepted/selected target path) and `enemy` (damage/attacker attribution path) must not be merged. `add` enumerates candidates and `raw` revalidates; reviewed loss paths clear selected/action state and show no demonstrated last-seen search memory.

**Derivation:** direct offsets and writer contexts distinguish the fields; whole-program absence of a separate memory owner is not established.

## 5. Prefab and asset limitations

**Claim — MEDIUM receipt-level static:** the evidence JSON contains exactly 25 curated serialized records reporting `m_StoppingDistance=0.0`, `m_AutoRepath=true`, and `apply_root_motion=false` for each listed record.

**Derivation:** the JSON array can be counted and the fields are present. This is stronger than prose alone but lacks extractor provenance, object-type/hierarchy proof, and runtime initialization evidence.

**Claim — LOW/UNKNOWN:** the records do not prove 25 live prefab agents, that all are prefabs, that the selected mode uses them, that a GR manager instantiates them, or that runtime values remain unchanged. One record is from `level43`; 24 are from `sharedassets3.assets`.

**Derivation:** no complete prefab/scene graph, live component census, or materialized manager relation table is present. The “37 GR-manager references” claim appears in narrative findings but not in an independently auditable relation receipt.

**Claim — HIGH failure / MEDIUM exact count:** the UnityFS extraction failure is real, but the canonical failed-block count is unresolved: one report records 2,238 failures and the E1 receipt/current control-flow narrative records 2,186 for the same bundle context.

**Derivation:** both records document many failing LZ4 blocks and no complete graph; parser/version/block-selection provenance is not pinned. Damaged offsets and synthetic filler must not support prefab, manager, Animator, NavMesh, or live-scene inference.

**Reconciliation:** the technical plan’s unqualified “25 prefab agents / 37 references / no root motion” should be narrowed to “25 curated serialized records report these fields; live wiring and runtime ownership remain unknown.” The older reports saying settings were unavailable are provenance-era findings; the later receipt adds partial records but does not establish a complete graph.

## 6. Lifecycle interference risks

**Claim — HIGH static / MEDIUM risk:** E1 directly writes no combat, reload, health, death, target, Animator-action, agent-enable, collider, or coroutine fields; its intended steady-state exclusions are action/reload/off-mesh plus inherited non-pending/non-arrival gates.

**Derivation:** payload writes timer bytes only and calls existing getters/destination routine; `kii1`, `rell`, and `oves` own the separately mapped state transitions.

**Claim — MEDIUM:** same-frame ordering can still allow destination contention at attack/reload entry or exit. E1 may observe `se=false`, `act=false`, and `ammee=true` before a coroutine writes its gate, or after a gate clears before animation/component state settles.

**Derivation:** E1 is in the per-frame movement path while `kd`/iterators write action fields; no runtime call-order trace establishes serialization.

**Claim — MEDIUM/HIGH documented risk:** reuse of `dao/+0x15` and `nextfire/+0x18` can leave an aged deadline across pending, death, respawn, target loss, or scene transitions, causing an immediate post-transition retry.

**Derivation:** the decision record explicitly identifies this tradeoff; no lifecycle-owned reset is added.

**Claim — LOW/UNKNOWN:** coroutine cancellation/completion, post-respawn writes, root-spawn validity, complete reset of `se/ammee/amme/act/zhu/sde/enemy/run/dao/nextfire`, disabled-agent getter behavior, and Animator transition order are unproven.

**Derivation:** static iterator bodies show intended writes, but no live trace proves cancellation, object destruction/recreation, manager interaction, or epoch separation.

**Required lifecycle controls:** attack entry/exit, reload entry/exit, target loss, off-mesh enter/exit, lethal hit, death wait, respawn, map/scene reset, and return-to-roaming must all be compared original-versus-candidate. Any stale retry, duplicate request, post-respawn action write, crash, or movement/animation regression rejects or revises E1.

## 7. Phone acceptance protocol

### 7.1 Preflight safety gates

1. Preserve the original complete APK and a known-good rollback artifact; never replace the original, uninstall, clear data, or install a loose library.
2. Record device model/API/ABI, package/version, installed certificate fingerprint, save state, graphics/FPS settings, temperature/power state, and exact mode/map/weapon/difficulty/bot count.
3. Verify the original APK/native/metadata identities and the candidate complete APK/native identity. Candidate native must be `446fca22…71bdc`; original must be `ed5b5105…5408e`.
4. Verify certificate compatibility with the installed package before replacement. A signature conflict, downgrade, unknown certificate, or request to uninstall/clear data is an immediate stop.
5. Prefer Android-compatible package verification (`apksigner --verify --verbose --print-certs` or equivalent) and alignment checks. Treat `jarsigner` “jar verified” as host evidence only.
6. Use the same cold/warm-start policy, settings, save/account, observation windows, and device thermal conditions for all arms.

**Confidence — HIGH for the need for these gates:** the workflow and all E1 audits agree that the smoke APK key is not the phone key and that rollback is by complete signing-compatible APK. **Confidence — LOW/UNKNOWN for any install result:** no device result is recorded.

### 7.2 Matched arms and observations

- **Original arm (O):** unchanged complete APK; at least three comparable baseline repetitions before candidate testing.
- **Candidate arm (C):** complete signed E1 APK, same scenario and observation window; at least three repetitions.
- **Rollback arm (R):** known-good original through a data-preserving compatible path after any failure.

First establish that the selected mode actually creates the live controller and that the baseline episode is a qualified non-combat, non-pending, non-arrived, stationary-far condition. If the original already recovers, the observed stall is intentional, the bot uses another controller, or the condition cannot be reproduced, do not attribute an E1 effect.

**Proposed acceptance metric — MEDIUM (protocol recommendation, not repository evidence):** predeclare a displacement/progress threshold before running, such as at least one bot-body-length or a fixed map-space distance, sustained after the retry and achieved in at least 2 of 3 candidate runs while comparable original runs fail the same threshold. A retry request or turn without measurable progress is not success. The exact threshold must be recorded before adjudication.

Collect, where authorized:

- visible displacement/progress and destination-request event times;
- `SetDestination` result, `pathPending`, `hasPath`, path status, remaining distance, velocity, and `isStopped`;
- retry cadence/flooding, frame time, bot count, load/crash outcome, and battery/thermal notes.

Video/notes are **user-observation** and can support only visible claims. Internal path/timer/ABI claims require actual read-only telemetry and must be labeled telemetry, not inferred from video.

### 7.3 Required negative and regression controls

Run arrived, pending, slow/nonzero drift, off-mesh, active attack, reload, target loss, death/respawn, unobstructed movement, a second bot, wrong mode/no-live-controller, and a fixed-duration performance scenario. These are primarily **non-regression controls**, not E1 recovery targets.

Reject or revise on: crash/load failure; no candidate improvement; retries without movement; excessive cadence/flooding; repeated invalid/partial routes; wrong-mode effects; intentional-stop interference; stale transition behavior; combat/reload/death/respawn regression; data loss; or unacceptable performance.

## 8. Prioritized next-ten-step roadmap for later adaptive AI

1. **Freeze evidence and identity boundaries (P0, HIGH necessity).** Preserve raw/original artifacts, hashes, current candidate source, receipts, and labels. Keep generated names, static analysis, host tests, user observation, and proposals distinct. No broader feature proceeds on unlabeled evidence.
2. **Harden native/ELF/ABI validation (P0, HIGH necessity; outcome unknown).** Add strict spec/schema and payload-size checks; independently parse ARM32 ELF/PT_LOAD/permissions/offsets; verify branch targets and call shapes; inspect unwind coverage; extend host probes for status/nonvolatile state. Falsify on malformed mapping, wrong branch, incompatible call convention, or unresolved release-blocking ABI risk.
3. **Harden APK/package verification (P0, HIGH necessity; outcome unknown).** Obtain the authorized exact APK; record manifest/version/certificate; create per-entry hash manifests; test positive builder, CRC metadata, signature cleanup, alignment, `apksigner`, and failure injection. Stop on certificate or data-continuity uncertainty.
4. **Identify the live controller and writers on the original build (P0, HIGH necessity).** In one fixed offline mode, establish whether visible bots instantiate/update `grAI`; map `Update`, `add`, `raw`, `LookAt`, `NewDestination`, `SetDestination`, action dispatch, and competing writers. Falsifier: another controller owns the scenario or ownership cannot be isolated.
5. **Run the original matched baseline and movement-gate matrix (P0/P1, HIGH necessity).** Separate intentional stop, arrival, pending, no-path, partial/invalid route, exact-zero stationary, slow drift, off-mesh, action, disabled-agent, and visual/animation-only cases. A repeatable qualified defect is required before calling E1 recovery relevant.
6. **Run the E1 phone gate (P1, MEDIUM readiness-to-test).** Use original/candidate/rollback arms, predeclared progress/cadence/performance thresholds, repeated matched trials, and all required negative controls. Report only observed phone facts; do not call a retry a recovery.
7. **Run transition/lifecycle non-interference validation (P1, LOW until run).** Trace action/reload/off-mesh/death/respawn/target-loss/scene-reset timing, reused timer state, coroutine cancellation, component enablement, and post-respawn field reset. Reject stale writes or transition retries.
8. **Test complete reachable-path selection separately (P1/P2, LOW today).** Correlate candidate selection with `SetDestination`, path status/completeness, displacement, arrival, timeout, and progress. Do not combine path validation with tactical ranking or E1 adjudication.
9. **Trace legitimate perception and add the smallest last-seen/search seam (P2, LOW today).** Resolve target root versus collider, masks/triggers, FOV/range, target-loss timing, observation timestamps, expiry, and lifecycle identity. Only then test one expiring search destination through the verified movement owner; reposition follows after route evidence.
10. **Add cover/retreat, personalities, and teamwork last (P2/P3, LOW today).** First isolate geometry-based cover and health/action-safe retreat. Then wrap already-proven actions with measured personality biases. Finally test read-only allied reservations/intent with identity epochs, duplicate-destination and spacing metrics, stale-reservation cleanup, and mobile CPU/frame budget. Never introduce a second per-frame controller or hidden enemy information channel.

## Final determination

**E1 changes:** one guarded native hook, one 240-byte ARM payload, and RX-size metadata; behaviorally, a two-second exact-zero-velocity destination re-request on the original non-arrival `Update` fall-through, using existing per-bot timer storage and original `NewDestination`.

**E1 proves:** exact pinned-byte transformation, internally coherent ARM branch/replay geometry, bounded mocked retry behavior, selected host ABI/tooling properties, and recorded host packaging/readback claims.

**E1 does not prove:** Android loader acceptance, signature/update compatibility, live controller reachability, route validity, useful movement, performance, crash/unwind safety, combat/reload/death/respawn preservation, prefab wiring, or adaptive AI.

The repository is ready for **staged validation**, not broad adaptive implementation. The only defensible next runtime claim is whatever a matched, hash-identified, data-safe phone experiment actually observes.
