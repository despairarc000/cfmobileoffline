# Open questions and next falsifiable tests

**2026-10-19 priority correction:** the user tested Shanxi, two-team respawn, and reports E2 unsuccessful. [Mode routing](OFFLINE_AI_CONTROLLER_ROUTING.md) statically establishes TD/GRais as the original team family; E1/E1D/E2 only hook grAI. Read [team behavior](TEAM_BOT_BEHAVIOR.md). Live build/controller identity and the exact internal map remain unverified.

The latest `manusresearch/` pass resolved several formerly missing static windows. The remaining questions below are primarily runtime, helper-semantics, asset-integrity, ABI, and acceptance questions.

| Priority | Question | Current confidence | Why unresolved | Smallest useful test |
|---|---|---:|---|---|
| P0 | Does the installed Shanxi team-respawn match execute the statically mapped TD/GRais family, and which build is installed? | High static / unverified runtime | All 37 decoded scene TD registries select twenty GRais prefabs; E2 only hooks grAI. Phone hash/live controller and exact map alias are missing. | Visible exact-build activation clue on the team owner plus matched phone observation; preserve original APK. |
| P0 | Does E1 improve a genuine non-combat, non-pending stationary-far case on the phone? | High that it is a distinct host experiment; low gameplay result | Host replay and packaging passed, but no Android install or match result exists. | Original versus E1 same map/mode/obstruction/duration, with negative controls. |
| P0 | Does physical body/muzzle/projectile direction agree at shot time? | Medium for body LookAt; low for muzzle/hit | `Update` statically calls LookAt, but muzzle child, weapon route and projectile alignment are unmeasured. | Record body yaw, muzzle direction, target visibility and hit result during one controlled shot. |
| P0 | Does original GRais.kiddai have any effective bot-vs-bot damage route despite Range(0,1)==1? | High static / host branch replay; unverified runtime | Valid integer Range return skips this damage body; other damage writers or a different installed build remain possible. | Controlled original-build bot duel and matched health/call evidence before changing damage. |
| P1 | Does InvokeRepeating plus frameCount%5 cause irregular team decision cadence? | High for gates / low for observed timing | GRais repeats every0.1 seconds but skips non-divisible frames; actual scheduling phase is unknown. | Record callback frame counts and action cadence in the selected match. |
| P1 | Can GRais safely equip and restore melee using compatible third-person ownership? | Low integration / high that dz/dai knife bots exist | Separate character/health/weapon/attack lifecycles are mapped, not a shared switch API. | Identify model/controller/attack events and cancellation/restoration contract on a GRais instance. |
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

- The 2026-10-19 audit distinguishes TD/GRais team bots, GR/grAI free-for-all bots and dz/dai melee bots. Empty TD grf/blf defaults are spawn-point arrays populated at runtime, not evidence of absent character prefabs.
- Team AIHP death/respawn destroys/recreates after three seconds when TD.jm=false; elimination decrements survivor counts. Do not reuse grAI.oves lifecycle assumptions.
- Original bundle decoding remains partial. Historical failing-block counts differ between tools; use hash-pinned ranges/decoder details, not an assumed universal failure count or synthetic repair.

