# Open questions and next falsifiable tests

The latest `manusresearch/` pass resolved several formerly missing static windows. The remaining questions below are primarily runtime, helper-semantics, asset-integrity, ABI, and acceptance questions.

| Priority | Question | Current confidence | Why unresolved | Smallest useful test |
|---|---|---:|---|---|
| P0 | Does the selected offline mode instantiate the serialized `grAI` prefabs and execute this controller? | Medium static / low runtime | 25 prefab records and GR-manager references exist, but no live instance trace. | Matched phone observation or authorized component/call trace in the selected mode. |
| P0 | Does E1 improve a genuine non-combat, non-pending stationary-far case on the phone? | High that it is a distinct host experiment; low gameplay result | Host replay and packaging passed, but no Android install or match result exists. | Original versus E1 same map/mode/obstruction/duration, with negative controls. |
| P0 | Does physical body/muzzle/projectile direction agree at shot time? | Medium for body LookAt; low for muzzle/hit | `Update` statically calls LookAt, but muzzle child, weapon route and projectile alignment are unmeasured. | Record body yaw, muzzle direction, target visibility and hit result during one controlled shot. |
| P1 | Are all helper calls and string-token interpretations correct for this exact build? | Medium | Native helper names and IL2CPP ABI details are partially mapped; generated names are metadata. | Reconcile each target with metadata and a bounded host/runtime check. |
| P1 | Does `raw` reject valid targets because stored roots differ from child hit colliders? | Medium hypothesis | Exact GameObject equality is confirmed; active prefab collider/storage identity is not. | Inspect the 25 decoded prefab records where intact, or observe target/collider references. |
| P1 | Does `oves` reset all policy/action state across death and respawn? | Medium static / low runtime | Static body resets several fields, but action ordering and scene spawn behavior need testing. | One lethal-hit/death/respawn run followed by movement, reload and combat checks. |
| P1 | Are UnityFS failures confined to irrelevant content for the selected mode? | Low | 2,238 LZ4 blocks fail and `level32` intersects a large damaged range. | Obtain an independent intact authorized APK/bundle or test the exact mode without synthetic repair. |
| P2 | What are the exact native ABI, interworking and safe storage/lifetime constraints for future hooks? | Low | ARM32/soft-float and method bytes are known, but hidden IL2CPP context, VFP conventions and lifecycle allocation are not. | Use a no-op/read-only ABI probe on the exact extracted native library and reject on ambiguity. |
| P2 | Does a complete-path candidate provider improve movement beyond E1? | Low | E1 intentionally reuses `NewDestination` and does not validate path status. | Only after E1 phone acceptance; then one bounded candidate/path-status experiment. |
| P3 | Can last-seen memory, personalities, cover/flank and squad intent be added without omniscience or performance regression? | Low | These remain proposals without runtime observations, state storage and mobile budget. | First pass target identity, lifecycle and per-bot telemetry; then one feature at a time. |

## Resolved static corrections

- `grAI.Update`, `add`, the three iterator bodies and relevant `jiaodu` control are no longer “missing” from local raw analysis.
- `Update` has a physical `LookAt` call after accepted target validation.
- `0.35` is not established as fire cadence; it is in the running-effect timer path.
- `kii1`, `rell`, and `oves` are resolved to shot, reload, and death/respawn roles at high static confidence through string tokens and body effects.
- Serialized `grAI` prefab/manager references are present, but not runtime attachment proof.
