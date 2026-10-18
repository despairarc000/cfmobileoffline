> **Later original-APK coverage (2026-10-18):** The matched original APK has now been downloaded. Update, add, iterator and jiaodu bodies are no longer missing from the investigation. Update already turns via LookAt and has arrival-gated recovery; the 0.35 literal is a running-effect timer. Read [current findings](../findings/GRAI_ORIGINAL_APK_CONTROL_FLOW.md). This earlier text-only audit remains a dated provenance record.

# grAI native control audit — 2026-10-18

## Scope and result

Owner: Codex. Branch: `version3/implementation3`. Reviewed tip: `aa6da2e119216ef7dc820d46614fd1919c036ab5`. Evidence labels below distinguish `confirmed-static`, `inferred`, and `proposed`. No new runtime evidence was collected and no APK was modified.

The available native excerpt proves that `raw(GameObject)` performs both a physics raycast/target-object check and an angle test. Earlier descriptions suggesting an angle-only function are incomplete. It also proves a direct bot damage call inside `kidd()`. Conversely, it does not contain the main Update or iterator bodies, so it cannot establish movement ownership, absence of global recovery, or the root cause of bad aiming. These are the immediate research priorities.

## Source identity and method

The repository manifest identifies build `CrossFire_Mobile_Offline_9.99_`:
- Original APK SHA-256: `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`; local-only.
- Original native SHA-256: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`.
- Generated dump SHA-256: `8c51f2d02ad6502646ee6e461c51bda3823cf54c354b2bb199eee7eff490a172`.
- ARM excerpt SHA-256: `1a064d44f0b5f70d389cf553fc0057c2eca70f55991f9c6b017613a3b50e0e84`.

These SHA-256 identities are inherited manifest claims, not newly verified against a downloaded native library or APK. The GitHub connection returned the generated dump from Git blob `18e35c9841947b2a511c5f5e0bbf88292ed4a53b` and the ARM excerpt from blob `989d31afc642adf10a99c3295123f7ff12edb3f0`. The raw native Git blob is `2401fc1c29241fdfddc91938141e3197adf004a2`.

Analysis used those existing text artifacts through the `despairarc000` connection. Native binary retrieval was unavailable through these UTF-8 connector methods; the larger script-map response also failed. There was no device, APK, keystore, or complete native binary available for a new build/test. No clone is required for the committed research.

Each direct ARM `BL` was independently decoded as:
`target = instruction_address + 8 + sign_extend_24(word & 0xffffff) * 4`.
All 165 decoded calls match the printed target. Targets were joined to generated dump method RVAs; unmatched helpers remain unresolved. This validates text consistency, not the unexamined raw ELF bytes or runtime execution. See [machine-readable call audit](GRAI_STATIC_CALL_AUDIT.json). Generated declarations are metadata, never recovered C# bodies.

## 1. Perception includes an occlusion gate

Evidence: `confirmed-static`, `raw` at `0xCCA030..0xCCA5A8` in the ARM excerpt, joined to the dump.

| Call site | Target | Recovered operation |
|---|---|---|
| `0xCCA1C0` | `0x41FB64` | Construct Ray from bot position toward requested object |
| `0xCCA338` | `0xCB52B4` | `Physics.Raycast(Ray, out RaycastHit)` |
| `0xCCA350`, `0xCCA39C` | `0xCB6FF8` | Obtain hit collider |
| `0xCCA388` | `0x579C60` | Unity object existence test |
| `0xCCA3B8` | `0x5701D4` | Collider's GameObject |
| `0xCCA3EC` | `0x56FDA4` | Compare that GameObject to requested object |

Raycast failure, missing collider, and unequal GameObjects branch to the false return at `0xCCA594`. Only after passing these checks does the routine compute facing: bot rotation multiplied by Vector3.forward, scaled by 5, normalized and dotted with normalized target displacement, then `acosf`. Literals at `0xCCA5A8` and `0xCCA5AC` decode to approximately 57.29578 and 90 degrees. The ARM conditional move at `0xCCA58C` rejects angles greater than 90; unordered comparisons also take that rejection condition. A finite angle of exactly 90 passes this final test.

Interpretation: this is a raycast-plus-hemisphere gate, not proof of a complete perceptual model. It does not establish reaction time, memory, which callers use the result, or firing permission. The overload does not explicitly supply a bounded distance, mask, or trigger policy; confirm the wrapper and scene configuration before relying on defaults.

Falsifiable concern: a ray hitting a child hitbox GameObject can fail equality with the requested root object. This is a hypothesis, not a confirmed prefab defect. Check actual collider hierarchy and target references. Do not remove LOS or widen angles as a shortcut.

## 2. Wander generation is bounded but does not validate a full route

Evidence: `confirmed-static`, `NewDestination` at `0xCC9CEC..0xCC9E00`.

The routine uses current position plus Random.insideUnitSphere multiplied by 30. It samples once with maximum distance 100 and area mask 1, then calls SetDestination on success. Sample failure exits; there is no local retry loop. The SetDestination return is not tested before returning. Therefore the earlier checklist's suggestion of replacing an unbounded loop is unsupported: this body has no loop.

Sampling finds nearby NavMesh, not necessarily a connected route. A large projection distance and vertical candidate can select a different level or disconnected surface; this is a risk, not evidence that this map does so. Mask 1 selects bit zero and must not silently become AllAreas.

Unknown: whether Update or an iterator already handles pending paths, rejection, arrival, or lack of progress. Absence from this method is not absence from the controller.

Next falsifiable test: trace all callers and all writes to the agent/state, then compare repeated displacement and path state while a live bot is visibly blocked. Treat attack/reload/death/off-mesh transitions separately.

## 3. Existing Unity wrappers constrain the native design

Evidence: `confirmed-static` metadata availability, not proof a callable ABI has been validated.

| Operation | RVA |
|---|---|
| NavMesh.CalculatePath(source, target, mask, path) | `0xCC5310` |
| NavMeshPath constructor | `0xCC5AE0` |
| NavMeshPath.get_status | `0xCC5E08` |
| NavMeshAgent.SetDestination | `0xCC55D4` |
| get_stoppingDistance / get_velocity | `0xCC568C` / `0xCC56DC` |
| get_remainingDistance / get_hasPath / get_pathPending | `0xCC57B4` / `0xCC5854` / `0xCC58A4` |
| get_isOnOffMeshLink / get_pathEndPosition | `0xCC5804` / `0xCC58F4` |
| set_isStopped | `0xCC59CC` |

NavMeshPathStatus values are Complete=0, Partial=1, Invalid=2. This dump's NavMeshAgent declaration does not expose agent CalculatePath, pathStatus, isOnNavMesh, areaMask, ResetPath, or updateRotation. Do not assume a current Unity C# example supplies native entry points in this stripped build. Static NavMesh.CalculatePath and path.status are present, but allocation, lifetime, agent constraints, and calling convention still need verification.

## 4. Coroutine identity is mapped; behavior is not

Evidence: `confirmed-static` factory calls plus generated iterator metadata (dump around lines 198089–198204).

| Factory | Iterator constructor | MoveNext | Owner field |
|---|---|---|---|
| oves, `0xCCA6F4` | `0xCEAD4C` | `0xCEAD70` | +0x10 |
| rell, `0xCCA76C` | `0xCEB340` | `0xCEB364` | +0x10 |
| kii1, `0xCCA7E4` | `0xCEAAA8` | `0xCEAACC` | +0x10 |

Each factory allocates/constructs the corresponding iterator and stores this grAI at iterator+0x10. Iterator+0x08 is state and +0x0C current. Do not confuse iterator+0x10 with grAI+0x10 (Animator).

In `kd`, if se==false and ammee==true, the routine calls StartCoroutine(string) at `0xCCA630`. It then checks signed amme: values greater than -1 return; values <= -1 with ammee==true can reach a second StartCoroutine at `0xCCA664`. This is not merely an equality check for -1. String targets and synchronous state changes before the first yield are unresolved. Two syntactic start sites do not prove concurrent conflicting actions.

Next study: disassemble the three MoveNext bodies; identify every write to run, dao, act, over, amme, ammee, agent.isStopped, Animator and targets. Resolve string literals through metadata/native usage tables before naming reload/attack/death ownership.

## 5. Animation direction is not proof of a missing turn controller

Evidence: `confirmed-static`, `checkTargetDirForMe` and `setAnim`.

The routine reads forward/right and cross products to select coarse float values. setAnim tail-calls Animator.SetFloat at `0xCAE530`; it does not set bot rotation in this body. However Update, NavMesh automatic rotation, animation/root motion and jiaodu have not been excluded. A missing turn controller is therefore unproven, and should not be ranked as the established root cause.

Generated metadata identifies:
- jiaodu.ove(Transform,bool): `0xCD1754`.
- jiaodu.checkTargetDirForMe(Transform,bool): `0xCD1758`.
- jiaodu.setAnim(float): `0xCD1A24`.

The four-byte separation of the first two entries is insufficient to label ove a forwarding stub without its instructions. Next test: compare physical bot facing, weapon/child facing, animation parameter, and target direction together.

## 6. Damage and visual effects must be traced separately

Evidence: `confirmed-static` call/field operations; gameplay interpretations remain `inferred`.

In kidd, a spawned object's Transform receives a rotation via `0x4327D8` at `0xCCAB18`; that object is then scheduled for Destroy after one second. This is not proof that the bot body is rotated. Its exact visual role is unresolved.

On another conditional path kidd reads sde (+0x40), obtains a component, checks health at +0x44, and calls `grsethp.shp` (`0xCCADEC`) at `0xCCAD48`, passing the current bot GameObject and dehp (+0x48); r3 and the stack carry additional arguments whose semantics are not all resolved here. The function also has a separate arithmetic health-update path. Thus do not assume a simulated projectile collision is the sole source of damage, or transplant a parallel damage routine.

Within grsethp.shp:
- grsethp+0x14 is the linked grAI.
- +0x55 (was) is written from argument d.
- +0x27 (tou) is copied from grsethp+0x0D.
- damage derives from grsethp.speed times incoming integer damage, converted and subtracted from grAI.hp.
- grAI.enemy (+0x60) receives the obj argument at `0xCCAEDC..0xCCAEF0`.
- the linked Animator receives a string-named trigger.

This supports an attacker-reference/response relationship, but does not establish a complete retaliation state transition. Distinguish sde (+0x40) from enemy (+0x60); do not merge them into one target variable without tracing Update. grAI.shp at `0xCCAF44` provides another trigger/health-subtraction entry. No death lifecycle is established from these snippets alone.

## 7. Missing native coverage is explicit

The five excerpt ranges are:
`0xCC9CEC..0xCCA030`, `0xCCA030..0xCCA5C4`, `0xCCA5C4..0xCCA680`, `0xCCA680..0xCCAFC8`, `0xCCAFC8..0xCCB080`.

They do not contain Start, Update, add, any of the three grAI MoveNext bodies, or jiaodu. They also do not contain the historical fire-timing location `0xCC961C`. Metadata gives addresses, not these missing instructions. No fresh byte guards for those locations can be claimed.

Priority next native windows, bounded by adjacent dump entries:
1. Start `0xCC8B40..0xCC90F0`, Update `0xCC90F0..0xCC9848`, add `0xCC9848..0xCC9CEC`.
2. kii1.MoveNext `0xCEAACC..0xCEACF4`.
3. oves.MoveNext `0xCEAD70..0xCEB2E8`.
4. rell.MoveNext `0xCEB364..0xCEB578`.
5. jiaodu `0xCD16F8..0xCD1B58`.
6. grsethp.Start/Update `0xCCB3F0..0xCCB5A8`, plus callers and serialized prefab/Animator relationships.

These are research ranges from metadata, not patch specifications. Verify ELF segment mapping, ARM/Thumb state, literal pools, relocations and function boundaries against original bytes before using offsets.

## Unity API research and implications

Consulted 2026-10-18. The 2018.4 documentation is an API-semantics reference, not a finding that this game uses Unity 2018.4.
- [SamplePosition](https://docs.unity3d.com/2018.4/Documentation/ScriptReference/AI.NavMesh.SamplePosition.html): ignores world obstruction; a large radius can be expensive and can select another floor. Unity suggests multiple small samples.
- [CalculatePath](https://docs.unity3d.com/2018.4/Documentation/ScriptReference/AI.NavMesh.CalculatePath.html): true can mean partial or complete. Check path.status, not just the Boolean.
- [SetDestination](https://docs.unity3d.com/2018.4/Documentation/ScriptReference/AI.NavMeshAgent.SetDestination.html): route computation can take several frames; pathPending distinguishes pending work.
- [remainingDistance](https://docs.unity3d.com/2018.4/Documentation/ScriptReference/AI.NavMeshAgent-remainingDistance.html): unknown distance can be infinity. Do not classify this alone as stalled/arrived.
- [Physics.Raycast](https://docs.unity3d.com/2018.4/Documentation/ScriptReference/Physics.Raycast.html): mask and trigger defaults matter; a ray starting inside a collider does not detect that collider.
- [StartCoroutine](https://docs.unity3d.com/2018.4/Documentation/ScriptReference/MonoBehaviour.StartCoroutine.html): coroutine completion order is not guaranteed. Inspect gates and suspension points.

## Decision and next falsifiable milestone

`proposed`: retain the original controller and add only bounded recovery at a verified movement decision point, if the missing bodies establish a genuine gap. Do not add a second every-frame movement/fire controller, a missing-rotation patch based on one animation method, or another combined two-constant experiment.

Before selecting patch bytes, establish that a live bot is intended to move, is not dead/reloading/attacking/traversing a link, and repeatedly fails to progress. Then demonstrate one context-dependent replacement destination through the existing NavMeshAgent, with a no-block control, a second unaffected bot, repeatable before/after video or observations, and normal combat/death afterward.

The technical plan is a draft with named evidence gates, not a locked implementation or runtime-success claim. The original APK and phone test are required to finish the in-game milestone; ADB/Frida is not presumed authorized or required. Research may continue without them.
