# grAI control flow and ownership

Scope: exact original APK/native pairing and static ARM32 analysis. No Android runtime behavior is claimed.

## Executive status

`grAI.Update` is now the strongest **static** controller owner candidate. It reads health, applies speed-based movement state, calls `add`, reads NavMesh path/velocity state, performs timed destination reselection, evaluates target/action state, and dispatches original actions. This is stronger than the earlier excerpt-only conclusion that `Update` was missing. Live instance attachment and runtime behavior remain unverified.

| Claim | Confidence | Evidence label | Derivation | Boundary / next falsifier |
|---|---|---|---|---|
| `Start` stores component references at `+0x74`, `+0x5C`, `+0x0C`, `+0x10` and initializes `hp=100`. | High | confirmed-static | Raw ELF `0xCC8B40..0xCC90F0`, decoded from the hash-pinned native library. | Exact generic component identity and prefab attachment still require asset/runtime confirmation. |
| `Update` is the demonstrated per-frame owner for movement intent, target enumeration, path checks, timed reselection and action dispatch. | High static / medium live attachment | confirmed-static / inferred | Raw `0xCC90F0..0xCC9848` calls `add`, NavMesh getters, speed setter, `NewDestination`, `raw` and action branches. | A live component census in the selected mode is still required. |
| Movement uses speed `6.5` when `run` is true and speed `0` otherwise; no reviewed `isStopped` setter call is present. | High | confirmed-static | `Update` calls `NavMeshAgent.set_speed`; metadata setter `0xCC59CC` is not called in reviewed ranges. | Other classes could write `isStopped`; speed zero does not prove path cancellation. |
| Existing Update reselection is behind the arrival-distance gate. A non-arrived, exactly stationary bot can bypass `hasPath`/velocity retry logic. | High | confirmed-static + host execution | Branch at `0xCC9524` and eight-case ARM replay in E1 evidence. | Mocked values do not establish frequency or cause of real stalls. Phone baseline is required. |
| `Update` physically turns toward an accepted target using `Transform.LookAt(Vector3)`. | High | confirmed-static | Native call at `0xCC97CC` after `raw` succeeds; target x/z combined with current y. | Muzzle alignment and target acquisition still require device observation. This corrects the older “missing physical rotation” hypothesis. |
| `0.35` at `0xCC961C` is a running-effect timer in this branch context, not proven firing cadence. | High for context; medium for effect role | confirmed-static / inferred | Loaded in the run=true path, updates `+0x58`, instantiates a global object and schedules destruction; fire interval is elsewhere. | Identify the spawned effect/audio asset if needed; do not call it faster firing. |
| `kii1` resolves to the shot/cooldown coroutine; `rell` resolves to reload; `oves` resolves to death/respawn. | High static | confirmed-static | Native string-token resolution plus MoveNext effects: `ki`, ammo decrement/effect/wait; `rel`, 2.8 s reload/ammo restore; death gate/disable/wait/respawn/reset. | Runtime side effects and serialized spawn validity still need a matched phone test. |
| `add` enumerates `enemys`, calls `raw`, filters candidates, and writes/clears `act` and `sde`. | High effects / medium semantic labels | confirmed-static | Raw `0xCC9848..0xCC9CEC`, candidate loop and direct field writes. | Do not rename `sde` as acquisition target without tracing all consumers. |

## E1 consequence

The bounded E1 recovery experiment is a defensible laboratory candidate because it extends the existing `Update` scheduler at `0xCC9528` rather than adding a second controller. It is host-verified, not Android-accepted. It excludes `hp<1`, active action/reload gates, pending paths and off-mesh traversal, and reuses `dao`/`nextfire` for a provisional two-second stationary deadline.

## Remaining ownership gaps

The exact Unity helper semantics, complete target/team filtering, runtime prefab instance census, muzzle/projectile alignment, damage/kill attribution in a live match, performance, and death/respawn behavior remain open. Static control flow narrows the safe patch seam; it does not prove gameplay success.
