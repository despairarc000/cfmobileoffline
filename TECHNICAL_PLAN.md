# Version 3 technical plan — evidence-gated draft

Owner: Codex. Branch: `version3/implementation3`. Updated: 2026-10-18.
Status: **research draft; implementation design not locked; no new native patch or runtime success**.

The user has directed Codex to pursue the project on Version 3. Root AGENTS.md defines the current branch workflow; older research snapshots describing a different future branch are historical context. This document develops the approach from the evidence rather than treating those snapshots as a completed architecture.

## Outcome

Preserve the original offline game's movement, aiming, weapon, animation, health and death systems while improving context-dependent bot decisions. First demonstrate one real bot selecting and executing a new appropriate action in the actual game, with repeatable before/after evidence and no major regression.

The first candidate is **bounded movement recovery**, followed by tactical repositioning and expiring last-seen search only after perception and ownership are understood. Recovery is a prerequisite, not a claim that personalities, cover, teamwork or the full adaptive architecture are implemented.

## Evidence baseline

Read [native control audit](knowledge-system/vault/GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md) and [call audit](knowledge-system/vault/GRAI_STATIC_CALL_AUDIT.json). Build identities are recorded in [MANIFEST.json](knowledge-system/evidence/manifests/MANIFEST.json). No original C# project exists: this is ARM32 Unity IL2CPP APK modification.

Established static facts:
- grAI contains a NavMeshAgent, Animator, health/ammo/action fields and separate sde/enemy references.
- NewDestination samples one random location, projects to NavMesh and submits it; it ignores SetDestination's result locally.
- raw combines Physics.Raycast, exact hit-GameObject equality and a 90-degree facing test.
- setAnim changes an Animator float; physical turning elsewhere is unresolved.
- Three iterator factories and their MoveNext addresses are mapped, not behaviorally decoded.
- kidd has a conditional direct grsethp.shp damage path. Do not substitute a new damage model or assume visible projectile effects own every hit.

Unknowns blocking a gameplay patch:
- Actual scene/prefab use of grAI versus alternative controllers.
- Movement, target, aiming, fire/reload and death ownership across Update, add and iterator bodies.
- Actual agent/Animator/root-motion configuration and collider hierarchy.
- Safe native insertion, per-bot storage/lifetime, callable ABI and managed allocation rules.
- Exact original bytes and ELF segment/file mapping at any proposed modification site.
- Reproducible phone baseline and the effect of any candidate change.

## Gate A — finish static control ownership

Study original native windows identified in the audit:
- Start 0xCC8B40–0xCC90F0, Update 0xCC90F0–0xCC9848, add 0xCC9848–0xCC9CEC.
- kii1.MoveNext 0xCEAACC–0xCEACF4.
- oves.MoveNext 0xCEAD70–0xCEB2E8.
- rell.MoveNext 0xCEB364–0xCEB578.
- jiaodu 0xCD16F8–0xCD1B58.
- grsethp initialization/update 0xCCB3F0–0xCCB5A8.

Create a state-writer table for agent destination/stopping, run, dao, act, over, amme, ammee, hp, sde, enemy, was and Animator parameters. Resolve coroutine string names and exact suspension/resume behavior. Trace the controller callers, serialized prefabs and relevant Animator parameters. Establish the source and lifetime of every observation.

Pass criterion: a backed-by-instructions transition map explains when a bot should move, deliberately stop, attack, reload, lose a target and die. Metadata names alone do not pass. If the original controller already recovers correctly, reject the proposed recovery patch and investigate a measured defect instead.

## Gate B — establish behavioral baseline

Use the original complete APK, exact recorded hashes, one map, fixed bot count, weapon, difficulty and positions as far as possible. The original APK stays local as cf_original.apk.

Record separate original runs:
1. No enemy: leave spawn and move normally.
2. Repeated blocked path: distinguish geometry failure from intentional stop.
3. Visible target ahead, at side and behind; then occluded target.
4. Reload/empty ammo, target death, bot death and target loss.
5. One target root versus a child collider, if the prefab inspection makes this relevant.

Video and written phone observations can provide the baseline. Do not assume ADB, Frida, root or an emulator; prior refusal of those tools remains respected. If optional instrumentation later becomes appropriate, agree on that separately. Ordinary phone observations must be labeled user-observation, not internal state telemetry.

Pass criterion: a repeatable failure and a control condition attributable to the same build and scenario. Lack of access to a phone is not replaced by Python simulation.

## Gate C — select a minimal integration design

Proposed design: augment one verified original movement decision point and preserve the existing controller as the sole command owner. No parallel polling controller, new weapon/damage path or global target omniscience.

For a movement recovery candidate:
- Maintain independent per-bot progress/destination/retry state, with reset on death, destruction, respawn and map changes.
- Count lack of progress only while the original controller intends movement. Exclude verified deliberate stops, attack/reload states and off-mesh traversal.
- Treat destination rejection, pending timeout and repeated low displacement as different conditions. Unknown/infinite remainingDistance alone is neither arrival nor stall.
- Use a bounded number of local candidates, preserve intended area constraints, reject unreachable/partial routes and excessive vertical projection, and back off after failure. Do not repeatedly choose the same blocked point.
- Submit a selected replacement through original NavMeshAgent.SetDestination. Check its return, wait appropriately for pending calculation and measure progress. Never teleport.
- Do not write new state into padding, unrelated gameplay fields, or global shared lists. Identify a safe lifetime/allocation scheme first.
- Reuse available original wrappers: NavMesh.CalculatePath at 0xCC5310 and NavMeshPath.get_status at 0xCC5E08 can support reachability; they need verified allocation/lifetime/ABI. Do not assume stripped NavMeshAgent methods exist.
- Derive thresholds from observed movement and agent configuration. No fixed retry count, timing constant or displacement threshold is locked yet.

Native integration must specify the exact original method/RVA, instruction replacement or branch site, displaced instructions, ARM/Thumb state, register/stack preservation, floating-point convention, hidden MethodInfo parameters, relocation handling, executable storage and rollback. Do not call RVAs as C functions based solely on generated C# signatures. The observed small inline edit and a larger native extension have different requirements; select only after the control-flow study.

Pass criterion: one concrete reviewable experiment specification with exact expected original bytes, replacement bytes/assembly, build hashes, per-bot lifecycle, expected behavior, rollback and falsifiable controls. Until then implementation remains unstarted. Source evidence remains immutable.

## Gate D — implement and verify the bounded experiment

After Gates A–C support the design, place authorized working copies and guarded scripts under implementation/ according to scoped instructions. Never change source-evidence/raw/ in place or push vendor payloads, APKs, keys or passwords.

Meaningful tooling checks must establish:
- Unsupported native/APK builds and mismatched original bytes are refused.
- Original inputs cannot be overwritten; conflicting or repeat application is rejected unless explicitly designed.
- Only intended native ranges change, and output hashes are recorded.
- Native entry replacement, control flow and rollback match the experiment specification.
- APK replacement preserves all unrelated uncompressed game/asset payloads; signing and archive integrity are checked.

Follow [Termux rebuild contract](knowledge-system/vault/TERMUX_APK_UPDATE_WORKFLOW.md): copy the original APK, replace only the verified native entry, sign the complete APK and verify compatibility. Handle any demonstrated stale CRC metadata issue explicitly. Keep the persistent key private. Do not uninstall an existing differently signed installation or lose saved data without explicit approval.

## Gate E — prove one real adaptive action

A candidate passes only when repeated matched blocked-path runs show the selected live bot chooses a valid alternative through the existing movement system and resumes useful movement. Compare the original, candidate and no-block control over the same observation duration; record failures as well as successes.

Also check that another bot's movement remains independent, normal firing/reload still works, death/respawn does not retain stale policy state, and there is no visible major performance regression at the baseline bot count. Record device/Android version, map/scenario, APK/native hashes, elapsed recovery observations, test counts, result and rollback.

Phone confirmation establishes observed behavior only to the detail actually measured. A report, static test, faster fire cadence or radius change is not an in-game adaptive-bot milestone.

## Later stages

Once the bounded integration works:
1. Verify visibility and target identity; add expiring last-known position without reading hidden current coordinates.
2. Introduce contextual pursue/search/reposition choices through the same command owner.
3. Add cover, retreat and reload-aware positioning after original damage/action states are mapped.
4. Add varied tendencies, weapon constraints and teammate coordination with measured mobile cost.

The full eventual policy architecture remains open. Compare alternatives against available integration, observability and device budget rather than adopting historical prototype assumptions.

## Current execution record and next action

Completed: reviewed routed project records, recovered full generated dump through GitHub, resolved native excerpt call targets, decoded all 165 direct BL targets with zero printed-target mismatches, mapped iterator bodies, identified LOS/direct-damage corrections, and researched Unity API constraints.

Not completed: missing native body disassembly, prefab/Animator inspection, verified native insertion/storage, APK build/sign/install, phone baseline or runtime improvement. Binary access through the present UTF-8 connector was unavailable; the generated dump supplies signatures, not the missing instructions. Continue by obtaining read-only native coverage for Gate A through an appropriate binary-capable access path or authentic bounded disassembly, while retaining the user's direct-GitHub Version 3 workflow. Do not invent those bodies.
