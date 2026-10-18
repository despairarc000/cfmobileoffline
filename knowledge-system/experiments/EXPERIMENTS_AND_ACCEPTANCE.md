# Experiments and acceptance gates

All items in this file are **planned** unless a dated result is added. Static analysis, Python tests, faster timing, or a rebuilt APK do not prove in-game adaptive behavior.

## Baselines

- **B0:** original unchanged APK, no instrumentation.
- **B1:** same build with bounded read-only tracing, if an authorized compatible runtime exists.
- **B2:** historical two-value patch, only if signing/data safety is known.
- **B3+:** one verified behavior change per build.

Keep map, mode, weapon, bot count, spawn conditions and observation duration comparable. Preserve original APK/native hashes and never overwrite the source evidence.

## Gate matrix

| Gate | Required observation | Confidence once passed | Failure action |
|---|---|---|---|
| Identity | Nonzero `grAI` lifecycle calls and distinct live instance pointers in an active offline match. | High for that build/mode only. | Stop; do not hook by class name. |
| Movement ownership | Destination requests correlated with path pending/status, velocity, intentional stop and later retries. | High for observed scenario. | Map missing callers/coroutines before changing movement. |
| Aim ownership | Body yaw, upper-body animation, muzzle direction and projectile/hit result correlated at shot time. | High for tested weapon/scenario. | Do not change angle gates or fire delay blindly. |
| Minimal correction | One isolated fix improves a reproducible failure without flooding requests or affecting unrelated states. | High for tested scenario. | Roll back on crash, regression, stale state or performance loss. |
| Personality | Five verified bot identities retain distinct bounded profiles and react to the same event differently without omniscience. | High only after repeated device runs. | Treat all policy results as prototype behavior. |

## Minimum scenarios

Navigation smoke; disconnected/two-floor candidate; target seen then hidden; visible target ahead/side/behind; moving target; reload/empty ammo; injured bot; teammates sharing a lane; death/respawn; objective urgency. Record whether the target was physically visible, body and muzzle angles, action state, destination/path status, hits, stalls, crashes and performance.

## Result record

Every completed test should record: build ID and native SHA-256, device/Android context if available, mode/map/weapon, bot count and IDs, scenario, observation time, calls and path results, LOS at shots, body/muzzle alignment, shots/hits, reload/death events, performance, confidence, decision and rollback.

## Current status

The original APK is verified, and a bounded native E1 insertion plus host ARM/packaging results now exist. See [E1 results and phone protocol](GRAI_RECOVERY_E1_RESULTS.md). No Android installation, phone trace or in-game acceptance has been recorded. Architecture remains proposed until the matched device gate passes.
