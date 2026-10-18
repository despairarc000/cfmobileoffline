> **Current coverage (2026-10-18):** [Verified original-APK control ownership](GRAI_ORIGINAL_APK_CONTROL_FLOW.md) now resolves several missing-native-body questions in this imported first-pass module. Update, coroutines, LookAt, recovery gating, serialized prefabs and the mislabeled 0.35 constant have new evidence. Android behavior is still unverified.

# Reverse-engineering findings

Scope: CrossFire Mobile Offline Unity/IL2CPP ARM32 build represented by the Version 3 raw artifacts. This is static research unless explicitly marked otherwise.

## Build and evidence boundary

| Claim | Confidence | Evidence label | How it was derived | Boundary / falsifier |
|---|---|---|---|---|
| The target is an ARM32 Unity IL2CPP APK patching project, not an ordinary source project. | High | confirmed-static | Root instructions, `NATIVE_IL2CPP_PROJECT_CONTRACT.md`, raw `libil2cpp.so`, metadata and dump. | Does not prove which controller is active in a match; runtime trace required. |
| `grAI` has a NavMeshAgent, Animator, action/ammo/health fields, enemy references and a `jiaodu` component. | High | confirmed-static | `evidence/extracts/grAI_definition.txt`, `vault/BOT_BEHAVIOR_REVIEW.md`, field offsets and declarations. | Metadata and declarations do not prove live prefab usage. |
| `grAI.NewDestination` samples one random candidate, calls `NavMesh.SamplePosition`, and submits a destination when sampling succeeds. | High | confirmed-static | ARM excerpt `grAI_key_methods_arm.txt`, RVA `0xCC9CEC..0xCC9FFC`. | The missing `Start`/`Update`/iterator bodies may provide additional recovery or pursuit behavior. |
| The local `NewDestination` body does not itself check full path completion or retry after a failed sample; its `SetDestination` result is not used locally. | High | confirmed-static | Instruction-level reading of the bounded method window. | It is not evidence that the controller as a whole never retries. Trace callers and later frames. |
| A large `SamplePosition` search radius is a design risk, not a proven cause of standing still. | Medium | inferred | Unity API semantics plus the recovered max search distance of `100`. | Measure actual sampled points, path status and displacement on the exact map. |
| `raw(GameObject)` includes a physics raycast/hit-object check followed by a roughly 90-degree facing gate. | High | confirmed-static | Call audit and ARM window `0xCCA030..0xCCA5A8`; mapped raycast, collider/GameObject equality and angle operations. | It is not a complete perceptual model and does not prove which caller uses the result to authorize firing. |
| `checkTargetDirForMe` and `setAnim` visibly drive coarse Animator values, but this excerpt does not prove physical body or muzzle rotation. | High for the limited statement; medium for the gameplay implication | confirmed-static / inferred | ARM calls and Animator.SetFloat mapping; absence of a rotation setter in that function. | `Update`, `jiaodu`, NavMesh automatic rotation, root motion and weapon code are missing; inspect them before patching rotation. |
| The branch's old fire-timer and wander-radius edits are parameter changes, not an adaptive bot implementation. | High | confirmed-static | Patch notes, technical plan and source diff description. | Gameplay effect still needs matched device testing. |
| `AIBehaviour` is a separate class and must not be assumed to control live `grAI` bots. | Medium | inferred | Distinct metadata fields/methods and the current `grAI` evidence path. | Prove active instances/call sites in the offline match. |
| `BP.AddAI`/`BP.grss` may be spawn integration points, but active execution and instance identity are unverified. | Low | inferred | Method declarations and addresses in bot extracts only. | A live same-build call trace is required before using either as a hook. |

## Missing control ownership

The highest-value missing native windows are `grAI.Start` (`0xCC8B40`), `Update` (`0xCC90F0`), `add` (`0xCC9848`), the three iterator `MoveNext` bodies, `jiaodu` (`0xCD16F8..0xCD1B58`) and `grsethp` lifecycle code. Their absence is itself a high-confidence research boundary because the checked-in ARM excerpts do not cover them. Do not convert that absence into a claim that recovery, aim rotation, reload, or death handling is absent.

## Reverse-engineering conclusion

The safest current conclusion is **not** “the bots have one known bug.” It is: `grAI.NewDestination` and `raw` have useful static semantics, but the live controller's ownership and runtime behavior remain unresolved. The next falsifiable milestone is a read-only, build-pinned trace or equivalent native coverage that correlates bot identity, destination requests, path state, physical facing, muzzle direction, action state and target visibility.
