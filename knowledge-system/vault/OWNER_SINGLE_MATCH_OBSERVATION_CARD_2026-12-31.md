# Owner observation card — one ordinary TDM match

**Status: proposed, not performed.** This is a small gameplay QA sample for the already-installed CrossFire Mobile Offline, following the [state ownership and verification contracts](ORIGINAL_STATE_OWNERSHIP_AND_VERIFICATION_CONTRACTS_2026-12-31.md). Its purpose is to narrow the six reported issues, not certify the hidden engine or authorize changes.

## Send to the owner (short version)

Use the version already installed; stock or a normal-speed signed control is preferred. No reinstall, patch, ADB, video or upload. If not sure which build you have, write "?". In your next **ordinary Team Deathmatch** match, observe these three things during normal play:

1. **Bot movement:** Keep one bot in view for roughly 5–10 seconds with a steady camera and a stationary map feature as a reference. Did it walk/run normally, stand still despite running animation, stop and start repeatedly, turn in place, or get stuck at one specific spot? If it disappears from view, do not count that interval as stuck.
2. **Death and spawn:** Watch one natural bot defeat. Note what was actually visible: defeat announcement/score change, body falling or disappearing, any bot appearing afterward, whether the same round continued, and approximate delay if noticed. If it is your own character that dies instead, mark "player", and record the same-game return or failure to return separately.
3. **Visuals:** From a steady unobstructed view, notice the first apparent shot after a quiet period and the next two visible flashes from the same apparent source, where possible. Say whether a line through the scene appears, independently of the flash and any surface mark. Say if the issue is the held model's position, movement animation, effect placement, or something else. If the camera moves, the source changes, or the effect is too brief to see, report "?" rather than "missing".

That is enough for a first pass. If a check never happens, leave it unanswered; don't keep playing just to force it. If convenient another day, watch a normal Elimination match and report whether the eliminated side's actors return **before the next round**, at round reset, or only after ending/restarting. No additional match is required right now.

Copy/paste (short text; ? = unsure or not observed):

```text
Installed version/file if known:
Mode / map, exact labels:
Bot motion (not moving, animation, position, approx. seconds):
Defeat (bot or player; fell/gone; score/notice; new actor? delay? same round?):
Visual (own/bot/?; first and repeat flashes; streak yes/no/?; mark yes/no/?; mismatch):
Elimination (optional: before next round / next round / result / ?):
```

Optional player gesture check, if it is easy while in the same match: confirm joystick and camera drag each work alone; hold joystick and drag camera with a second finger, then lift only the second finger; reverse the order and release the joystick alone. Tell us which action stops and whether that happens on second touch, drag, or release. This check is separate from bot movement; OS contact-versus-game delivery investigation is not needed to send this answer.

## How to interpret the answer

Only use the owner’s actual observed mode, build and actor description. No claim of an exact hash/controller/lifetime from a filename or appearance. A previously tested zero-speed diagnostic is a **negative control for locomotion**, not an ordinary gameplay baseline. If the installed build is that diagnostic, skip ordinary motion conclusions; retain clearly labeled observations of other behavior without extrapolating to stock.

| Record | Informative contrast | Do not claim |
|---|---|---|
| Root displacement visible, clip loops without displacement, or both idle | Separate presentation from actual world-relative movement. Remaining in one specific place differs from reappearing elsewhere and from repeated pauses in view. Ground position must be observable; camera motion, collision, normal stationary behavior and old speed variants are confounds. | That the bot admitted, skipped, or completed a specific decision callback, that its perception failed, or that a route was invalid. |
| Defeat cue → disappearance/fall → new actor seen during same ordinary round | The visible sequence bounds the symptom; record only apparent characters, not distinct instances. Record an appearance observed after a delay separately from no appearance during the visible sample. A visible score change establishes a displayed counter changed, not who caused it. Compare match flow against Elimination's ordinary nonfinal and final transitions when available. | That the new actor is the defeated actor's logical replacement, that a requested destruction completed, that same-slot reuse is safe, or that a match ending was a spawn failure. Do not demand individual return in Elimination. |
| Flash and streak/mark observed from same apparent source, first versus repeats | Separate visible events. A source where a streak is visible at least once is a useful positive control; if later flashes do not show it, report intermittent visibility. If the source is uncertain, offscreen, or no flashes are observed, the streak is unassessed. Distinguish own-player presentation from nearby bot representation. | Which effect object was created or reused, render suppression versus timing/visibility, damage validity, or missing media/asset. A flash is not proof that a renderer was submitted. A missing mark is not a streak failure. |
| Visual mismatch identified and described | Scope the reported visual bug (world-relative movement/clip, held model/body, effect placement, or other). Sample at one camera pose and state; state-specific mismatches matter. | That static attachment metadata establishes actual animation pose or the submitted effect is wrong. |

**Negative controls:** Withhold a conclusion if visibility is obstructed, camera is moving too quickly, the selected mode or variant is unknown, the actor leaves view, a match has ended, or a flash/effect cannot be associated with the visual source. These can be genuine experiences and worth recording; they are not comparable mode- and actor-specific results. The owner may distinguish a visible bug in one match, but one observed normal event cannot disprove intermittent failure.

## Decision after the first usable answer

- Clear, same-view repeated stop/start with visibly absent displacement or movement/animation disagreement → prioritize the referenced [team state ownership](TEAM_STATE_OWNERSHIP_2026-12-31.md) and motion/animation separation. Otherwise ask only which visible AI behavior is poor (standing, repeated turning, repetitive route, or something else); a successful short observation does not resolve the complaint.
- Distinct death/return/result failure in a known ordinary mode → use [lifecycle scheduling ownership](TEAM_LIFETIME_SCHEDULER_OWNERSHIP_2026-12-31.md) and [cross-mode oracles](CROSS_MODE_STATE_OWNERSHIP_ORACLES_2026-12-31.md). Do not transfer actor identities across rounds or expect an actor-specific result from the scoreboard alone.
- Repeated clear flashes with absent visible lines, or an effect/held-model mismatch → use the appropriate source/visual category in [model-to-effect binding](ORIGINAL_BOT_VISUAL_BINDING_COVERAGE_2026-12-31.md). If flashes and lines both appear, the effect is only demonstrated visible on the observed conditions.
- Gesture conflict with each single gesture working → route to the independent input audit. No additional OS setting or test is required here.

No direct evidence of controller ownership, active instance/life, pending callback delivery, precise match-rule flag, submitted visual object/renderer, or actual OS-to-Unity touch routing is gained from this card. Those causation questions remain unresolved until separate evidence can be obtained (future owner-approved instrumentation if necessary). No new native/Android evidence, APK work, or gameplay modification in this document. Original research base: `aba61bb8cb5cb172f069bdf57f1dfafeef7450af`.
