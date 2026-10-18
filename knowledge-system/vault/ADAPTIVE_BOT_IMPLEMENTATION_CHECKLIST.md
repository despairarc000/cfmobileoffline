> **Research-only design checklist (not implemented).** These unchecked items identify evidence gaps for a possible future implementation on a **different, explicitly authorized** branch. The Version 3 branch retains findings and original source-evidence files only. Do not add bot-AI code, gameplay injectors, or unsupported claims here.

# Adaptive bot implementation checklist

## Phase A — establish the live control loop

- [ ] Confirm the active bot class is `grAI`, not the sample `AIBehaviour`.
- [ ] Trace `grAI.Update`, `NewDestination`, `SetDestination`, path getters, `isStopped`, and velocity.
- [ ] Map the compiler-generated `MoveNext` methods for movement, attack, reload, and death-related coroutines.
- [ ] Map `jiaodu` rotation/aim methods and compare them with `grAI.checkTargetDirForMe`.
- [ ] Identify the Animator parameter names and values for locomotion, strafe, crouch, hit, and death.

## Phase B — make movement reliable

- [ ] Add bounded NavMesh sampling retries rather than an unbounded loop.
- [ ] Add a fallback destination near the last valid point.
- [ ] Detect `hasPath == false`, `pathPending` timeout, and near-zero velocity while the bot is supposed to move.
- [ ] Clear or replace stale destinations when the target dies or disappears.
- [ ] Preserve the original agent speed, stopping distance, and avoidance settings unless measured evidence says otherwise.

## Phase C — add believable tactical actions

- [ ] Select pursue, reposition, strafe, crouch, shoot, reload, retreat, or recover from a bounded state machine.
- [ ] Reuse existing Transform/rotation and Animator systems.
- [ ] Gate strafe and crouch by distance, visibility, grounded/path state, and cooldown.
- [ ] Prevent attack/reload/movement coroutines from fighting over the same state fields.
- [ ] Keep camera, player damage, and death changes in separate experiments.

## Phase D — validate

- [ ] Compare original, current parameter patch, and one new integration change.
- [ ] Use the same map, spawn, bot count, weapon, and difficulty.
- [ ] Record whether the bot leaves spawn, recovers from obstacles, turns physically, strafes, ducks, fires, reloads, and resumes after target loss.
- [ ] Record APK/native hashes and preserve the last known-good build.
