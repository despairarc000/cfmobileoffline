# Phone acceptance and measurement audit — GRAI Recovery E1

**Audit ID:** `round2-10-phone-protocol`  
**Subject:** Phone acceptance and measurement audit only  
**Repository:** `/tmp/cfmobileoffline-version3`  
**Branch observed:** `version3/implementation3`  
**Audit date:** 2026-10-18  
**Report status:** protocol and evidence audit; no phone action, APK build, APK install, launch, or runtime trace was performed.

## Executive verdict

**E1 is ready for a controlled, data-preserving phone experiment but is not phone-accepted.** The repository supports a narrow, hash-pinned candidate whose intended effect is a bounded re-request of the original `NewDestination` path after an exactly stationary, non-arrived, non-combat bot has remained stalled for approximately two seconds. The host evidence supports byte identity, mocked ARM control flow, and packaging claims only; it does not establish live `grAI` use, NavMesh progress, Android loading, signature compatibility with the installed game, combat preservation, death/respawn behavior, or performance.

The protocol below treats **original**, **candidate**, and **rollback/known-good original** as separate test arms with the same scenario controls. Acceptance requires a matched candidate improvement in the stationary-far scenario plus no material regression in normal movement, an unaffected bot, combat/reload, target loss, death/respawn, launch stability, or performance. A retry request without useful movement is **not** success.

**Overall confidence:**

- **HIGH:** repository evidence boundaries, exact hashes and guarded patch direction, intended E1 predicate/exclusions, required safety controls, and the fact that no phone acceptance is recorded.
- **MEDIUM:** feasibility of the proposed manual matched-scenario measurements and the operational thresholds proposed here; exact phone-specific thresholds must be recorded as protocol decisions before the first run.
- **LOW/UNKNOWN:** every live-game conclusion, including whether the selected mode creates `grAI` instances, whether the baseline actually stalls, whether E1 produces progress, whether the APK updates in place, and whether any observed effect is caused by E1.

## Scope and exclusions

### In scope

1. A reproducible phone protocol for the original unchanged APK, the complete signed E1 candidate, and a rollback/known-good original installation.
2. Matched scenarios and negative controls for the intended movement recovery, ordinary movement, action-state exclusions, combat/reload, target loss, death/respawn, another bot, mode selection, and performance.
3. Observable metrics that can be collected with ordinary video/notes, with optional read-only telemetry clearly separated from manual observation.
4. Device, package, certificate, APK/native/metadata hash, scenario, failure, and rollback capture.
5. Signature compatibility and data-safety constraints, including stop conditions that forbid uninstalling or clearing data.

### Explicit exclusions

- No phone, emulator, ADB session, Frida session, APK, or loose native library was used in this audit.
- No file under `source-evidence/raw/` was accessed or modified. This report relies on curated documentation, scripts, reports, and receipts only.
- No source, implementation, APK, native library, asset bundle, signing key, or installation state was changed.
- Host ARM replay, Python tests, ZIP/ELF inspection, hashes, generated names, path IDs, and recovered method labels are not runtime gameplay evidence. Generated labels such as `grAI`, `kii1`, `rell`, and `oves` are metadata, not proof of original source-level names or live ownership.
- Optional Frida tracing is not a prerequisite. The repository records no connected device, and the trace is explicitly diagnostic/read-only and build-specific.

## Evidence register and derivation

| Evidence path and range | Evidence label | What it establishes | Audit conclusion and derivation |
|---|---|---|---|
| `TECHNICAL_PLAN.md:5-6,23-29,42-58` | Confirmed-static + host-execution record | E1 is a host-verified laboratory candidate; predicate, two-second provisional watchdog, exclusions, host gate, and pending phone gate are stated. | **HIGH:** phone acceptance must test the narrow movement action, not the wider adaptive architecture. The plan itself says host tests are not game simulation and Android acceptance is pending. |
| `knowledge-system/experiments/GRAI_RECOVERY_E1_RESULTS.md:5-18` | Host/forensic record | Original/candidate hashes, 11 host tests, mocked six-second retry counts, signed smoke APK hashes, ZIP/native/metadata/bundle readback claims. | **HIGH for what is recorded; LOW for live behavior:** the record explicitly labels the result non-runtime and says the local verification-only key was not the phone key. |
| `knowledge-system/experiments/GRAI_RECOVERY_E1_RESULTS.md:20-35` | Confirmed negative status + planned protocol | No Android install, live instance trace, movement improvement, frame-time, crash, or respawn result; five-step matched phone plan and falsifier list. | **HIGH:** this report expands the planned comparison into an auditable run matrix and explicit acceptance/rejection rules. |
| `knowledge-system/experiments/EXPERIMENTS_AND_ACCEPTANCE.md:1-12,24-34` | Acceptance contract | B0 original, B1 optional tracing, B3+ one behavior change per build; matched map/mode/weapon/bot/spawn/duration; minimum scenarios and result fields. | **HIGH:** use the original as baseline, candidate as one isolated change, and preserve matched controls and full result fields. |
| `implementation/termux/README.md:1-23` | Workflow documentation | Reuse local original; complete APK only; persistent local key; no password in package; no loose `.so`; signature conflict is a stop; no automatic install/uninstall. | **HIGH:** phone work must be full-APK and data-preserving. |
| `knowledge-system/vault/TERMUX_APK_UPDATE_WORKFLOW.md:15-35` | Workflow contract | Exact-source guard, copy-only rebuild, native-only replacement, known CRC metadata repair, complete APK signing, v1 caveat, manual install, device recording. | **HIGH:** capture source/build identity and do not infer Android installability from `jarsigner`. |
| `implementation/native/grai_recovery_e1.json:2-24` | Patch specification | E1 status not phone-tested; original native SHA-256 `ed5b...5408e`; candidate native SHA-256 `446f...71bdc`; three ranges; watchdog `2.0`; exact offsets/bytes. | **HIGH:** these are the native identity gates for candidate and native rollback verification. |
| `implementation/native/patch_grai_recovery.py:14-37,39-60` | Static guard/rollback code | Apply accepts only original hash and expected bytes; rollback accepts only candidate hash and replacement bytes; complete output hashes are checked; inputs are not overwritten and outputs are exclusive. | **HIGH:** native round-trip can be verified off-phone, but a phone rollback is by complete signing-compatible APK, not a loose `.so`. |
| `implementation/termux/build_grai_recovery.py:22-35,41-95` | Static builder code | Source APK hash guard, duplicate-name/ZIP checks, native transform, known CRC metadata repair, signature invocation, readback, output publication, receipt and `phone_tested:false`. | **HIGH:** build safety is documented; **UNKNOWN:** target-device update/install and certificate compatibility. |
| `knowledge-system/evidence/diagnostics/replay_grai_movement_gate.py:1-65` | Mocked ARM host diagnostic | Eight branch fixtures; Unity calls and time are mocked; far stationary original has no retry while arrival controls do. | **HIGH for branch reachability only:** do not call the host count a phone movement result. |
| `knowledge-system/evidence/diagnostics/frida_trace_grai_movement.js:1-97` | Optional read-only diagnostic | Build-specific method hooks for `Update`, `NewDestination`, `SetDestination`, path getters, and `isStopped`; logs only. | **HIGH for diagnostic scope; LOW for availability:** it requires a compatible target and does not prove behavior by existing in the repository. |
| `knowledge-system/vault/DYNAMIC_MOVEMENT_TRACE.md:1-9,39-90` | Static/runtime-boundary record | No device/emulator was available; trace fields and limitations are documented; user previously declined ADB/Frida setup. | **HIGH:** manual observation is the default; telemetry requires renewed authorization and a compatible target. |
| `knowledge-system/findings/GRAI_ORIGINAL_APK_CONTROL_FLOW.md:15-43,55-58` | Confirmed-static + host corroboration | Arrival gate, physical `LookAt`, action ownership, death/respawn path, prefab reachability, and E1 consequences. | **HIGH for static ownership; LOW for live mode use:** test the selected offline mode rather than assume serialized reachability is a live instance. |
| `knowledge-system/vault/DAMAGE_DEATH_REVIEW.md:3-5,47-95` | Static damage/death review | Health/death gates and proposed small-hit/lethal-hit observations; runtime animation/effect wiring remains uncertain. | **HIGH for test necessity; LOW for visual outcome:** record damage/death as observed, not as inferred from static code. |
| `knowledge-system/experiments/GRAI_RECOVERY_E1_EVIDENCE.json:1247-1300` | Supplied host receipt | Mock retries at `2.0167` and `4.0167` seconds, 11 host tests, unsigned/signed output hashes, `phone_tested:false`, local verification-only key scope. | **HIGH for receipt contents:** use candidate native hash as an identity check, never use the smoke APK certificate as proof of update compatibility. |

## Build arms and identity gates

Use three arms, each assigned a run ID. Do not mix results across different APKs, devices, modes, maps, or settings.

### Arm O — original baseline (B0)

- Complete unchanged original APK, package expected as `com.gz.cfm`.
- Recorded original APK SHA-256: `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`.
- Recorded original native SHA-256: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`.
- Recorded metadata SHA-256: `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`.
- Recorded Unity/binary identity: Unity `2020.3.12f1c1`, metadata version 27, ARM32 soft-float evidence, target SDK 29 (`GRAI_RECOVERY_E1_EVIDENCE.json:6-19`; `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:5-11`).

### Arm C — E1 candidate

- Complete APK rebuilt from the exact original and signed with the user’s existing persistent phone-compatible key. Do **not** use the recorded smoke-test artifact as the phone deliverable merely because it is `jarsigner`-verified.
- Expected candidate native SHA-256: `446fca226cae97c1edd3303209bfcdbacbbb0bab6b8df21cc02b4c874d371bdc`.
- Candidate changes are limited by the spec to hook offset `0xCC9528`, 240-byte payload at `0xF60040`, and ELF RX-size fields at offset `0x64/0x68`; the exact byte identity remains a host/pre-install gate, not a runtime claim.
- The recorded signed smoke APK SHA-256 is `adaf59df7d88b72b531e2a9ebc407e07ece445af5e1245480bb2d0249f50226e`, but it was signed with a local verification-only key (`GRAI_RECOVERY_E1_EVIDENCE.json:1286-1300`). Record a new phone artifact hash and certificate fingerprint for the actual candidate.

### Arm R — rollback/known-good original

- Roll back using a preserved complete original/known-good APK through a signing-compatible, data-preserving update path. Never install a loose library.
- If a native round-trip is performed off-phone, `patch_grai_recovery.py rollback` must start from candidate native hash `446f...71bdc` and end at original native hash `ed5b...5408e` (`patch_grai_recovery.py:14-37`). This is a forensic/host check, not a phone rollback.
- Record rollback APK hash, package certificate fingerprint, install/update result, app-data continuity, launch result, and a short smoke replay. If rollback requires uninstall, clearing data, downgrading through an incompatible signature, or accepting an unverified package, **stop and preserve the current data**; do not count rollback as passed.

## Preflight and data-safety protocol

Perform these steps before any app replacement. A failed preflight is a safety failure, not a gameplay result.

1. **Device record:** model, manufacturer, Android release/API, build fingerprint, ABI/CPU, RAM, display resolution/refresh rate, available storage, battery percentage/charging state, thermal state if visible, date/time/time zone, and whether battery-saver/game-booster settings are enabled.
2. **Game record:** package name, version name/code, installed certificate SHA-256 fingerprint, install source/path if visible, current save/profile presence, selected offline mode, map, difficulty, weapon/loadout, bot count, round/time limit, graphics/FPS settings, audio settings, and network/airplane-mode state. Do not upload private saves or logs.
3. **Artifact record:** hash the complete original and candidate APK files locally where available; record native and metadata hashes from the build receipt/extraction; preserve output receipts. For candidate, verify the complete APK contains exactly one referenced `lib/armeabi-v7a/libil2cpp.so` with native hash `446f...71bdc`. A certificate or APK hash mismatch is an identity failure.
4. **Signature/data gate:** confirm the candidate certificate is compatible with the installed original before replacement. A signature conflict, package/version downgrade, unknown certificate, or prompt to uninstall/clear data is an immediate stop. Do not disable Android protections. `jarsigner` “jar verified” is insufficient by itself; record device acceptance and, if available, Android package-manager/apksigner verification.
5. **Installation discipline:** use only a complete signed APK; never hot-swap or copy a `.so` into the installed app. Do not overwrite `cf_original.apk`, delete the baseline, or let an output path silently replace an existing artifact. Keep the original available for Arm R.
6. **No hidden instrumentation:** use ordinary user-visible observation by default. Optional read-only trace requires a compatible authorized target and must be labeled telemetry; it must not modify registers, fields, movement, targeting, or firing (`frida_trace_grai_movement.js:1-9,34-40`).
7. **Stabilization:** reboot or use the same cold/warm-start policy for every arm; close unrelated apps; use the same graphics/performance settings; let the device reach the same temperature range; and record any interruption, reload, crash, thermal throttling, or background event.

## Matched-run design

### General controls

- Use the same device, account/save state, game settings, mode/map/weapon/difficulty, bot count, comparable spawn/obstruction, observation duration, camera position, and human input schedule for O, C, and R.
- Prefer one fixed scenario seed or a reproducibly marked spawn. If the game randomizes spawns or destinations, run at least **three independent repetitions per arm** and compare distributions, not one favorable clip. This is a proposed protocol control (**MEDIUM**), not a repository result.
- Start each run with a timestamp and arm/build ID. Use continuous screen recording where privacy-safe; otherwise record a time-stamped observation sheet. Do not claim internal path state from video alone.
- Do not steer, shoot, damage, or otherwise alter the test bot during the stationary-far observation except for the explicitly scripted action in a scenario. Record any accidental input as a confounder and repeat.
- Use the same fixed observation windows: **30 s precondition/baseline**, **30 s primary observation**, and **30 s post-observation smoke** unless a scenario requires a shorter safe window. The exact duration must be held constant across arms.
- Test O before C. After any candidate failure, stop candidate testing, preserve evidence, and install R only through the safe path. Re-run a short R smoke before any further candidate run.

### Scenario matrix

| ID | Matched setup and control | Primary observables | Candidate acceptance implication |
|---|---|---|---|
| S0 identity/launch | Cold launch the same offline mode/map with the same settings; no gameplay change. | Install/update result, launch success, package/version, certificate, loading time, crash/ANR, save/profile continuity. | Any candidate load failure, crash/ANR, data loss, wrong package/mode, or signature issue rejects C before gameplay. |
| S1 stationary-far recovery (primary) | Select a bot that is visibly roaming toward a goal, is short of the apparent goal, outside shooting/reload/link traversal, and then remains visibly stationary. Mark the obstruction/spawn and start timer only after stable stationary state. | Time stationary; visible displacement before/after a new destination opportunity; resumed motion duration; distance/displacement proxy; number/time of visible direction changes or route attempts; whether movement is useful rather than a twitch/animation. | Baseline must show a repeatable stall or the scenario is invalid. C must show reproducible useful movement after the stall where O does not, without a retry-like flood. A request without movement fails the intended claim. |
| S2 negative controls | Repeat with moving bot; deliberate/intentional stop; active attack; reload/empty ammo; target/action state; path-pending/loading transition if visible; off-mesh/link traversal if visible; bot at/near arrival. | Any movement command-like change, interruption, animation/state change, extra visible destination behavior, or stall timing. Telemetry, if authorized, records `Update`, `NewDestination`, path getters, velocity, and `isStopped`. | C must not alter controls excluded by E1. Any wrong-state recovery, action interference, stale transition, or repeated requests rejects/revises C. |
| S3 ordinary navigation | Use an unobstructed route and a comparable roaming bot, with no deliberate stall. | Time to leave spawn, continuous movement, arrivals, route completion/progress, looping, stuck time, visible stops, crashes. | C must be no worse than O within the predeclared tolerance. No new idle loops, route disruption, or visible regression. |
| S4 independent bot/mode control | Observe a second bot not used for S1 and, if available, a mode/map known not to use the selected controller. Do not infer controller identity from a generated name. | Bot count, motion, combat state, wrong-mode effects, frame pacing, crashes. | The second bot and control mode must remain ordinary. If selected mode does not use the live controller, classify S1 as invalid/unknown, not as candidate failure or success. |
| S5 combat/aim/fire/reload | Same visible target geometry (ahead/side/behind where feasible), weapon and ammo state. Include one active combat window and one empty/low-ammo reload cycle. | Body/muzzle alignment if visible, shots, hits/damage, target visibility, fire/reload animation/audio, time to resume after reload, bot movement during combat. | E1 is intended to exclude action/reload states and preserve original firing/reload. Any changed cadence, sideways firing, combat interruption, or reload failure rejects C. Static `kii1`/`rell` labels do not substitute for observation. |
| S6 target loss | Let the bot see a target, then hide/leave line of sight without deliberately changing the bot’s movement. | Target visibly lost, movement/search/stop behavior, stale targeting, destination changes, recovery requests, return to normal roam. | No omniscient or stale target behavior may be attributed to E1. Any stale transition or candidate-only target-loss regression rejects/revises C. |
| S7 damage/death/respawn | Use a repeatable non-lethal hit, two quick non-lethal hits where safe, lethal hit, and post-respawn observation. Use the same weapon/collider where possible. | Health/visible hit feedback, death transition, disappearance/freeze/animation, respawn time/location, agent resumption, bot targeting reset, post-respawn movement/combat, crash. | C must preserve O’s outcome. Any death/respawn crash, stuck disabled agent, stale target, missing reset, or data/round corruption rejects C. Static death ownership is not proof of visible animation. |
| S8 performance/repetition | Repeat S1–S7 at the same bot count and settings; include a representative idle/non-combat window and combat window. | Subjective frame pacing plus device-visible FPS/frame-time if available, battery/thermal trend, loading time, dropped frames/stutter, CPU/GPU indicators if safely available, crash/ANR, bot-count scaling. | No unacceptable regression. If no objective frame-time source exists, label performance **LOW/MEDIUM** and use repeated paired observations; do not claim a numerical improvement from video alone. |
| S9 rollback smoke | Install/update Arm R after C, then repeat S0, a short S1-like observation, S3 and one combat/death smoke. | Safe update, data continuity, launch, behavior returns to O-like result, no residual candidate-only effect. | R must be known-good and data-preserving. Failure is a safety stop even if C gameplay looked positive. |

## Measurement definitions and record format

### Manual/user-observable metrics

Record the following per run, using `not observable` rather than inventing a value:

- **Stationary onset:** wall-clock timestamp when the bot is visibly not translating; record whether it is an intentional stop, combat/reload, link transition, arrival, or unexplained stall.
- **Useful movement:** timestamp to first sustained translation after onset; define before testing as translation that persists for at least 2 s or visibly advances toward a new route/goal, not an animation turn, camera movement, recoil, or one-frame twitch. This is a proposed operational definition (**MEDIUM**).
- **Progress proxy:** approximate screen-space or world-space displacement if available, route landmarks crossed, and whether the bot reaches a new local position. Label video-derived values as user-observation.
- **Stall duration:** stationary onset to first useful movement or end of observation.
- **Recovery success:** binary per run: `1` only if useful movement occurs after the baseline stall condition and is not accompanied by an excluded action; `0` otherwise. A retry/turn with no useful movement is `0`.
- **Action integrity:** attack, reload, target-loss, death, and respawn outcomes compared with O; record exact failure mode rather than a global “works.”
- **Crashes/ANRs:** count, time, screen, and whether the app relaunched or lost state.
- **Performance:** identical subjective rating scale (for example, smooth / intermittent stutter / severe stutter) plus any device-visible numeric metric. The scale must be applied blind to arm where practical; it is not an engine frame-time measurement.

### Optional read-only telemetry metrics

Only if independently authorized and technically available on the exact build, collect per-bot traces aligned to timestamps:

- `grAI.Update` calls per second;
- `NewDestination` call timestamps per bot;
- `SetDestination` accepted/rejected result;
- `pathPending`, `hasPath`, `remainingDistance`, and `velocity` sequence after each request;
- `isStopped` changes;
- bot instance pointer identity for the session, without treating pointer values as stable identities across runs.

The fields and hooks come from `frida_trace_grai_movement.js:13-23,43-93` and the trace plan `DYNAMIC_MOVEMENT_TRACE.md:39-85`. Treat them as **diagnostic telemetry**, not proof that a method label is original source. For E1’s narrow scheduler, an observed candidate request interval below 2.0 s after arming is a hard protocol failure because the watchdog is specified as two seconds (`grai_recovery_e1.json:22`; `GRAI_RECOVERY_E1.md:8-10`). Exact host times `2.0167` and `4.0167` seconds are mocked-frame outputs, not a required phone timestamp (`GRAI_RECOVERY_E1_EVIDENCE.json:1247-1266`).

### Per-run record template

```text
run_id: O-S1-01 | C-S1-01 | R-S1-01
arm: original | candidate | rollback
utc_start/end:
device/model/android/build/abi:
package/version/certificate fingerprint:
apk_sha256:
native_sha256:  (if extracted/recorded)
metadata_sha256:  (if available)
mode/map/difficulty/weapon/bot_count:
spawn/obstruction/landmarks:
settings/network/battery/thermal:
precondition and exclusion checks:
expected result:
observed result:
stationary_onset:
useful_movement_time / stall_duration:
progress proxy:
combat/reload result:
target-loss result:
death/respawn result:
crash/ANR/data-loss:
performance observation:
telemetry present? fields/source:
video/notes local reference:
confidence: HIGH | MEDIUM | LOW
classification: pass | fail | invalid-control | unknown
rollback action/decision:
```

### Result aggregation

Do not accept a single clip. For each scenario, report all repetitions for O, C, and R, including invalid and failed runs. A proposed minimum is three valid paired repetitions for S1 and two for each regression scenario; if fewer are available, label the conclusion **LOW** and do not lock the architecture. Report:

- O recovery successes / valid runs;
- C recovery successes / valid runs;
- R smoke outcome;
- median and range of stall-to-useful-movement time where measurable;
- candidate-only crashes/ANRs and action/death failures;
- request spacing and request count if telemetry exists;
- performance observations and confounders;
- final decision: `accept bounded E1`, `reject`, `revise/retest`, or `inconclusive`.

A candidate acceptance statement must be limited to: **“In the tested device/mode/map/scenario, E1 produced [observed bounded movement outcome] without [listed observed regressions].”** It must not claim general adaptive AI, all maps, all modes, all devices, or internal state not measured.

## Explicit rejection, stop, and invalidation criteria

### Immediate safety stop (do not continue candidate testing)

- Android signature conflict, unverified certificate, package identity mismatch, install/update failure, request to uninstall or clear data, save/profile loss, or any need to bypass platform protections.
- Candidate APK/native hash mismatch, wrong ABI/package/version, missing native entry, a loose-library installation attempt, or inability to identify the tested artifact.
- Crash, ANR, boot/load failure, repeated force-close, corrupted round/save, or device instability attributable to candidate.
- Any request to share passwords, keystores, private device logs, or private saves.

### Gameplay rejection or revision

Reject or revise E1 if any of the following is observed in a valid matched run:

- O already recovers in the same S1 scenario, so C has no causal improvement to demonstrate.
- The selected mode has no live instance of the relevant controller, the scenario is not reproducible, or the bot is intentionally stopped, in combat/reload, path-pending, on a link, at arrival, or otherwise excluded.
- C has no improvement over O, or a destination/retry-like action does not produce useful movement.
- Candidate-only wrong-mode effects, combat/aim/fire/reload change, target-loss stale state, death/respawn failure, persistent post-respawn stall, or another-bot regression.
- Any observed request cadence below the two-second watchdog, repeated invalid destinations, request flooding, stale timer behavior after action/death transitions, or retries that continue without progress. The exact count limit for long-duration retries is not defined by E1; use the first repeated no-progress pattern as a stop/revise signal rather than claiming the host bound is a total-match bound.
- Unacceptable performance, thermal/battery impact, frame pacing regression, or increased crash/ANR rate. If performance cannot be measured objectively, classify the result as inconclusive rather than silently passing it.
- A positive result depends on an unrepeatable spawn, undocumented manual input, hidden instrumentation, or a mode/build/device mismatch.

**Important:** the repository’s falsifier says “roll back rather than accepting those results as success” (`GRAI_RECOVERY_E1_RESULTS.md:34`). A rejection is not evidence that the original game is defective; it is a result about this candidate under the tested conditions.

## Contradictions, gaps, and explicit unknowns

### Contradictions or apparent tensions resolved

1. **“Complete signed APK” versus “not phone-tested.”** The results record a complete host-signed archive, but the same record says `phone_tested:false` and no Android installation or gameplay occurred (`GRAI_RECOVERY_E1_RESULTS.md:14-22`; receipt `:1286-1300`). These are different evidence classes, not contradictory runtime claims.
2. **Local verification-only key versus phone key.** The signed smoke artifact is valid for the recorded host `jarsigner` check but explicitly uses a verification-only key; the phone workflow requires the persistent user key (`GRAI_RECOVERY_E1_RESULTS.md:15,26`; receipt `:1299`). Therefore the smoke APK hash cannot be used as proof of in-place update compatibility.
3. **Original stale CRC versus unchanged bundle payload.** The builder repairs demonstrated ZIP CRC metadata while preserving bundle bytes (`build_grai_recovery.py:43-54`; results `:16-18`). A changed CRC field does not mean the Unity payload was changed; neither does the repair validate the failed LZ4 blocks.
4. **Original zero retries versus candidate retries.** The `0` versus `2` retry count is a mocked ARM replay with mocked Unity returns (`replay_grai_movement_gate.py:1-4,15-40`; receipt `:1247-1266`), not a live NavMesh or movement measurement. The phone protocol therefore requires visible useful movement, not a counted request alone.
5. **Frida trace available versus no trace result.** The script is a prepared read-only diagnostic; the dynamic-trace review says no connected device/emulator existed and Frida requires a compatible target (`DYNAMIC_MOVEMENT_TRACE.md:1-9,39-71`). It is optional instrumentation, not evidence that tracing ran.

### Explicit unknowns

- Whether the selected offline mode actually instantiates and updates the recovered controller at runtime.
- Whether the apparent stationary condition is a real path stall, a deliberate stop, an unresolved path, an invalid sampled destination, or an animation/camera illusion.
- Whether a candidate retry produces a valid reachable route and sustained progress; E1 samples once and does not prove path completeness (`TECHNICAL_PLAN.md:27-29`).
- Whether exact-zero velocity is observed reliably on the target device; slow drift is outside E1.
- Whether per-bot scheduler fields survive combat, pending paths, death, and respawn without stale deadlines.
- Whether physical body/muzzle alignment, firing cadence, reload, damage, and death visuals remain unchanged on-device.
- Whether the actual signed candidate certificate is compatible with the installed original, whether Android accepts the archive, and whether app data survives update/rollback.
- Whether v1-only signing is accepted by the target device; the recorded target SDK is 29, but device package-manager behavior and certificate continuity remain untested.
- Objective frame time, thermal, battery, and memory effect without an authorized device metric source.
- Generalization beyond the exact tested device, mode, map, bot count, settings, and scenario.

## Falsifiable next tests

1. **Identity/install falsifier:** On a disposable, data-preserving test window, compare the candidate’s package/version/certificate and complete APK/native hashes with the receipt. Attempt only a normal compatible update. A signature conflict or data-preservation failure falsifies the install path and requires R, not an uninstall.
2. **Mode-use falsifier:** In O, demonstrate at least one live bot in the selected offline mode with repeatable Update-like roaming behavior. If no bot or no relevant behavior can be observed, mark S1 invalid and do not attribute C’s outcome to E1.
3. **Baseline-stall falsifier:** Run O S1 three times. If the bot moves usefully before the two-second threshold or under the same stationary-far condition every time, E1’s proposed defect is not demonstrated. If O never reaches the condition, revise scenario setup rather than force a comparison.
4. **Causal movement falsifier:** Run C under the same S1 controls. If C retries/turns but does not produce sustained useful displacement, the intended recovery claim fails. If C improves and O does not, repeat on a second bot and a second matched spawn before accepting.
5. **Exclusion falsifier:** In C, exercise S2 transitions around the watchdog boundary (motion begins, action/reload starts, target is lost, death/respawn occurs). Any candidate-only request or stale transition in excluded states falsifies the isolation claim.
6. **Route-quality falsifier:** Where telemetry is authorized, correlate each candidate `SetDestination` return with `pathPending`, `hasPath`, `remainingDistance`, velocity, and visible movement. An accepted call with no route/progress across repeated attempts falsifies “recovery” even if request counts rise.
7. **Regression falsifier:** Paired S3–S8 runs comparing O and C. Any reproducible candidate-only combat, reload, death/respawn, wrong-mode, crash, or performance regression rejects the build regardless of S1 improvement.
8. **Rollback falsifier:** Install R through the compatible path and repeat S0/S3/S5/S7 smoke. Failure to launch, preserve data, or return to O-like behavior is a release-safety failure; preserve the device state and stop.

## Final decision rule

At the end of the run set, choose exactly one:

- **Accept bounded E1 (HIGH only for tested scope):** identity and data-safety gates pass; S1 shows repeated candidate-only useful movement against a non-recovering original baseline; S2–S8 show no material candidate-only regression; R succeeds; all hashes/certificate/device/run records are complete.
- **Reject E1:** any hard safety stop, crash/ANR, data loss, wrong-mode effect, no improvement, retry-without-movement, flooding/invalid destinations, stale transitions, or unacceptable regression.
- **Revise/retest:** a clear instrumentation or scenario failure prevents a causal comparison, or a bounded regression is attributable to a fixable test/setup issue without a safety violation.
- **Inconclusive:** insufficient repetitions, missing identity records, no objective performance evidence where performance is decisive, or no way to tell whether the selected mode uses the relevant controller.

Until one of these decisions is supported by actual matched phone records, the correct project status remains: **host-verified laboratory candidate; Android installation and in-game acceptance pending.**
