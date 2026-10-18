# Perception and target selection review

## Scope

This report reviews the `grAI` bot's perception and target-selection path: line-of-sight (LOS), ray construction and raycast behavior, hit identity, candidate/enemy references, visibility gates, last-seen/search possibilities, and aiming/facing control. It is a **static reverse-engineering review only**. No APK was modified, no raw evidence was changed, no native patch was applied, and no runtime/device success is claimed.

The primary subject is `grAI`, not the separate `AIBehaviour` class. Generated dump declarations and method names are treated as **metadata** describing recovered type/method locations, not as original C# source. Conclusions below distinguish direct instruction evidence from interpretation.

## Source/build identity and evidence discipline

- Checkout/branch: `/tmp/cfmobileoffline-version3`, `version3/implementation3`.
- Checkout tip: `c1c4f9c603c4024a45ad983de652a8087076fe13`. The earlier native audit records reviewed commit `aa6da2e119216ef7dc820d46614fd1919c036ab5`; this report cites the current checkout's files and also notes that audit identity where relevant.
- Build label from `knowledge-system/evidence/manifests/MANIFEST.json`: `CrossFire_Mobile_Offline_9.99_`.
- Immutable native input: `source-evidence/raw/libil2cpp.so`, SHA-256 `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`.
- Generated dump metadata: `source-evidence/raw/dump.cs`, SHA-256 `8c51f2d02ad6502646ee6e461c51bda3823cf54c354b2bb199eee7eff490a172`.
- Curated ARM excerpt: `knowledge-system/evidence/extracts/grAI_key_methods_arm.txt`, SHA-256 `1a064d44f0b5f70d389cf553fc0057c2eca70f55991f9c6b017613a3b50e0e84`.
- Curated `grAI` declaration: `knowledge-system/evidence/extracts/grAI_definition.txt:46-128`; equivalent generated declaration: `source-evidence/raw/dump.cs:198205-198287`.
- Static call audit: `knowledge-system/vault/GRAI_STATIC_CALL_AUDIT.json:1-20,316-505`. It validates ARM BL displacement against printed targets and joins targets to generated metadata; it explicitly says this is text-only/static and not runtime verification.
- Supporting reviews: `GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md`, `BOT_BEHAVIOR_REVIEW.md`, `NATIVE_POLICY_SLICE.md`, `ASTRA_SOL_HANDOFF.md`, `DAMAGE_DEATH_REVIEW.md`, and `01-movement-navigation.md`.

## Executive conclusion

**CONFIDENCE: HIGH — `raw(GameObject)` is an instantaneous LOS-plus-front-hemisphere gate, not an angle-only test.** In the immutable ARM body at `0xCCA030..0xCCA5C4`, the bot constructs a `Ray` from its position toward the requested object's position, calls `Physics.Raycast(Ray, out RaycastHit)`, obtains the hit collider's `GameObject`, and compares that object with the requested object. Only then does it calculate a forward-facing angle and reject angles over approximately 90 degrees. This corrects the earlier angle-only description in `BOT_BEHAVIOR_REVIEW.md:102-110`; the correction is explicitly recorded in `GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:1-7,25-42`.

**CONFIDENCE: HIGH — `add()` enumerates `grAI.enemys` and repeatedly calls `raw` as a hard candidate gate.** Direct decoding of immutable `libil2cpp.so` at `0xCC9848..0xCC9CEC` shows indexed list traversal through `grAI+0x64`, candidate existence checks, calls to `raw` at `0xCC9974`, `0xCC9A74`, and `0xCC9C08`, component/state checks, and writes to `act`/`sde` in selected paths. The list is therefore a real source of candidate GameObjects, but the exact semantic role of each branch and the meaning of `sde` versus `enemy` require caution.

**CONFIDENCE: HIGH — the selected target reference is not proven to be `enemy` (`grAI+0x60`).** The candidate-selection body visibly writes `grAI+0x40` (`sde`) at `0xCC9CAC` and elsewhere reads `+0x60` only indirectly through other object/component paths. The `enemy` field is present in metadata, but the available damage-path evidence shows it being assigned by `grsethp.shp` as an attacker/response reference (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:110-118`), not necessarily as the acquisition target. Do not merge `enemy`, `sde`, and a list candidate without tracing all writes and consumers.

**CONFIDENCE: MEDIUM — there is no demonstrated last-seen/search memory.** The analyzed `grAI` layout exposes `enemy`, `enemys`, `root`, and timing/state fields, but no obvious last-visible position, visibility timestamp, or search-mode field. `NewDestination` is a random NavMesh wander helper, not proof of enemy search. Update repeatedly invokes `add`, but the visible code does not prove persistence after LOS loss, a memory timeout, or investigation of a last-known position.

**CONFIDENCE: HIGH for the checked methods / LOW for the whole controller — aim direction drives animation, while physical turning remains unresolved.** `checkTargetDirForMe` computes relative direction from a supplied world target and calls `setAnim`, whose body tail-calls `Animator.SetFloat`; the checked bodies do not call `Transform.LookAt`, set Transform rotation, or otherwise visibly rotate the bot. However, `NavMeshAgent` automatic rotation, root motion, the separate `jiaodu` component, prefab configuration, or another controller may turn the body. Thus “animation direction is not physical rotation” is a strong checked-method finding, not proof that no physical turning exists anywhere.

## Findings

### 1. Live class, fields, and alternate AI metadata

**Finding — CONFIDENCE: HIGH for metadata; MEDIUM for live-scene attachment.**

`grAI` is declared as a `MonoBehaviour` with `NavMeshAgent agent` at `+0x0C`, `Animator ss` at `+0x10`, `jiaodu` at `+0x5C`, `GameObject enemy` at `+0x60`, `List<GameObject> enemys` at `+0x64`, `string type` at `+0x6C`, and `List<GameObject> root` at `+0x70` (`grAI_definition.txt:46-80`; `dump.cs:198205-198239`). Its methods are located at `Update 0xCC90F0`, `add 0xCC9848`, `checkTargetDirForMe 0xCC9E00`, `raw 0xCCA030`, and `setAnim 0xCCA680` (`grAI_definition.txt:82-124`; `dump.cs:198241-198283`).

The binary also contains a separate `AIBehaviour` declaration with `_targets`, `_newTargets`, `_target`, `_newTarget`, `FindTarget`, `Shoot`, `MoveandRotateAgent`, and `InShootingRange` (`knowledge-system/evidence/extracts/bot_classes.txt:1587-1645`). Those names are generated metadata and do not establish that this class controls the observed game bots. The reviewed `grAI` native paths use a different field layout and are the relevant target for this report. A runtime/component inventory is still needed before asserting that every visible bot is attached to `grAI`.

### 2. Candidate enumeration and selection in `add()`

**Finding — CONFIDENCE: HIGH for instruction effects; MEDIUM for semantic labels.**

The immutable native body at `0xCC9848..0xCC9CEC` performs an indexed loop over the list at `this+0x64`:

- `0xCC98D0..0xCC98D8` compares the loop index (`r6`) with `this+0x28` (`id`) and exits/skips when equal. This is an index/identifier exclusion, not proof of a direct GameObject self-reference comparison.
- `0xCC98DC..0xCC9934` loads an element from the list, checks Unity-object existence (`0x579C60`), and skips if absent.
- `0xCC9964..0xCC9974` obtains the list element and calls `raw(this, candidate)`; a false return branches to the loop continuation at `0xCC9BC8` (`/tmp/update_add.dis:512-555`).
- `0xCC99BC..0xCC99D8` calls the generic `GameObject.GetComponent<T>` helper at `0x6A9728`, then reads byte `+0x26` from the returned component and skips when set. `+0x26` matches the generated `grAI.over` slot, but generic method sharing means the dump alone does not prove the exact original type argument (`/tmp/update_add.dis:565-580`; `dump.cs:147037-147044`).
- `0xCC9A3C..0xCC9A50` compares a candidate component string at `+0x6C` with `this+0x6C` using `System.String.op_Inequality` (`0x9A81A8`). The branch rejects the candidate when the strings differ (`/tmp/update_add.dis:603-608`; `dump.cs` helper metadata around the `0x9A81A8` declaration).
- Additional paths load another global/component reference and call `raw` again at `0xCC9A74` and `0xCC9C08`; they also inspect byte `+0x68` and compare a string at `+0x64`/`+0x6C`-relative object data. These operations establish more filtering, but not enough type metadata is present to name the global object or every field semantically (`/tmp/update_add.dis:609-744`).
- A selected/accepted path writes `this+0x24` (`act`) and stores the current candidate GameObject to `this+0x40` (`sde`) at `0xCC9CA8..0xCC9CAC`, then clears `this+0x54` (`zhu`) at `0xCC9CB0..0xCC9CB4` (`/tmp/update_add.dis:745-761`).

**Reasoning.** This is stronger than a name-based inference: there is a real list loop, real candidate object loading, real calls to the verified `raw(GameObject)` body, and real state/object writes. The safe wording is “`add()` filters and records candidate state,” not “`add()` definitively assigns the combat target to `enemy`.” The `sde` write is direct; `enemy` is a separate field at `+0x60` and is not interchangeable by offset.

### 3. LOS ray origin, direction, and raycast overload

**Finding — CONFIDENCE: HIGH.**

`raw(GameObject obj)` begins by obtaining the requested object's Transform and position, obtaining the bot's Transform and position, subtracting bot position from target position, and constructing a Unity `Ray`:

- Target Transform/position calls occur at `0xCCA0C0..0xCCA130` and bot Transform/position calls at `0xCCA134..0xCCA16C` (`grAI_key_methods_arm.txt:262-305`; audit `GRAI_STATIC_CALL_AUDIT.json:307-313,316-322,325-330,341-348`).
- The direction is the target-position minus bot-position (`0xCCA170..0xCCA1BC`), and `UnityEngine.Ray.ctor(Vector3 origin, Vector3 direction)` is called at `0xCCA1C0` (`grAI_key_methods_arm.txt:306-326`; audit lines 316-322).
- The ray is also sent to `Debug.DrawRay` at `0xCCA314` (`grAI_key_methods_arm.txt:387-411`; audit lines 423-429). This is a diagnostic draw call, not evidence that the ray is visible in a shipped scene or that it changes decisions.
- `UnityEngine.Physics.Raycast(Ray, out RaycastHit)` is called at `0xCCA338`; a false result branches to the false return at `0xCCA594` (`grAI_key_methods_arm.txt:418-426`; audit `GRAI_STATIC_CALL_AUDIT.json:432-438`).

The call is the two-argument `Raycast(Ray, out RaycastHit)` overload (`dump.cs:155709-155711`), not the explicit max-distance/layer-mask/trigger-policy overload. The exact effective defaults depend on the game engine version and wrapper implementation; do not infer a custom combat layer or finite range from this call alone. The ray is a point ray from the bot Transform position, not visibly a muzzle/eye ray, and it targets the candidate Transform position rather than a separately selected head/chest/muzzle point.

### 4. Hit identity and child-collider behavior

**Finding — CONFIDENCE: HIGH for exact comparison; MEDIUM for practical child-collider failure risk.**

After a successful raycast, `raw`:

1. Reads `RaycastHit.collider` at `0xCCA350` (`grAI_key_methods_arm.txt:420-426,443-452`; audit lines 441-447).
2. Tests collider existence with `UnityEngine.Object.op_Implicit` at `0xCCA388`; null/missing collider returns false (`grAI_key_methods_arm.txt:438-442`; audit lines 457-463).
3. Reads the collider's `GameObject` via `Component.get_gameObject` at `0xCCA3B8` (`grAI_key_methods_arm.txt:450-465`; audit lines 482-488).
4. Compares that hit GameObject with the requested `obj` using `UnityEngine.Object.op_Equality` at `0xCCA3EC`; inequality returns false (`grAI_key_methods_arm.txt:462-467`; audit lines 498-504).

The generated `RaycastHit` metadata confirms that `collider` is a first-class property (`dump.cs:155302-155329`), and `Collider.gameObject` is the helper used by the native body (`dump.cs` metadata around `0x5701D4`, as mapped in the audit). Therefore the gate is **hit GameObject identity**, not “hit any collider belonging to the same character hierarchy.”

**Falsifiable hypothesis.** If the candidate reference is a root GameObject but the first ray hit is a child hitbox GameObject, equality can fail even though the ray intersected the intended character. This is not proven to be the game's prefab arrangement. Inspect the actual collider hierarchy and the exact objects stored in `enemys`; do not remove the LOS gate or widen the angle before this check.

### 5. Angular/facing gate after LOS

**Finding — CONFIDENCE: HIGH for the checked routine.**

Only after raycast and GameObject equality succeed does `raw` compute a facing angle:

- The bot Transform rotation is read at `0xCCA424` (`0x4326F0`), the bot Transform forward vector is read at `0xCCA43C` (`0x432DB4`), and quaternion-vector multiplication at `0xCCA45C` (`0x41EF14`) produces the rotated forward direction (`grAI_key_methods_arm.txt:476-494`; helper mappings from generated metadata).
- The target displacement is normalized and dotted with the normalized facing vector through the vector helper calls around `0xCCA428..0xCCA568`; `acosf` is called at `0xCCA56C` (`grAI_key_methods_arm.txt:480-562`).
- The result is multiplied by the literal at `0xCCA5A8`, approximately 57.29578 degrees, and compared with the literal at `0xCCA5AC`, 90 degrees (`grAI_key_methods_arm.txt:561-577`). The conditional move at `0xCCA58C` returns false when the angle is greater than 90 degrees; a finite angle exactly at 90 degrees passes the final comparison (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:37-42`).

This is a front-hemisphere gate, not a narrow cone and not a complete perceptual model. It says nothing about reaction delay, target persistence, target prioritization among multiple valid candidates, firing authorization, projectile spread, or whether a caller actually uses the Boolean result.

### 6. Update call sites and target visibility use

**Finding — CONFIDENCE: HIGH for call topology; MEDIUM for action semantics.**

Direct decoding of `Update` at `0xCC90F0..0xCC9848` shows:

- `Update` calls `add()` at `0xCC94AC..0xCC94B0` (`/tmp/update_add.dis:247-255`).
- In a later active/action branch, it reads `jiaodu` from `this+0x5C`, obtains an object at `+0x18`, and calls `raw(this, object)` at `0xCC96A0`; a false result clears `this+0x54` and `this+0x24` at `0xCC97DC..0xCC97E8` (`/tmp/update_add.dis:358-374,451-456`).
- Another branch reads `sde` from `this+0x40`, verifies its Transform/component state, and calls `raw(this, sde)` at `0xCC9718`; false results write `act`/related state through `0xCC97EC..0xCC97F0` (`/tmp/update_add.dis:383-405,448-456`).
- Movement code calls `checkTargetDirForMe` with `pathEndPosition` at `0xCC955C`, so that helper's target vector is not necessarily an enemy position (`/tmp/update_add.dis:284-292`).

**Reasoning.** `raw` is not an isolated utility: the controller invokes it during candidate enumeration and action-state branches. However, because `Update` and `add` use several object fields and some global/component references whose original type names are not recovered, this establishes visibility gating but not a full source-level state machine.

### 7. Enemy references: `enemy`, `enemys`, `sde`, and attacker response are distinct

**Finding — CONFIDENCE: HIGH for distinct offsets; MEDIUM for role assignment.**

The `grAI` metadata distinguishes:

- `enemy` at `+0x60` (`GameObject`),
- `enemys` at `+0x64` (`List<GameObject>`),
- `sde` at `+0x40` (`GameObject`), and
- `root` at `+0x70` (`List<GameObject>`) (`grAI_definition.txt:63-80`; `dump.cs:198222-198239`).

The candidate loop reads `enemys` and directly writes `sde` in an accepted path (`/tmp/update_add.dis:515-759`). By contrast, the native control audit reports that `grsethp.shp` receives an `obj` argument and stores it into `grAI.enemy` at `0xCCAEDC..0xCCAEF0`; the same audit warns not to merge `sde` and `enemy` without tracing `Update` (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:102-118`). `DAMAGE_DEATH_REVIEW.md:30-46` independently describes `grsethp.shp` as the bot damage receiver.

**Conclusion.** It is plausible that `enemy` records the last attacker or damage source, while `sde` is an active selected object used by the combat branch. The static evidence does not justify calling `enemy` the current acquisition target. Any policy or instrumentation must log all four references and their write sites separately.

### 8. Visibility is instantaneous; last-seen/search behavior is not shown

**Finding — CONFIDENCE: MEDIUM for absence in reviewed paths; LOW for whole-program absence.**

Each observed `raw` call computes a fresh current-position ray and current forward-angle test. The body has no visible timestamp, timer, cached target position, or “last visible” field. The `grAI` declaration has fire timers (`nextfire`, `nextfiremin`, `nextfiremax`, `speednextfire`) and state flags, but no field explicitly representing a last-seen vector/time (`grAI_definition.txt:49-80`). `add()` re-enumerates the `enemys` list rather than showing a cache of prior visibility results.

`NewDestination` at `0xCC9CEC` generates a random point using `Random.insideUnitSphere * 30.0`, projects it with `NavMesh.SamplePosition`, and submits one destination (`grAI_key_methods_arm.txt:1-217`; `GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:44-54`). That can produce wandering after no target is accepted, but it is not evidence of searching toward a last-known enemy position. The reviewed `Update` body does not show a stored last-seen coordinate being fed to `NewDestination`.

**What cannot be claimed.** There is no static proof here of target hysteresis, a visibility grace period, search waypoints, cover investigation, predictive pursuit, or a memory timeout. Missing `jiaodu` and coroutine bodies, serialized prefab/scene data, and unexamined callers leave room for such behavior elsewhere.

### 9. Aiming/facing control and animation quantization

**Finding — CONFIDENCE: HIGH for the checked `grAI` methods; LOW for global physical-turning absence.**

`checkTargetDirForMe(Vector3 target)` at `0xCC9E00` obtains the bot position, subtracts it from the supplied target, reads Transform forward/right-related vectors, computes directional/cross-product values, and selects coarse float values. The method calls `setAnim` rather than a Transform rotation setter (`grAI_key_methods_arm.txt:218-674` is the section boundary; `grAI_definition.txt:90-95`; `GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:89-100`). `setAnim` at `0xCCA680` loads `Animator ss` and tail-branches to the Animator.SetFloat helper at `0xCAE530` (`grAI_key_methods_arm.txt:638-674`).

The checked body contains no `Transform.LookAt`, `Transform.set_rotation`, `Quaternion.LookRotation`, or equivalent direct body-rotation call. Unity metadata confirms that such APIs exist in the build (`dump.cs:148983-148986` for Transform rotation and `dump.cs:149060-149071` for LookAt), but API availability is not proof that `grAI` uses them. `jiaodu` has separate `ove`, `checkTargetDirForMe`, and `setAnim` metadata entries (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:95-100`), and `NavMeshAgent`/Animator/root-motion configuration is not present in the reviewed evidence.

**Hypothesis.** The bot may display directional/aim animation while its body or weapon remains physically misaligned, causing the raw 90-degree gate to reject candidates or causing shots to miss. The hypothesis becomes weaker if prefab `updateRotation`, `jiaodu`, root motion, or another component demonstrably turns the body correctly. The coarse blend values also suggest possible snapping at directional boundaries, but exact parameter names and ranges are unknown.

**No leading proof.** The visible `raw` ray uses current target position and bot position. No target velocity or future intercept is computed in this body. This is evidence against leading in this checked path, not proof that projectiles or another combat routine cannot lead elsewhere.

## Contradictions and corrections

1. **Earlier angle-only interpretation vs corrected raycast proof.** `BOT_BEHAVIOR_REVIEW.md:102-110` says the recovered `raw` body did not prove a Physics.Raycast. The later native audit corrects this: the immutable excerpt contains `Ray` construction, `Physics.Raycast`, collider retrieval, collider GameObject retrieval, and equality (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:25-42`; `GRAI_STATIC_CALL_AUDIT.json:316-505`). This report follows the corrected instruction evidence.
2. **Curated excerpt coverage vs raw checkout coverage.** The native audit's “missing native coverage” section describes what was absent from the curated ARM excerpt (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:120-135`). The checkout also contains the manifest-listed immutable raw ELF. The `Update`/`add` observations here come from read-only disassembly of that raw file and are still static, not runtime evidence.
3. **`enemy` target wording vs attacker-reference evidence.** Generic prior discussion may call `enemy` the current target because the field has that name. The available damage path writes `enemy` from a damage-object argument, while candidate acquisition visibly writes `sde`. Treating both as one target is unsupported (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:110-118`).
4. **`AIBehaviour` method names vs `grAI` behavior.** `AIBehaviour` has conventional `FindTarget`/`Shoot`/`MoveandRotateAgent` metadata (`bot_classes.txt:1587-1645`), but `grAI` has the distinct `add`/`raw`/`checkTargetDirForMe` layout (`grAI_definition.txt:46-128`). Names in the generated dump do not prove which MonoBehaviour is attached in a particular scene.
5. **Historical policy slice is not perception implementation.** `NATIVE_POLICY_SLICE.md:1-16,32-42` explicitly says the earlier two-constant experiment did not implement Python-level LOS, target hysteresis, cover scoring, or squad coordination. It is not evidence that current APK behavior has those features.

## Explicit unknowns

- Which exact generic component type is used by the `GameObject.GetComponent<T>` call at `0xCC99C4`/`0xCC9A28`; the shared RVA metadata does not preserve the source generic argument in this call site.
- Whether list elements in `enemys` are root character GameObjects or child hitbox objects, and whether `type` strings represent team, faction, bot class, or another grouping.
- Whether `sde` is the active attack target, a damage/effect object, or an intermediate target reference in every branch.
- All writes and consumers of `grAI.enemy` (`+0x60`) outside the reported damage path; whether it later becomes a current target is unresolved.
- The exact global/component object loaded in the additional `raw` calls around `0xCC9A54..0xCC9ACC` and `0xCC9BE8..0xCC9C70`.
- Physics defaults actually used by the target Unity build for the two-argument raycast: effective max distance, layer mask, trigger interaction, and behavior when the ray starts inside a collider.
- Whether candidate Transform positions are root, chest, head, or another point; whether a muzzle/eye ray is used by another firing routine.
- Whether a child-collider hit is the practical cause of target rejection.
- Whether `raw`'s Boolean gates firing, only target activation, or both, and how callers handle a false result over subsequent frames.
- Whether any target-memory, last-seen, search, prediction, or hysteresis behavior exists in missing `jiaodu`, coroutine, scene, prefab, Animator, projectile, or other controller code.
- Whether `jiaodu`, NavMeshAgent automatic rotation, Animator root motion, weapon-child transforms, or another component provides physical turning.
- Exact Animator parameter names and whether the coarse values from `checkTargetDirForMe` represent yaw, strafe, upper-body aim, or another blend axis.
- Runtime target visibility, target-selection ordering, hit rate, and physical facing; no compatible device/emulator trace is present (`DYNAMIC_MOVEMENT_TRACE.md:5-9`).

## Falsifiable next tests

1. **Collider identity test.** In an authorized read-only runtime trace on the exact manifest build, log candidate root GameObject instance ID, each collider hit instance ID, collider GameObject instance ID, and `raw` return. Construct a target with a root collider and a child collider separately. Falsifier: if hit child GameObjects are always the same object references stored in `enemys`, the child-hierarchy failure hypothesis is weakened; if child hits return false while the root is intended, it is supported.
2. **Ray parameter/default test.** Instrument the `raw` call boundary or use a controlled scene to record origin, direction length, hit distance, layer, and trigger configuration. Compare targets at varying distances and with trigger-only colliders. Falsifier: if hit behavior demonstrates an explicit finite range/mask/trigger policy from the wrapper or scene, do not describe this as default-overload behavior.
3. **Caller-use test.** Record each `raw` invocation's caller (`add`, `Update` branches), object argument, Boolean result, and subsequent writes to `act`, `zhu`, `sde`, and `enemy`. Falsifier: if false results do not alter action/target state, `raw` is a diagnostic/selection helper rather than the assumed hard firing gate for that caller.
4. **Target-reference lifetime test.** Snapshot `enemys`, `sde`, and `enemy` per bot before/after acquisition, damage, LOS loss, target death, and respawn. Falsifier: if `enemy` changes only on incoming damage while `sde` tracks acquisition, the attacker-reference interpretation is supported; if both always alias the selected target, the distinction must be revised.
5. **Last-seen/search test.** Hide a target behind geometry after a confirmed visible acquisition and log bot destinations, raw target vectors, state flags, and movement for several seconds. Falsifier: if the bot moves to the target's last position or uses non-random search points, missing-body/scene evidence must be located; if it only clears state and resumes random destinations, no last-seen behavior is supported in that path.
6. **Facing/animation separation test.** For target positions directly ahead, 45 degrees, and 90+ degrees to the side, record body forward, weapon/muzzle forward, `jiaodu` transform, Animator float values, `raw` result, fire animation, and target health. Falsifier: if body and muzzle rotate with the animation before raw passes, physical turning exists outside the checked `grAI` method; if only Animator values change and raw remains false until an unrelated turn, the aim-state hypothesis is supported.
7. **Moving-target leading test.** Use a laterally moving target at a fixed range and compare ray direction/target point with target velocity and impact position. Falsifier: if the ray or projectile origin is consistently offset toward future target position, leading exists elsewhere; if it always uses current Transform position, no leading is present in the tested path.
8. **Selection-order test.** Provide multiple valid same-type visible candidates at controlled distances/angles and log list order, chosen reference, and state writes. Falsifier: if nearest/angle/distance ordering is observed, decode that comparator; if list order wins, do not assume tactical prioritization.
9. **Prefab/controller ownership test.** Inspect the exact scene/prefab/Animator/agent configuration for `updateRotation`, root motion, child colliders, and components attached alongside `grAI`/`jiaodu`. Falsifier: correctly configured automatic/root-motion rotation weakens any proposal to add a direct rotation setter; absent rotation ownership strengthens the checked-method hypothesis.

## Bottom line

The strongest static conclusion is a **two-stage perception gate**: `grAI.raw` first requires a raycast whose first hit's `GameObject` equals the requested candidate, then requires the candidate to lie within the bot's forward 90-degree hemisphere. `grAI.add` feeds this gate from the `enemys` list and records at least one accepted object in `sde`/action state. The evidence does **not** establish a last-seen memory, search behavior, target prediction, or that `enemy` is the acquisition target; `enemy` is separately implicated by the bot damage-response path. The checked aim method changes Animator parameters but does not itself physically rotate the Transform, while `jiaodu`, NavMeshAgent, root motion, and prefab configuration remain unresolved. The next safe step is read-only runtime/asset validation of collider identity, reference lifetimes, caller use, and physical facing—not removal of LOS, widening the angle, or a new parallel controller.
