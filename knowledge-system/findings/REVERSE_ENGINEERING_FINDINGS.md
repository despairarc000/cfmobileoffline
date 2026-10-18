# Reverse-engineering findings

Scope: exact CrossFire Mobile Offline Unity/IL2CPP ARM32 APK/native pairing represented by the current Version 3 raw artifacts and `manusresearch/`. This file is static/host evidence only unless explicitly labeled; no Android gameplay success is claimed.

## Current corrections

The new raw-ELF disassembly and exact-APK analysis supersede the earlier excerpt-only statement that `grAI.Start`, `Update`, `add`, iterator bodies and `jiaodu` were missing. They are now statically covered in `manusresearch/09-grai-control-disassembly.txt` and summarized in `GRAI_CONTROL_FLOW_AND_OWNERSHIP.md`. The old statement remains historically true only for the curated excerpt.

| Claim | Confidence | Evidence label | How it was derived | Boundary / falsifier |
|---|---|---|---|---|
| The target is an ARM32 Unity IL2CPP APK patching project, not a conventional source project. | High | confirmed-static | Root contract, ELF, metadata, dump and manifest. | Does not prove live scene ownership. |
| The exact original APK/native/metadata pairing is known for static analysis. | High | confirmed-static | Drive APK SHA `96bbd6f3…de5209`; extracted native and metadata hashes match raw artifacts; Unity version `2020.3.12f1c1`, package `com.gz.cfm`, version `9.99`. | No Android install or live trace is present. |
| `grAI.Start` resolves component references and initializes `hp=100`. | High | confirmed-static | Raw ELF `0xCC8B40..0xCC90F0`. | Generic helper semantics and live prefab execution remain separate questions. |
| `grAI.Update` is the strongest static per-frame owner for movement intent, candidate enumeration, path checks, timed reselection and action dispatch. | High static / medium live attachment | confirmed-static / inferred | Raw `0xCC90F0..0xCC9848` calls `add`, NavMesh getters, speed setter, `NewDestination`, `raw` and action paths. | Confirm selected-mode live attachment. |
| `NewDestination` makes one random NavMesh sample and ignores `SetDestination`'s Boolean. | High | confirmed-static | `0xCC9CEC..0xCCA030`, literal radius `30`, sample max distance `100`, area mask `1`. | `Update` has a separate timed reselection path; this is not the whole controller. |
| Existing reselection is gated by arrival distance; a non-arrived exactly stationary case can bypass the original retry branch. | High | confirmed-static + host replay | `0xCC9524` branch and eight-case original ARM replay. | Mocked control flow is not a live stall measurement. |
| `Update` physically calls `LookAt` after accepted target validation. | High | confirmed-static | `Transform.LookAt(Vector3)` at `0xCC97CC`; accepted target path follows `raw`. | Muzzle/projectile alignment still requires a phone observation. |
| `raw` is raycast + hit-GameObject identity + front-hemisphere gating. | High | confirmed-static | `0xCCA030..0xCCA5C4` constructs Ray, calls `Physics.Raycast`, compares collider GameObject, then rejects angles over ~90°. | Range/mask/trigger defaults, root/child identity and caller semantics remain unresolved. |
| `add` enumerates `enemys`, filters candidates and writes/clears `act`/`sde`; `enemy` is distinct and is written by damage attribution. | High effects / medium semantic labels | confirmed-static | `0xCC9848..0xCC9CEC`, candidate writes and `grsethp.shp` attacker write. | Do not merge target, selected object and attacker fields. |
| `kii1`, `rell`, and `oves` resolve to shot, reload, and death/respawn roles. | High | confirmed-static | String-token resolution plus iterator effects: `ki`/ammo/effect/wait; `rel`/2.8s/ammo restore; death gate/agent disable/spawn reset. | Device side effects and all transition ordering remain unobserved. |
| The historical `0.35` value is a running-effect timer, not established fire cadence. | High for branch context | confirmed-static / inferred | It updates `+0x58` in the run=true path and drives an effect lifetime; shot interval is elsewhere. | Do not market the old constant edit as faster firing. |
| Serialized evidence contains 25 `grAI` agents and 37 GR-manager references. | High | confirmed-static | Intact decoded `sharedassets3.assets` records from the exact APK. | Static reachability is not a runtime instance census for every mode. |
| The UnityFS payload is integrity-damaged for forensic purposes. | High | confirmed-static | Stale ZIP CRC and 2,238 failing LZ4 blocks; `level32` intersects a large failing range. | Do not use synthetic filler or claim a complete scene graph. |
| E1 is host-verified but not Android-accepted. | High | host-execution result | Eight ARM replays, eleven host tests, guarded candidate build/package checks. | Phone install, gameplay, performance, death/respawn and rollback remain pending. |

## Safe conclusion

The evidence supports one narrow, reviewable experiment: extend the existing `Update` scheduler for a specifically gated non-arrival stationary case while preserving original movement, LookAt, action, damage and death owners. It does **not** support a claim of integrated adaptive personalities, squad AI, universal path recovery, perfect target selection, or improved gameplay.

Use `GRAI_CONTROL_FLOW_AND_OWNERSHIP.md`, `COMBAT_DAMAGE_DEATH.md`, `ANIMATION_AND_ASSET_EVIDENCE.md`, `OPEN_QUESTIONS.md`, and the E1 decision/results files for current details. Do not use generated names as source semantics; preserve hashes and distinguish static, host, user-observation and runtime evidence.
