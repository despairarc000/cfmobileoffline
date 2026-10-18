# Animation and runtime ownership review

## Scope

This report reviews **Animator parameter writes, movement/rotation/root-motion ownership, controller lifecycle, serialized prefab/scene unknowns, iterator/coroutine ownership, and the likely live bot behavior owner** for `/tmp/cfmobileoffline-version3` on branch `version3/implementation3`.

The review is static and evidence-gated. It uses the repository's immutable raw IL2CPP artifacts, curated ARM extract, generated declarations, graph, technical plan, vault reports, and the preceding research reports. It does **not** access Drive, change raw evidence, modify implementation, build or patch an APK, or claim runtime success. Generated `dump.cs`/`script.json` output is treated as **metadata**, not original C# source.

### Build/provenance

- Build label: `CrossFire_Mobile_Offline_9.99_` (`knowledge-system/evidence/manifests/MANIFEST.json:1-4`).
- Native evidence: `source-evidence/raw/libil2cpp.so`, manifest SHA-256 `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e` (`MANIFEST.json:15-22`).
- Generated dump: `source-evidence/raw/dump.cs`, manifest SHA-256 `8c51f2d02ad6502646ee6e461c51bda3823cf54c354b2bb199eee7eff490a172` (`MANIFEST.json:33-40`).
- Curated declaration and ARM excerpt: `knowledge-system/evidence/extracts/grAI_definition.txt:46-128` and `knowledge-system/evidence/extracts/grAI_key_methods_arm.txt:1-1294`.
- Graph scope is research-only (`knowledge-system/graphify/GRAPH.json:1-4`); its `grAI -> Update/NewDestination/NavMeshAgent` edges are relationship records, not runtime proof (`GRAPH.json:141-160`).

## Executive conclusion

**CONFIDENCE: HIGH for static control flow; MEDIUM for scene attachment; LOW for live runtime behavior.** The strongest candidate for the ordinary offline bot controller is `grAI`, specifically `grAI.Update` at `0xCC90F0`, because it reads/writes movement/action state, calls `add()`, reads NavMeshAgent path/velocity state, changes agent speed, calls `NewDestination()`, and drives target/action branches. `grAI` also owns the relevant Animator reference (`ss`), `jiaodu` reference, coroutine factories, health, ammo/action, target-list, and lifecycle fields (`grAI_definition.txt:46-80`; `dump.cs:198205-198239`).

That conclusion is **not** equivalent to proving every visible bot has `grAI` attached. The binary also contains an `AIBehaviour` sample/alternate controller with its own NavMeshAgent/Animator and explicit `MoveandRotateAgent` method (`AIBehaviour_definition.txt:1-59`), plus other controller-like classes such as `TAI`, `TZboom`, and `sfai` (`bot_classes.txt:389-426`, `bot_classes.txt:550-571`; `dump.cs:199139-199239`). No scene/prefab/component inventory is present in the checkout. The live attachment and any co-owner remain unvalidated.

`grAI.Update` is not a mere destination helper: prior raw-native decoding documented in `manusresearch/01-movement-navigation.md:22-28,51-74` shows a conditional roaming loop that changes `run`, speed, and a timer-gated `NewDestination` request. The local `NewDestination` body itself still performs one random NavMesh sample and one unchecked `SetDestination` (`grAI_key_methods_arm.txt:8-77`, especially `0xCC9D60-0xCC9DF0`). Thus “no local retry in `NewDestination`” and “some controller-level reselection in `Update`” are both true.

For animation and rotation, the checked `grAI.checkTargetDirForMe` body computes coarse directional values and calls `setAnim`, whose native tail calls `Animator.SetFloat`; it does not itself show a Transform rotation setter (`grAI_key_methods_arm.txt:78-217,638-674`). This proves **animation-parameter writing in that path**, not that physical turning is absent. NavMeshAgent automatic rotation, root motion, the separate `jiaodu` component, animation-controller transitions, or another component may still rotate the visible body. The exact Animator parameter name, blend-tree semantics, controller asset, `applyRootMotion`, and update-rotation configuration are unknown.

The three `grAI` iterator bodies are per-instance compiler-generated state machines. Factories store the owning `grAI` at iterator `+0x10`; `kii1`, `rell`, and `oves` have distinct `MoveNext` bodies and concrete owner-field/component writes, but their string names and complete transition semantics are not proven. `kd()` can reach two `StartCoroutine(string)` sites under different gates (`0xCCA604-0xCCA664`), which creates a potential action/animation contention risk but does not by itself prove concurrent conflict. The safe architecture remains: preserve `grAI.Update`/its action owner until strings, writers, prefab wiring, and runtime ordering are validated.

## Evidence-backed state-writer/owner inventory

The table uses field offsets rather than trusting obfuscated field names as semantics. “Writer/owner” means the code path where a write or command is statically demonstrated; it does not mean the original source intent is known.

| State or command | Static writer/reader evidence | Most likely owner | Confidence and caveat |
|---|---|---|---|
| `agent` reference (`grAI+0x0C`) | `grAI` declares `NavMeshAgent agent` (`grAI_definition.txt:46-50`; `dump.cs:198208`). Prior raw `Start` decoding stores a component lookup into `+0x0C` (`01-movement-navigation.md:30-34`). | `grAI.Start` initializes; `grAI.Update` consumes | **HIGH** for field/use; scene component wiring unverified. |
| Destination submission | `NewDestination` reads Transform position, `Random.insideUnitSphere`, scales by `30.0` at `0xCC9D64`, samples with `NavMesh.SamplePosition`, then calls `NavMeshAgent.SetDestination` at `0xCC55D4` (`grAI_key_methods_arm.txt:8-77`; `GRAI_STATIC_CALL_AUDIT.json:23-88`). | `grAI.NewDestination`, invoked by `grAI.Update` | **HIGH** for command path. The Boolean return from `SetDestination` is not consumed; no route-status check or local retry is shown. |
| Destination reselection/recovery | Raw `Update` decoding records `pathPending`, `remainingDistance`, `stoppingDistance`, `hasPath`, and `velocity` reads; when no path/zero movement is seen, `dao` gates a time deadline and `Update` calls `NewDestination` at `0xCC9664` (`01-movement-navigation.md:51-62`). | `grAI.Update` | **HIGH** for partial reselection. It is not proof of robust recovery, nor of a visible runtime stall. |
| Agent speed / effective stop | `Update` writes speed `6.5` when `run` is true and `0` when false through `NavMeshAgent.set_speed` at `0xCC5A74`; no observed `set_isStopped` call in reviewed grAI ranges (`01-movement-navigation.md:64-68`). | `grAI.Update` | **HIGH** for speed-based command. `isStopped` is available in metadata (`dump.cs:157093-157144`) but not shown as the active owner. |
| `run` (`+0x14`) | `Update` writes `run=1` when remaining distance exceeds stopping distance and `run=0` on arrival (`01-movement-navigation.md:51-62`). | `grAI.Update` | **HIGH** for observed writes; semantic label “locomotion state” is **MEDIUM**. Iterator writes were not established as `run` writers. |
| `dao` (`+0x15`) | `Update` uses `dao` as a timer/reselection gate and clears it before a timer-expired `NewDestination` (`01-movement-navigation.md:51-62`). | `grAI.Update`; other writers not exhaustively proven | **HIGH** for observed use; all writers/lifecycle reset unknown. |
| `agent.enabled` | `oves.MoveNext` contains a `Behaviour.set_enabled` operation on the object reached from `grAI+0x0C` (`01-movement-navigation.md:76-86`, native range `0xCEAD70-0xCEB2E8`). | `oves` action/lifecycle iterator, exact role unknown | **HIGH** for operation; **LOW/MEDIUM** for meaning. It may be respawn, death, action gating, or unrelated branch. |
| `agent.isStopped` | Metadata exposes setter `0xCC59CC` (`dump.cs:157104-157138`); no call is reported in reviewed `Start`, `Update`, `add`, or three iterator windows (`01-movement-navigation.md:64-68,94-98`). | No demonstrated owner | **HIGH** that no reviewed call is known; not proof no other class calls it. |
| `ss` Animator reference (`+0x10`) | `grAI` declares public `Animator ss` (`grAI_definition.txt:49-50`). `setAnim` loads `this+0x10` and tail-calls `Animator.SetFloat` (`grAI_key_methods_arm.txt:645-674`). | `grAI.Start` likely obtains/wires it; `grAI.setAnim` writes float parameters | **HIGH** for reference and SetFloat path; serialized binding unknown. |
| Directional locomotion/aim float | `checkTargetDirForMe` computes relative target/path direction using forward/right/cross/normalized vectors and calls `setAnim` with coarse values around `1/3`, `2/3`, and `1` (`grAI_key_methods_arm.txt:78-217`; `BOT_BEHAVIOR_REVIEW.md:85-100`). `Update` passes `pathEndPosition` to this method in movement branch (`02-perception-targeting.md:99-110`). | `grAI.checkTargetDirForMe -> setAnim` | **HIGH** for coarse float writes; parameter string/name and whether value means strafe/turn/locomotion are unknown. |
| Animation triggers/bools during actions | `kii1`, `rell`, and `oves` native bodies call animator/property helpers and write action fields; `grsethp.shp` sends a string-named Animator trigger in the bot damage path (`03-combat-damage-death.md:45-55,69-77`). | Action iterators and damage receiver, not one global animator owner | **HIGH** for writes/calls; parameter names and controller transitions unknown. |
| `jiaodu` reference (`+0x5C`) | `grAI` has a `jiaodu` field (`grAI_definition.txt:74-75`). Metadata gives `jiaodu.ove(Transform,bool)` at `0xCD1754`, `checkTargetDirForMe` at `0xCD1758`, and `setAnim` at `0xCD1A24` (`dump.cs:198582-198602`). `oves.MoveNext` calls `jiaodu.ove` (`01-movement-navigation.md:76-86`). | `jiaodu` may own upper-body/aim rotation or animation | **MEDIUM**. Method bodies are not decoded here; adjacent RVAs do not establish forwarding or physical rotation. |
| Physical body rotation | No Transform rotation setter/LookAt/Quaternion write is visible in `grAI.checkTargetDirForMe` or `grAI.setAnim` (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:89-100`; `grAI_key_methods_arm.txt:78-217,638-674`). `raw` reads current rotation/forward for its angle gate (`02-perception-targeting.md:87-97`). | Unknown: NavMeshAgent auto-rotation, `jiaodu`, Animator/root motion, or another controller | **HIGH** that checked methods do not prove a rotation write; **LOW** for whole-runtime ownership. |
| Root motion / Animator-driven translation | No serialized Animator/scene asset is present. No static evidence in reviewed paths establishes `Animator.applyRootMotion`, clip root transforms, or an Animator-driven position write. | Unknown | **HIGH** unknown status. Do not infer root motion disabled merely because NavMeshAgent is present. |
| `act` (`+0x24`) | `add()` writes accepted-candidate action state and `Update` clears action-related state after raw/target checks (`02-perception-targeting.md:43-57,99-110`; `03-combat-damage-death.md:25-33`). | `grAI.add` plus `grAI.Update` | **HIGH** for observed writes; semantic “active attack” is **MEDIUM**. |
| `se` (`+0x25`) | `kd()` gates coroutine dispatch on `se`; `kii1`/`rell` write it in iterator bodies (`grAI_key_methods_arm.txt:590-637`; `03-combat-damage-death.md:45-55`). | `kd` reads; action coroutines write | **HIGH** for gates/writes; meaning (alive/action/permission) unresolved. |
| `over` (`+0x26`) | `add()` reads candidate component byte at matching offset in a generic component path; `oves.MoveNext` writes/uses owner lifecycle fields including `over` according to prior native review (`01-movement-navigation.md:76-86`). | `oves`/lifecycle path, with `Update`/`add` consumers | **MEDIUM** because generic-method sharing and incomplete body decode prevent a complete writer map. |
| `tou` (`+0x27`) | `grsethp.shp` copies linked receiver `tou` into `grAI.tou` (`grAI_key_methods_arm.txt:113-116`; `03-combat-damage-death.md:69-77`). | `grsethp.shp` damage path | **HIGH** for write; semantic interpretation unresolved. |
| Ammo/action `amme` (`+0x2C`) | `kii1.MoveNext` decrements `+0x2C`; `rell.MoveNext` later writes/restores it; `kd` compares it to `-1` (`03-combat-damage-death.md:35-55`). | Action/reload iterators; `kd` dispatches | **HIGH** for writers; “magazine ammo” is only a plausible label. |
| Reload/action gate `ammee` (`+0x3C`) | `Start` initializes `ammee=1` in raw body around `0xCCB014`/`grAI.Start` boundary as documented by `grAI_key_methods_arm.txt:1240-1287`; `kd` gates both coroutine starts; `rell` clears/sets it (`03-combat-damage-death.md:35-55`). | `grAI.Start`, `kd` read, `rell` write | **HIGH** for static effects; semantic role and reset timing unresolved. |
| `sde` (`+0x40`) | `add()` accepts a candidate and writes `this+0x40`; `Update` reads it for a raw gate; `kidd` has a conditional direct `grsethp.shp` path involving it (`02-perception-targeting.md:43-57,99-110`; `GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:102-118`). | `grAI.add` candidate path; `Update`/`kidd` consumers | **HIGH** for distinct offset/use; target semantics **MEDIUM**. Do not merge with `enemy`. |
| Bot health `hp` (`+0x44`) | `Start` writes `100` (`grAI_key_methods_arm.txt:1240-1287`); `grsethp.shp` subtracts scaled damage; `grAI.shp` subtracts direct damage (`grAI_key_methods_arm.txt:1121-1236`). | `grAI.Start` initializes; damage receivers mutate | **HIGH** for writes; bot death transition after zero unknown. |
| `dehp` (`+0x48`) | `kidd` passes/uses the field on a conditional direct damage path (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:102-118`). | `kidd`/damage path | **MEDIUM**; exact semantics not decoded. |
| `was` (`+0x55`) | `grsethp.shp` stores incoming bool; `grAI.shp` also stores its bool; `oves` checks it (`grAI_key_methods_arm.txt:1121-1236`; `01-movement-navigation.md:76-86`). | Damage entry points write; `oves` consumes | **HIGH** for writes/reads; retaliation/death meaning unknown. |
| `enemy` (`+0x60`) | `grsethp.shp` stores its `obj` argument into linked `grAI.enemy` (`grAI_key_methods_arm.txt:1182-1186`). Candidate acquisition directly writes `sde`, not proven `enemy` (`02-perception-targeting.md:21-31,112-124`). | `grsethp.shp` attacker attribution; other target owner unknown | **HIGH** for damage-path write and distinctness; target-lock meaning unresolved. |
| `enemys` (`+0x64`) | `add()` enumerates the list and calls `raw` on candidates (`02-perception-targeting.md:43-57`). | External roster/setup plus `grAI.add` reader | **HIGH** for enumeration; who populates list and lifetime/reset unknown. |
| `root` (`+0x70`) | `Start` stores a list reference in raw body around `0xCCB054`; field is declared in `grAI_definition.txt:75-80`. | `Start`/global roster setup | **MEDIUM** for initialization; contents and whether it is shared/global are unknown. |
| Coroutines themselves | Factories `oves`, `rell`, `kii1` allocate iterator objects and store owner at iterator `+0x10`; constructors/MoveNext: `oves` `0xCEAD4C/0xCEAD70`, `rell` `0xCEB340/0xCEB364`, `kii1` `0xCEAAA8/0xCEAACC` (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:73-87`; `dump.cs:198165-198201`). | One iterator instance per owning `grAI` per start | **HIGH** for ownership layout; start-string identity, cancellation, overlap, and completion order unresolved. |

## Animator parameters and movement/rotation findings

### `grAI` animation path

`checkTargetDirForMe(Vector3)` is a real directional computation, not just a name. It obtains the bot Transform, calculates target/path displacement, reads `forward` and `right`, uses normalized/cross-style vector operations, and calls `setAnim` with discrete float values (`grAI_key_methods_arm.txt:78-217`). `Update` supplies `NavMeshAgent.pathEndPosition` to this helper in the movement path, so the helper is used for more than enemy aiming (`02-perception-targeting.md:99-110`).

`setAnim(float)` loads `ss` at `grAI+0x10` and invokes Unity's `Animator.SetFloat` through the generated string/static metadata path (`grAI_key_methods_arm.txt:645-674`). The string parameter is not printed in the curated extract, and no Animator Controller/BlendTree asset is in the checkout. Therefore the report can establish a float write but cannot call it “forward,” “strafe,” “run,” or “aim yaw” with high confidence.

Action paths additionally invoke Animator property helpers/triggers. `grsethp.shp` sends a string-named trigger through the linked bot Animator before/around health subtraction (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:110-118`; `03-combat-damage-death.md:69-77`). `oves`/`rell`/`kii1` include animation/property operations, but parameter names and transition conditions remain unjoined to assets (`03-combat-damage-death.md:45-55`). The player-health `hp` component separately drives Animator bools and a one-shot death/effect path; that is not proof of bot Animator wiring (`DAMAGE_DEATH_REVIEW.md:47-70`).

### Physical rotation and root motion

The fact that `checkTargetDirForMe` writes Animator floats does not prove it rotates the Transform. The checked `grAI` body contains no visible `Transform.SetRotation`, `LookAt`, `Quaternion.LookRotation`, or equivalent setter (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:89-100`). Conversely, this absence does not prove that the bot never turns: `NavMeshAgent` may rotate automatically, `jiaodu` may rotate an upper body or root, an Animator Controller may use root motion, or another component may write rotation.

`raw(GameObject)` reads the bot's current rotation/forward and applies a post-raycast angle gate at about 90 degrees (`grAI_key_methods_arm.txt:500-577`; `02-perception-targeting.md:87-97`). This makes physical-facing validation important: a visually changing float parameter may coexist with a stale world forward vector, but the repository cannot decide whether that is the observed live failure.

The `jiaodu` class has only a private Animator field in metadata and methods `ove(Transform,bool)`, `checkTargetDirForMe(Transform,bool)`, and `setAnim(float)` (`dump.cs:198582-198602`). The close RVAs for `ove` and `checkTargetDirForMe` are not enough to infer that one forwards to another; no jiaodu body is included in the curated ARM excerpt. `oves.MoveNext` calls `jiaodu.ove`, which makes it a likely animation/aim/action participant, not a proven physical-rotation owner.

No serialized agent or Animator settings were recovered. In particular, the following are unknown: `NavMeshAgent.updateRotation`, `updatePosition`, `speed`, `stoppingDistance`, `areaMask`, radius/height, obstacle avoidance, `isStopped`, enabled state; Animator `applyRootMotion`, controller, avatar, parameter names/types/defaults, transition conditions; transform hierarchy, root bone, weapon/muzzle child, collider child objects, and whether any animation clip contains root translation. Treating root motion as enabled or disabled without asset evidence would be fabrication.

## Controller lifecycle and coroutine ownership

### Initialization

`grAI.Start` is declared at `0xCC8B40` (`grAI_definition.txt:82-88`; `dump.cs:198241-198247`). Prior raw decoding reports component lookups for the agent, Animator, `jiaodu`, collider and associated objects, initializes `hp=100`, initializes `ammee=1`, and sets roster/list references (`01-movement-navigation.md:30-34`; `grAI_key_methods_arm.txt:1240-1287`). This supports a per-component controller lifecycle, but not successful wiring in any particular scene.

`Start` does not demonstrate a destination submission or `isStopped` write in the decoded range (`01-movement-navigation.md:30-34`). Initial `run`/`dao` values may simply be object defaults; they are not established as explicit Start assignments. Any null component, unexpected list, disabled agent, or different prefab can change the live result.

### Per-frame control

`grAI.Update` is at `0xCC90F0` and is the best static candidate for live decision ownership. It calls `add()`, reads path pending/distance/velocity, toggles `run`, writes agent speed, invokes directional Animator updates, and enters target/action logic (`01-movement-navigation.md:22-28,51-74`; `02-perception-targeting.md:99-110`). The evidence supports one integrated controller that coordinates movement and action state rather than a standalone animation script.

The speed-based stop is particularly important: `run=false` maps to speed `0`, not an observed `agent.isStopped=true`. A future policy that writes `isStopped`, speed, or `run` concurrently would create a second command owner and could leave stale path state. The technical plan therefore correctly proposes augmenting one verified original decision point rather than adding a parallel every-frame controller (`TECHNICAL_PLAN.md:63-79`).

### Action dispatch and iterators

`kd()` at `0xCCA5C4` first gates on `se` and `ammee`, calls `StartCoroutine(string)` at `0xCCA630`, then checks signed `amme`; values `<= -1` can reach a second `StartCoroutine(string)` at `0xCCA664` while `ammee` is true (`grAI_key_methods_arm.txt:590-637`; `03-combat-damage-death.md:35-43`). Unity's metadata exposes `StartCoroutine(string)` at `0x583EA0`, plus StopCoroutine/StopAllCoroutines APIs (`dump.cs:147525-147549`). The literal method names at the two call sites are not resolved in the reviewed report; completion/cancellation is unknown.

The factories use `IEnumerator` objects rather than an externally shared iterator: each stores its owning `grAI` at generated iterator `+0x10` (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:73-87`). Static body findings:

- `kii1.MoveNext` (`0xCEAACC-0xCEACF4`) decrements `amme`, toggles `se`, calls `kidd`, performs Animator/action work, and yields a wait. This is consistent with a shot/action routine, but “attack” is not proven from the name.
- `rell.MoveNext` (`0xCEB364-0xCEB578`) writes `ammee`, `se`, and `amme`, toggles an Animator boolean, reads a component/weapon state, and yields. Its name and writes are consistent with reload, but generated names are metadata.
- `oves.MoveNext` (`0xCEAD70-0xCEB2E8`) checks `was`, toggles collider state, calls `jiaodu.ove`, writes lifecycle/action fields, and performs `Behaviour.set_enabled` on the agent object in one path. Its role could be death, hit response, or another action; exact string/callers are unresolved.

None of these reviewed iterator bodies submits a NavMesh destination or calls `set_isStopped`; the movement command remains associated with `Update`/`NewDestination` on current evidence. However, agent `enabled`, collider enabled, Animator, `over`, `was`, and action fields can still indirectly determine whether movement appears to stop.

### Damage/death lifecycle boundary

`grsethp.shp` and `grAI.shp` subtract bot health and trigger Animator effects (`grAI_key_methods_arm.txt:1121-1236`; `03-combat-damage-death.md:69-77`). Neither reviewed excerpt establishes the complete bot death transition: no proven `hp<=0` branch, destroy/disable sequence, respawn reset, or animation-controller transition is available. `over`, `se`, `was`, `agent.enabled`, and `BoxCollider` interactions are clues, not a complete lifecycle. `BP`/spawn classes and `grhp`/`grsethp` declarations do not prove which scene object owns respawn (`03-combat-damage-death.md:97-103`).

This matters to runtime ownership: a per-bot policy state must reset on death/destruction/respawn, but the repository does not expose a verified hook or owner for that transition. Adding state to padding or a global list before lifecycle validation would risk cross-bot contamination.

## Likely live behavior owner

### Primary candidate: `grAI`

**CONFIDENCE: MEDIUM-HIGH.** The case follows from converging evidence:

1. `grAI` has the integrated field set: NavMeshAgent, Animator, run/action flags, ammo/fire timing, health, `jiaodu`, target references, and rosters (`grAI_definition.txt:46-80`).
2. Its native methods form a coherent lifecycle: `Start`, per-frame `Update`, `add`, `NewDestination`, directional animation, action dispatch, iterators, damage, and visibility (`grAI_definition.txt:82-128`).
3. Raw static decoding shows actual movement commands and state writes in that class (`01-movement-navigation.md:22-74`).
4. The graph directly links `grAI` to `Update`, `NewDestination`, and NavMeshAgent (`GRAPH.json:141-160`).

### Alternatives and limits

**CONFIDENCE: MEDIUM for “not necessarily every bot.”** `AIBehaviour` has a conventional target/movement/shooting API and its own NavMeshAgent/Animator (`AIBehaviour_definition.txt:1-59`), but repository instructions explicitly identify it as a separate sample/alternate implementation, not proof of live bots (`knowledge-system/evidence/extracts/AGENTS.md:1-7`). `TAI`, `TZboom`, and `sfai` also contain NavMeshAgent/Animator/Update/coroutine patterns in generated metadata (`bot_classes.txt:389-426,550-571`; `dump.cs:199139-199239`). Some may belong to other modes, maps, or enemies. Without scene/prefab/component enumeration, a class-level “live bot” assertion remains incomplete.

**CONFIDENCE: LOW for any external controller co-owning the same agent.** No reviewed evidence identifies a second component writing the same `grAI.agent`, Transform, or Animator in the target match. This is an explicit missing runtime validation, not evidence of absence.

## Serialized prefab/scene unknowns

No Unity project, scene, prefab, Animator Controller, avatar, NavMesh asset, or serialized component dump is present in the reviewed checkout. The raw files are native/metadata evidence only (`knowledge-system/evidence/README.md:3-14`; `TECHNICAL_PLAN.md:26-31`). Consequently unknowns include:

- Which prefab(s) carry `grAI`, `AIBehaviour`, `jiaodu`, `grsethp`, weapon/effect, collider, and Animator components.
- Which GameObject is stored in `ss`, `sde`, `enemy`, `enemys`, `root`, and `shou`; whether references point to roots or child objects.
- Animator Controller parameter names, types, default values, transition graph, layer masks, avatar, and whether trigger/float/bool writes are consumed.
- `Animator.applyRootMotion`, clip root-bone motion, and whether animation drives world position/rotation.
- NavMeshAgent `updateRotation`, `updatePosition`, speed, stopping distance, area mask, obstacle avoidance, agent dimensions, `isStopped`, enabled state, and off-mesh-link settings.
- Transform hierarchy and collider ownership; `raw` compares the ray-hit collider's GameObject directly with the requested object (`02-perception-targeting.md:72-85`), so root-versus-child wiring can change target acceptance.
- Whether `grAI.Start` is invoked on spawned bots, whether global roster/list objects are populated before it, and whether a scene manager later replaces references or enables/disables components.
- Whether `grAI.Update` coexists with an alternate controller on the same hierarchy or whether the apparent alternatives are inactive assets/other game modes.

## Contradictions and corrections

1. **Angle-only description versus raycast-plus-angle.** The older `BOT_BEHAVIOR_REVIEW.md:102-110` described `raw` as likely angle-only. The native audit corrected this: `raw` constructs a Ray, calls `Physics.Raycast`, checks hit collider existence and exact hit-GameObject equality, then applies the approximately 90-degree gate (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:25-42`; `grAI_key_methods_arm.txt:306-577`). The corrected finding is used here.
2. **“Missing native coverage” versus local raw body decoding.** The native audit calls the curated excerpt incomplete for `Start`, `Update`, `add`, iterator bodies, and `jiaodu` (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:120-135`). The earlier movement/combat reports decoded additional windows from the immutable `source-evidence/raw/libil2cpp.so` (`01-movement-navigation.md:7,22-34`; `03-combat-damage-death.md:17`). This resolves a coverage difference, not a runtime difference; all findings remain static.
3. **No recovery in `NewDestination` versus controller-level reselection.** `NewDestination` has no local retry/path validation (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:44-54`), while `Update` has a timer-gated re-request when path/velocity conditions warrant (`01-movement-navigation.md:51-62`). These are not contradictory because they are different methods.
4. **High-confidence “visual aim does not rotate” versus unresolved physical turning.** `setAnim` definitely writes an Animator float and does not visibly write Transform rotation, but automatic NavMeshAgent rotation, `jiaodu`, root motion, or another component remain possible (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:89-100`). Therefore this report does not promote “missing turn controller” to a whole-runtime fact.
5. **Obfuscated iterator names versus semantic labels.** `kii1`, `rell`, and `oves` are generated metadata names. Their field writes make attack/reload/action interpretations plausible, but they do not prove exact roles. `TECHNICAL_PLAN.md:18-31,34-46` correctly keeps these ownership questions open.
6. **Historical patch values versus current code.** `BOT_PATCH_NOTES.md:7-20` records an earlier `30.0 -> 12.0` experiment. Current raw `NewDestination` evidence still shows `30.0` at `0xCC9D64`; the historical patch is not current behavior and has no live validation (`BOT_PATCH_NOTES.md:1-4,42-44`).

## Missing runtime validation

The following checks are required before claiming animation or live ownership:

- **Component inventory:** On the exact manifest build, identify every visible bot GameObject and attached MonoBehaviour; verify `grAI`, `AIBehaviour`, `jiaodu`, `grsethp`, Animator, NavMeshAgent, weapon/effect and collider hierarchy. Record inactive/enabled components and spawned instances.
- **Animator parameter audit:** Capture the Animator Controller and list all parameter names/types/defaults, layer/state transitions, blend trees, avatar and `applyRootMotion`. Correlate every `SetFloat`, `SetBool`, and trigger call with a consumed parameter.
- **Rotation/root-motion trace:** For a target ahead, side, and behind, record world Transform forward/up/rotation, child weapon/muzzle forward, Animator float values, `jiaodu` calls, NavMeshAgent velocity, `updateRotation`, and position deltas. Falsify animation-only rotation if the body/weapon rotates independently of the float; falsify missing physical turning if no world rotation changes despite valid movement/aim commands and automatic/root-motion settings disabled.
- **Movement command ownership trace:** Per bot, record `Update`, `NewDestination`, `SetDestination` result, `pathPending`, `hasPath`, `remainingDistance`, `pathEndPosition`, velocity, speed, `isStopped`, `enabled`, displacement and off-mesh state. Separate path-pending, arrival, attack/reload/death, disabled-agent, off-mesh, and geometry-blocked cases.
- **Coroutine trace:** Resolve the string literals at `Update`/`kd` StartCoroutine sites, log start/completion/stop order, and correlate writes to `run`, `dao`, `act`, `over`, `se`, `amme`, `ammee`, `was`, Animator, collider, agent enabled/speed/isStopped. A second writer after `Update` would falsify sole-owner assumptions.
- **Lifecycle trace:** Apply non-lethal damage, lethal damage, destruction/disable, respawn, and map reload; verify whether `hp`, `over`, `was`, `se`, `act`, ammo, Animator state, agent enabled/speed/path and any policy state reset per instance.
- **Target/collider validation:** Confirm whether candidate references are root or child GameObjects and whether the raycast's first collider equals the stored object. This tests the exact identity gate rather than widening or removing LOS.
- **Matched no-block/blocked controls:** Use original unmodified runtime, fixed map/spawn/bot count/weapon/difficulty, and matched scenarios. A parameter patch or static trace is not a success metric. No phone/emulator trace is present in this checkout (`DYNAMIC_MOVEMENT_TRACE.md:3-9`).

## Falsifiable next tests

1. **Prove the live class.** Enumerate spawned bot components and hook/log `grAI.Update`, `AIBehaviour.Update`, `TAI.Update`, `TZboom.Update`, and `sfai.Update` where present. Expected falsifier: if visible movement is produced by another controller with no `grAI` on the object, the current primary-owner conclusion is wrong for that bot.
2. **Prove Animator consumption.** Change/observe one directional float in a controlled, read-only diagnostic run while logging Animator state and world transforms. Expected falsifier: if the parameter is not present/consumed by the attached controller, `setAnim` is not the visible locomotion/aim owner for that prefab.
3. **Prove physical turning versus animation/root motion.** Compare body forward, muzzle forward, and world rotation while `checkTargetDirForMe` writes each coarse value. Expected falsifier: if rotation changes only through `jiaodu` or automatic agent rotation, `grAI.setAnim` is not the physical-turn owner; if no physical rotation occurs under valid target/path conditions, the missing-turn hypothesis strengthens.
4. **Prove root motion configuration.** Inspect Animator `applyRootMotion` and record position deltas with NavMeshAgent movement disabled/enabled in an isolated authorized test. Expected falsifier: if clip root motion moves the object while the agent is stopped, root motion participates in translation; otherwise NavMeshAgent/another component remains the stronger candidate.
5. **Prove movement ownership and recovery.** For a deliberately blocked route and a no-block control, compare `SetDestination` acceptance, path pending/status, velocity, speed, `run`, `dao`, displacement, and timer-triggered reselection. Expected falsifier: if existing `Update` reselection restores motion or if zero velocity occurs only during deliberate action states, do not patch movement or add a parallel controller.
6. **Prove coroutine semantics.** Resolve the two `kd` strings and correlate them to `kii1`, `rell`, `oves` starts and MoveNext writes. Expected falsifier: if a start immediately gates or stops the other, apparent concurrency is not contention; if independent routines write the same Animator/agent state in overlapping windows, contention becomes a testable defect.
7. **Prove death/reset ownership.** Trace `grsethp.shp`/`grAI.shp` through zero health, `oves`, agent enable/collider state, respawn and list membership. Expected falsifier: if a different manager resets/destroys bots, `grAI` is not sole lifecycle owner and any per-bot policy state must attach to that manager's lifecycle.
8. **Prove target identity.** With a candidate root reference and child collider, record raycast hit GameObject and `raw` result. Expected falsifier: if stored candidates are already the collider GameObjects, the child-collider mismatch hypothesis is weakened; if not, exact equality can explain rejected visible targets without changing the angle gate.

## Bottom line

The evidence supports a bounded conclusion: **`grAI.Update` is the most likely owner of live ordinary-bot movement/action decisions, `grAI.NewDestination` is its destination submission helper, `grAI.setAnim` is a verified Animator float writer, and the per-instance iterators own asynchronous action state.** Physical body rotation, root motion, Animator parameter semantics, serialized wiring, alternate-controller participation, exact coroutine roles, and death/respawn reset are still unknown. The next safe step is runtime/component/asset validation and a state-writer trace—not a new animation controller, a second movement poller, a direct health/damage path, or a claim that any prior parameter patch succeeded in-game.
