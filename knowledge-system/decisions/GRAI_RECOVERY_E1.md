# E1 decision: extend the original wander scheduler to non-arrival stalls

Date: 2026-10-18. Owner/branch: Codex, version3/implementation3.
Status: exact laboratory candidate implemented and host-verified; **architecture remains proposed and Android acceptance is pending**. User authorization to continue Version 3 work plus root technical-plan workflow covers preparing this reviewable experiment. This is not approval to replace an installed game or a runtime-success claim.

Claim: the original arrival-gated recovery path cannot service a stationary bot whose remainingDistance remains greater than stoppingDistance. Confidence high for the static statement; evidence is the matched original bytes, eight-case original ARM replay, and [ownership findings](../findings/GRAI_ORIGINAL_APK_CONTROL_FLOW.md). Whether this gap causes the user's observed stalls is unverified. The falsifier is a matched phone test showing intentional stopping, another original recovery route, no candidate improvement, or a regression.

Choose a 240-byte ARM augmentation at the existing non-arrival branch, not a second controller. For act=false, se=false, ammee=true, no pending path and no off-mesh traversal, exactly zero velocity arms a two-second deadline in the existing dao/nextfire wander scheduler. Continued zero velocity past that deadline calls the original NewDestination and schedules the next deadline. Motion resets the watch. Arrival takes the original path. Combat, damage, aiming, asset payloads and weapon cadence are preserved by this experiment.

The two-second value is an explicit provisional experimental parameter, not a measured optimum. Exact zero velocity matches the existing code's predicate; slow drift is not covered. Path-pending timeouts, complete-path validation, alternate destination scoring and target-loss memory are deferred. A request is not a guarantee of movement.

## Exact integration and rollback

Source and guards live in implementation/native/. Original native hash is ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e; candidate is 446fca226cae97c1edd3303209bfcdbacbbb0bab6b8df21cc02b4c874d371bdc.

- Hook RVA/file offset 0xCC9528 replaces `0c509ae5` with `c45a0aea`.
- Payload occupies 240 previously zero bytes at 0xF60040; this is inside the existing inter-segment file padding, without extending the file.
- The first executable LOAD's file/memory sizes at 0x64/0x68 increase from 0xF60030 to 0xF60130. They do not reach the following LOAD at file 0xF60ED0 / virtual 0xF61ED0.
- Relative BL calls reuse get_isOnOffMeshLink, get_velocity, Time.time and NewDestination. No new managed method, allocator or object layout is invented.
- r0-r9/r12/lr and d0-d7 are saved, stack alignment is preserved, the displaced load is replayed and execution resumes at 0xCC952C.
- Three exact changed ranges and the complete native input/output hashes guard apply and rollback. Refuse unknown/repeated builds and existing output files.
- No unwind entry is added for the padding payload. Host checks do not establish exception/unwind behavior in Android; any crash or loading failure rejects E1.

Rollback restores the three ranges to the original hash in a separate native file. Device rollback uses the preserved original/known-good complete APK and a signing-compatible path; no script uninstalls anything or replaces original evidence.

## Alternatives and rationale

A radius/fire-constant patch was rejected as the new adaptive action: 0.35 is a running-effect timer, and shrinking radius does not repair the control-flow gate. A parallel policy/controller was rejected because it would compete with original destinations and weapon state. A global per-bot side table was deferred because allocation, lifetime and stale identity across respawn would add unnecessary unknowns. Changing every prefab's stoppingDistance was deferred because it changes arrival semantics without covering a stalled route farther away. Full NavMesh recovery is a later experiment once this smaller insertion and its runtime behavior are proven.

The existing per-bot timer reuse is a tradeoff: pending/death transitions can leave an aged deadline; the first stationary frame after those transitions may retry immediately. It does not retain an enemy/destination pointer and subsequent attempts are bounded. Test death/respawn, target loss and transitions back to roaming. If these interactions are undesirable, reject or revise E1 instead of claiming success.

## Acceptance

Host scope is backed by [completed results](../experiments/GRAI_RECOVERY_E1_RESULTS.md). Phone scope is still planned: record the original baseline, compare the same mode/map/scenario, observe recovery outside intentional action states, and check normal movement, another bot, combat, reload and death/respawn. Stop on crash, persistent stalls, flooding, wrong-mode effects or visible performance regression. Record negative outcomes. No broader tactical architecture is locked by E1.
