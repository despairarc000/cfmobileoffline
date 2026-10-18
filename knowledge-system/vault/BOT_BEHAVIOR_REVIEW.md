> **2026-10-18 review correction:** Read [the native control audit](GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md) and the root technical plan before using this historical review. The saved assembly proves raw() calls Physics.Raycast and checks hit-GameObject equality before its angle test. Missing rotation and controller-wide recovery defects remain hypotheses; Update, jiaodu and iterator bodies are absent from that excerpt. Coroutine factory/body addresses are now mapped, but their ownership is not yet decoded.

# `grAI` static behavior review

## Scope and confidence

This review covers the recovered IL2CPP type metadata and ARM32 disassembly for the offline Unity build. It focuses on the actual `grAI` class rather than the separate tutorial/demo-style `AIBehaviour` class. Findings marked **high confidence** come directly from mapped native calls and field offsets. Findings marked **likely** are behavioral interpretations where IL2CPP stripped the original source names.

The review is static only. It does not claim that a change improves gameplay until it is tested on a device.

## Important distinction: two AI implementations exist

The binary contains both `AIBehaviour` and `grAI`. `AIBehaviour` has conventional fields such as `moveSpeed`, `fireRate`, `minDistanceToShoot`, `radius`, target lists, `FindTarget`, `Shoot`, `MoveandRotateAgent`, and `InShootingRange`. That looks like a sample or alternate implementation.

The game bot being analyzed is `grAI`, whose fields are different: a `NavMeshAgent`, Animator, fire timers, ammo/item state, health, team/enemy lists, a `jiaodu` aim/animation component, and several coroutine-driven actions. Patching `AIBehaviour` would probably have no effect on the bots controlled by `grAI`.

## Recovered `grAI` structure

The important fields and offsets are:

| Offset | Field | Interpretation |
|---:|---|---|
| `0x0C` | `agent` | NavMeshAgent used for movement |
| `0x10` | `ss` | Animator used by `setAnim` |
| `0x14` | `run` | Movement/animation state flag |
| `0x15` | `dao` | Boolean action/state flag |
| `0x18` | `nextfire` | Fire timing value |
| `0x1C` | `nextfiremin` | Lower fire/randomization parameter |
| `0x20` | `nextfiremax` | Upper fire/randomization parameter |
| `0x24` | `act` | Active/action flag |
| `0x25` | `se` | Team/side or state flag used by action dispatch |
| `0x26` | `over` | Death/end/finished state flag |
| `0x27` | `tou` | Touch/target/interaction state flag |
| `0x28` | `id` | Bot/weapon/player identifier |
| `0x2C` | `amme` | Ammunition or ammo state; `-1` is treated specially |
| `0x30` | `item` | Item/weapon type or action selector |
| `0x34` | `clone` | Spawned/associated GameObject |
| `0x38` | `shou` | Associated visual/weapon GameObject |
| `0x3C` | `ammee` | Private ammo/action gate |
| `0x40` | `sde` | Associated GameObject |
| `0x44` | `hp` | Health; Start writes `100` |
| `0x48` | `dehp` | Derived/secondary health value |
| `0x4C` | `jus1` | Float parameter |
| `0x50` | `jus2` | Float parameter |
| `0x54` | `zhu` | State flag |
| `0x55` | `was` | State flag |
| `0x58` | `speednextfire` | Timer/cooldown accumulator |
| `0x5C` | `jiaodu` | Aim/upper-body direction component |
| `0x60` | `enemy` | Current enemy GameObject |
| `0x64` | `enemys` | Enemy list |
| `0x68` | `nan` | Side/team or mode flag |
| `0x6C` | `type` | Type string |
| `0x70` | `root` | Root/roster list |
| `0x74` | `boxCollider` | Collider |

## Lifecycle and initialization

`grAI.Start` performs component lookups and selects/configures associated objects. It initializes health to `100`, obtains the NavMeshAgent, Animator, `jiaodu`, and other components, and creates or selects the bot’s associated GameObjects. It also reads team/side-dependent data from global lists. This means a null component, an empty roster, or an unexpected team list can break behavior before the main decision loop begins.

The initialization code also selects an integer/randomized item or identifier from a list and uses it to configure associated bot assets. The bot is therefore not just a free-standing NavMesh agent; it depends on prefab wiring and global object lists.

## Movement: `NewDestination`

`grAI.NewDestination` is at RVA `0xCC9CEC`. The mapped operations are high confidence:

1. Read the bot Transform position.
2. Read `Random.insideUnitSphere`.
3. Multiply the random vector by `30.0`.
4. Add it to the current position.
5. Call `NavMesh.SamplePosition` with an area mask of `1` and a max sample distance of `100.0`.
6. If sampling succeeds, read the sampled position and call `NavMeshAgent.SetDestination`.

The current experimental patch changes the multiplier from `30.0` to `12.0` at file/native offset `0xCC9D64`. This is a valid, isolated parameter patch, but it is not necessarily a complete fix for standing still.

### Movement weaknesses indicated by the code

The destination is generated with `insideUnitSphere`, not a horizontal `insideUnitCircle`. The candidate can therefore have a vertical component. `SamplePosition` may correct this by finding nearby NavMesh, but the resulting destination is not deliberately selected in the bot’s navigable plane.

The method checks whether `SamplePosition` succeeds before calling `SetDestination`, but there is no visible retry loop, fallback point, path-status validation, or recovery if `SetDestination` returns false. A failed sample or failed destination can therefore leave the agent using an old destination or no useful destination.

The routine is a wandering destination generator. It does not pursue the current enemy. If the main update loop does not continuously replace wander movement with a valid enemy destination, a bot can look passive even though `NewDestination` itself is functioning.

The radius of `30` is not inherently too large because the sample max distance is `100`; reducing it to `12` should make local wandering more compact, but it may also make bots circle or hesitate near their spawn if no enemy-pursuit branch takes over.

## Aiming and visual flow: `checkTargetDirForMe`

`grAI.checkTargetDirForMe` is at RVA `0xCC9E00`. The native routine:

- reads the bot’s current Transform position;
- subtracts that position from the supplied target vector;
- reads the bot Transform’s `forward` and `right` vectors;
- normalizes/combines direction vectors using Unity vector operations;
- branches on the resulting signed directional components;
- calls `grAI.setAnim` with coarse values including approximately `1/3`, `2/3`, and `1`.

`grAI.setAnim` maps directly to `UnityEngine.Animator.SetFloat`. The important observation is that this routine does not show a `Transform.SetRotation`, `Transform.LookAt`, `Quaternion.LookRotation`, or equivalent rotation setter. It appears to drive animation blend parameters based on where the target lies relative to the current facing direction, rather than physically turning the bot toward the target.

This is a strong candidate for the reported visual problem: the bot may play an aiming/turning animation while its actual forward vector remains stale or turns too slowly elsewhere. That creates the appearance of poor flow and causes shots to be fired from a direction that does not match the target.

The values are coarse rather than continuous. A target moving across a directional boundary can cause abrupt animation changes instead of smooth tracking. This can look like snapping, hesitation, or an animation that never settles on the target.

## `raw(GameObject obj)` and field-of-view behavior

`grAI.raw` is at RVA `0xCCA030` and returns a Boolean. Its mapped operations include Transform position/forward/right access, vector normalization and dot/cross-style calculations, `acosf`, and a comparison against approximately `90` degrees. It also contains a `Debug.DrawRay` call.

This strongly suggests a directional cone/front-facing test, likely used to decide whether an object is in front of the bot or whether an attack/target action is allowed. It is not safe to call this a complete line-of-sight test: the recovered routine does not by itself prove a Physics.Raycast occlusion check. It may be checking angular visibility only.

If `raw` is used as a hard gate, a bot whose Transform is not actually rotated toward the enemy can repeatedly fail the front-facing test, even while its Animator visually indicates aiming. That would connect the movement/rotation issue directly to the “miss most shots” symptom.

The likely test sequence on-device is: observe whether a bot begins an aim animation while still facing away; observe whether firing occurs only after a visible turn; and compare behavior when the target is directly in front versus at the bot’s side.

## Firing and cooldown behavior

`grAI.Update` is at RVA `0xCC90F0`. The routine reads `Time.time`, accesses the fire-related fields, and uses `Random.Range` in both integer and float forms. At one point it compares a random/time-derived value against the private field at `0x58` (`speednextfire`) and, on one branch, increments that field by a literal `0.35`.

The current experimental patch changes that literal at `0xCC961C` from `0.35` to `0.15`. This is a cadence/timing change, not an accuracy fix. It may reduce the time between fire decisions, but it does not correct aim direction, projectile spread, target leading, or hit registration. It could also make the bot fire more frequently while still aiming incorrectly.

The public fields `nextfire`, `nextfiremin`, and `nextfiremax` are likely used alongside the private timer. Their serialized prefab values may be more appropriate tuning targets than changing native code, provided the actual prefab component can be identified.

The `kd` routine at RVA `0xCCA5C4` is a state dispatcher. It checks the boolean at `0x3C` and the integer at `0x2C`; the special comparison against `-1` indicates an ammo/action sentinel. It starts different string-named coroutines depending on these states. This means reload, attack, or item behavior is split across coroutines rather than being a single straight-line fire routine.

## Coroutines and action flow

The `grAI` coroutine entry points are:

- `oves`: RVA `0xCCA6F4`
- `rell`: RVA `0xCCA76C`
- `kii1`: RVA `0xCCA7E4`
- `kidd`: RVA `0xCCA85C`

The coroutine factory methods create compiler-generated iterator objects and `kd`/other update logic starts them through `MonoBehaviour.StartCoroutine`. Their names are obfuscated, so the current static evidence is insufficient to label each one as movement, reload, attack, or death behavior with certainty.

The key practical risk is overlapping coroutines. If `Update` or `kd` starts a new action coroutine without cancelling or gating an older one, animation and weapon state can fight each other. That would produce the reported poor action flow. This should be investigated before making a broad branch patch.

## Likely root causes ranked by confidence

### High-confidence candidate: visual aiming does not equal physical rotation

`checkTargetDirForMe` reads forward/right vectors and calls `Animator.SetFloat`, but the disassembled routine does not show a physical rotation setter. This is the strongest explanation for awkward aim flow and a significant contributor to misses.

### High-confidence candidate: movement recovery is weak

`NewDestination` samples one random point and calls `SetDestination` only on success. There is no visible retry/fallback/path-status recovery in the method. The main update loop must provide that recovery; otherwise a single failed decision can leave the bot idle.

### Likely candidate: hard angular gate in `raw`

`raw` computes an angle and compares it against approximately `90` degrees. If the bot’s actual forward vector is stale, target acceptance or firing permission can fail even when the enemy is nearby.

### Likely candidate: coarse animation quantization

The directional routine uses a small set of blend values rather than a smooth continuous parameter. That can create abrupt visual transitions and poor tracking.

### Possible candidate: action coroutine contention

The obfuscated coroutines and state fields suggest attack/reload/item actions are asynchronous. Overlapping starts or stale flags could interrupt movement or firing, but this needs device observation or deeper coroutine disassembly to confirm.

## Recommended test matrix for the current experimental APK

Use the original and patched builds in separate installations if possible. Test the same map, spawn position, number of bots, and weapon each time. Record short videos or notes rather than relying only on overall impressions.

| Test | What to observe | Diagnostic value |
|---|---|---|
| Idle spawn for 30 seconds | Do bots leave spawn? Do they loop locally? | Separates NavMesh/wander failure from combat failure |
| Enemy placed directly ahead | Time until first shot; whether shots land | Tests fire timing versus basic aim |
| Enemy 90 degrees to the side | Does the body rotate, only the upper body animate, or neither? | Tests `checkTargetDirForMe`/`raw` interaction |
| Enemy moving laterally | Whether shots trail, lead, or remain fixed behind | Tests target tracking/leading; current code shows no obvious lead calculation |
| Bot blocked by geometry | Whether it retries, slides, or remains frozen | Tests destination/path recovery |
| Empty/invalid target moment | Whether bot resumes wandering or freezes | Tests stale `enemy` and state cleanup |
| Low-ammo condition | Whether it reloads, switches, or stops firing | Tests `kd` and the coroutine branches |
| Death/despawn | Whether other bots continue normally | Tests `over`, `hp`, and shared-list cleanup |

For each test, note whether the bot is physically facing the target, whether the muzzle/weapon points at the target, whether the firing animation occurs, and whether the target loses health. Those four observations distinguish animation, rotation, fire scheduling, and hit registration.

## Safe next steps

The safest next analysis target is not a blind branch change. First map the compiler-generated `MoveNext` routines for `oves`, `rell`, and `kii1`, then identify which coroutine changes `act`, `run`, `dao`, `ammee`, `amme`, and `over`. In parallel, inspect the `jiaodu` implementation at RVA `0xCD1754` and compare its `checkTargetDirForMe`/`ove` methods with `grAI.checkTargetDirForMe`.

A second safe target is a parameter-only adjustment to the angle gate in `raw`, but only after confirming from on-device testing that bots are correctly facing targets and are being rejected solely by the angular threshold. Changing the threshold before fixing rotation could make bots fire sideways more often rather than improve accuracy.

The existing `0.35 -> 0.15` and `30 -> 12` changes should be tested independently if possible. They should not be treated as a single combined improvement. The next build should ideally use one change at a time so the observed effect is attributable.

## Current conclusion

The evidence points more strongly to a **rotation/aim-state problem** than to a pure fire-rate problem. The bot’s decision logic calculates relative direction and drives animation, but the recovered `grAI` routine does not visibly rotate the actual Transform. Movement also lacks obvious recovery after failed destination sampling. The best next patch, after device confirmation, is likely a controlled rotation/aim correction or a fix to the action-state transition—not a larger fire-rate reduction.
