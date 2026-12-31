# Owner observation card — one ordinary TDM match

**Status: proposed, not performed.** This is a small gameplay QA sample for the already-installed CrossFire Mobile Offline, following the [state ownership and verification contracts](ORIGINAL_STATE_OWNERSHIP_AND_VERIFICATION_CONTRACTS_2026-12-31.md). Its purpose is to narrow the six reported issues, not certify the hidden engine or authorize changes.

## Send to the owner (short version)

Use the version already installed; stock or a normal-speed signed control is preferred. If you are on the zero-speed/stationary-bot test, label that version and skip normal bot-movement conclusions. No reinstall, patch, ADB, video or upload. If not sure which build you have, write "?". During your next **ordinary Team Deathmatch** match, note only what you happen to see:

1. **Bot movement and natural defeat:** Keep one bot in view for roughly 5–10 seconds against a stationary map feature. Did it move normally, run in place, stop/start or get stuck? If a natural defeat occurs, note the score/notice, falling/disappearing, whether another bot appears, approximate delay and whether the same round continues. Mark your own death/return separately. Skip normal movement if using the stationary diagnostic.
2. **Visuals:** From a steady unobstructed view of the same apparent bot, note the first apparent event after a quiet period and the next one or two if naturally seen. For each, separately mark visible flash, streak through the scene, surface mark and effect/held-model placement. What actually looks wrong: held model, body animation, effect origin, missing streak, or something else? If camera, source or visibility changes, use "?" rather than claiming it is missing.
3. **Optional look tap:** In an empty look-control area, tap and lift without dragging; then try an ordinary look swipe and lift. Did the next swipe/controls behave normally, or did anything remain stuck? This is separate from two-finger input. Skip if inconvenient.
4. **Optional two-finger input:** If joystick and look each work alone, hold joystick, drag look with a second finger, then lift only the look finger. Reverse the press order, then lift only the joystick finger. Note which action stops and whether that begins on second press, drag, or lift; the still-held action should continue.

That's enough. If an opportunity never occurs, leave it unanswered; don't force it or play another match just for this. Elimination observations already available are useful, but no separate match is requested.

Copy/paste (short text; ? = unsure or not observed):

```text
Installed version/file if known (stationary test?):
Mode / map, exact labels:
Bot motion:
Defeat (bot or player; fell/gone; score/notice; new actor? delay? same round?):
Visual (own/bot/?; same source/clear view?; first flash/streak/mark; repeats; placement or other mismatch):
Look tap and lift, next swipe (normal/stuck/?):
Two fingers (stick first / look first; which stops and when; remaining held action works?):
```

## How to interpret the answer

Only use the owner’s actual observed mode, build and actor description. No claim of an exact hash/controller/lifetime from a filename or appearance. A previously tested zero-speed diagnostic is a **negative control for locomotion**, not an ordinary gameplay baseline. If the installed build is that diagnostic, skip ordinary motion conclusions; retain clearly labeled observations of other behavior without extrapolating to stock.

| Record | Informative contrast | Do not claim |
|---|---|---|
| Root displacement visible, clip loops without displacement, or both idle | Separate presentation from actual world-relative movement. Remaining in one specific place differs from reappearing elsewhere and from repeated pauses in view. Ground position must be observable; camera motion, collision, normal stationary behavior and old speed variants are confounds. | That the bot admitted, skipped, or completed a specific decision callback, that its perception failed, or that a route was invalid. |
| Defeat cue → disappearance/fall → new actor seen during same ordinary round | The visible sequence bounds the symptom; record only apparent characters, not distinct instances. Record an appearance observed after a delay separately from no appearance during the visible sample. A visible score change establishes a displayed counter changed, not who caused it. Compare match flow against Elimination's ordinary nonfinal and final transitions when available. | That the new actor is the defeated actor's logical replacement, that a requested destruction completed, that same-slot reuse is safe, or that a match ending was a spawn failure. Do not demand individual return in Elimination. |
| Flash and streak/mark observed from same apparent source, first versus repeats | Separate visible events. A source where a streak is visible at least once is a useful positive control; if later flashes do not show it, report intermittent visibility. If the source is uncertain, offscreen, or no flashes are observed, the streak is unassessed. Distinguish own-player presentation from nearby bot representation. | Which effect object was created or reused, render suppression versus timing/visibility, damage validity, or missing media/asset. A flash is not proof that a renderer was submitted. A missing mark is not a streak failure. |
| Visual mismatch identified and described | Scope the reported visual bug (world-relative movement/clip, held model/body, effect placement, or other). Sample at one camera pose and state; state-specific mismatches matter. | That static attachment metadata establishes actual animation pose or the submitted effect is wrong. |
| Look-only no-drag tap/lift vs normal drag; two separate control press orders and one lift | A no-drag discrepancy narrows termination/reset; an order-specific conflict narrows independent control routing. Compare with ordinary single controls and intact still-held action. | A physical lift is not necessarily the same as a game callback; visible behavior cannot identify the actual receiver, final dispatch, contact identity or reset source. |

**Negative controls:** Withhold a conclusion if visibility is obstructed, camera is moving too quickly, the selected mode or variant is unknown, the actor leaves view, a match has ended, or a flash/effect cannot be associated with the visual source. These can be genuine experiences and worth recording; they are not comparable mode- and actor-specific results. The owner may distinguish a visible bug in one match, but one observed normal event cannot disprove intermittent failure.

## Decision after the first usable answer

- Clear, same-view repeated stop/start with visibly absent displacement or movement/animation disagreement → prioritize the referenced [team state ownership](TEAM_STATE_OWNERSHIP_2026-12-31.md) and motion/animation separation. Otherwise ask only which visible AI behavior is poor (standing, repeated turning, repetitive route, or something else); a successful short observation does not resolve the complaint.
- Distinct death/return/result failure in a known ordinary mode → use [lifecycle scheduling ownership](TEAM_LIFETIME_SCHEDULER_OWNERSHIP_2026-12-31.md) and [cross-mode oracles](CROSS_MODE_STATE_OWNERSHIP_ORACLES_2026-12-31.md). Do not transfer actor identities across rounds or expect an actor-specific result from the scoreboard alone.
- Repeated clear flashes with absent visible lines, or an effect/held-model mismatch → use [model-to-effect binding](ORIGINAL_BOT_VISUAL_BINDING_COVERAGE_2026-12-31.md) and the [one-model metadata specification](https://github.com/despairarc000/cfmobileoffline/blob/44bacfbf7c660b624e25f1193c2df33713075580/knowledge-system/vault/SELECTED_VISUAL_METADATA_RECEIPT_SPEC_2026-12-31.md). An archived sample root is not the actual model in this observed match. A flash/streak is presentation evidence, not proof of which component activated or why a line failed.
- Look-only tap/lift followed by abnormal swipe → prioritize termination/reset; if individual controls work but the combined press order or release fails → investigate independent receiver ownership. The [original input admission review](https://github.com/despairarc000/cfmobileoffline/blob/dd18bb98e5470a00720c35277a897131b66b8f94/knowledge-system/vault/PLAYER_POINTER_NATIVE_ADMISSION_2026-12-31.md) finds the recovered look registration uses EndDrag, not PointerUp; an unrecognized drag can lack EndDrag, while press-transfer can emit PointerUp before physical lift. Additional active scene listeners and actual dispatch remain unknown. No additional OS setting or test is required here.

No direct evidence of controller ownership, active instance/life, pending callback delivery, precise match-rule flag, submitted visual object/renderer, or actual OS-to-Unity touch routing is gained from this card. Those causation questions remain unresolved until separate evidence can be obtained (future owner-approved instrumentation if necessary). No new native/Android evidence, APK work, or gameplay modification in this document. Original research base: `aba61bb8cb5cb172f069bdf57f1dfafeef7450af`.
