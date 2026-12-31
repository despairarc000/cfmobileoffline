# Which fix should be tried, and what would count as a fix?

**Decision at `51a41dc`: keep gameplay unchanged.** An owner-confirmed diagnostic and conditional failures in recovered routines justify focused experiments, not a combined “better bots” package. The shortest path is to classify one visible symptom on the existing installation, select one causal seam, and compare one independently verified change against a matched normal-speed baseline. Nothing here asks for an install, authorizes a test, or reports new Android evidence.

This is the acceptance companion to the [single-match observation card](OWNER_SINGLE_MATCH_OBSERVATION_CARD_2026-12-31.md), [state ownership contracts](ORIGINAL_STATE_OWNERSHIP_AND_VERIFICATION_CONTRACTS_2026-12-31.md) and [issue index](ORIGINAL_AI_DEEP_AUDIT_2026-12-31.md). Read one relevant row below after an observation; do not rerun every earlier replay. Selecting a *hypothesis* is not accepting its cause.

**Later scoped revision:** The [timed-result lethal-credit revision](TEAM_LETHAL_CREDIT_TIMED_END_SCOPE_REVISION_2026-12-31.md) supersedes the narrow `c342c3e` candidate discussed below. The revised authored guard passed its scoped host cases; the full original receiver/score path was not rerun. Both records remain **HOLD** for a phone trial. See the [current trial handoff](ISOLATED_REPAIR_SOURCE_AND_TRIAL_HANDOFF_2026-12-31.md).

**Triage in one minute:** AI irregularity → stale wait vs existing path; visual “off” → name the mismatch; streak missing → verify the selected emitter; death → name whether motion, credit or retirement is wrong; spawn → distinguish timing, marker choice and identity; multitouch → identify which action stops on second press, drag or lift. No observation supplied for one row blocks only that row, not the others.

## Baselines are not interchangeable

| Reference | What has actually been established | Use and exclusion |
|---|---|---|
| Owner original `96bbd6f3…e5209`, native `ed5b5105…5408e` | Immutable local version; a same-gameplay signed control reportedly completed a match. | Prefer a known normal-speed stock/control for normal behavior. A historical builder, filename or earlier owner result does not identify the currently installed binary, map or rule. Write “unknown” rather than reinstalling just for this guide. |
| [Stationary diagnostic](https://github.com/despairarc000/cfmobileoffline/commit/72b7b400072fb728cbd4b763713f381219538173) | Owner observed the conspicuous zero-speed effect. | Positive diagnostic for that specific effect and installation path only. Not a normal AI baseline, not general proof of actor identity, death fixes or visual renders. A labeled gesture observation is still useful. Exclude the stationary feature from any future ordinary candidate. |
| [Normal Phase 2 packaging source](https://github.com/despairarc000/cfmobileoffline/commit/d165d9feaf0d9743f11b041daa14769e87eeaba8) | Authored local packaging and verifier checks; normal here means ordinary movement, **not** unmodified gameplay. | If this is a future baseline instead of stock, freeze it on both sides and name it. Do not quietly compare it to another version or infer installed candidate effects from the stationary result. |
| [Death candidate](https://github.com/despairarc000/cfmobileoffline/commit/c342c3e10d576f370d0757e0d8d750069b3e9f3e), [spawn candidate](https://github.com/despairarc000/cfmobileoffline/commit/f3e94fe119c63a3f72dfd44dc4bb66cc9f342f49), [independent QA](https://github.com/despairarc000/cfmobileoffline/blob/5d0a19a9c1b9dad053cc4f140f4e66fdf58daaa6/implementation/CANDIDATE_QA.md) | Death fails active/end isolation; spawn suppressed the narrow post-result replacement branch in host fixtures while ordinary running calls were preserved. | Held death source; unshipped spawn source. Combined normal packaging was [stopped at its plan](https://github.com/despairarc000/cfmobileoffline/commit/0f3e5ba85952167bad20751627fdf0075fc7ec33). Spawn reservations overlap the existing stationary allocation; unused emitted bytes are not free reservation capacity. No combined candidate or phone outcome. |

## Decision order, not a feature schedule

1. **Observation is free of game changes.** From one ordinary TDM match, distinguish intermittent motion, a pose mismatch, an early/late return and absent streak. If already on the stationary diagnostic, do not infer normal locomotion. The input symptom is orthogonal: the stick/look comparison is useful without running another AI experiment. No sighting is not a pass.
2. **Choose a single meaningful contrast.** Running TDM vs after timed result, old vs current wait completion, same vs separately routed contacts, or first vs repeat effect on the *same* selected source. An unknown owner, stale clock or ambiguous mode is a reason to abstain, not to zero fields or replay a guess. Mode selection and `TD.jm` matter; a skin or returned character is not a rule or life identifier. See the [cross-mode controls](CROSS_MODE_STATE_OWNERSHIP_ORACLES_2026-12-31.md).
3. **Work only on the branch that the observation supports.** AI waits first if repeated stops in one ordinary bot dominate; for the narrower “a new bot appeared during TDM results” instead prioritize the isolated spawn cutoff. If player controls stop on a second contact, evaluate the input route, not AI movement. If nothing matches, retain the report as unresolved. No amount of passing synthetic tests selects a user's symptom.
4. **Separate a model, a native candidate and an accepted result.** A synthetic contract tests proposed semantics; original-code host replay addresses existing behavior under supplied engine calls. Neither proves full Unity dispatch, exact live touch receiver/life binding, rendered pixels or timing on this phone. Future integration needs an admissible source seam, positive paths and failure controls, subsequent authorization and a verifiable local candidate. Symptom resolution requires actual matched comparison, not a successful package or a missing opportunity for failure.

## Six issue decisions

### AI · Poor AI (ordinary TDM first)

| Decision point | Requirement |
|---|---|
| Discriminate on baseline | Pick one repeated behavior on a normal-speed, identified controller: e.g., old arrival resumes and changes a newer route. A bot standing in one spot with a moving camera is not enough. |
| What is eligible for a narrowly scoped design | Match the old and current wait to their component, life and route; qualify completion or cancellation before issuing a replacement wait. A state flag or elapsed timeout does not establish terminal delivery. If no admitted route event is identifiable, request an observation, not a new planner. |
| Prove benefit **and** retained behavior | Old A → invalidate A → issue B → late A must not cancel B. Also test unchanged patrol completion, genuine interruption, pause/round transition and an unrelated bot. Observe the actual motor action *and* map-relative displacement separately from animation. |
| Reject, split, or stop | Advance only the stale-wait hypothesis. A path rejection without the hypothesized old event belongs to navigation; an on-screen run loop without displacement belongs to presentation or physics until separated. |

### VIS · Visual inaccuracy (undefined symptom)

| Decision point | Requirement |
|---|---|
| Discriminate on baseline | Identify the mismatch: body motion vs clip, held object vs hand, effect origin vs model, or something else. Note actor/viewpoint/state and a stable landmark. Capture the normal counterpart; a crop with no reference is inconclusive. |
| What is eligible for a narrowly scoped design | Select exactly one presentation writer and a measurable contrast (e.g., requested movement vs root displacement vs playing clip). Match the selected model and attachment if testing an object offset. No change to game action, hit result or actor ownership from a visual discrepancy alone. |
| Prove benefit **and** retained behavior | Same actor/pose, first vs repeat and idle vs moving; same view when comparing. Test the other character/model as a negative, and unchanged score/health. No diagnosis solely from an animation flag. |
| Reject, split, or stop | If the specific discrepancy cannot be stated, defer. If world displacement is also wrong, return to AI/motor or avatar lane rather than hiding it with animation. |

### TRAIL · Missing bullet trails (visuals only)

| Decision point | Requirement |
|---|---|
| Discriminate on baseline | Record bot vs player, known source and fixed unobstructed view; note flash, between-source-and-surface streak, and surface mark separately. Any positive visible streak on that exact source is useful; no opportunity is unassessed. |
| What is eligible for a narrowly scoped design | Demonstrate a file-qualified selected model → effect → renderer/helper relationship, plus a supported activation/retrigger path for that exact effect. Thirty-two models and 35 components sharing a file, or a line renderer elsewhere, do not supply that join. If a renderer cannot retrigger, record unsupported instead of toggling it. |
| Prove benefit **and** retained behavior | First event vs repeated events; old visual completion after effect swap, reused reference and scene teardown. A late cleanup cannot end a newer visual lease. Pass requires a rendered streak outcome, not just a hook, flash, audio or boolean activation. Controls: unrelated effect unchanged; no change in game actions. |
| Reject, split, or stop | Without a renderer join, adding a new streak is a *new feature*, not repairing a proven original defect. With verified renderer but no view evidence, label runtime unknown; no new model/asset fetch or force-enable. |

### DEATH · Death bug (select one symptom and mode)

| Decision point | Requirement |
|---|---|
| Discriminate on baseline | Distinguish death cue, root motion after death, wrong lethal-hit attribution and later retained-life damage. Identify bot vs player and match/run state. These are separate proposed changes, not one package. |
| What is eligible for a narrowly scoped design | TDM duplicate-hit candidate c342c3e preserves lethal attribution in admitted fixtures but still intervenes for ended/unknown timed state. HOLD this revision. Any later design must positively establish an active ordinary timed match, current actor and ownership before filtering; unknown stays stock. For motion, seek evidence of root motion, not just a death clip. |
| Prove benefit **and** retained behavior | First lethal event retains stock score/notice/animation and legitimate retirement; subsequent late input cannot reattribute in intended scope. Exact prior 12 timed-end/unknown counterexamples plus wrong manager/life and healthy control must match original behavior. Validate unrelated actor and team result; a same-slot lookalike is not a life boundary. |
| Reject, split, or stop | An active-match touch at end/unknown, a lost retirement/score, or confused player/AI death is a stop. Do not reuse this candidate to answer missing despawn or movement. No current package. |

### SPAWN · Spawn bug (separate timing, location and identity)

| Decision point | Requirement |
|---|---|
| Discriminate on baseline | First distinguish ordinary TDM no/duplicate/late replacement vs Elimination next-round reset vs FFA/melee reuse. Capture round/result time relationship and whether a bot merely appeared. For an FFA location complaint identify eligible marker set, not apparent scene count. |
| What is eligible for a narrowly scoped design | TDM result-only f3e94fe has conditional original/host evidence with intended no-changes while running. A gated replacement is not proof of successful retirement/readiness; the previous binder observer cannot prove births. FFA last-marker issue (count >1; exclusive bound) is independent: it explains one selection never chosen, not a missing actor. |
| Prove benefit **and** retained behavior | Running TDM: normal retirement and expected one distinct ready life; ended ordinary TDM: no new individual replacement **but retirement and scoring still complete**. Intermediate and final Elimination are separate no-individual-replacement controls. The end latch alone is not a mode identifier; preserve Elimination’s survivor debit and intermediate round reset. A result latch is not completed scene exit or delivered reward. FFA location-only: legal indices/eligible locations, including last and singleton; unchanged count, health and alive survivors. No pointer/skin-count shortcut. |
| Reject, split, or stop | If only a delayed disappearance was seen, do not suppress spawns. Lifecycle authority and pending/committed status must survive duplicates; unknown teardown is not evidence of readiness. Do not change spawn rates. |

### TOUCH · Player movement: simultaneous touch

| Decision point | Requirement |
|---|---|
| Discriminate on baseline | On the installed variant try stick and look separately then together, each press order, lift only one. Note exactly which stops when. Existing 64 histories establish the control contract, *not* that a phone sent two events to the same pad. |
| What is eligible for a narrowly scoped design | Preserve independent ownership for separate controls. Resolve hit receiver and actual pointer/contact generation before selecting a per-widget repair; distinguish merged touch routing from input sampling after release. A global lock, timers, or a single ID cannot validate a reused pointer or stale event. |
| Prove benefit **and** retained behavior | Stick+look and button+look work both orders; either release preserves the other action and single-touch sensitivity. Same pad: second down must not corrupt first drag baseline; define a deliberate release/handoff policy. Canceled/disabled/rebound views, lost release, reentry, stale release vs newly reused ID require controls. |
| Reject, split, or stop | No timeout can distinguish a still-held stationary finger from a lost release. Require trustworthy complete contact-state or explicit lifecycle cancellation before clearing it. Two OS contact traces prove only OS recognition, not Unity receiver or avatar movement. If the widgets are distinct and both emit correct events, investigate downstream consumption; don't patch the widgets or avatar speed on that evidence. |

## Two acceptance traps that span all four repair models

- **A token invalidated is not a resource freed.** Preventing an old route/visual/life callback from mutating the new owner does not prove old work finished. The old operation must still settle its own release, retirement, or bookkeeping exactly once where applicable. Otherwise “nothing acted on the new owner” passes while cleanup or progress is broken. Require the subsequent legitimate action to succeed, not just absence of a stale action. A legitimate score/retirement in an old round must not be applied to the current round; if original ledger authority is unknown, hold the change, not the original game.
- **Same request or pointer is not the same owner, contact, or frame.** Two widgets may hold different valid contacts, visual leases may reuse an object, a retained FFA actor may acquire a new life, and two identically named timers may belong to different components. Explicit release/cancel receipts, generation scope and a new-positive control matter. A visible return or a stationary bot does not demonstrate this hidden ownership. Unknown renderer capabilities or dispatcher behavior must not be silently replaced by assumptions.

These are design acceptance rules, not capabilities known to exist. See [team motor order](TEAM_NAVIGATION_MOTOR_ORDER_2026-12-31.md), [wait scheduling](TEAM_DECISION_CALLBACK_2026-12-31.md), [retained-life counterexamples](ORIGINAL_BOT_LIFETIME_DEEP_AUDIT_2026-12-31.md), [visual binding limits](ORIGINAL_BOT_VISUAL_BINDING_COVERAGE_2026-12-31.md), and [multitouch behavior](ORIGINAL_PLAYER_MULTITOUCH_OWNERSHIP_2026-12-31.md). No new result from the earlier unfinished perception pass is used.

## Why not combine fixes?

- **No change / normal observation:** correct starting point. No risk to the working install. It distinguishes symptoms, not hidden causes.
- **Passive observation (only if later needed and separately approved):** use the minimum missing owner/order fact. Prefer existing evidence; add no instrumentation just to repeat a known host case. Never treat observing a branch as changing visible gameplay.
- **One reversible change:** for a future candidate, A = named normal control, B = same baseline plus exactly one logical change (several coupled sites only if a single invariant requires them). Scope mode, map or scene if relevant, user input and observation window. Compare the nominated symptom, a valid positive action, an unrelated actor/control and a non-applicable mode/lifecycle path. Report opportunities and failures rather than “played fine.” A single observed occurrence can classify a symptom, not establish that an intermittent one is eliminated. Set an exposure criterion *before* the paired trial (eligible retirements, repeat effects, or paired gesture sequences) and report actual eligible observations and unknowns. If a cause cannot be isolated, withhold symptom attribution.
- **Combined changes:** only after each isolated delta independently meets its own positive and negative gates. For interacting A+B, require control, A only, B only, A+B in equivalent scopes. Test old completion exactly at the transition and legitimate post-transition action. Compare declared allocations and dependencies, not just changed-byte lengths. A missing single-change control means the combined result is not attributable; keep integration paused.

## Release, rollback and escalation boundary

Only if implementation is later requested: reserve the untouched original, normal control and its verification record separately. Identify whether an in-place return to the *same signed normal control* is actually possible without destroying saves, signing identity or relying on a forbidden downgrade. A backup file alone is not verified rollback. In particular, the previously assumed local signed-control filename was reported missing; do not count it as available. Re-establish availability of a known signed control or leave the trial blocked. If this cannot be established, a device trial is **blocked**, not “reversible.” Use the documented [owner-local workflow](TERMUX_APK_UPDATE_WORKFLOW.md): small authored tooling, owner local original, a fresh output and normal signer/identity and payload verification. No GitHub Actions build, uploaded game, shared keystore/password, forced reinstall, downgrade or uninstall. Refuse unresolved source, signer, version, unknown preconditions or unexpected payload differences. No steps here were performed.

**Stop at the first contrary result:** crash, surprise actor/score/visual change, lost ordinary movement or independent touch, missing legitimate retirement/respawn, unknown scope admitting a change, or partial effect that cannot be attributed. Preserve only necessary receipts and return to a *known, safe* baseline if already approved and possible. Otherwise stop and obtain the owner's decision; do not replace a working app or save to get evidence. An unfavorable or missing result is itself valuable; label it rather than silently relaxing a test.

## Record one decision, not just another test count

For each future decision: exact build/variant and mode; symptom and whether it actually had an opportunity to occur; **one** expected difference; preserved positive/negative control; evidence class; prior and new outcome; what changed or stayed unknown; link the immutable report. Store “?” for unknown; keep missing and disproven separate. Close only that scoped symptom. The [decision-rule receipt](../evidence/manifests/REPAIR_ACCEPTANCE_DECISIONS_2026-12-31.json) records synthetic checks of this rubric alone. It is not a gameplay test, an Android result, or authorization to act.

**Completion of this lane:** acceptance and rollback design documented; **no gameplay fix released**. All six owner-reported issues remain open.
