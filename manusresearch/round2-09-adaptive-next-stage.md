# Adaptive architecture readiness audit — next-stage research

**Repository:** `/tmp/cfmobileoffline-version3`  
**Branch:** `version3/implementation3`  
**Audit subject:** adaptive architecture readiness for complete path recovery, last-seen search, reposition, cover, retreat, personalities, and teamwork  
**Date:** 2026-10-18  
**Scope:** documentation/evidence audit only. No source-evidence/raw file was accessed or modified; no source/implementation file was changed; no APK was patched, built, installed, or accepted on Android.

## 1. Executive conclusion

**Overall confidence: HIGH** that the checkout supports a staged research sequence, but **LOW** that any of the seven requested next features is ready for native/runtime implementation as a broad adaptive policy.

The strongest current seam is the original movement loop: static native evidence identifies `grAI.Update` as the strongest demonstrated per-frame owner of movement intent, path checks, timed destination reselection, and action dispatch; `NewDestination` samples one candidate and submits it through the original agent path. The E1 record adds a bounded, host-verified laboratory candidate for a very narrow non-arrival/zero-velocity recovery case. However, E1 is an ARM replay and packaging result, not Android gameplay. Its result record explicitly reports no install, live `grAI` trace, in-game improvement, frame-time measurement, or device crash/respawn test (`knowledge-system/experiments/GRAI_RECOVERY_E1_RESULTS.md:L5-L22`).

Therefore:

- **Complete path recovery** is the only feature with enough *static ownership and host-observability evidence to justify the next gated research experiment*. It is not ready for runtime acceptance or a full path planner. Confidence in the readiness-to-test conclusion: **MEDIUM-HIGH**; confidence that a runtime defect is proven: **LOW-MEDIUM**.
- **Last-seen search** and **reposition** have coherent behavioral specifications, but no verified in-game observation producer, target-lifecycle semantics, path-completeness contract, or single command-owner integration. Readiness: **LOW**.
- **Cover** and **retreat** additionally require geometry and action-state evidence. They are not ready beyond fixture/design research. Readiness: **LOW**.
- **Personalities** and **teamwork** are internally coherent Python/specification designs, but their observations, state lifetime, ownership, map candidates, and performance budget are not connected to Unity/IL2CPP. Readiness: **LOW**.

The next feature should not be selected by architectural attractiveness. It should be selected by evidence gates: first establish the live controller and state writers, then qualify a movement failure, then run the matched E1/complete-path research arm. Only after that seam is accepted should a single observation-backed tactical action be tested. Last-seen search should precede reposition; cover and retreat should follow route/visibility/action evidence; personalities should be a measured wrapper around already-proven actions; teamwork should be last because it depends on all of those relationships and on a real reservation/candidate provider.

## 2. Evidence discipline and source boundaries

The audit treats evidence according to the repository rules:

- **Generated names are metadata.** Class names, method names, RVAs, fields, and generated declarations do not prove instantiation, runtime ownership, or semantic meaning. This is explicit in `AGENTS.md:L37-L40`, `knowledge-system/README.md:L5-L6`, and `manusresearch/README.md:L9-L16`.
- **Host tests are host evidence.** E1's mocked ARM replay, source-reassembly, register/stack, changed-range, refusal/rollback, and APK packaging tests establish host execution and artifact integrity only. They do not establish Unity/device behavior (`TECHNICAL_PLAN.md:L42-L58`; `GRAI_RECOVERY_E1_RESULTS.md:L5-L22`).
- **Static/forensic results are not runtime.** Static native relationships, generated maps, asset observations, and historical reports support hypotheses and constraints; they do not establish active match ownership, path connectivity, target visibility, aim, or gameplay quality.
- **Proposals are not implementations.** The policy decision record says it is a proposed design and “not implemented in native gameplay” (`knowledge-system/decisions/PLAYER_LIKE_POLICY_ARCHITECTURE.md:L1-L7`). The player-like plan and personality plan explicitly say their Python artifacts are from other branches and are not integrated into the APK (`knowledge-system/vault/PLAYER_LIKE_BOT_PLAN.md:L1-L5,L26-L37`; `knowledge-system/vault/DYNAMIC_BOT_PERSONALITIES.md:L1-L5,L45-L54`).
- **No raw source evidence was accessed.** This report uses the named documentation, technical plan, E1 records, open-question record, and existing research report only. It does not promote any claim from `source-evidence/raw/`.

### Primary evidence paths

| Path | Role in this audit |
|---|---|
| `TECHNICAL_PLAN.md:L5-L29,L42-L64` | Current evidence boundary; E1 scope, host gate, pending phone gate, and ordered post-E1 direction. |
| `knowledge-system/decisions/PLAYER_LIKE_POLICY_ARCHITECTURE.md:L3-L34` | Proposed ownership boundary, perception/memory/tactical layers, hard gates, and implementation gate. |
| `knowledge-system/vault/PLAYER_LIKE_BOT_PLAN.md:L26-L63` | Behavioral specification, Unity/IL2CPP integration contract, proposed cadence, and Python-only verification. |
| `knowledge-system/vault/DYNAMIC_BOT_PERSONALITIES.md:L7-L31,L45-L73` | Traits, tactics, squad information boundary, model test result, and integration prerequisites. |
| `knowledge-system/decisions/GRAI_RECOVERY_E1.md:L4-L10,L26-L35` | Narrow E1 hypothesis, exclusions, alternatives, and acceptance boundary. |
| `knowledge-system/experiments/GRAI_RECOVERY_E1_RESULTS.md:L5-L34` | Host result, non-runtime caveat, planned phone comparison, and falsifiers. |
| `knowledge-system/findings/OPEN_QUESTIONS.md:L1-L20` | All currently open questions, priorities, stop conditions, and smallest tests. |
| `manusresearch/05-architecture-and-experiments.md:L29-L58,L62-L133,L153-L231,L233-L300` | Prior cross-document synthesis, readiness matrix, ownership gates, contradictions, explicit unknowns, and staged tests. |

## 3. Readiness rubric

A feature is **ready for the next research stage** only when both dimensions are present:

1. **Observability evidence:** the game can expose the inputs and outcomes needed to falsify the feature without hidden knowledge (for example, visibility, target identity, path status, progress, action state, or allied intent).
2. **Ownership evidence:** one verified runtime owner is known for the command/state being changed, including lifecycle, ABI/storage, and exclusion states.

Labels below mean:

- **HIGH:** direct evidence supports the conclusion within the stated scope; no broad runtime claim follows.
- **MEDIUM:** multiple static/host facts support a bounded next test, but live runtime or semantic gaps remain.
- **LOW:** proposal, model, or static fragment is not enough to safely test as a native gameplay feature.

The word **ready** below means “ready to enter the next evidence-gated research stage,” not “safe to ship” or “proven on Android.”

## 4. Feature-by-feature audit

### 4.1 Complete path recovery

**Readiness: MEDIUM-HIGH for a bounded next experiment; LOW for full runtime feature/acceptance.**

**Observability evidence: MEDIUM.** The technical plan records that Update checks path state and physically turns after accepting a target, while the recovery checks are gated by `remainingDistance <= stoppingDistance`; before arrival, even a stationary agent can bypass them (`TECHNICAL_PLAN.md:L15-L18`). E1's matched ARM replay exercised eight original movement-gate scenarios: non-arrival cases did not reach `hasPath`/velocity/retry while arrival controls did (`GRAI_RECOVERY_E1_RESULTS.md:L9-L13`). The candidate's six-second mocked stationary-far scenario produced zero original retries versus two candidate retries, with at least two seconds between requests (`GRAI_RECOVERY_E1_RESULTS.md:L11-L13`). This gives a falsifiable host-observable predicate: movement is intended, the bot is not in excluded action/path/link states, velocity is exactly zero, and elapsed time crosses the provisional deadline.

**Ownership evidence: MEDIUM-HIGH static, LOW runtime.** The current plan calls `grAI.Update` the strongest demonstrated per-frame owner of movement intent and timed destination reselection (`TECHNICAL_PLAN.md:L15-L29`), and E1 deliberately reuses the original `NewDestination` and per-bot scheduler rather than adding a second controller (`GRAI_RECOVERY_E1.md:L7-L10,L16-L22`). The proposed architecture also insists on one fresh `SetDestination` writer and explicit exclusion of intentional stops, action, death/respawn, and off-mesh traversal (`PLAYER_LIKE_POLICY_ARCHITECTURE.md:L22-L30`). But active offline-match instantiation, competing writers, and Android behavior remain unverified. The result record says exactly that no live `grAI` trace or in-game improvement exists (`GRAI_RECOVERY_E1_RESULTS.md:L20-L22`).

**What is and is not supported:**

- Supported: a narrow research hypothesis that an arrival-gated gap may leave a non-arrived stationary bot without the original retry path; an E1 host candidate exists and is guarded/rollback-capable.
- Not supported: complete reachable-path selection, `CalculatePath` ABI/use, path-completion semantics, arbitrary invalid/partial-path recovery, slow drift, pending timeout, deliberate tactical positioning, or a claim that the game visibly stalls because of this gap. E1 explicitly excludes those cases (`GRAI_RECOVERY_E1.md:L8-L10`; `TECHNICAL_PLAN.md:L25-L30`).

**Conclusion derivation:** static instruction/control-flow evidence establishes a candidate seam; host replay establishes that the candidate changes the intended host predicate; the absence of phone/live evidence prevents a runtime conclusion. The next test is therefore the planned matched phone comparison, not a larger recovery policy (`GRAI_RECOVERY_E1_RESULTS.md:L24-L34`).

**Falsifiable next tests:**

1. On the exact original build, confirm the selected offline mode instantiates and updates `grAI` (P0 open question; `OPEN_QUESTIONS.md:L5-L9`).
2. Reproduce a legal blocked/stationary-far episode with movement intent and exclude attack, reload, death, target transition, pending route, off-mesh traversal, and deliberate stop.
3. Compare original/E1 complete APKs under the same map, spawn, obstruction, weapon, difficulty, bot count, and fixed duration; record visible progress and, if available, `SetDestination`, pending, path status, `hasPath`, velocity, and `isStopped` (`GRAI_RECOVERY_E1_RESULTS.md:L27-L32`).
4. Reject E1 on no effect, wrong controller/mode, false recovery, flooding, crash, state leakage, or performance regression (`GRAI_RECOVERY_E1_RESULTS.md:L34`; `TECHNICAL_PLAN.md:L54-L58`).
5. Only after a qualified recovery result test complete-path filtering as a separate arm; do not call a sampled destination a complete path.

### 4.2 Last-seen search

**Readiness: LOW.**

**Observability evidence: LOW.** The player-like plan specifies visibility/LOS/FOV-gated target acquisition, hysteresis, and an expiring last-known enemy location (`PLAYER_LIKE_BOT_PLAN.md:L26-L37,L39-L43`). The architecture record proposes “last seen position with expiry and increasing uncertainty” and prohibits reading hidden target transforms (`PLAYER_LIKE_POLICY_ARCHITECTURE.md:L19-L24`). Those are sound information constraints, but no runtime producer is demonstrated for a legitimate observation event, target identity, hit/collider normalization, timestamp/expiry, or map-space position. `raw` has a static raycast/object-equality plus facing gate, but its caller, target-root versus child-collider behavior, range/mask/trigger semantics, and memory behavior remain open (`manusresearch/05-architecture-and-experiments.md:L45-L50,L261-L274`).

**Ownership evidence: LOW.** No verified owner writes last-seen memory, target-loss transitions, search destinations, or lifecycle reset. The plan explicitly says the Python model needs game-generated observations and must be ported to the actual runtime; it does not replace `grAI` or move/shoot real bots (`PLAYER_LIKE_BOT_PLAN.md:L37-L48`). Per-bot identity/lifetime across death, respawn, and map reset is an explicit unresolved question (`OPEN_QUESTIONS.md:L13-L15`).

**Conclusion derivation:** the model proves only that an anti-omniscience behavior can be specified and tested outside the game. Without runtime visibility and target-loss events, implementing search would either invent observations or risk stale/hidden target knowledge. The feature must wait until perception and lifecycle ownership are measured.

**Falsifiable next tests:**

- Run a read-only visible/occluded/target-loss trace on an exact original build. Compare requested target, raycast hit object, target root, last visible position, time since observation, and search termination. This directly addresses `OPEN_QUESTIONS.md:L10-L12` and the collider/visibility unknowns.
- Test target disappearance, occlusion, death, respawn, and map reset separately; verify memory expires and does not cross bot identity or lifecycle epochs.
- Only then implement a single search destination through the already-verified movement owner, with no wall-tracking and a predeclared expiry.

### 4.3 Reposition

**Readiness: LOW for a tactical feature; MEDIUM only as a post-recovery research seam.**

**Observability evidence: LOW-MEDIUM.** The architecture lists `REPOSITION` as a utility action and calls for a small candidate set, local NavMesh projection, complete-path check, and top-candidate cover/shot tests (`PLAYER_LIKE_POLICY_ARCHITECTURE.md:L21-L25`). The player-like plan similarly proposes path-valid candidates and alternatives after path failure/stuck movement (`PLAYER_LIKE_BOT_PLAN.md:L30-L45`). Static evidence supports that a destination can be sampled and submitted, but it does not expose route connectivity, tactical usefulness, angle quality, or whether a current position is bad. `OPEN_QUESTIONS.md:L10-L15` leaves complete connectivity and map-specific tactical positions unresolved.

**Ownership evidence: LOW-MEDIUM static, LOW runtime.** The original movement command owner is the strongest current seam, and the architecture correctly says all movement should flow through one `SetDestination` writer. Yet no runtime owner for tactical intent, candidate reservations, destination epoch, or reset transitions is proven. `TECHNICAL_PLAN.md:L60-L64` explicitly orders complete reachable-path selection before contextual pursue/search/reposition.

**Conclusion derivation:** reposition is not merely “choose another random point.” It needs a validated reason to move, route-complete candidates, action-state gates, progress accounting, and a single owner. The existence of `NewDestination` is insufficient. It becomes eligible only after complete path and target/action observation are demonstrated.

**Falsifiable next tests:**

1. Establish an open-route baseline and a qualified failed-route baseline with path pending/invalid/partial/no-progress separated.
2. Build a small authorized map-specific fixture of candidate points; measure `SamplePosition`, `SetDestination` acceptance, path completion, displacement, and arrival.
3. Test one reposition trigger (poor angle or qualified no-progress) with a tiny fixed candidate budget and compare no-block travel, arrival, and false recovery.

### 4.4 Cover

**Readiness: LOW.**

**Observability evidence: LOW.** The plans describe cover as a tactical position with a shooting angle (`DYNAMIC_BOT_PERSONALITIES.md:L15-L27`) and propose geometry-based cover/visibility checks (`PLAYER_LIKE_BOT_PLAN.md:L39-L48`). No real cover labels, occlusion geometry, muzzle/target ray, candidate provider, or map-specific tactical point set is present. Even target visibility is only partially understood: the newer static audit corrects older angle-only wording to raycast-plus-hemisphere, but caller, target hierarchy, masks, triggers, and runtime semantics remain unresolved (`manusresearch/05-architecture-and-experiments.md:L251-L256,L261-L274`).

**Ownership evidence: LOW.** There is no verified owner for cover assessment, tactical reservation, aim orientation, or the action that would move/hold behind cover. Physical body/muzzle yaw and Animator/root-motion ownership are explicitly unresolved (`OPEN_QUESTIONS.md:L10-L12`; `manusresearch/05-architecture-and-experiments.md:L270-L272`).

**Conclusion derivation:** cover requires both a map geometry observation and a verified relation among target visibility, body/muzzle orientation, and movement destination. A Python cover score or static raycast body cannot establish this. It must not be bundled into the first recovery or reposition experiment.

**Falsifiable next tests:**

- Create a small map-specific, read-only fixture with known obstacle, bot, and target positions. For each candidate, record body-to-target and muzzle-to-target visibility, target-root/collider hit identity, path status, and whether the original controller reaches/holds the point.
- Test visible/occluded target pairs and side/behind targets without changing fire cadence. Reject any cover result that relies on concealed enemy coordinates or animation-only facing.

### 4.5 Retreat

**Readiness: LOW.**

**Observability evidence: LOW-MEDIUM for prerequisites, LOW for the feature.** Static/native records show fields and coroutine factories associated with action, ammo, health, and death/reload areas, and the proposed personality design gives retreat a critical-health/taking-fire trigger (`DYNAMIC_BOT_PERSONALITIES.md:L15-L27`; `TECHNICAL_PLAN.md:L18-L20`). But exact meanings of `hp`, `amme`, `ammee`, `act`, `over`, coroutine string names, damage timing, and target/action transitions are unresolved. The open-question record explicitly requires tracing ownership and coroutine bodies before using those signals (`OPEN_QUESTIONS.md:L7-L14`).

**Ownership evidence: LOW.** `kii1`/`rell`/`oves` and related names are metadata until call/state writes and lifecycle are proven. The architecture hard gates dead/friendly/occluded/invalid targets and no-ammo firing, but that is a proposed safety contract, not evidence that a retreat command owner exists (`PLAYER_LIKE_POLICY_ARCHITECTURE.md:L28-L34`). Movement, reload, damage, death, and respawn may compete unless a single owner and reset protocol are observed.

**Conclusion derivation:** retreat is coupled to health/damage observation, incoming-fire or danger observation, safe reachable cover, and reload/death/action ownership. The static presence of health/ammo fields or coroutine methods cannot authorize it. It follows, not precedes, path and action-state tracing.

**Falsifiable next tests:**

- In the original game, trace a controlled damage sequence: health change, damage source, target visibility, action state, reload state, destination writer, death/respawn, and post-respawn identity.
- First test a non-tactical emergency movement trigger under a known health threshold only if threshold semantics are observed. Then separately test safe-cover selection. Do not combine retreat with personalities or teamwork.
- Falsify on stale health, movement during death/reload, unsafe or partial routes, or cross-respawn state leakage.

### 4.6 Personalities

**Readiness: LOW.**

**Observability evidence: LOW.** The dynamic design is internally coherent: seven independent 0–1 traits, seeded mixtures, situation-sensitive utility scores, retained decisions, boredom pressure, and critical reload/retreat overrides (`DYNAMIC_BOT_PERSONALITIES.md:L7-L27`). Its 28 passing Python tests cover model behavior only (`DYNAMIC_BOT_PERSONALITIES.md:L45-L54`). The real runtime does not yet supply a verified `Situation` containing danger, objectives, enemy visibility, team advantage, damage, and eliminations. Proposed 5–10 Hz sensing and approximately 1 Hz tactical selection remain tuning hypotheses, not measured device settings (`PLAYER_LIKE_BOT_PLAN.md:L49-L55`).

**Ownership evidence: LOW.** No safe runtime allocation, identity/respawn epoch, trait persistence/reset, decision ownership, or conflict arbitration is established. The architecture decision says personality is proposed and low-confidence, and requires a live controller, ABI, command owner, target visibility, path state, and rollback-capable test build before injection (`PLAYER_LIKE_POLICY_ARCHITECTURE.md:L9-L15,L32-L34`).

**Conclusion derivation:** the Python tests show a useful behavioral specification and regression harness, not Android readiness. Traits should remain a later bias layer, not permanent classes and not a second controller. A personality experiment is meaningful only after one or more underlying actions have observably correct inputs and outputs; otherwise any apparent variety is un-attributable.

**Falsifiable next tests:**

1. After movement/perception ownership is proven, add deterministic trait seeds in a host fixture that consumes recorded game observations, not synthetic hidden state.
2. Port one trait-to-one already-proven tactical choice, with critical safety overrides fixed and independent of personality.
3. Compare repeated seeded runs for tactic variety, safety, target-loss behavior, state reset, CPU/frame time, and no increase in command conflicts. Reject if traits alter hard gates or produce variety without observable situation changes.

### 4.7 Teamwork

**Readiness: LOW.**

**Observability evidence: LOW.** The squad design shares only allied intended tactic and destination and deliberately avoids unobserved enemy state (`DYNAMIC_BOT_PERSONALITIES.md:L29-L43`). That is a good information boundary. However, the plan admits that two bots can select the same point when a map provides one direct lane, and says real NavMesh tactical points and reservations are needed (`DYNAMIC_BOT_PERSONALITIES.md:L41-L43`). No allied intent source, team membership/liveness, reservation lifetime, spatial candidate provider, or measurable spacing outcome is available. `OPEN_QUESTIONS.md:L14-L16` leaves per-bot lifetime and map-specific tactical positions open.

**Ownership evidence: LOW.** There is no verified squad coordinator or owner allowed to arbitrate several bots without competing with each bot's original movement/action controller. Team state must not write enemy knowledge or issue a second per-frame command loop. The proposed architecture itself conditions communication on proven team-state access and measurable cost (`PLAYER_LIKE_POLICY_ARCHITECTURE.md:L13-L16,L22-L26`).

**Conclusion derivation:** teamwork is downstream of every unresolved layer: live bot identity, per-bot state/lifecycle, valid route candidates, tactical intent, and performance. The allied-intent-only rule can guide future design but cannot be treated as a runtime capability.

**Falsifiable next tests:**

- With two otherwise verified bots, record team membership, identity/respawn epoch, selected destination, intended tactic, route validity, spacing, and command writer.
- Add a read-only reservation fixture first. Test one-lane and multi-lane maps separately; measure duplicate destinations, spacing, starvation, and stale reservations after death/respawn.
- Only then test a single shared allied-intent channel. Reject if it leaks hidden enemy data, persists stale state, or causes command conflicts/performance regression.

## 5. Cross-document contradictions and resolutions

1. **E1 versus runtime readiness:** E1 is described as implemented and host-verified, while the wider architecture remains proposed and Android acceptance is pending (`TECHNICAL_PLAN.md:L3-L5`; `GRAI_RECOVERY_E1_RESULTS.md:L20-L22`). Resolution: use E1 as a laboratory candidate and host evidence, never as runtime success.
2. **NewDestination weakness versus controller-wide recovery:** older plans emphasize no local retry/path-completion check (`PLAYER_LIKE_BOT_PLAN.md:L9-L13`), while the current audit/plan warns Update or iterators may recover elsewhere. Resolution: a method-local absence is not proof of a controller-wide defect; trace callers/writers first (`TECHNICAL_PLAN.md:L15-L29`; `GRAI_RECOVERY_E1.md:L26-L30`).
3. **Angle-only versus raycast-plus-angle perception:** older wording says `raw` appears angle-only; newer static audit records ray construction, `Physics.Raycast`, collider GameObject equality, then hemisphere gating. Resolution: treat it as partial raycast-plus-angle static evidence, not complete LOS/perception (`manusresearch/05-architecture-and-experiments.md:L251-L255`).
4. **Python “prototype” versus native implementation:** both plans call the referenced Python files historical/separate and not integrated. Resolution: Python unit tests are model/specification evidence only (`PLAYER_LIKE_BOT_PLAN.md:L1-L5,L26-L37`; `DYNAMIC_BOT_PERSONALITIES.md:L1-L5,L45-L54`).
5. **Historical parameter edits versus adaptive features:** fire timing and wander radius edits are isolated historical parameter experiments, not proof of aim, recovery, search, cover, or personality. Resolution: keep any historical arm separate from E1 and do not use it as a causal adaptive result (`TECHNICAL_PLAN.md:L20-L29`; `manusresearch/05-architecture-and-experiments.md:L135-L151`).
6. **Open questions versus current E1 decoding:** `OPEN_QUESTIONS.md` retains older “missing window” wording, while current E1 records say missing native windows were decoded and host tests passed. Resolution: the technical plan and E1 result supersede the older static-gap wording for host evidence, but P0 live identity and Android validation remain open (`OPEN_QUESTIONS.md:L1-L2`; `GRAI_RECOVERY_E1_RESULTS.md:L5-L22`).

## 6. Explicit unknowns that block broader readiness

The following unknowns remain material to the seven features and are not resolved by generated names, static fields, host replay, or Python tests:

- Whether the selected offline mode instantiates and updates `grAI`, and whether all bots use the same controller (`OPEN_QUESTIONS.md:L7-L8`).
- Every destination/stopping/action/target/Animator writer and whether Update or coroutines already recover paths or deliberately stop (`OPEN_QUESTIONS.md:L8-L9`; `manusresearch/05-architecture-and-experiments.md:L261-L270`).
- Exact runtime semantics/lifetime of `run`, `dao`, `act`, `over`, `amme`, `ammee`, `was`, `sde`, `enemy`, health, ammo, and coroutine string targets (`OPEN_QUESTIONS.md:L8-L14`).
- Complete path status versus pending/partial/invalid route, agent constraints, area mask, route topology, and map-specific candidates (`OPEN_QUESTIONS.md:L10-L15`).
- Target root versus child collider, ray mask/trigger policy, visibility range, reaction timing, and target-memory semantics (`OPEN_QUESTIONS.md:L10-L12`).
- Physical body rotation, NavMesh automatic rotation, root motion, `jiaodu`, muzzle orientation, and projectile ownership (`manusresearch/05-architecture-and-experiments.md:L270-L272`).
- Safe allocation/lifetime for per-bot memory, personality traits, reservations, and respawn/map reset; exact ABI/hidden parameters for proposed native calls (`manusresearch/05-architecture-and-experiments.md:L273-L276`).
- Device CPU/frame budget and whether sensing/tactical cadences are affordable (`PLAYER_LIKE_BOT_PLAN.md:L49-L55`; `manusresearch/05-architecture-and-experiments.md:L276-L277`).
- Whether a complete APK can be signed/installed compatibly and tested without save/signature loss (`GRAI_RECOVERY_E1_RESULTS.md:L24-L32`; `OPEN_QUESTIONS.md:L17-L20`).

## 7. Staged research sequence and confidence

### Stage 0 — Preserve the evidence boundary (**HIGH confidence; already satisfied for this audit**)

Maintain immutable raw evidence and keep generated names, host tests, static/forensic work, Python tests, and user observations labeled. Do not modify source-evidence/raw, implementation files, or the original APK. Keep each experiment in a complete, hash-recorded, rollback-capable artifact. This is required by `AGENTS.md:L35-L47` and the experiment instructions.

### Stage 1 — Ownership and lifecycle map (**HIGH confidence as the next gate; outcome currently LOW**) 

Produce a claim-level writer/transition table for `Start`, `Update`, `add`, `kii1.MoveNext`, `oves.MoveNext`, `rell.MoveNext`, `jiaodu`, and health/death paths. Confirm destination, `isStopped`, movement/action flags, enemy, ammo/health, Animator, fire/reload, death, and respawn writers. Then establish, on the exact original build and selected mode, whether `grAI` is active. This directly follows the P0 questions and the checklist cited by `OPEN_QUESTIONS.md:L5-L9` and `TECHNICAL_PLAN.md:L13-L19`.

**Pass condition:** one live controller and one command owner can be stated for movement, target/action state, and lifecycle, with exclusions and reset points. **Falsifier:** active class differs, competing writer cannot be excluded, or ABI/lifecycle is uncertain. No broader feature proceeds.

### Stage 2 — Matched baseline and path-state observability (**HIGH confidence that it is necessary; outcome LOW until run**)

On the original complete APK, use fixed map/spawn/obstruction/weapon/difficulty/bot count and repeat open-route, blocked-route, target-visible/occluded, target-loss, reload, and death/respawn scenarios. Where authorized, capture destination requests, `SetDestination` result, `pathPending`, `hasPath`, path status, remaining distance, velocity, `isStopped`, displacement, action state, and progress. If only video/notes are possible, label them user-observation and report visible facts only (`GRAI_RECOVERY_E1_RESULTS.md:L27-L34`; `manusresearch/05-architecture-and-experiments.md:L206-L223`).

**Pass condition:** a reproducible qualified failure or a clear finding that the original already recovers. **Falsifier:** apparent stall is intentional, pending-only, action-controlled, or visual/animation-only. In that case revise ownership instead of adding recovery.

### Stage 3 — E1 bounded recovery and complete-path research (**MEDIUM-HIGH readiness-to-test; runtime result LOW**) 

Run the existing E1 original-versus-candidate matched phone comparison first. Keep its exact narrow scope: non-arrived, no pending path, no off-mesh link, `act=false`, `se=false`, `ammee=true`, exactly zero velocity, provisional two-second deadline. Include no-block, second-bot, combat, reload, target-loss, and death/respawn controls (`TECHNICAL_PLAN.md:L23-L30,L50-L58`).

If E1 passes without regressions, run a separate complete-path arm. Validate candidate route status/complete connectivity before submission; do not conflate candidate sampling, retry timing, and tactical ranking. Predeclare candidate count, radius, timeout, displacement threshold, and backoff from the baseline. **Do not implement search/reposition yet.**

### Stage 4 — Perception and target-memory seam (**LOW readiness today; MEDIUM after Stage 1–3 evidence**)

Trace actual visible target acquisition and target identity. Resolve root/collider equality, masks/triggers, FOV/range, reaction timing, target loss, and lifecycle reset. Record only legitimately perceived positions. Then implement or host-test the smallest expiring last-seen memory/search behavior through the existing movement owner. Search should have expiry, uncertainty/backoff, and no hidden-target transform reads.

**Pass condition:** repeated visible/occluded/lost-target fixtures produce correct memory creation, expiry, and bounded search; no stale memory crosses respawn. **Falsifier:** target identity or visibility cannot be made reliable.

### Stage 5 — One tactical reposition action (**LOW readiness today; MEDIUM after path/perception gates**)

Select exactly one reason to reposition (for example, a qualified poor-angle or no-progress condition). Use a tiny map-specific candidate fixture; validate route completeness and submit through the original owner. Measure arrival, displacement, no-block behavior, false triggers, and command conflicts. Do not add cover scoring, retreat, personality, or squad coordination in this arm.

### Stage 6 — Geometry/action features: cover, then retreat (**LOW readiness today; MEDIUM only after observations**)

For cover, establish obstacle/target/muzzle/body geometry and candidate visibility. For retreat, establish health/damage/incoming-fire/reload/death semantics and safe route selection. Run each as an isolated experiment with the original action/damage/death systems preserved. Cover must not depend on animation-only facing; retreat must not write health/ammo or compete with death/reload owners.

### Stage 7 — Deterministic personalities (**LOW readiness today; MEDIUM as a wrapper after Stage 5–6**)

Feed recorded, legitimate observations into a single deterministic trait/tactic layer. Keep traits as tendencies, not hard classes; hard safety gates override personality. Compare seeded variety, retained decision intervals, state reset, command conflicts, and CPU/frame cost. The 28 Python tests remain regression tests for the behavioral specification, not Android evidence.

### Stage 8 — Teamwork and reservations (**LOW readiness today; LOW-MEDIUM only after all prerequisites**)

Start with read-only allied-intent/reservation data for two bots. Verify identity, team membership, destination validity, spacing, one-lane duplicate behavior, reservation expiry, respawn reset, and performance. Only then allow one shared allied-intent channel. Never share unobserved enemy state or create a second competing per-frame controller.

## 8. Prioritized actions

1. **P0:** Confirm live offline-mode controller identity and produce the ownership/lifecycle writer table.
2. **P0:** Run the matched original baseline; distinguish intentional stop, pending path, invalid/partial path, accepted-but-no-progress, and action-writer suppression.
3. **P1:** Execute the existing E1 phone gate with full hash/scenario/negative-control/rollback record. Treat visible notes as user-observation unless telemetry exists.
4. **P1:** If E1 is accepted, test complete-path validity as a separate movement arm with predeclared candidate and progress metrics.
5. **P1:** Trace target visibility and target/collider identity before any last-seen memory or search behavior.
6. **P2:** Add one isolated reposition trigger only after path and perception observations are reliable.
7. **P2:** Build map-specific cover and retreat fixtures separately; do not bundle them with personality or squad logic.
8. **P3:** Add deterministic personality bias around already-proven actions, then measure variety/safety/performance.
9. **P3:** Add teamwork/reservations last, beginning read-only and testing one-lane duplicate behavior and lifecycle expiry.
10. **Stop immediately** on build/hash mismatch, wrong active method, uncertain ABI, deliberate stop, pending-only path, inability to roll back, crash, state leakage, or material performance regression (`OPEN_QUESTIONS.md:L17-L20`; `TECHNICAL_PLAN.md:L50-L58`).

## 9. Readiness summary matrix

| Feature | Observability evidence | Ownership evidence | Readiness conclusion | First falsifiable test |
|---|---:|---:|---|---|
| Complete path recovery | **MEDIUM** static/host predicate; no phone proof | **MEDIUM-HIGH** static movement owner; live identity pending | **Proceed only as bounded E1/then separate complete-path research; not accepted runtime** | Exact original/E1 matched blocked/no-block phone comparison |
| Last-seen search | **LOW**; no verified event producer/target semantics | **LOW**; no memory/lifecycle owner | **Defer** | Visible/occluded/target-loss trace with expiry and respawn reset |
| Reposition | **LOW-MEDIUM** destination seam only; tactical/path validity absent | **LOW-MEDIUM** original movement seam, tactical owner absent | **Defer until recovery + perception** | One-trigger, small-candidate, complete-path A/B |
| Cover | **LOW** geometry/muzzle/LOS absent | **LOW** no cover/aim owner | **Defer** | Map fixture measuring obstacle, body/muzzle ray, route and hold |
| Retreat | **LOW-MEDIUM** health/ammo fields only; semantics unresolved | **LOW** action/reload/death ownership unresolved | **Defer** | Controlled damage-to-safe-route trace, then isolated emergency move |
| Personalities | **LOW** Python Situation only | **LOW** no runtime state/decision owner | **Defer until underlying actions pass** | Recorded-observation deterministic trait wrapper |
| Teamwork | **LOW** allied-intent concept only; no reservations/provider | **LOW** no squad owner/lifecycle | **Last; read-only first** | Two-bot intent/reservation fixture with one- vs multi-lane maps |

## 10. Bottom line

The evidence supports **one next-stage direction, not seven parallel features**: verify ownership and runtime observability, run the narrow E1 phone gate, then test complete-path validity through the original movement owner. The architecture documents are useful because they preserve hard information boundaries—visible contact rather than roster omniscience, expiring memory, complete-path gates, one command owner, and lifecycle resets—but those are design constraints, not recovered runtime capabilities.

A successful E1 result would authorize only the next bounded movement/path experiment. It would not authorize last-seen search, reposition, cover, retreat, personalities, or teamwork. Each later feature requires its own observation producer, owner, falsifier, and complete-APK/device evidence. Until those gates pass, the correct conclusion is **research-ready for a staged movement investigation; not implementation-ready for an adaptive architecture**.
