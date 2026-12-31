# Team bot research — deterministic model receipts (2026-12-31)

**Scope:** fictional offline team bots, not player weapon tuning or a native implementation plan. Evidence type: **synthetic host models / agent-reported fixture results**, with separate `confirmed-static` source context and `user-observation` APK identity. No Android launch, live match, platform scheduler measurement, actual NavMesh query, or new native execution occurred in this wave. These observations prioritize validation, not authorize a gameplay edit.

> Subsequent owner report: signed unchanged control entered and played a match. This is not independent runtime verification or a validation of the models below. See the [canonical architecture evidence map](ORIGINAL_BOT_ARCHITECTURE_2026-12-31.md) and [dated package receipt](LOCAL_PACKAGING_CONTROL_2026-12-31.md). This document preserves the earlier wave's evidence boundary.

## Provenance and non-duplication

- Shared documentation parent: `77fce065e11f25e413b55b9ee277018225fe07e2` (the [December feasibility diary](../../.ai-cache/diary/0001.md) already records the earlier package study).
- Historical research source: `b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f` on Version 3. Read its [controller routing](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/findings/OFFLINE_AI_CONTROLLER_ROUTING.md), [team behavior](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/findings/TEAM_BOT_BEHAVIOR.md), [perception and asynchronous owners](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/findings/TEAM_PERCEPTION_AND_ASYNC_OWNERS.md), and [function catalog](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/vault/OFFLINE_AI_FUNCTION_CATALOG.json).
- Owner-reported local original APK checksum (not independently read from the phone in this wave): `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`, the archived Version 3 input. The native and metadata checksums recorded for that input are `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e` and `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`; original Unity bundle `3b6c075214542e7f7b2cd80beaf6f044bccd13d97f749ea30265bbec2a079530`. The Softonic 9.99 package in the earlier diary has the same reported native/metadata hashes but different full APK and bundle hashes. Do not use the latter as the phone's verified base.
- The archived static team-mode chain points to TD / GRais rather than the separate free-for-all grAI. The live selected controller and installed game are still unverified. Earlier grAI E1/E2 experiments and E3's scoped knife/chase diagnostic are not unchanged team-gameplay controls. E3's historic package receipt is host-only.
- The earlier static evidence and host ARM branch replays already establish the frame filter, single blocked damage path, unchecked routing possibility, empty-scan stale flags, and separate death/respawn ownership. None is counted as a new discovery here. The following five independent work lanes examine *additional failure scenarios or evidence ambiguities*. They did not repeat the binary replay or inspect new vendor payloads. The smaller fixture summaries below are receipts, not a complete source/test archive for other agents' temporary simulations.

## 1. Decision cadence, fairness and stalls

**Prior static context:** GRais schedules Updates approximately every 100 ms, plus a frame-count divisibility gate. The earlier replay samples frames; it does not implement the Unity timer. Phase starvation at steady 50/100 FPS was already mathematically identified in the previous read-only review; this wave compares alternate admission behavior rather than presenting that observation as new.

**New host model:** 20 independent synthetic timer phases at 0–190 ms in 10 ms steps; one 100 ms periodic callback delivered on the first modeled frame at or after its nominal deadline. A 30-second common window follows a 1-second warm-up. Frames are integer microseconds, rounded from steady FPS; all counts are admissions to a hypothetical decision body, not actions actually completed. Irregular frame intervals cycle through 16.667, 9, 30, 11, 15, 40, 8, 12, 22, 14, 18, 26 ms. The hostile stall fixtures use a 1.8 s steady-frame gap immediately before an eligible frame, and a 1.9 s irregular-frame gap. Both coalesced delivery and delivery of every missed callback on that frame were examined; no claim about Unity's real delivery policy.

Compare original modeled frame-count admission to a conservative explicit elapsed-time model: a live bot may admit at most one decision in a frame, and only after 200 ms since its last admission; discard overdue opportunities rather than replaying them. All accepted successive decisions in the candidate cases met the minimum separation.

| Synthetic scenario | Original, min / mean / max admissions per bot/sec | Strict 200 ms, min / mean / max |
|---|---:|---:|
| Steady 15, 30, 60, 90, 120 FPS (each) | 2 / 2 / 2 | 5 / 5 / 5 |
| Steady 50 FPS | 0 / 2 / 10 | 5 / 5 / 5 |
| Irregular 8–40 ms frames, coalesced callbacks | 1.867 / 1.997 / 2.133 | 3.900 / 3.915 / 3.933 |
| 1.8 s stall, adversarial missed-callback delivery | 2.467 / 2.480 / 2.500 | 4.700 / 4.713 / 4.733 |
| Irregular + 1.9 s stall, adversarial missed-callback delivery | 2.333 / 2.503 / 2.667 | 3.667 / 3.688 / 3.733 |

In the hostile missed-callback delivery fixtures the original model admitted as many as 18/19 decisions in one frame for a bot; the conservative model admitted at most one. This is a counterexample for a *hypothetical* catch-up scheduler, not evidence that Unity actually does it. Neither model can produce decisions while no callback is delivered. The separate strict 100 ms option admitted 5/sec at 15 FPS and 10/sec at 30+ steady FPS, versus ~6.917/sec in the irregular fixture; its aggregate work would be much higher. A timing-only phase-preserving alternative with a shorter spacing floor varied from 5 to 10/sec between bots at 15 FPS. A conservative comparison is preferable; increased admission is not improved gameplay.

Another 21/21 abstract clock/identity transition assertions passed for duplicate frame/time, pause-like repeated clock, backward time refusal, stop, stale callbacks, retired generation, replacement and new epoch. A generation is an abstract token, not evidence of a usable native field. Same-frame bursts across different bots remain possible. For 20 active bots at common steady frame rates, modeled useful entries rise from ~40/sec to 100/sec with 200 ms; the actual CPU cost and perceived behavior remain open.

**Falsifier / acceptance:** same base/control and team mode; per-bot callback entries versus meaningful decisions, elapsed interval distribution, age of state, actual frame time and frame pacing before/after; freeze/resume, different achievable frame rates, replacement and re-entry. Reject unbounded backlogs or inferred cross-lifetime identity. Do not infer a hard 2/sec cap or a proven lag bound from idealized timer assumptions.

## 2. Perception stability and genuine information freshness

**Prior static context:** the Version 3 team perception findings describe tag-array scanning, first accepted visibility, player checks inside that loop, stale flags after an empty scan, and exact collider/object identity constraints. A receipt from this wave enumerated **120 orderings** in a synthetic population of one visible bot plus four unseen bot candidates, with a visible player evaluated under the modeled scan. The reported target selections were bot 24, player 96. Across all 14,400 ordered pairs of those scans, 4,608 switched selection solely by reordering unchanged candidates. The comparison model retained its stable eligible incumbent across those unchanged candidate combinations (0 switches), and passed eight targeted challenger-freshness guard cases.

These are reported synthetic order/freshness cases, not a real scan, target-selection trace, fairness guarantee or retesting of the prior ARM branch replay. The incumbent test does not establish correct acquisition of new threats, real LOS, memory fairness or a compatible native owner. No instruction, target ranking policy or combat implementation is published.

**Falsifier / acceptance:** ordinary repeated encounters with unchanged candidates; distinguish newly visible, recently seen, occluded, invalid and empty sets; verify bounded state freshness and no unexplained aim/pursuit of a hidden moving target. Confirm legitimate ownership and identity across entity replacement. Timely response to actual changed information is as important as stability; do not optimize for zero target switches.

## 3. Navigation and pending-path ownership

**Prior static context:** GRais roaming uses the game's path agent; the historical inspection did not establish a complete failed-route recovery contract. In particular the prior grAI movement settings are not evidence that GRais has equivalent runtime navigation behavior. A new toy-grid fixture report covered 110 adjacent start/goal cases: 10 unit-distance traversable, 90 needing detours, 10 disconnected. This establishes only in the toy fixture that geometric proximity does not imply path reachability.

Reported async-plan fixture comparisons: a naive caller replacing pending work failed to complete in 36/72 modeled cases, while the one-in-flight comparison completed 72/72; at 100 ms polling with a 350 ms modeled solver, the replacement case submitted 61 requests over six seconds without a completed answer, versus an observed 400 ms answer in the one-in-flight fixture. A bounded retry/no-response guard reported three attempts then wait; nine trace assertions passed. These are abstract requests and completions, not Unity's actual asynchronous behavior, map topology or a native route recovery fix.

**Falsifier / acceptance:** record the original navigation owner's request acceptance, pending state and eventual path result separately from distance; observe open route, detour, disconnected goals, transient obstruction, no response and interruption. Ensure movement actually completes, no request churn or indefinite freeze, and no cross-lifetime or scene result acceptance. Do not assert a route must be possible or forcibly change geometry.

## 4. Interaction attribution and animation/damage evidence

**Prior static context:** the pinned catalog and team behavior audit record the same `ki` visual trigger for the bot and player damage action routes; a raycast-related hit-reaction path is downstream. That evidence does not establish a fresh-visibility check immediately before a specific action. Six separate synthetic attribution fixtures reported that event/cue sequences can remain ambiguous, including simultaneous actors and a reused slot. Thus a visible action cue, apparent animation completion, health/score change or reaction by itself does not establish which actor/action owned the effect. This wave did not exercise native combat, improve weapon behavior or demonstrate a new damage route.

**Falsifier / acceptance:** a matched ordinary offline encounter, followed by independently attributable action and reaction observations where the same actor lifetime and the event ordering can be established; simultaneous activity and replacement are negative controls. Where attribution or visibility is missing, mark unknown rather than interpreting output as successful action. Preserve the original game owners; the receipt is an evidence-quality finding only.

## 5. Lifecycle and asynchronous completion

**Prior static context:** GRais.rell has an approximately 2.8 s reload wait; AIHP.s1 has an approximately 3 s removal wait; GRais.s1 is a separate waypoint wait. The matching static documentation already distinguishes these owners, and the prior checker does not determine runtime scheduler ordering. A new abstract timing report found that all 140 sampled reload timing candidates could occur before retirement in its modeled schedule. For an example with a 460 ms gap, 130 were before the boundary and 10 fell on the same modeled frame. Same-frame execution order remains unestablished. These are timing combinations allowed by the model, not 140 observed native races, actual post-death writes or proof of corruption.

**Falsifier / acceptance:** with the original/control comparison, keep reload/waypoint completion, visible death, last motion, cleanup, replacement and scene exit separately ordered; verify when old work ceases and when replacement owns new work. A stale callback after loss of ownership must not be mistaken for successful current behavior. Do not change lifecycle or force completion on this evidence.

## Runtime acceptance matrix and next gate

The existing packaging-control tooling is recorded on a separate approach commit [b139b8e](https://github.com/despairarc000/cfmobileoffline/commit/b139b8e6a8f01efe2418b7288e992098710bd146). Host synthetic fixtures: 16/16 reported passing. **The actual owner's APK has not been rebuilt, its installed signature/environment has not been verified, and an Android launch/match has not been demonstrated by that receipt.** Preserve the original; no further game-specific behavior claims or implementation until an unchanged-gameplay local control is verified for the owner's exact base using permitted ordinary installation/play. A failure must be recorded, not worked around via access-control or integrity circumvention.

| Gate | What counts | What does not count |
|---|---|---|
| Base/control | Exact immutable input, appropriate local signature, actual ordinary launch and representative team match, round/scene re-entry | Hash or synthetic packaging pass alone |
| Decision cadence | Ordered per-lifetime callback/meaningful decision timing, performance and recovery | FPS prediction alone |
| Perception | Ordered observed actual visibility/freshness and context change | A nonzero target pointer or appearance alone |
| Navigation | Observed request/result and actual movement, recovery, bounded workload | Candidate proximity or pending state alone |
| Interaction attribution | Correlated observable action and consequence; ambiguity explicitly recorded | Cue, reaction or score alone |
| Lifecycle | Ordered completion, last motion, retirement and replacement, including interruption | Matching slot or same-frame timestamp alone |

Publication scope is shared research documentation only. All five reported investigations used deliberately limited synthetic models; no combined model or empirical gameplay acceptance exists in this receipt.
