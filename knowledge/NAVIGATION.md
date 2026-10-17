# Navigation knowledge — evidence ledger

Read `knowledge/CURRENT_STATE.md` before changing this page. All addresses refer to the **analyzed ARM32 Unity/IL2CPP game build**, not arbitrary APK versions. The user's original and old patched native SHA-256 fingerprints are documented in CURRENT_STATE; **only the local phone copy is the real binary**.

## What the extracted source actually shows

| ID | Claim | Evidence | Confidence | Runtime status |
|---|---|---|---|---|
| NAV-001 | `grAI` owns a `NavMeshAgent agent` field at object offset `0x0C` | `analysis/grAI_definition.txt` (`grAI` fields) | High, recovered type metadata | No live object/pointer check |
| NAV-002 | `grAI.NewDestination` begins at `0xCC9CEC` and obtains a Transform position and random vector | `analysis/grAI_key_methods_arm.txt` `0xCC9CEC-0xCC9D60`, crosschecked `BOT_BEHAVIOR_REVIEW.md` | High, static | No live call frequency |
| NAV-003 | Wander radius literal `30.0` at `0xCC9D64`, changed to `12.0` by basic patch | ARM `0xCC9D64: eeb30a0e` and `patches/BOT_PATCH_NOTES.md` | High, patched byte/hash guard | APK native hash verified; no bot outcome verified |
| NAV-004 | `NewDestination` calls a NavMesh sampling helper at `0xCC54F4` then conditionally calls `NavMeshAgent.SetDestination` at `0xCC55D4` | ARM `0xCC9DA4-0xCC9DF0`; `research/DYNAMIC_MOVEMENT_TRACE.md` | High for control-flow; helper's meaning supported by research mapping | Need live call/return trace |
| NAV-005 | The sampled candidate uses `maxDistance=100` and `areaMask=1` | ARM `0xCC9D78-0xCC9D84` plus `BOT_BEHAVIOR_REVIEW.md` | High for embedded constants; semantics tied to mapped function signature | Not tested in live maps |
| NAV-006 | `NewDestination` itself branches around `SetDestination` when sampling fails; within this method it does not show a complete path-state retry loop or a check of SetDestination's result | ARM `0xCC9DA8-0xCC9DFC` | High for **scope of this method only** | Whether Update/coroutines retry is **unknown** |
| NAV-007 | `grAI.Update` RVA `0xCC90F0` is likely the per-frame controller and could manage other movement recovery | `analysis/grAI_definition.txt`; static review | Method identity high; exact recovery **unknown** | Need device trace and deeper caller analysis |
| NAV-008 | There are mapped Unity NavMeshAgent wrappers for `SetDestination`, `get_velocity`, `get_remainingDistance`, `get_hasPath`, `get_pathPending`, and `set_isStopped` | `research/DYNAMIC_MOVEMENT_TRACE.md` | High confidence in research mapping; no live ABI proof | Prepared read-only Frida trace only |
| NAV-009 | `insideUnitSphere` has a vertical component, so a sampled point is not inherently a navigable planar target | Native review; Unity API semantics | Reasonable inference | No proof that this causes actual stuck behavior |
| NAV-010 | The previous radius reduction alone is not a navigation/behavior fix; it may reduce range but can cause tighter local wandering | `BOT_BEHAVIOR_REVIEW.md`, `patches/BOT_PATCH_NOTES.md` | Inference | Requires controlled original vs patched gameplay |
| NAV-011 | Existing `experimental/player_like_bot.py` has simple stuck tracking/path_failed input; `experimental/dynamic_squad.py` consumes host path candidates | Linked source and unit tests | Verified code presence; *Python only* | Not integrated in Unity |

### Native movement control-flow (from the isolated routine)

```text
grAI.NewDestination (0xCC9CEC)
  -> read grAI Transform.position
  -> Random.insideUnitSphere * 30.0 [12.0 in old patch] + position
  -> NavMesh.SamplePosition (0xCC54F4; maxDist=100, mask=1)
      -> if sampling failed: return without new movement request
      -> if sampling succeeded: agent = grAI + 0x0C
          -> NavMeshAgent.SetDestination (0xCC55D4)
  -> return (this routine does NOT inspect eventual path status)
```

**Do not assert** that other methods never recover failed movement. There is no successful on-device trace yet. The direct `grAI.NewDestination` snippet does *not* establish where/how the game generates combat pursuit, cover positions or flank routes.

### What a proper navigation controller needs

*This is an implementation contract for the **Python prototype**, not a statement that the APK implements these features.*

1. Host supplies real `NavMeshAgent` flags: `isStopped`, `pathPending`, `hasPath`, `remainingDistance`, `velocity`, and (if accessible) path completeness. Differentiate a **pending** calculation from a **rejected** goal.
2. Avoid a false "stuck" report for intentional stops/animations and for agents that are already within arrival distance.
3. Require a grace period after `SetDestination` for path calculation and movement start. Detect *actual* lack of displacement across a time window rather than tiny frame-to-frame noise.
4. On repeated failure, suppress the same goal for a bounded cooldown and ask the higher-level policy to choose a different **host-validated reachable** candidate. Do not teleport.
5. Feed `path_failed` and filtered candidates to a single movement-command owner. Don't force a new SetDestination on every frame or while native calculations are pending.
6. A host should supply diverse tactical candidate points/cover/flank labels based on actual geometry and complete-path checks. The Python policy cannot invent map-aware positions.

## Portable navigation recovery proof-of-concept

The independent `experimental/navigation_guard.py` module is now implemented and tested with synthetic `AgentTelemetry`. It tracks goal submissions by one external movement owner, waits through startup/pathPending, distinguishes intentionally stopped agents and arrival, detects rejected/partial/missing paths and displacement-based stalls, and temporarily quarantines repeatedly failing goals. This is **not wired into native grAI**. The host must provide real valid, complete-path candidates and decide when to dispatch one SetDestination call.

Unity's scripting documentation states that `NavMeshAgent.remainingDistance` can be **infinite** if its value is unknown, not necessarily an error. The guard treats infinity as unknown/non-arrived and delays remaining-distance arrival checks until the path has had startup time. Source: https://docs.unity.com/en-us/engine/6000.0/script-reference/unityengine/ai/navmeshagent/remainingdistance (behavior also documented in older API versions). A true device adapter also needs to verify path-status and whether a movement-command acceptance result belongs to the current goal.

The new `tests/test_navigation_guard.py` verifies navigation states and a guarded fallback through the existing PlayerLikeBot `path_failed` interface. `experimental/bot_controller.py` composes `DynamicBot` with `NavigationGuard`, exposing a distinct `set_destination` command *only for a newly admissible goal*. Its 7 tests verify one-writer behavior, pending suppression, rejected-goal fallback, and telemetry identity/time consistency. Read `integration/NAVIGATION_BRIDGE_CONTRACT.md` before native porting. The Python model and the real game's engine path flags remain entirely separate until instrumented integration.

## Failure hypotheses and how to falsify them

| Failure hypothesis | Confirm by | Alternative to rule out |
|---|---|---|
| Sampling fails frequently | See NewDestination called without later SetDestination | Bot deliberately idle or out of range |
| SetDestination rejected | Log bool return `false` | Native ABI interpretation wrong |
| Path pending never completes | `pathPending` remains true beyond budget | Expensive path query or update pause |
| Destination invalid | `hasPath` false or path status partial/invalid after grace | Engine intentionally cancelled path |
| Bot frozen although path valid | Remaining distance high; velocity and position remain low | Animator action/attack intentionally stops agent |
| Bot loops around spawn | Smaller radius produces repeated near-spawn goals | Map lacks valid enemy pursuit/visible target |

## Read-only on-device experiment (not yet performed)

Use the existing `tools/frida_trace_grai_movement.js` only on an authorized test device/runtime with correct matching `libil2cpp.so` build. The documented trace in `research/DYNAMIC_MOVEMENT_TRACE.md` hooks `0xCC90F0`, `0xCC9CEC`, `0xCC55D4`, `0xCC56DC`, `0xCC57B4`, `0xCC5854`, `0xCC58A4`, and `0xCC59CC`. Capture matching original versus patched runs with at least 2 bots; independently verify module base, ARM/Thumb ABI and pointer safety before accessing internals.

**Privacy:** Keep raw logs on device or share sanitized excerpts privately; never commit device identifiers, whole memory dumps, third-party game binaries, keys, or the removed massive IL2CPP extracts.

## Subsequent work

- Portable `experimental/navigation_guard.py` + `tests/test_navigation_guard.py`: graceful pending/arrival/rejected/stuck detection and cooldown. Explicitly marked **host-independent**.
- Then validate it against a small, on-device trace before porting a build-specific native policy.
- Next inspect who owns physical aim/fire coroutine state; dynamic bot personalities should not create competing movement or weapon command writers.


## Research checkpoint: why this comes before better aim/personality

The 2026-10-18 research study ranks native NavMesh reliability and ownership first, body/muzzle aim next, then directional cover/peek/weapon-specific and mixed personality logic. See [the full synthesis](../research/BOT_RESEARCH_2026-10-18.md). Unity warns that a large `SamplePosition` radius can be expensive and does **not** guarantee path connectivity; our analyzed `NewDestination` uses maxDist 100. This remains a testable hypothesis, not confirmed in gameplay. The `SetDestination` call return is only a request acceptance; eventual `pathStatus` must be measured. The old Frida script is incompatible with Frida 17 module lookup; the new `tools/frida_trace_grai_movement_v2.js` collects bounded activity only and still has no live verification.
