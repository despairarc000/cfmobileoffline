# Combat, damage, death, and respawn findings

Scope: static original-APK/native analysis. No Android combat or respawn result is confirmed.

| Claim | Confidence | Evidence label | Derivation | Boundary / next falsifier |
|---|---|---|---|---|
| `kd` dispatches original string-named action coroutines under `se`, `ammee`, and signed `amme` gates. | High for gates; medium for semantic labels | confirmed-static | `0xCCA5C4..0xCCA680`, resolved string tokens and iterator bodies. | Preserve original gates; do not infer a complete action state machine from field names. |
| `kii1` is the shot/cooldown path. | High | confirmed-static | Resolved target `kii1`; `MoveNext` sets `se`, decrements `amme`, triggers `ki`, plays effect/audio, calls `kidd`, waits for weapon interval, then clears `se`. | Does not prove hit rate, target validity or every weapon path. |
| `rell` is reload. | High | confirmed-static | Resolved target `rell`; `MoveNext` sets reload/action flags, triggers `rel`, waits about 2.8 seconds, restores ammo from weapon state, then re-enables action. | Device test required for animation, interrupted reload and resumed fire. |
| `fire.kus` can reach `grsethp.shp`; `fire.tus` is a separate substantial effect route. | High route existence; medium centrality | confirmed-static | Native `fire.kus` at `0xA00C10`, generated declarations and call to `0xCCADEC`. | Do not assume every weapon uses `kus` or that `fire` is the only damage owner. |
| Bot damage has direct health-writing paths through `grsethp.shp` and `grAI.shp`. | High | confirmed-static | `grsethp.shp` scales/subtracts damage from `grAI.hp`, stores attacker in `enemy`, writes response fields and Animator trigger; `grAI.shp` also subtracts health and triggers animation. | Lethal transition, kill credit and respawn ownership remain runtime questions. |
| `enemy` must not be merged with `sde`. | High | confirmed-static | Candidate acquisition writes `sde`; damage receiver writes its object argument to `enemy`. | Trace all other writers before using either as policy memory. |
| `oves` is a death/respawn lifecycle coroutine. | High static | confirmed-static | `hp<1`/`over` gate starts resolved `oves`; body disables agent, performs death response, waits, clears targeting, moves to root spawn, re-enables agent and resets hp/over/collider. | Spawn validity and visible behavior require a matched phone test. |
| Player `hp.Update` is separate from bot `grAI` lifecycle. | High | confirmed-static | `hp.Update` at `0xCCC388` updates UI/thresholds and has a one-shot death gate. | Do not transfer player-health conclusions to bots. |

## Safety constraint

Adaptive firing must call the verified original action/weapon path. It must not subtract health or call `grsethp.shp` directly as a substitute for shooting, because that bypasses muzzle/effect ownership, ammo, collision filtering, animation/audio and attribution.
