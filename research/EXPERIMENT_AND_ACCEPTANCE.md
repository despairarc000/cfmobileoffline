# Experiment plan + acceptance gates: player-like offline bots

All measures are **planned**, not observed. No Android/Frida telemetry has been provided or collected for the advanced bot system. The local cf.apk/previously patched APK have been verified by native SHA but not by these experiments.

## 0. Baselines are mandatory

At least three *distinguishable* configurations:
- **B0:** original unchanged local cf.apk, no Frida instrumentation (game performance and gameplay).
- **B1:** same original APK + compatible **read-only trace** only (measure instrumentation overhead and actual grAI/NavMesh call evidence).
- **B2:** existing old two-value cf_botpatch.apk with comparable trace, when it can be installed without damaging app data.
- **B3+ (future):** one isolated behavior modification at a time after identifying a verified root cause.

Never assume B2 can be installed over B0 due to signing mismatch. Do **not** uninstall the existing game to obtain test results unless a separate backup/restore procedure has been proven; use an isolated test profile/device or appropriately renamed test package when supported and verified.

Use same map, offline mode, selected weapon(s), spawn positions, number of bot actors (2, 5 and 8 if supported) and test duration. Repeat multiple runs because behavior is stochastic. Label match metadata rather than silently comparing different modes. Count if the target is human player vs bot separately.

## 1. Instrumentation prerequisites and known limitations

- Verify `lib/armeabi-v7a/libil2cpp.so` SHA locally matches original or known old-patched build before any RVA-based trace.
- Verify process is **arm32** at runtime; check Frida version and compat. The original `tools/frida_trace_grai_movement.js` relies on removed `Module.findBaseAddress` (Frida 17+ incompatible). `tools/frida_trace_grai_movement_v2.js` instead uses a Frida 17 module observer, bounded event logs and aggregated call counters.
- V2 trace still **requires an authorized compatible runtime**, correct module/RVA mapping and accurate method entry points. It has NOT been tried on an Android device. It uses Interceptor (which instruments code) but no script-directed object or return-value mutation. It records raw registers and call counts, not decoded Vector3/float semantics.
- `get_velocity` and `get_remainingDistance` return floating-point or structure values; don't misread their `retval` registers as final Unity values until AArch32 ABI is proven. A new safe decoder is a future milestone.
- V2 trace is primarily a **hook sanity probe**, not a complete navigation pathology recorder. After finding actual active call sites, build a second, bounded telemetry decoder with verified ABI and goal request correlation.
- Frida Android notes: https://frida.re/docs/android ; Frida 17 API change: https://frida.re/news/2025/05/17/frida-17-0-0-released ; code API: https://frida.re/docs/javascript-api/

## 2. What logs must answer (before deciding a fix)

| Question | Minimal read-only evidence | What it permits / does NOT permit |
|---|---|---|
| Is grAI the actual match bot? | Start/Update nonzero counts, distinct per-instance pointers, in active offline match | Lets us prioritize grAI; not proof of all native call semantics |
| Does BP spawn AI? | Verified BP.AddAI/ BP.grss callsite in same match | Potential profile hook; not yet unique instance ID |
| Are movement goals requested? | Calls/return of NewDestination and SetDestination on matching agent | Shows submissions, not path completion |
| Does SamplePosition fail? | Verified returned bool for sampling in this callsite + attempted goal count | Failure rates can motivate a local sampler fix |
| Is a destination reachable? | Verified pathPending/hasPath/pathStatus/remainingDistance via ABI-correct getter results | PathComplete vs Partial vs Invalid required |
| Is the bot intentionally stationary? | isStopped + animation/reload/shooting state and actual velocity | Distinguish legitimate holding from stuck |
| Does it ever recover failed paths already? | call graph trace into Update/kd and future SetDestination after a failure | Decides if replacement recovery would duplicate work |
| Why does it miss? | body yaw, upper-body aim parameter, muzzle direction, projectile direction and hit registration | Determine actual aim ownership before rotation patch |
| Do bots see hidden opponents? | enemy LOS vs target-fire decision, geometry raycasts and last-sighting timestamps | Detect unfair omniscient tracking |
| Does native reload dispatch race? | kd/oves/rell/kii1 event ordering and flags across shots/reload | Justifies fixing a state transition, not changing random values |

The existing V2 tracer only proves the first few counting questions and raw call activity; the others need more targeted, *later* instrumentation. Avoid adding all hooks simultaneously on a low-end phone.

## 3. Metrics to compute consistently

**Navigation reliability:**
- `destinations_requested`, `request_rejected`, `path_status_complete/partial/invalid`, `pending_over_timeout`, `stalled_seconds_per_bot_minute`, `arrival_success_rate`, `same_goal_spam`, `off_navmesh_errors`.
- Stuck definition must exclude intentional stopped state, death/respawn, overshort commands or valid animations.

**Combat quality and fairness:**
- `valid_visible_contacts`, `opportunities_with_weapon_ready`, `first_reaction_latency_ms`, `shots_fired`, `hits_registered`, `kills`, `bot_deaths`, `shoots_without_LOS`, `friendly_target_events`.
- Aim alignment: body-to-target yaw error at shot, muzzle-to-target angle at shot and visual blend mode. Distinguish weapon spread/recoil from controller aim.

**Player-like movement and personality:**
- Per-bot time split HOLD/PUSH/FLANK/REPOSITION/SEARCH/RETREAT/RELOAD, transitions per minute, stable trait vectors, events causing change, time spent in good cover, useful crossfire angles, overlapping proposed/actual destinations.
- Across five bots, compare individual action distributions and trajectories—not merely names/skins or weapon stats. Different behavior should remain responsive to the same objective, with some meaningful overlap allowed.
- Lower-difficulty bots should have human-like delays and inconsistent aim, not omniscient knowledge. High-skill bots should select better cover/timing, not necessarily have zero reaction time or 100% hits.

**Performance:**
- median and p95 frame time/FPS under 2, 5, 8 bots; AI queries/Physics.Raycast/NavMesh.CalculatePath counts per frame; peak path query time; change relative to B0, with B1 isolating instrumentation overhead.
- Separate native scripting overhead from high-frequency Frida callback/logging overhead.

## 4. Hypothesis-driven acceptance matrix

| Milestone | Minimum credible success | Failure/rollback conditions |
|---|---|---|
| Read-only trace | Original app plays without new crashes; call counts from actual grAI/agent in active match | Attach fail, mismatched ABI, module/offset mismatch, high profiler overhead |
| Single navigation correction | Tested scenario that previously failed now reaches a valid goal; no repeated SetDestination flood; no regressions in unrelated maps | New crash, stuck rate worsens, invalid/partial path accepted |
| Aim/body correction | Body + muzzle point toward target with reasonable delay; real weapon hit/damage operates through original code | Weapon damage bypass, shooting through walls, jerky movement, animation race |
| Five personality identities | 5 independent persistent profiles assigned to 5 actually active bots | Duplicate IDs, profile resets mid-round, all bots same seed/decisions |
| Mixed tactical behavior | Bots choose different useful positions and sometimes *switch tactics in response to events*; no hard permanent camper/rusher class | Clones/hive mind, all five camp forever, frantic plan flipping every frame |
| Team cooperation | Some useful complementarity and bounded information-sharing; no impossible opponent tracking | Friendly collisions, stolen destinations, team omniscience |
| Offline mobile release | Device test data and Android frame times acceptable compared with B0; reversible/test signed build | Poor FPS, privacy failure, app-data loss, certificate conflicts |

Numerical performance and hit-rate pass thresholds are **TBD from measured baseline**; never manufacture an improvement percentage from desktop Python tests. Suggested initial qualitative demo: five bots start with distinct profiles; visibly mix hold/push/flank/reposition over repeated identical-map rounds; retreat or regroup if low health; take alternative path after a rejected one; never fire at occluded target.

## 5. Minimal scenario suite

1. **Navigation smoke:** spawn 5 bots, stand at known point, watch 30 seconds; identify movement and repeated stuck moments.
2. **Two floors/walls:** candidate across wall or another level, require true PathComplete before movement.
3. **No enemy:** scouts make bounded, varied decisions without knowing hidden enemy positions.
4. **Seen then hidden:** bot moves to *last seen* position, searches within expiry, then stops following unseen enemy.
5. **Static enemy ahead:** quantify reaction time, physical aim, muzzle angle, first shot/hit.
6. **Enemy behind or side:** ensure smooth scanning/rotation and no immediate 180-degree aimbot snap.
7. **Moving enemy:** aim tracking/strafe without continuous 100% precision.
8. **Simultaneous teammates:** distinct cover/peek points with coherent pushes.
9. **One bot injured:** defensive shift rather than fixed role behavior.
10. **Objective urgency change:** defensive-leaning bot may push; aggressive bot may hold when holding objectively valuable.
11. **Ammo/reload:** resume combat after reload, no overlapping fire/reload coroutines.
12. **End-round/death/respawn:** no stale native pointers/profile bleed across instances.

## 6. Result record format (human-readable; keep raw data local)

```text
build (original / old-patch / experimental ID):
native_sha256:
device model and Android version (optional private):
offline mode/map/weapon:
bots active, bot IDs:
test scenario, start/end local clock:
grAI observed?:
NavMesh result counts:
body yaw vs target / muzzle aim:
LOS status at shots:
stuck seconds / 5 bot-minutes:
shots/hits/reload events:
median/p95 frame time if measurable:
crashes or recovery:
confidence of interpretation:
decision: next experiment / revert / accept
```

Never upload full game logs, raw APK/native binaries, device IDs, screenshots of private credentials or 1 GB assets to GitHub; store only sanitized summaries and a small evidence ID in the knowledge system.

## 7. Go/no-go logic for native integration

Do **not** start personality injection until:
- a live bot identity and a safe per-bot lifecycle are confirmed;
- existing NavMesh movement and firing ownership is known;
- we can read LOS/path-state correctly and avoid false entity associations;
- a reversible local APK instrumentation/patch test succeeds without save loss.

Then integrate **one feature per native test** and keep the ability to disable/revert it. Prefer improving real positioning and aim stability before expanding combat tactics. This protects both project quality and the user's local test environment.
