# Adaptive architecture and experiment design audit

**Repository:** `/tmp/cfmobileoffline-version3`  
**Branch:** `version3/implementation3`  
**Audit subject:** adaptive architecture, historical experiments, personality plans, implementation readiness, handoffs, and technical plan  
**Status:** research-only review; no implementation, APK build, patch, install, or runtime claim

## 1. Scope and evidence discipline

This review answers four questions:

1. Which parts of the desired player-like bot behavior are actually supported by the checkout's evidence?
2. What architecture is safe to attempt, given the unresolved IL2CPP control ownership and ABI questions?
3. What is the smallest bounded experiment that can falsify a useful hypothesis without conflating it with historical parameter changes?
4. Which controls, measurements, contradictions, unknowns, and follow-up tests must be recorded before a larger adaptive policy is attempted?

The reviewed material is the requested `IDEA_PLAN.md`, `TECHNICAL_PLAN.md`, and the vault reports: `PLAYER_LIKE_BOT_PLAN.md`, `DYNAMIC_BOT_PERSONALITIES.md`, `ADAPTIVE_BOT_IMPLEMENTATION_CHECKLIST.md`, `BOT_BEHAVIOR_REVIEW.md`, `BOT_PATCH_NOTES.md`, `NATIVE_POLICY_SLICE.md`, `ASTRA_SOL_HANDOFF.md`, plus the supporting vault reports `GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md`, `DYNAMIC_MOVEMENT_TRACE.md`, `DAMAGE_DEATH_REVIEW.md`, `TERMUX_APK_UPDATE_WORKFLOW.md`, `PATCHES_AGENTS_ARCHIVE.md`, and `PATCHING_WORKFLOW_FOR_OTHER_MODELS.md`.

Evidence is classified as follows:

- **Confirmed-static:** an instruction/call/field relationship reported from the recovered native excerpt or generated map. This is not runtime behavior.
- **Confirmed-runtime:** an observed behavior on the actual game/device. The reviewed records contain no such confirmation for adaptive bot behavior.
- **User-observation:** an observation reported by a user, not internal telemetry.
- **Inferred:** a behavior interpretation that is plausible but not established by the available body/callers/assets.
- **Proposed:** a design or test, not an existing feature.

Generated `dump.cs`/`script.json` declarations and method names are treated as metadata, not original C# source. This follows the repository contract and is explicit in `TERMUX_APK_UPDATE_WORKFLOW.md:L1-L13` and `Patching_WORKFLOW_FOR_OTHER_MODELS.md:L13-L15` (filename in the checkout is `PATCHING_WORKFLOW_FOR_OTHER_MODELS.md`). The raw inputs exist under `source-evidence/raw/`; their presence does not prove that a particular class is instantiated in a match or that any reported method has the proposed ownership.

## 2. Executive conclusion

**CONFIDENCE: HIGH — the checkout supports a research architecture and a bounded movement experiment, not an integrated adaptive bot.**

The stable evidence is that a `grAI` type has a `NavMeshAgent`, Animator, state/ammo/health fields, an `enemy` reference, and several Unity/native method mappings. `NewDestination` makes one random sample and calls `SetDestination` if sampling succeeds; `raw` includes both a physics raycast/object-equality gate and a facing-angle gate. These are static facts, not proof that `grAI` is the live match controller or that the controller lacks recovery. See `GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:L25-L54`, `L56-L71`, and `L120-L135`.

The player-like Python policy and dynamic-personality/squad plan are useful behavioral specifications. They are explicitly not integrated into Unity/IL2CPP, and their tests validate Python logic only (`PLAYER_LIKE_BOT_PLAN.md:L26-L37`, `DYNAMIC_BOT_PERSONALITIES.md:L1-L5,L45-L54`). The two historical native edits (`0.35 -> 0.15` fire timing and `30.0 -> 12.0` wander radius) are isolated parameter experiments in concept, not an adaptive policy; no gameplay result is established in the reviewed branch (`BOT_PATCH_NOTES.md:L1-L4,L7-L20,L35-L44`; `NATIVE_POLICY_SLICE.md:L7-L16`).

**Recommended first experiment:** after static ownership review and a matched original baseline, add only bounded movement recovery at one verified original movement decision point. Keep the original controller as the sole command owner, use per-bot state, choose a small number of local path-complete alternatives, submit through the existing `NavMeshAgent.SetDestination`, never teleport, and exclude attack/reload/death/off-mesh/deliberate-stop states. This is the explicit direction of `TECHNICAL_PLAN.md:L63-L79` and the native audit's milestone at `GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:L147-L153`.

**Do not start with personalities, squad coordination, cover scoring, firing changes, physical rotation, or a second every-frame policy controller.** Those require unresolved observation, ownership, asset, ABI, and performance evidence, and would make a first result non-attributable.

## 3. Desired behavior versus actual support

The vision is to make bots believable and adaptive while preserving the original movement, aiming, weapons, animation, health, damage, and death systems (`IDEA_PLAN.md:L3-L19`). The first milestone is explicitly one context-dependent decision in the actual game through original systems with repeatable before/after evidence (`IDEA_PLAN.md:L21-L28,L37-L41`). The following matrix separates that goal from what this checkout can support today.

| Proposed capability | Evidence status | What follows from the files | Main blocker / safe interpretation |
|---|---|---|---|
| Leave spawn and move through reachable areas | **CONFIDENCE: MEDIUM** static support only | `grAI` has an agent and `NewDestination` samples and submits a destination (`BOT_BEHAVIOR_REVIEW.md:L19-L24,L62-L83`; `DYNAMIC_MOVEMENT_TRACE.md:L11-L37`). | The live class, update callers, path connectivity, and runtime stall rate are unresolved. A wander call is not proof of useful roaming. |
| Bounded recovery from a blocked/stale destination | **CONFIDENCE: MEDIUM** proposed, not supported as a defect | The one `NewDestination` body has no local retry/path-status check, but Update/coroutines may recover elsewhere (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:L44-L54`). | Trace writers and runtime path state first. Do not infer controller-wide failure from one method. |
| Perceive visible targets without wall-tracking | **CONFIDENCE: MEDIUM-HIGH** partial static support | `raw` constructs a ray, calls `Physics.Raycast`, obtains collider GameObject, compares it to the requested object, and then applies a 90-degree hemisphere test (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:L25-L42`). | Distance/mask/trigger defaults, caller, reaction timing, target-root versus child collider identity, and memory semantics remain unknown. This is not a complete perception model. |
| Target persistence and expiring last-seen search | **CONFIDENCE: LOW** proposed only | The Python design specifies hysteresis and expiring last-known position (`PLAYER_LIKE_BOT_PLAN.md:L26-L37`). | No game observation producer or native state/lifetime is shown. Porting it before perception ownership is established risks omniscience or stale targets. |
| Pursuit and context-dependent repositioning | **CONFIDENCE: LOW** proposed only | The plans list pursue/search/reposition and candidate scoring, but no Unity/IL2CPP integration exists (`PLAYER_LIKE_BOT_PLAN.md:L30-L37,L39-L48`). | Need verified target, path, command-owner, and action-state gates. First bounded recovery should prove the integration seam. |
| Cover, flank, retreat | **CONFIDENCE: LOW** proposed only | Personality and player-like plans describe cover/flank/retreat scoring and tactical modes (`DYNAMIC_BOT_PERSONALITIES.md:L15-L27`; `PLAYER_LIKE_BOT_PLAN.md:L30-L37`). | Real cover geometry, tactical points, NavMesh candidates, damage/visibility observations, and mobile cost are absent. |
| Reload-aware movement/action | **CONFIDENCE: LOW** | `grAI` has ammo/action fields and coroutine factories; `kd` can start string-named coroutines, but ownership and string targets are unresolved (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:L73-L87`; `BOT_BEHAVIOR_REVIEW.md:L120-L133`). | Do not write ammo/action state or add reload logic until MoveNext bodies and state writers are mapped. |
| Physical aim/turning and muzzle alignment | **CONFIDENCE: LOW-MEDIUM** hypothesis, not established root cause | `checkTargetDirForMe` drives coarse Animator values and does not set rotation in that body (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:L89-L100`). | Update, NavMesh automatic rotation, root motion, `jiaodu`, weapon child, and projectile origin remain unexcluded. Earlier high-confidence wording in `BOT_BEHAVIOR_REVIEW.md:L135-L151` is corrected by the newer audit. |
| Firing, damage, death through originals | **CONFIDENCE: MEDIUM-HIGH** static preservation constraint | Mapped fields/coroutines and `kidd`/`grsethp.shp` show existing action and damage paths; the audit warns against a parallel damage model (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:L102-L118`; `DAMAGE_DEATH_REVIEW.md:L30-L45`). | Static call relationships do not prove complete runtime ownership or normal behavior. Any policy must call verified existing actions and test death/respawn isolation. |
| Varied tendencies/personality | **CONFIDENCE: LOW** proposed design only | Seven independent traits, seeded RNG, utility tactics, boredom, and critical-action overrides are specified (`DYNAMIC_BOT_PERSONALITIES.md:L7-L27`). | No runtime state allocation, persistence/reset, observation mapping, or performance measurement. Traits must remain tendencies, not hard classes, if later implemented. |
| Squad coordination without enemy omniscience | **CONFIDENCE: LOW** proposed design only | `SquadBrain` shares allied intended tactic/destination and not unobserved enemies (`DYNAMIC_BOT_PERSONALITIES.md:L29-L43`). | Requires per-bot state and reservations/tactical locations. The plan itself admits two bots can share one point when the map supplies only one lane. |
| Android performance suitability | **CONFIDENCE: LOW** | The plans propose 5–10 Hz sensing/1 Hz tactical selection as numbers to measure, not adopted settings (`PLAYER_LIKE_BOT_PLAN.md:L49-L55`). | No device baseline, frame/CPU measurements, or integrated policy exists. |

## 4. Architecture audit

### 4.1 Current ownership is not decoded

**CONFIDENCE: HIGH.** The technical plan correctly treats control ownership as the primary gate. It lists `grAI.Start`, `Update`, `add`, the three iterator bodies, `jiaodu`, and health paths as missing or insufficiently decoded windows (`TECHNICAL_PLAN.md:L26-L46`; `GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:L120-L135`). The existence of method RVAs, generated declarations, and fields does not answer:

- whether `grAI` is instantiated by the actual offline match rather than the alternate `AIBehaviour`;
- who writes destination, `isStopped`, run/action flags, enemy references, aim, fire, reload, and death state;
- whether Update or a coroutine already handles pending paths and retries;
- whether Animator/root-motion/agent rotation already supplies physical turn;
- which coroutine factory is attack, reload, movement, or death;
- whether a proposed helper can safely call stripped Unity methods with the correct ARM/Thumb state, hidden `MethodInfo`, stack/register convention, and object lifetime.

The older review distinguishes `AIBehaviour` and `grAI` and identifies `grAI` as the target of analysis (`BOT_BEHAVIOR_REVIEW.md:L11-L16`), but that is not runtime confirmation that `grAI` controls the live scene. The checklist correctly makes this a first task (`ADAPTIVE_BOT_IMPLEMENTATION_CHECKLIST.md:L7-L14`).

### 4.2 Safe architecture: augment, do not compete

**CONFIDENCE: HIGH.** The only defensible initial architecture from the evidence is:

1. verify the live `grAI` control loop;
2. select one existing movement decision point;
3. retain the original controller as the sole movement/action owner;
4. add a bounded recovery decision only when the original controller intends movement and a verified failure condition exists;
5. submit the replacement destination through the existing agent API;
6. retain independent per-bot state with explicit reset at death/destruction/respawn/map change;
7. leave combat, damage, aim, death, and squad policy unchanged for the first experiment.

This is not a claim that the hook is presently known or safe. It is the minimum architecture that avoids two controllers fighting over the same fields. `TECHNICAL_PLAN.md:L63-L79` specifically rejects a parallel polling controller, hidden target knowledge, teleportation, unvalidated `remainingDistance`, unsafe padding/global storage, and unverified native calls. `PLAYER_LIKE_BOT_PLAN.md:L39-L48` reaches the same command-owner constraint for future target/aim/fire integration.

A useful abstract policy boundary is:

```text
original observation/state writers
          |
          v
verified movement decision point
          |
          +-- original destination, when valid
          +-- bounded recovery candidate, only on verified stall/rejection
          |
          v
existing NavMeshAgent.SetDestination
```

This boundary deliberately does **not** own the weapon, projectile, damage, Animator, death, or global enemy list. It also does not read concealed enemy coordinates. A later policy may consume host-provided observations, but the host must establish visibility, team/death filtering, and target identity first (`PLAYER_LIKE_BOT_PLAN.md:L39-L47`).

### 4.3 Per-bot recovery state

**CONFIDENCE: MEDIUM-HIGH** proposed design, consistent with the field/lifetime risks. The minimum state should be external or otherwise explicitly allocated per bot, not hidden in padding or shared globals:

- bot identity/object reference and lifecycle generation;
- current destination epoch and last candidate identity/hash;
- last measured position/time while movement is intended;
- retry/backoff counter and failed-candidate set for the current epoch;
- recovery-active flag and last accepted candidate;
- reset reason (death, destruction, respawn, map change, target/action transition).

Count lack of progress only while the original controller intends movement. Exclude deliberate stop, attack, reload, death, target/action transition, and off-mesh traversal. Separate these diagnoses: `SetDestination` rejected; destination accepted but path pending; path invalid/partial; path complete but no displacement; movement stopped by state. `GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:L44-L71` and `TECHNICAL_PLAN.md:L67-L75` explicitly require these distinctions. `remainingDistance == infinity` alone is not a stall or arrival signal because route computation can be pending/unknown.

### 4.4 Candidate generation and route validity

**CONFIDENCE: MEDIUM** proposed, not tested. A bounded recovery should use a small, predeclared candidate budget around the last valid position or intended area. Each candidate should be sampled on the permitted NavMesh area, checked for acceptable vertical displacement, and tested for complete route status using a verified `NavMesh.CalculatePath`/`NavMeshPath.status` path if the native ABI and allocation are established. The audit maps `NavMesh.CalculatePath` at `0xCC5310`, `NavMeshPath` constructor at `0xCC5AE0`, and `get_status` at `0xCC5E08`, but explicitly says allocation, lifetime, agent constraints, and calling convention are unverified (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:L56-L71`).

The candidate logic must not silently broaden area mask `1` to all areas, choose a disconnected floor, repeatedly choose one blocked point, or teleport. `SamplePosition` finds nearby NavMesh and does not prove route connectivity; `CalculatePath` returning true does not necessarily mean complete route (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:L44-L54,L137-L145`). Candidate count, timeout, displacement threshold, and backoff must be derived from a measured baseline and fixed before the comparison, not tuned after observing the result.

### 4.5 Later policy architecture, if the seam succeeds

**CONFIDENCE: LOW-MEDIUM** future proposal. The Python plans are coherent as layered specifications:

- a lower-level player-like policy gates target acquisition by host-provided visibility/LOS/range/FOV, applies hysteresis and reaction latency, and expires last-known locations;
- a higher-level personality layer turns seven traits and situation into retained tactical choices;
- a squad layer shares allied intent, not hidden enemy observations.

This decomposition is preferable to hard-coded camper/rusher classes because the personality report explicitly treats traits as tendencies and allows context overrides (`DYNAMIC_BOT_PERSONALITIES.md:L7-L14,L27-L31`). It is not evidence that any of those layers can be connected safely now. Integration must wait until observation producers, command ownership, state allocation, and performance budget are proven. The first movement experiment should establish the control seam without introducing this stack.

## 5. Historical parameter experiments

### 5.1 Fire timing: `0.35 -> 0.15`

**CONFIDENCE: HIGH — historical static edit; effect remains unverified.** `BOT_PATCH_NOTES.md:L7-L14` identifies `grAI.Update`, offset/RVA `0xCC961C`, original literal `0.35`, and replacement `0.15`; the intended effect is earlier re-engagement. `BOT_BEHAVIOR_REVIEW.md:L112-L120` correctly warns this changes cadence, not aim direction, spread, leading, or hit registration. It may make a wrongly aimed bot fire more frequently. No runtime success is recorded (`BOT_PATCH_NOTES.md:L35-L44`).

This is a useful single-variable historical arm only if the exact build and bytes are verified and it is kept separate from movement recovery. It is not a first adaptive architecture experiment because it does not produce context-dependent movement or prove target reasoning.

### 5.2 Wander radius: `30.0 -> 12.0`

**CONFIDENCE: HIGH — historical static edit; effect remains unverified.** `NewDestination` multiplies `Random.insideUnitSphere` by `30.0`, samples once, and calls `SetDestination`; the historical edit changes the literal at `0xCC9D64` to `12.0` (`BOT_PATCH_NOTES.md:L15-L20`; `BOT_BEHAVIOR_REVIEW.md:L62-L83`). A smaller radius may reduce long/invalid candidates, but can also make a bot loop locally or hesitate if no pursuit branch takes over. It does not add retry, route completion, last-seen memory, cover, or tactical decisions.

The native audit further corrects the interpretation: the one method has no local retry loop, but Update may still provide controller-wide recovery (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:L44-L54`). Therefore the radius edit cannot be called a fix without a matched runtime result.

### 5.3 Combined historical patch

**CONFIDENCE: HIGH — confounded as a behavior claim.** Applying both constants in one APK changes firing cadence and movement candidate scale simultaneously. A behavioral difference cannot be attributed to either edit without separate arms. The checklist asks for original, current parameter patch, and one new integration change (`ADAPTIVE_BOT_IMPLEMENTATION_CHECKLIST.md:L31-L37`), while the workflow insists on one change at a time (`PATCHING_WORKFLOW_FOR_OTHER_MODELS.md:L119-L132`). The historical artifacts/hash claims in `BOT_PATCH_NOTES.md:L21-L40` establish a documented prior packaging record, not a successful adaptive-bot runtime result; its own limitation says there was no emulator/device validation (`L42-L44`).

## 6. Minimal bounded experiment

### 6.1 Hypothesis and scope

**Pre-registered hypothesis (proposed):** When a verified live bot is intentionally in a movement state, its current movement request repeatedly fails to produce a valid progressing route for a measured reason, and the bot is not attacking/reloading/dying/traversing an off-mesh link, a bounded local alternative submitted through the original `SetDestination` path will reduce stuck episodes and restore useful movement without changing normal no-block behavior or unrelated bot combat/lifecycle behavior.

This is narrower than “bots become player-like.” It tests one adaptive action: **context-dependent movement recovery**. It does not test aim, fire rate, personalities, search memory, squad coordination, cover, damage, death, or full navigation intelligence.

### 6.2 Required preconditions (Gate A/B)

Do not patch until these are satisfied:

1. **Static ownership map:** decode `Start`, `Update`, `add`, `kii1.MoveNext`, `oves.MoveNext`, `rell.MoveNext`, `jiaodu`, and health/death windows listed in `TECHNICAL_PLAN.md:L34-L46` / `GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:L120-L135`. Record every writer to destination/stopping, `run`, `dao`, `act`, `over`, ammo, enemy, and relevant Animator parameters.
2. **Live-controller confirmation:** establish that the selected offline match actually instantiates `grAI`, not merely that metadata contains the class.
3. **Original baseline:** use the exact original APK/native identity, one map, fixed spawn/positions, bot count, weapon, difficulty, and scenario. The baseline must include a no-block control and a reproducible blocked-path episode. `TECHNICAL_PLAN.md:L48-L61` provides the required scenario families.
4. **Failure qualification:** show that the bot intends movement, is alive and not in action exclusion states, and then repeatedly exhibits the chosen failure signature. Record whether rejection, pending timeout, invalid/partial path, or no displacement is the failure.
5. **Build guard:** verify exact original bytes, ARM32/Thumb mode, segment/file mapping, and a rollback artifact before any implementation. The reports explicitly state that existing RVA/offset mentions are not patch specifications (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:L127-L135`).

If the original controller already recovers in the baseline, the recovery hypothesis fails and no recovery patch should be attempted (`TECHNICAL_PLAN.md:L44-L46`).

### 6.3 Arms and controls

Use separate, hash-recorded complete APKs/builds. The preferred minimal set is:

| Arm | Change | Purpose |
|---|---|---|
| **O-block / O-free** | original unmodified build | blocked-path and no-block controls; establishes natural failure and normal movement |
| **H-radius (optional historical arm)** | only `30.0 -> 12.0`; leave fire timing at `0.35` | isolates the historical movement-parameter claim |
| **R-block / R-free** | only the new bounded recovery at the verified decision point; keep historical constants at original values | tests the adaptive hypothesis without cadence confounding |

If resources allow, add **H-fire** (`0.35 -> 0.15`, radius unchanged) solely as a historical cadence comparator. Do not combine H-fire, H-radius, and R in the primary causal comparison. If the exact prior APK is unavailable, omit the historical arms and state that limitation; do not reconstruct them from unverified bytes.

Within every build, use both:

- **blocked-path condition:** repeated, deterministic obstacle/invalid-goal setup that is legal in the map and keeps the bot alive and intended to move;
- **no-block condition:** same map/spawn/bot count/weapon/difficulty and an open route.

Use at least one second bot whose policy state is not the selected test bot. Check that it does not inherit recovery counters or destination state. Include an attack/reload/death/respawn observation after movement episodes as a guard, but do not treat those as primary endpoint data.

### 6.4 Candidate behavior specification

The candidate policy is deliberately bounded:

1. On each destination epoch, maintain progress samples only while movement is intended.
2. Wait for path calculation according to observed `pathPending` behavior; do not classify pending as failure prematurely.
3. If `SetDestination` rejects, record rejection and select at most the predeclared small number of alternatives.
4. If a path is invalid/partial, reject it; do not teleport or broaden the area mask.
5. If a complete path is accepted but progress remains below the predeclared threshold for the predeclared timeout, select another local candidate, excluding prior failed points and applying backoff.
6. On success, return command flow to the original controller and clear recovery state at arrival/target/action/lifecycle transitions.
7. On candidate-budget exhaustion, fail safely: preserve or clear the original destination according to the traced original semantics, and do not spin in an unbounded loop.

Candidate radius, count, timeout, displacement threshold, and backoff are **not** locked by existing evidence. They must be measured from the original agent speed, stopping distance, update cadence, and map geometry before the run. This requirement is explicit in `TECHNICAL_PLAN.md:L67-L75`.

### 6.5 Primary metrics and decision rule

Record per bot and per episode:

- destination submissions and `SetDestination` accepted/rejected result;
- path pending duration, `hasPath`, route status (if safely observable), and `isStopped`;
- displacement/velocity while movement is intended;
- time from qualified stall to valid resumed progress;
- recovery success, candidate count, repeated-candidate rate, and false recovery during deliberate stop/action;
- time stuck and fraction of episode stuck;
- no-block travel/arrival behavior;
- secondary-bot independence;
- visible fire/reload, death/respawn, and stale-state behavior after the episode;
- device/Android version, map/scenario, bot count, APK/native hashes, elapsed observation, and failures.

Pre-register a pass rule before looking at candidate results. A concrete example is: the recovery arm must improve the blocked-condition median time-to-progress and recovery proportion relative to O-block over repeated matched episodes, while showing no material regression in O-free movement and no observed state leakage or major frame/performance regression. The exact numeric margins and episode count must be chosen from the baseline and device budget before testing; they must not be selected after seeing outcomes. A failed primary endpoint, even with prettier animation or more firing, is a failed recovery experiment.

No device telemetry is available in the reviewed checkout. If only phone video/notes are possible, label them **user-observation** and report only what is visible; do not claim internal path states. `DYNAMIC_MOVEMENT_TRACE.md:L39-L49,L73-L89` describes a read-only tracing design, but also records that no device/emulator trace ran (`L5-L9`).

### 6.6 Falsifiable outcomes

The experiment should be able to produce each of these outcomes:

- **Supports recovery:** O-block repeatedly stalls with qualified movement intent; R-block selects valid alternatives and resumes progress more often/faster; R-free remains comparable to O-free; no secondary-bot or lifecycle regression.
- **Rejects the recovery hypothesis:** O-block does not reproduce a qualified stall; or the original controller already retries; or R does not improve qualified recovery; or any improvement is explained by a changed historical radius/cadence; or R introduces false recovery, state leakage, teleport-like movement, or material no-block regression.
- **Identifies a different root cause:** `SetDestination` is accepted and path is valid but the bot is stopped by an action/Animator/controller writer; or the visible “stall” is an intentional stop; or path is complete but the observation target/animation makes motion look absent. In this case do not widen candidate sampling; revise the ownership map.

## 7. Personality and historical architecture plans

### 7.1 Player-like policy

**CONFIDENCE: HIGH that it is a specification, not an implementation.** The plan defines target visibility/LOS/range/FOV gating, hysteresis, reaction latency, capped turning, aim variation, expiring last-known positions, tactical modes, path-valid candidate selection, deterministic seeds, and test coverage (`PLAYER_LIKE_BOT_PLAN.md:L26-L37,L57-L63`). It explicitly says the model does not replace `grAI`, does not shoot or move real APK bots, and needs game-generated observations and a port to Unity/IL2CPP.

Its integration contract is architecturally sound in two respects: host observations must supply visibility and team/death filtering, and there must be one owner per movement/fire command (`PLAYER_LIKE_BOT_PLAN.md:L39-L48`). Its proposed 5–10 Hz sensing and roughly 1 Hz tactical selection are tuning hypotheses, not supported runtime settings (`L49-L55`).

**Recommendation:** retain it as a testable future policy specification. Do not use its Python tests as evidence of Android behavior. Port only after the recovery seam, perception ownership, target identity, physical aim, action coroutines, and per-bot storage are proven.

### 7.2 Dynamic personalities and squad

**CONFIDENCE: HIGH that the design is internally coherent; LOW that it is deployable.** Seven independent 0–1 traits, seeded distinct mixtures, situation-sensitive utility selection, retained tactic intervals, boredom pressure, and critical reload/retreat overrides avoid permanent role stereotypes (`DYNAMIC_BOT_PERSONALITIES.md:L7-L27`). Sharing only allied intended tactic/destination protects against direct enemy omniscience (`L29-L43`).

The plan is honest about a key limitation: when a map has one direct lane, multiple bots can still choose the same location; real tactical points and reservations are needed. That makes the personality layer dependent on map-derived candidate generation, not a substitute for navigation/perception. The reported 28 passing Python tests (`DYNAMIC_BOT_PERSONALITIES.md:L45-L54`) demonstrate model-level regression coverage only.

**Recommendation:** implement no personality state in the first native experiment. Later, introduce one deterministic trait/tactic layer only after movement and observation are stable; compare seeded variety, safety overrides, spacing, CPU cost, and action conflict separately.

## 8. Contradictions and corrections

1. **`IDEA_PLAN.md:L30-L35` calls `TECHNICAL_PLAN.md` intentionally empty, but the current plan is a populated evidence-gated draft.** The current checkout's `TECHNICAL_PLAN.md:L1-L6,L112-L117` is the authoritative newer state. Treat the idea document's “empty” wording as historical project intent, not current status.
2. **Angle-only versus raycast-plus-angle perception.** `BOT_BEHAVIOR_REVIEW.md:L102-L110` says `raw` cannot be called a complete LOS test and describes a strong angle-only interpretation. The newer native audit proves ray construction, `Physics.Raycast`, collider retrieval, exact GameObject equality, then angle gating (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:L25-L42`). Use the newer correction: raw is a raycast-plus-hemisphere gate, still not a complete perceptual model.
3. **Missing physical rotation labeled high-confidence versus unresolved.** The older review ranks visual aim without physical rotation as high-confidence (`BOT_BEHAVIOR_REVIEW.md:L135-L151`). The native audit narrows this: the inspected method itself does not set rotation, but Update, NavMesh automatic rotation, root motion, and `jiaodu` are not excluded (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:L89-L100`). Treat missing rotation as a hypothesis requiring a four-way physical-facing/muzzle/Animator/target test.
4. **NewDestination “weak recovery” versus controller-wide recovery unknown.** The older review says no visible retry/fallback/path validation (`BOT_BEHAVIOR_REVIEW.md:L75-L83,L141-L143`). The audit agrees for that body but explicitly says Update/iterators may recover elsewhere (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:L44-L54`). The checklist's wording about an “unbounded loop” (`ADAPTIVE_BOT_IMPLEMENTATION_CHECKLIST.md:L15-L21`) is not supported by the body: there is no local loop. The correct next action is tracing callers/writers, not replacing a nonexistent loop.
5. **Historical patch artifact claims versus runtime success.** `BOT_PATCH_NOTES.md:L21-L40` documents hashes and archive/signature checks for a prior experiment, while `L42-L44` says no live gameplay validation. Do not turn packaging verification into an adaptive-behavior result.
6. **“Executable Python prototype” versus branch contents.** `PLAYER_LIKE_BOT_PLAN.md:L1-L5,L26-L37` and `DYNAMIC_BOT_PERSONALITIES.md:L1-L5` both state that referenced experimental files are from other branches and absent/not integrated here. Their designs/tests are historical specifications, not checkout implementation.
7. **“No locally accessible original native library” in historical reports versus current checkout.** The checkout contains `source-evidence/raw/libil2cpp.so` (an ARM32 ELF, 16 MB) and other raw artifacts. The reports' statement is best read as “no usable native retrieval/coverage through the prior connector or no original APK/device,” not as permission to ignore the raw evidence. Even with the raw file present, missing disassembly/control-flow and runtime proof remain real blockers.

## 9. Explicit unknowns

These are not resolved by method names, field offsets, generated declarations, or the Python prototypes:

- Which class/prefab is active in the actual offline match and whether all bots use the same controller.
- Exact `Start`/`Update`/`add` state transitions and all destination/stopping/action writers.
- Whether Update or any iterator already retries paths, clears stale destinations, or deliberately stops.
- Meaning and lifecycle of `run`, `dao`, `act`, `over`, `amme`, `ammee`, `was`, `sde`, `enemy`, and Animator parameters in the live match.
- Coroutine string names and whether syntactic start sites can overlap in practice.
- Physical body rotation, agent automatic rotation, root motion, `jiaodu` behavior, weapon/muzzle orientation, and projectile ownership.
- Target root versus child collider hierarchy and the runtime effect of exact hit-GameObject equality.
- Physics ray mask/trigger policy, target range, caller semantics, reaction-time and memory semantics.
- NavMesh agent speed, stopping distance, avoidance, area mask, on-mesh status, route topology, and map-specific reachable candidates.
- Safe allocation/lifetime for per-bot state and verified ABI/hidden-argument conventions for every proposed native call.
- Exact ELF file/segment mapping and original bytes at historical or proposed modification sites; the cited RVAs are not sufficient patch specifications.
- Whether a complete APK and target device can be reproduced, signed, installed alongside the original, and tested without save/signature loss.
- Device CPU/frame budget and whether any proposed sensing/tactical cadence is affordable.

## 10. Handoff and implementation-readiness judgment

**CONFIDENCE: HIGH — not implementation-ready.** `ASTRA_SOL_HANDOFF.md:L7-L17` asks the reviewer to resolve live class, coroutine ownership, physical rotation, NavMesh stalls, Animator parameters, projectile ownership, and separate per-bot policy state before implementation. The current technical plan records those as unresolved and says no native insertion, APK build/sign/install, phone baseline, or runtime improvement has been completed (`TECHNICAL_PLAN.md:L26-L31,L112-L117`). The checklist is explicitly unchecked and research-only (`ADAPTIVE_BOT_IMPLEMENTATION_CHECKLIST.md:L1-L3`).

Implementation can become ready only after Gate A static ownership, Gate B matched baseline, and Gate C exact integration specification pass. The exact native method/RVA, displaced bytes/instructions, ARM/Thumb mode, register/stack preservation, floating-point convention, hidden parameters, storage/lifetime, rollback, and falsifiable controls must be written before editing a working copy (`TECHNICAL_PLAN.md:L77-L89`; `PATCHES_AGENTS_ARCHIVE.md:L1-L4`). The immutable raw evidence must not be modified. APK packaging must replace only the verified native entry in a copy, preserve unrelated assets, sign the complete APK, and record hashes/results (`TERMUX_APK_UPDATE_WORKFLOW.md:L15-L31`).

## 11. Recommended next tests (ordered)

1. **Static ownership test:** disassemble the listed Start/Update/add/MoveNext/jiaodu/grsethp windows; produce a state-writer table and transition map. Pass only if it explains deliberate stop, movement, attack, reload, target loss, and death, not merely metadata names.
2. **Live controller test:** in an exact original build, establish whether a match bot is `grAI`, while labeling phone/video observations as user-observation. Do not infer activation from class presence.
3. **Movement baseline:** use no-enemy, open-route, blocked-route, target-visible/occluded, target-loss, reload, death/respawn scenarios. Record destination requests, visible intent, stuck episodes, and unaffected-bot behavior.
4. **Path-state diagnostic:** where authorized and available, use the read-only trace design to compare `SetDestination`, `pathPending`, `hasPath`, remaining distance, velocity, and `isStopped`; otherwise report only visible facts.
5. **Collider identity test:** with prefab/scene inspection, compare requested target root versus child collider hit object under the raw equality gate; test both visible and occluded targets without removing LOS.
6. **Aim ownership test:** simultaneously observe body forward, weapon/muzzle direction, Animator parameter, and target displacement for targets ahead, side, and behind. This can falsify the missing-rotation hypothesis without changing fire rate.
7. **Historical arms:** if exact inputs are available, run radius-only and fire-only parameter arms separately; never claim either is adaptive without matched runtime endpoints.
8. **Minimal recovery A/B:** after the prerequisites, run O-block/O-free versus R-block/R-free with fixed candidate budget and predeclared pass rule. Include a second bot and post-episode attack/reload/death/respawn guards.
9. **Failure triage:** if recovery fails, classify rejection/pending/invalid path/action writer/intentional stop before changing thresholds. Do not respond to an ownership failure by adding a parallel controller.
10. **Only after recovery:** add expiring last-known search using verified visible observations, then one tactical reposition action, then measured personality variety. Keep fire, damage/death, squad coordination, and camera changes in separate experiments.

## Bottom line

The evidence supports a disciplined direction: **verify the original control loop, then test one bounded movement-recovery action through that loop.** It does not support a claim that player-like behavior, dynamic personalities, squad tactics, physical aim correction, or even a controller-wide navigation defect is implemented. Historical constants and Python tests are useful controls/specifications, but neither substitutes for a matched complete-APK phone observation. A successful first milestone is a repeatable, context-dependent alternative destination for one live bot, with no-block, second-bot, combat/lifecycle, performance, hash, and rollback controls—not a faster fire cadence or a larger AI architecture.
