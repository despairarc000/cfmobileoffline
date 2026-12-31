# Team bot death-system research and acceptance gates — 2026-12-31

**Status:** research only. This is the canonical death-specific integration record. No native death fix, signed candidate APK, or new device death observation is established.

## Scope and provenance

- Owner reports entering a match on the signed unchanged-gameplay control. A complete round, exact selected controller/map, signed-output identity, death/retirement chronology and performance remain unverified. See [local control](LOCAL_PACKAGING_CONTROL_2026-12-31.md). Owner original SHA-256 `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`; original native `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`; metadata `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`. The earlier Softonic APK/bundle is distinct.
- Start with [original controller architecture](ORIGINAL_BOT_ARCHITECTURE_2026-12-31.md), [team behavior §6](TEAM_BOT_BEHAVIOR_2026-12-31.md#6-death-retirement-and-the-next-round), [original-instruction evidence](TEAM_BOT_EVIDENCE_2026-12-31.md), [earlier models](TEAM_BOT_MODEL_RECEIPTS_2026-12-31.md) and [dynamic design](TEAM_BOT_DYNAMIC_DESIGN_REVIEW_2026-12-31.md). Prior 8,833-case replays and reload-versus-retirement timing models are not new tests counted here.
- Historical source pinned at [Version 3 b2a9ec0](https://github.com/despairarc000/cfmobileoffline/tree/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f): [team behavior](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/findings/TEAM_BOT_BEHAVIOR.md), [async owners](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/findings/TEAM_PERCEPTION_AND_ASYNC_OWNERS.md), [mode wiring](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/vault/OFFLINE_AI_MODE_WIRING.json). This wave consolidates independent agent-reported host receipts and bounded static findings. It does not publish vendor instructions/bytes, game assets or native implementation.

## 1. Death admission and physical stop are separate

The team health owner is AIHP; its `Update` owns lethality and original score/presentation/retirement requests. The team movement/decision owner is GRais. Team respawn (`stt.sa=1`) replaces the object; team elimination (`sa=7`) retires without individual replacement and progresses through TD. The separate FFA grAI family retains/repositions its actor. Do not use GRais fields, retirement owner or round predicates for FFA.

**New original-instruction subset replay (mocked engine boundaries):** 2,640 AIHP.Update and 2,640 GRais.Updates fixture cases. The replay lane reported abbreviated method digests AIHP.Update `2d5ad229…` and tus `232337ab…`; these abbreviations are not substitutes for complete method-byte verification.

| Result | Meaning and limitation |
|---|---|
| 360 eligible death entries | Score call precedes the `over` latch, then original animation/presentation/retirement requests. Preserve that sequence. AIHP.Update does not directly call the agent setter in this subset. |
| 432 admitted dead GRais calls | Disable their fixture-owned navigation agent and call qin. This is not proof of actual motion cessation. |
| 288 positive-HP cases with over=1 | Reach the live GRais path. Contradictory fields alone cannot be treated as a demonstrated current runtime life. |
| 17,280 paired shadow cases | 432 eligible extra disable requests after the authoritative death latch and before original animation; 16,848 unchanged or refused. The shadow fixture admits only a known same-life owned enabled navigation agent in the tested respawn scope. Original event sequence remains unchanged. No actual agent mapping, call safety, Unity physics or Android stop was verified. |

**Synthetic callback model:** 5,020 schedules at nominal 100 ms. In admitted-decision schedules the modeled maximum death-to-stop lag was 14 frames (0.467 s) at 30 FPS, 29 (0.483 s) at 60 FPS, 44 (0.489 s) at 90 FPS. Perfect phase-lock samples at 50/100 FPS had 400/500 and 1,600/2,000 cases respectively skip the two-second modeled window. These are fixture counts and bounds within the chosen model, not prevalence, a scheduler guarantee or measured phone delays.

**Proposed first native repair boundary, pending validated integration:** at the authoritative original death latch, revoke new policy actions and make a single same-life voluntary-agent disable request only with verified ownership and valid engine state. Preserve native health, score, animation, physics, action cleanup, coroutine scheduling, retirement, replacement and round progression. This is a constrained candidate supported by the shadow model; the actual binding, legal call boundary, effect and safe failure behavior remain open. Do not suppress the original death path, alter its timer, or borrow a different mode’s lifecycle.

## 2. Pending actions and component ownership

**New original-instruction continuation replay:** five original GRais iterator resume types (two shot completions, reload, waypoint wait, temporary effect), 80 fixtures. All 60 nonliving/contradictory-state comparisons matched their living controls; 20 corpse callbacks made writes when explicitly delivered by the harness. This does not prove Unity will actually deliver any such callback after death or destruction.

- Shot completion clears busy; reload restores ammo/readiness and requests animation changes; waypoint wait clears aim/route state; temporary effect clears its cooldown. Keep legitimate original completion and cleanup distinct from *new* action admission.
- Eighty distinct-replacement direct-field fixtures kept new actor memory isolated. That is not proof of isolation for helper components: five artificially aliased owners and ten helper-focused cases demonstrate why shared sinks need separate verification (five distinct-owner cases did not target the fresh instance; two shared reload/waypoint sink cases crossed the artificial owner boundary). Five fixture-scheduler cancellations produced no writes.
- Nine missing-reference guard cases stopped before actor writes; in two reload cases an animation request had already occurred. A stopped field write does not imply no prior side effect.
- **2,880 synthetic fenced histories:** no new admission once the modeled life was dead. 2,400 fresh-admission/old-own-release cases preserved both legitimate operations. Require actual component/channel ownership, round/life/control epoch and explicit executor quiescence; a generation token is not an established native field. Do not blindly clear busy or force-cancel the original game’s pending work to make a handoff appear clean.

## 3. Presentation and displacement

**Static prefabs:** all 20 saved team Animators have root motion disabled; 14 use controller 7434 in the examined set. All 25 examined FFA Animators also have root motion disabled; the reported FFA saved agent base offset is 1.01. Original runtime controller reassignment means prefab settings do not establish the final selected death controller or clip.

**Synthetic checks:** 45 presentation/displacement cases and 27 illustrative playback-timing combinations. At the nominal 3-second removal boundary, the model sampled normalized progression from 0 to 2.78; no original clip playback, state transition or actual frame was measured. An Animator parameter is not proof of the corresponding state or completed clip; disabling locomotion is not a guarantee of a stationary entire visual mesh. Distinguish ground-relative root displacement from visual pose settling, slope/falling/platform motion and presentation timing. Do not force a death clip, change the collider or extend the retirement timer based on these abstract cases.

## 4. Retirement, score identity and round transition

The earlier original-instruction replay already mapped single-death admission, tag-based scoring, retirement statistics and replacement, plus separate TD end and cleanup request sites. Those handlers were call boundaries. The new composition checks do not rerun them.

| New abstract fixture | Result | Boundary |
|---|---|---|
| Two opposite final retirements plus manager sample, all six orders | First end-request survivor snapshot `(0,0)` in 4/6; `(0,1)` or `(1,0)` in 1/6 each. | Same fatalities; actual terminal/winner/tie handler result unresolved. Not evidence that either team receives the wrong result. |
| Late death entry after accepted round-end, offsets 0–4.5 s by 100 ms; nominal +3 s retirement, cleanup at +4 to +4.5 s, new spawn +5 s | 25/46 retirement deadlines after new spawn, one ties it. | Conditional only if death is allowed at that offset **and** the old iterator survives; Unity cancellation and actual delivery untested. Do not interpret as native race frequency. |
| Final-count versus lifetime-event acceptance | All six constructed incorrect histories match total/by-team population and total credits; identity-ordered oracle rejects 6/6 and accepts clean. | Stale old actor hiding missing new actor; extra birth then removal; duplicate retire; duplicate credit hiding missing credit; old/new-life credit confusion; wrong planned side-to-actor mapping. These are synthetic acceptance counterexamples. |

Actor lifetime, spawn slot, stats roster index and round epoch must remain separate: the existing source documents AIHP.id versus GRais.id, saved retirement roster versus later-read values, and the original mode-specific retirement branch. Do not introduce a new independent death score, alter the survivor counters or force replacement. Score/round completion must be attributed to its original owner. Earlier timed end-request lock asymmetry is known; only complete, observed handler outcomes can demonstrate duplicate result/reward or its absence.

## 5. Host policy acceptance and independently identified defects

Independent QA targeted the exact published host reference [2bfe2f4cd5cc237e7eab2bc07e40dd4c01967f99](https://github.com/despairarc000/cfmobileoffline/commit/2bfe2f4cd5cc237e7eab2bc07e40dd4c01967f99). It is not the game engine.

- 56/56 death/cancellation/replacement permutations; 18/18 independent simultaneous-death ports; 392/392 old callbacks rejected; 168/168 nonquiescent obsolete completion cases correctly classified; 12/12 synthetic death trace classifications.
- Two concrete **host-model defects** at that reference: the dead policy clock rejects a delayed legitimate quiet-release receipt as future; cross-slot rebinding A dead → B → A allows a retired life to return. Both were addressed in the subsequent separate host revision [ad0c2739787edc590ba253e35f5e88003ee3a265](https://github.com/despairarc000/cfmobileoffline/commit/ad0c2739787edc590ba253e35f5e88003ee3a265), with [fixture receipt](https://github.com/despairarc000/cfmobileoffline/blob/ad0c2739787edc590ba253e35f5e88003ee3a265/implementation/HOST_DEATH_RECEIPT.md). Independent exact-source recheck: 36/36 host tests (32 prior, four new). A surviving monotone executor clock admits exact delayed quiet release after the dead policy clock freezes, rejects stale/future/nonquiet receipts, and immutable scene/round/slot ownership prevents old-life resurrection. A legitimate new birth cannot claim fresh action until the old lease is quiet. The prior wrong-cue trace remains byte-identical. These fixes are to the authored synthetic model; real adapter clock/quiet evidence and cross-resource ownership are still unverified. Neither original Unity nor native death behavior was repaired.

## 6. Native acceptance matrix (not yet exercised)

First establish exact control/candidate identity, ordinary selected team mode and attributable actor lifetime, using permitted test access; keep the original and data safe. One matched death repair at a time after integration gates. If a needed field or callback cannot be observed, mark it unknown/unexercised rather than inventing a pass.

| Test | Required observations |
|---|---|
| Running, aiming, standing, off-mesh, fall/slope and platform deaths | Original lethal/death entry, last voluntary ground-relative locomotion, legitimate fall/settling and visible death state separately; no new voluntary work after death. |
| Pending shot, reload, waypoint and effect completions; delayed or missing receipt | Existing legitimate cleanup untouched and same-life release/drain preserved; no fresh actor/component contaminated; no timeout-based assertion that owner is neutral. |
| Single team respawn, both sides; repeated actor slot reuse | Applicable score once, death presentation, retirement and one correct-slot replacement; no old action owned by fresh life. Compare to unchanged control, preserve existing scoring and approximate retirement. |
| Team elimination and simultaneous terminal deaths | No individual replacement, same-tick/reversed orders, actual winner/tie/result and reward once where applicable, old roster retired before new roster, no stale mutation of new round. |
| Two consecutive rounds; scene exit/re-entry; interrupted pending retirement | New actors and counters follow original mode, old controller work cannot affect new life/round; repeated mode selection and legitimate reset. FFA separate retained-object comparison, no team fix assumed. |
| Frame cadence, smoothness and stability | Measure latch-to-last voluntary movement and presentation separately, recorded callback/field evidence where available, frame-time tails across repeat matched conditions. No claim of complete native repair from a matched pose or method-entry count. |

Stop and preserve the unchanged control on actual integration failure, unresolved ownership, duplicate/missing attributable outcomes or unexplained cross-lifetime effects. Host tests reduce uncertainty; neither branch coverage nor successful package creation verifies Android death behavior.
