# Round 2-06 — Original control-flow ownership audit

**Subject:** Original control-flow ownership audit  
**Repository/branch:** `/tmp/cfmobileoffline-version3`, `version3/implementation3`  
**Build identity used by the records:** `CrossFire_Mobile_Offline_9.99_`; original APK SHA-256 `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`; native SHA-256 `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`  
**Audit status:** static/forensic reconciliation only. No APK was patched, built, installed, or executed by this audit; no Android runtime observation is claimed. I did not access or modify `source-evidence/raw/`. Existing native-disassembly reports are treated as static evidence supplied by the checkout. Host ARM replays and packaging results are treated as host evidence, not game/runtime evidence.

## 1. Scope and method

This report answers one question: **after the later native coverage, who owns movement gates, physical turning, action transitions, and target-loss behavior in the original controller?** It reconciles:

- `knowledge-system/findings/GRAI_ORIGINAL_APK_CONTROL_FLOW.md`;
- `knowledge-system/findings/REVERSE_ENGINEERING_FINDINGS.md`;
- `knowledge-system/findings/OPEN_QUESTIONS.md`;
- `knowledge-system/vault/GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md`;
- the current `TECHNICAL_PLAN.md`;
- existing `manusresearch` reports, especially `01-movement-navigation.md`, `02-perception-targeting.md`, `03-combat-damage-death.md`, `04-animation-runtime-ownership.md`, `09-native-control-analysis.md`, and `round2-01-e1-contract.md` through `round2-05-apk-workflow.md`.

The later coverage is not one undifferentiated proof source. It combines instruction-level/native static analysis, generated metadata joins, serialized-asset observations, host control-flow replay, and proposed phone tests. The labels below mean:

- **HIGH / confirmed-static:** an instruction, call, field effect, serialized value, or control-flow relationship is directly documented by the cited native/asset analysis. It is not an Android runtime claim.
- **MEDIUM / inferred:** the effect is strongly suggested by native structure, string resolution, or cross-report ownership, but source semantics, all callers, or live wiring are incomplete.
- **LOW / UNKNOWN:** not established without a matched runtime/component trace, serialized context, or further bounded static coverage.
- **HOST:** execution of ARM bytes or mocked Unity values on the host. Host evidence validates the modeled branch, not live NavMesh, Animator, physics, or gameplay.

Generated names (`grAI`, `dao`, `act`, `kii1`, `rell`, `oves`, `enemy`, and similar) are used only as metadata labels. Conclusions rely on offsets, instruction effects, call placement, and resolved string/native relationships rather than assuming those names are original C# semantics.

## 2. Executive ownership conclusion

### 2.1 Strongest static owner: `grAI.Update`, but not proven live in every match — **HIGH static / MEDIUM live attachment**

The later native coverage changes the earlier “ownership unresolved” conclusion. Among the reviewed windows, `grAI.Update` is now the **sole demonstrated per-frame owner** for the following related operations:

1. applying the previous/current movement-intent state to `NavMeshAgent.speed`;
2. calling `add()` for target/candidate enumeration;
3. reading `pathPending`, `remainingDistance`, `stoppingDistance`, `hasPath`, and `velocity`;
4. changing the `run` byte and scheduling timed destination reselection;
5. calling `NewDestination()`;
6. entering the target/action branch, including `raw()` validation and the physical `LookAt` call after an accepted target.

This is a claim about the analyzed native control windows, not proof that every visible bot in the selected offline mode has a live `grAI` component. The current plan correctly says that the active mode still needs observation (`TECHNICAL_PLAN.md:7-21,50-58`). The earlier alternate-controller concern remains valid: `AIBehaviour` and other controller-like metadata exist, so class presence alone is not a live component census.

**Derivation:** `manusresearch/09-native-control-analysis.md:17-32,74-85` records the direct `Update` reads/writes and calls; `manusresearch/01-movement-navigation.md:22-28,51-74` gives the control-flow interpretation; `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:31-43` maps state/command ownership; `TECHNICAL_PLAN.md:15-21` explicitly adopts the corrected static findings.

### 2.2 Ownership is distributed by command, not one “AI method” — **HIGH static**

The original controller is integrated rather than a set of independent policy owners:

| Command/state | Static owner or writer | Correct interpretation and boundary |
|---|---|---|
| Movement intent, run animation, agent speed | `grAI.Update` | `run` and speed are controlled in the per-frame path. `run=true` selects speed `6.5`; `run=false` selects speed `0`. This is not evidence of `agent.isStopped=true`. |
| Destination generation/submission | `grAI.NewDestination`, called by `Update` | One random candidate, one `NavMesh.SamplePosition`, then one `SetDestination`; no local complete-path check or local retry. |
| Timed movement reselection | `grAI.Update` | `dao`/`nextfire` are used in the existing scheduler. Reselection is a bounded roaming behavior, not proven robust stuck recovery. |
| Candidate enumeration/selection | `grAI.add` | Enumerates the candidate list, filters candidates, calls `raw`, and writes `act`/`sde` on accepted paths. Exact semantic names remain partly inferred. |
| Target validity/loss | `grAI.Update` plus `add` | `raw` is re-evaluated; false paths clear action/selected-target state. No last-seen/search state is shown in the reviewed windows. |
| Physical turning toward an accepted target | `grAI.Update` | Later coverage shows `Transform.LookAt(Vector3)` at `0xCC97CC` after `raw` succeeds. This corrects the earlier whole-controller “physical rotation unresolved” wording. |
| Directional animation values | `checkTargetDirForMe` -> `setAnim` | The checked helper still writes coarse Animator floats; that is separate from the `Update` `LookAt` path. |
| Action dispatch | `Update`/`kd` | `kd` reaches string-named coroutine starts under `se`, `ammee`, and signed `amme` gates. It dispatches; the iterators perform the action transitions. |
| Shot/action cooldown | `kii1.MoveNext` | Native body decrements `+0x2C`, sets action gate `+0x25`, triggers `ki`, invokes `kidd`, applies effect/audio, waits on the weapon interval, then clears the gate. Role is strongly mapped by body plus resolved string. |
| Reload | `rell.MoveNext` | Native body clears/sets reload gate `+0x3C`, sets action gate, plays `rel`, waits about 2.8 seconds, restores ammo from the item/weapon path, and reopens the gate. |
| Death/respawn lifecycle | `oves.MoveNext` | Native body disables agent/collider-related state, calls `jiaodu.ove`, clears targeting/action flags, waits, relocates to a root spawn, re-enables/reset fields, and restores health/collider state. |
| Damage/attacker attribution | `grsethp.shp`, `grAI.shp`, and weapon/effect paths such as `fire.kus` | Damage and feedback are distributed. `enemy +0x60` must not be conflated with selected target `sde +0x40`. |

This table describes **static writer/command ownership**, not proven runtime ordering or live prefab wiring. The high-confidence static state table in `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:29-43` is the most compact current map; `04-animation-runtime-ownership.md:29-62` provides the broader writer inventory.

## 3. Correction 1 — movement gates and recovery ownership

### 3.1 Original movement gate: path state first, recovery only on the non-arrival path — **HIGH static; HOST corroboration**

The original `Update` reads `pathPending`, then compares `remainingDistance` with `stoppingDistance`. The `hasPath` and `velocity` checks are **behind the non-arrival distance gate**. If `remainingDistance <= stoppingDistance`, the controller sets `run=0` and bypasses the has-path/velocity reselection path. If the bot is not arrived, the controller sets `run=1`, updates directional animation from `pathEndPosition`, and then evaluates `hasPath` and velocity before a timer-gated `NewDestination` call.

This corrects any earlier broad statement that the controller always uses `hasPath`/velocity to diagnose a stationary bot. A stationary bot that is already within stopping distance is not equivalent to a stationary bot that is non-arrived. Positive-infinity `remainingDistance` follows the non-arrival side in the documented host replay, but infinity/unknown distance remains an engine state that must not be treated as a universal stall diagnosis.

**Evidence and derivation:** `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:17-19` states the getter set and arrival-gated branch; `manusresearch/01-movement-navigation.md:51-62` annotates the call sites and timer; `manusresearch/round2-01-e1-contract.md:48-70` explains that the E1 insertion inherits the upstream branch rather than re-testing these terms locally. The host replay evidence is limited to mocked Unity values (`round2-01-e1-contract.md:109-129`).

### 3.2 Existing recovery is `Update` reselection, not `NewDestination` retry — **HIGH static**

`NewDestination` samples a single random point, projects it to NavMesh with a maximum distance of 100 and area mask 1, and submits the sampled position through `SetDestination`. Its local body does not inspect path completion, `pathStatus`, or the Boolean result of `SetDestination`, and has no local retry loop. Separately, `Update` can schedule a later `NewDestination` request when the non-arrived path has no path or zero velocity and the existing timer permits it.

Therefore these statements are both true and must not be collapsed:

- **“`NewDestination` has no local retry/path-completion validation.”** HIGH static.
- **“The original controller already has timer-gated destination reselection.”** HIGH static.
- **“The original game has a proven stuck-movement defect.”** LOW/UNKNOWN; no runtime trace establishes that the branch is reached for the reported symptom.

**Evidence:** `manusresearch/01-movement-navigation.md:36-62`; `GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:44-56`; `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:17-19,41-43`.

### 3.3 E1's gates are composite, not all payload-local — **HIGH static / MEDIUM portability**

The current E1 contract should be read as:

> The original control flow must first reach `pathPending=false` and `remainingDistance>stoppingDistance`; inside that fall-through, E1 additionally requires `act=false`, `se=false`, `ammee=true`, no off-mesh traversal, and exactly zero velocity before arming its two-second watch.

The payload itself checks the local state/off-mesh/velocity terms. It does not independently fetch `pathPending` or compare remaining/stopping distance. Calling all of these “payload conditions” without saying that two are inherited from the original branch is a documentation weakness, not a behavioral contradiction in the pinned build.

**Evidence:** `TECHNICAL_PLAN.md:23-29`; `round2-01-e1-contract.md:54-70,142-149`; `implementation/native/grai_recovery_e1.s:9-35` as cited by that audit. The host suite exercises mocked controls, not a Unity path (`round2-04-host-tests.md:48-65`).

### 3.4 What this means for ownership

A replacement every-frame movement controller would compete with the original `Update` over speed, run state, destination timing, and action exclusions. The defensible architecture is to augment one verified `Update` decision point, reuse `NewDestination`/`SetDestination`, and preserve the original gates. This is a proposed integration rule, not proof that E1 improves movement. `TECHNICAL_PLAN.md:23-29,50-58` and `GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:149-155` make the same distinction.

## 4. Correction 2 — physical `LookAt` rotation versus animation-only evidence

### 4.1 New correction: `Update` physically turns after accepted target validation — **HIGH static**

The earlier reports were correct only for the narrow body they inspected: `checkTargetDirForMe` computes relative direction and calls `setAnim`, while `setAnim` writes an Animator float. They were not correct as a whole-controller statement that no physical turn is present. Later native coverage finds a `Transform.LookAt(Vector3)` call in `Update` at `0xCC97CC`, after `raw` succeeds. The current original-APK finding therefore maps **physical facing** to `Update`, not to `checkTargetDirForMe` or an unverified `jiaodu` rotation path.

The static conclusion is:

1. candidate selection/validity is established first through `add`/`raw` and the action branch;
2. after a target passes the preceding gate, `Update` constructs a target point using the bot's current vertical coordinate and calls `LookAt`;
3. `checkTargetDirForMe` remains an Animator-direction path used for movement/path-end direction and possibly other coarse directional state;
4. `jiaodu.ove` is mapped in the death/lifecycle coroutine and its reviewed body does not establish a physical rotation setter.

**Evidence:** `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:20,25,40`; `TECHNICAL_PLAN.md:15-21`; correction history in `04-animation-runtime-ownership.md:17-27,64-82`; native body ownership summary in `09-native-control-analysis.md:17-32,74-85`.

### 4.2 Important gate ordering and boundary — **HIGH static / LOW runtime effect**

`LookAt` is not evidence that the controller can acquire a target from any bearing. `raw` first performs the raycast/hit-GameObject equality and approximately 90-degree front-hemisphere test. The `LookAt` call occurs after an accepted target path. Thus physical turning can maintain or align an accepted target, but it does not by itself remove the initial LOS/facing gate. The exact muzzle/weapon-child orientation and shot direction remain unobserved.

The corrected wording should be:

- **Supported:** “`Update` physically turns toward an accepted combat target.” HIGH static.
- **Not supported:** “The bot's body/muzzle always aligns with the target at firing.” LOW/UNKNOWN runtime.
- **Not supported:** “`checkTargetDirForMe` is the physical turn owner.” Its body only proves Animator float writes. HIGH for the narrow negative, not for global absence.

`raw`'s exact hit-object comparison also means a root target versus child collider mismatch remains a viable rejection hypothesis; do not remove the gate or widen it based on the old animation-only theory (`02-perception-targeting.md:72-97,137-147`).

## 5. Correction 3 — action ownership is now mapped, but runtime action behavior is not

### 5.1 Dispatch versus execution ownership — **HIGH static**

The older action reports correctly identified two `StartCoroutine(string)` sites in `kd`, but left their roles partly unresolved. The later coverage resolves the generated string targets and maps the iterator effects. The correct ownership model is:

- `Update` owns the per-frame decision path and reaches `kd`/action logic.
- `kd` owns dispatch gates: it checks `se`, `ammee`, and signed `amme` conditions before starting string-named iterators.
- The iterator `MoveNext` bodies own the actual temporal action transitions and action-field writes.
- Weapon/effect/damage components remain separate owners for effects and health mutation; a policy must not substitute direct `grsethp.shp` or direct health subtraction for firing.

**Evidence:** `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:21-24,31-43,45-47`; `manusresearch/03-combat-damage-death.md:35-77`; `manusresearch/04-animation-runtime-ownership.md:98-108`.

### 5.2 `kii1`: shot/cooldown owner — **HIGH static role mapping; LOW runtime cadence/hit-rate**

The resolved string target and `MoveNext` body show: `se=true`, decrement of `amme`, Animator trigger `ki`, weapon audio/effect work, a call through `kidd`, effect activation/destruction behavior, a wait based on the item's fire interval, then `se=false`. This is sufficient to correct the old description that action ownership was wholly unknown and to reject the historical interpretation that the 0.35 literal is the firing interval. The 0.35 literal is in a running-effect/timer branch, while the actual weapon cadence waits on the item interval (`GRAI_ORIGINAL_APK_CONTROL_FLOW.md:21-23`).

It still does not prove hit rate, projectile behavior, muzzle alignment, or that every weapon uses this path. Those require the original game/runtime and weapon-specific tests.

### 5.3 `rell`: reload owner — **HIGH static role mapping; LOW runtime transition timing**

`rell.MoveNext` sets the reload/action gates, writes the reload Animator state (`rel`), plays reload audio, waits about 2.8 seconds, restores ammo from the item path, clears the action state, and reopens the reload-ready gate. The exact field labels are metadata, but the combined string, wait, animator, ammo, and gate effects make reload ownership a high-confidence static conclusion.

The remaining runtime questions are whether `kd` starts it in all intended empty-ammo conditions, whether action starts overlap, and whether a live weapon/prefab uses the same serialized item data.

### 5.4 `oves`: death/respawn owner — **HIGH static lifecycle mapping; LOW runtime scene/reset behavior**

The new body maps `oves` to the health/death/respawn lifecycle, not wandering. The death gate in `Update` starts the iterator; `MoveNext` disables the agent, invokes the `jiaodu.ove` death response, waits about three seconds, clears targeting, relocates to a root spawn, waits briefly, re-enables the agent, resets health to 100, clears `over`, and restores collider/state. This corrects the earlier medium/low wording that `oves` could be any effect/action routine.

The static body does not by itself prove that every live death reaches this path, that the serialized root spawn is valid in the selected mode, or that all coroutines are cancelled/cleanly reset across respawn. Those are runtime/lifecycle questions, not reasons to continue calling `oves` a wander action.

### 5.5 E1 consequence

E1 must remain a movement-only augmentation. It must not write `run`, `se`, `amme`, `ammee`, `over`, `hp`, target fields, Animator action parameters, or weapon/damage state. Its existing exclusions (`act`, `se`, `ammee`, off-mesh, exact-zero velocity, and inherited non-pending/non-arrival path) are ownership-preserving guards. The host suite proves only the mocked branch and byte behavior (`round2-01-e1-contract.md:90-107,109-129`; `round2-04-host-tests.md:48-65`), not non-interference on Android.

## 6. Correction 4 — target acquisition and target-loss behavior

### 6.1 Acquisition owner: `add` enumerates; `Update` validates and acts — **HIGH static topology / MEDIUM semantic labels**

`add` walks the candidate list at `+0x64`, filters object existence/component/team-like state, calls `raw`, and on an accepted path writes `act` and `sde`. `Update` later reads target/action references, calls `raw` again where needed, and enters the physical `LookAt` path only after acceptance. This is a two-stage ownership model, not a single `enemy` field lookup.

The offsets must remain separate:

- `enemys +0x64`: candidate list enumerated by `add`;
- `sde +0x40`: directly written selected/accepted object in the acquisition path;
- `enemy +0x60`: written by `grsethp.shp` from a damage object argument, consistent with attacker/response attribution;
- `zhu +0x54` and `act +0x24`: action/validity state used and cleared by `Update`/`add`.

The old tendency to call `enemy` the current acquisition target is therefore corrected. It is not safe to merge `enemy`, `sde`, and the list candidate in policy or instrumentation.

**Evidence:** `manusresearch/02-perception-targeting.md:21-31,43-57,99-125`; `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:35,39`; `03-combat-damage-death.md:69-77`.

### 6.2 On current static evidence, target loss is clear-and-reacquire, not last-seen search — **HIGH for reviewed paths / MEDIUM for whole-program absence**

When `raw` fails in the reviewed action/selection branches, the controller clears action/selected-target state (`act`, `zhu`, and/or `sde` according to branch). `add` also has an explicit clear path when no acceptable candidate survives. Each `raw` call recomputes current positions, raycast/hit identity, and current forward angle; the reviewed windows show no cached last-known position, visibility timestamp, hysteresis timer, search waypoint, or target-memory write.

The safest static statement is therefore:

> The covered `grAI` path re-evaluates visibility immediately and has explicit target/action clearing on loss; it does not demonstrate last-seen pursuit or search behavior.

This does **not** prove that no other controller, scene manager, weapon routine, or omitted helper ever maintains target memory. It also does not prove that `enemy` is cleared on LOS loss; its damage-path write makes it a separate attacker/response reference until all consumers are traced.

**Evidence and derivation:** `manusresearch/09-native-control-analysis.md:28-32`; `manusresearch/02-perception-targeting.md:99-135,157-171`; `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:35,39`; current plan's future proposal for expiring last-known target position (`TECHNICAL_PLAN.md:60-64`).

### 6.3 Runtime boundary

No record shows a live target being hidden, the subsequent `raw` result, or the visible movement/action response. Thus “target loss clears state” is static control-flow evidence, while “the bot immediately stops, wanders, or resumes combat in the selected mode” is LOW/UNKNOWN runtime. The Python policy's target persistence and expiring last-known position remain proposed behavior, explicitly not integrated (`PLAYER_LIKE_BOT_PLAN.md:26-37,39-48`).

## 7. Reconciled contradictions and stale statements

1. **“Missing native windows” versus later native coverage.** `REVERSE_ENGINEERING_FINDINGS.md:22-28` and the earlier `GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:5-10,122-137` describe the curated excerpt as lacking `Start`, `Update`, `add`, iterator bodies, and `jiaodu`. That was accurate for the earlier excerpt. `manusresearch/09-native-control-analysis.md:74-85` and `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:13-43` record later static coverage from the matched original-APK/native analysis. The correct current statement is: **the control windows are statically covered in the later report, but runtime ownership/live attachment remains unverified.** The old “missing window” text is provenance, not the current conclusion.

2. **“Animation direction does not prove physical turning” versus `Update.LookAt`.** `02-perception-targeting.md:137-147` and `04-animation-runtime-ownership.md:64-82` remain correct about `checkTargetDirForMe`/`setAnim` in isolation. They must not be generalized to the whole controller after `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:20` identifies `LookAt` at `0xCC97CC`. The current conclusion is physical target turning in `Update`, with animation direction as a separate path; muzzle alignment is still unknown.

3. **“`oves` role unresolved” versus death/respawn mapping.** Older `03-combat-damage-death.md:45-55,97-103` correctly described the earlier partial body evidence as insufficient. The later original-APK finding (`GRAI_ORIGINAL_APK_CONTROL_FLOW.md:24,38,47`) resolves the static role to death/respawn. Runtime death reachability, spawn validity, and reset ordering remain open.

4. **“No recovery in `NewDestination`” versus `Update` reselection.** These are different scopes, not contradictory claims: `NewDestination` has no local retry/path validation, while `Update` has a timer-gated re-request (`01-movement-navigation.md:36-62`; `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:17-19`).

5. **`enemy` as target versus attacker reference.** Earlier target language is corrected by the separate `sde` acquisition write and `enemy` damage-path write (`02-perception-targeting.md:112-125`; `03-combat-damage-death.md:69-77`). A policy must log both independently.

6. **E1 predicate wording.** The plan lists pending/non-arrival, local state, off-mesh, and velocity terms together (`TECHNICAL_PLAN.md:23-29`), but the payload only checks the local terms; the first two come from the original branch. This is the documentation correction identified by `round2-01-e1-contract.md:142-149`, not a behavior contradiction.

7. **Static ownership versus runtime acceptance.** The plan's line 13 says the original-APK findings supersede earlier gaps, but lines 5, 50-58 still correctly say Android/in-game acceptance is pending. Host tests, signed archives, hashes, or generated names cannot be promoted to runtime claims (`round2-04-host-tests.md:10-16`; `round2-05-apk-workflow.md:10-20`).

## 8. Explicit unknowns after the correction

### Live attachment and execution

- Whether the selected offline mode instantiates this `grAI` class, invokes its `Start`/`Update`, and uses the examined prefabs; static manager/prefab references are not a live instance trace.
- Whether another component writes the same agent speed, Transform rotation, Animator, action fields, or target references in that mode.
- Whether `Update.LookAt` runs for every shot-relevant target or only the accepted branch observed statically.

### Movement and gates

- Whether the reported stationary symptom is non-arrived/non-pending/exact-zero velocity, a pending path, slow drift, deliberate stop, disabled agent, off-mesh transition, or an alternate controller.
- Whether `SetDestination` succeeds for each sampled point, whether the resulting route is complete, and whether reselection produces displacement.
- Whether `dao`/`nextfire` state survives target loss, reload, death, respawn, or map reset in a way that causes stale immediate retries.
- Runtime behavior for NaN/infinity/unknown path values beyond the mocked branch cases.

### Rotation and action

- Whether body rotation, weapon-child/muzzle rotation, projectile direction, and Animator direction agree at firing time.
- Exact coroutine suspension/concurrency behavior and every `kd` start condition in the live mode.
- Whether every weapon's fire interval/ammo path uses `kii1`, and whether `rell` is reached for every empty/reload condition.
- Whether `oves` is reached on bot health zero, whether agent/collider/coroutines are reset, and whether the selected root spawn is valid.

### Target loss

- Whether `raw` gates firing, target activation, or both at each caller.
- Whether a hidden target causes immediate clear, delayed reacquisition, random roaming, or behavior owned by another class.
- Whether `enemy` changes only on incoming damage, also tracks selected targets, or participates in retaliation after LOS loss.
- Whether candidate list entries are root GameObjects or child hitbox objects; exact GameObject equality can reject a child-collider hit even when the intended character was struck.
- Whether any last-seen/search behavior exists outside the covered `Update`/`add`/`raw` paths.

### Runtime/host boundary

- No phone crash, performance, hit-rate, reload, target-loss, death, respawn, or movement result is recorded. The host ARM tests establish mocked control-flow behavior only (`round2-01-e1-contract.md:109-129`; `round2-04-host-tests.md:48-65`).

## 9. Priority falsifiable next tests

These tests should use the exact matched build and remain read-only/observational unless a separately authorized experiment says otherwise.

1. **Live controller identity and call-order test — P0.** In one fixed offline mode, establish whether the visible bot has `grAI`, then correlate `Update`, `add`, path getters, `NewDestination`, `raw`, `LookAt`, and action dispatch for one bot. A result with no `grAI.Update` activity falsifies the assumption that this is the active mode owner; activity confirms live attachment but not all semantics.

2. **Movement-gate matrix — P0/P1.** Record, for matched bots, `pathPending`, remaining/stopping distance, `hasPath`, velocity, run/speed, `dao` deadline, and `NewDestination` calls for: arrived, pending, non-arrived with path and motion, non-arrived with zero velocity, non-arrived with no path, infinity/unknown distance, slow drift, active action/reload, off-mesh, and dead states. The expected static pattern is that hasPath/velocity/reselection are bypassed on arrival, and E1 never adds a retry in excluded action/reload/off-mesh states.

3. **Recovery efficacy test — P1.** For original and E1 candidate, use the same map/mode/spawn/bot count and a visibly roaming bot short of its goal. Correlate each retry request with `SetDestination` result, path status/pending, remaining distance, velocity, and actual displacement. A retry without movement falsifies only the stronger “recovery” claim; it does not falsify the narrower “bounded reselection” description.

4. **LookAt/facing separation test — P0/P1.** Use targets ahead, approximately 45 degrees, exactly near 90 degrees, and behind. Record raw raycast result, target acceptance, body forward, weapon/muzzle forward, Animator direction value, `LookAt` call, and shot direction. If `LookAt` occurs only after raw acceptance, the static gate ordering is confirmed; if body/muzzle do not follow, physical weapon alignment remains a separate defect.

5. **Action state-transition test — P1.** On the original build, observe one shot, empty-ammo attempt, reload, and a lethal hit. Correlate visible fire/audio/effect, ammo, `se`, `ammee`, reload wait, health, Animator state, agent enabled state, and respawn. Confirm that `kii1`, `rell`, and `oves` transitions occur in the expected contexts without claiming the generated names are source semantics.

6. **Target-loss/identity test — P0/P1.** After a confirmed visible target, hide it behind geometry, destroy/disable it, and restore visibility. Log `enemys`, `sde`, `enemy`, `act`, `zhu`, raw result, destination requests, and `LookAt`. The static hypothesis is immediate clear/reacquire with no last-seen position in the covered path. A last-known pursuit result requires locating a different owner/helper; persistent `enemy` after LOS loss must not be interpreted as selected-target memory without write/consumer evidence.

7. **Collider hierarchy test — P1.** Compare a root target reference with a child hitbox collider while logging the ray-hit GameObject and raw Boolean. If child hits return false when the candidate list stores the root, the exact-equality rejection hypothesis is supported; if the stored references are the child objects, it is weakened. Do not remove the LOS gate before this test.

8. **Transition/reused-timer test — P1.** Exercise target loss, return to roaming, reload, death, respawn, and map reset around a stationary non-arrival condition. Check whether `dao`/`nextfire` causes an immediate, duplicated, delayed, or wrong-mode retry. This directly falsifies the known E1 stale-scheduler risk and separates recovery from non-regression controls.

9. **No-regression control set — P1.** Compare original and candidate for normal unobstructed movement, a second independent bot, active combat, reload, target loss, death/respawn, and performance. These are controls, not E1 recovery targets. Reject on crash, wrong-mode effects, action interference, retry flooding, or no measurable useful movement.

## Bottom line

The latest static coverage materially narrows original control-flow ownership. `grAI.Update` owns the demonstrated per-frame movement/action decision path; movement recovery is an arrival-gated, timer-based `Update` reselection rather than a `NewDestination` local retry; `Update` contains a physical `LookAt` after target acceptance, correcting the earlier whole-controller animation-only concern; `kii1`, `rell`, and `oves` statically map to shot/cooldown, reload, and death/respawn lifecycle owners; and target loss in the covered path is clear-and-reacquire, with no demonstrated last-seen memory. These are **static ownership conclusions**, not proof that the selected match instantiates the class or that the phone visibly behaves accordingly. The next valid milestone remains a build-pinned live identity/transition test followed by the narrowly scoped movement, facing, action, and target-loss checks above.
