# Visual pulse ownership: compare model contracts before any game change

**A stale delayed visual cleanup can be harmless or can suppress a different visible event depending on its exact owner.** A model that captures only an object reference is insufficient even when that reference is correct. A model that qualifies its logical life, binding and event can reject stale completions, but it still needs an independently supported way to produce an actual visible pulse. This is an exploration of *fictional presentation feedback* using invented event data, not an implementation, actual renderer test or diagnosis of the owner's missing streak.

## Existing evidence and unresolved scope

The [original visual event audit](ORIGINAL_BOT_VISUAL_EVENT_AUDIT_2026-12-31.md) at source `580fdba270aee6f234b91921239b034fa3cfcc0e` established repeated `SetActive(true)` requests and cleanup windows which re-read the current reference. Its host comparison contained 24 enable requests but eight mock boolean activation transitions; that result did **not** simulate Unity's particle, line or draw behavior. The subsequent [binding coverage](ORIGINAL_BOT_VISUAL_BINDING_COVERAGE_2026-12-31.md) at source `f8731bdd7c610a102918daf7bc83779ff4aa8616` identified 32 candidate model roots, 35 same-file component records and one checked static hand attachment, but did not join the selected item to its visual effect and renderer. A missing trail in the game is still unverified as an ownership, rendering, visibility, or retrigger fault. No original native instructions or owner assets were read or replayed in this analysis.

Source archive for this context is original owner APK `96bbd6f3…e5209`. Prior [verification contracts](ORIGINAL_STATE_OWNERSHIP_AND_VERIFICATION_CONTRACTS_2026-12-31.md) require mode/scene, actor and life identification independently. The synthetic model presumes an ordered, authorized source and known binding; it does not supply that source.

## Four intentionally distinct alternatives

| Model | Abstract behavior | Weakness/prerequisite |
|---|---|---|
| Current-reference boolean | Enable existing target; a delayed completion reads current reference and disables. Active-to-active enable is a no-op in this toy. | Can disable a different target after rebinding, or an overlapping newer event even on the same target. This is only a scoped analogy to two prior window observations, **not a full model of stock Unity**. |
| Captured-reference boolean | Completion remembers the original visual target; no forced retrigger. | Fixes reference change to a distinct object in the fixture, but not shared/reused reference or overlapping event. Existing `active` does not guarantee a fresh pulse. |
| Qualified latest pulse | Exclusive target lease; one current visual event per binding. Reject unqualified/stale request and completion, monotonically admitted event serial, explicit newer binding or closure. A verified restart-capable adapter is a precondition for a fresh start command on an already active target. | Can supersede an older overlapping pulse; re-trigger capability, exclusivity and monotonic identity must be independently established. Edge-only adapter does **not** promise repeated pulses; refuse unsupported retrigger, don't toggle. |
| Isolated pulse instances | Distinct synthetic lease for each admitted visual event, same identity requirements, explicit verified isolation; finite capacity. | May preserve independent overlapping presentation but requires actual isolated resources and cleanup. The toy capacity of two is illustrative, not a recommendation or Unity memory estimate. When full, decline; do not silently reuse another active instance. |

Both qualified policies retain a logical actor, life, binding generation, resolved target and event serial. The fixture assigns increasing life/binding/serial values and trusted source context. Their necessity is demonstrated with cases where one dimension resets while others match. This is not a claim every application must use five fields; a trustworthy globally unique lease would encode equivalent authority. Bind/closure and completion are separate authenticated records. A reported cancellation is **not** proof of actual callback cancellation or renderer reset. Unknown adapter or unqualified binding evidence prevents admission; stale/duplicate requests do not generate an extra start. A start command is never a confirmed visible pulse. No rendering or real-time delivery is modeled.

## Executed synthetic comparisons

Tested the same 24 direct lifecycle scenarios for each of the four contracts, plus 659 old-event insertion sequences of length 1–3 per contract over five handoff/overlap histories. The invariant is that the inserted stale events cannot alter the control's active visual leases, number of start commands, or stated visibility. The fixture enumerates only the listed old event types; no sampling or live frequency estimate. Re-execution and a third evaluation of the committed script produced identical output.

| Model | Direct scenario obligations | Stale-event sequences leaving control unchanged |
|---|---:|---:|
| Current-reference boolean | 7/24 | 175/659 |
| Captured-reference boolean | 7/24 | 145/659 |
| Qualified latest pulse | 24/24 | 659/659 |
| Isolated pulse instances | 24/24 | 659/659 |

These obligations were chosen to reject stale/misbound events and distinguish fresh requests. The weak baseline models intentionally lack those checks; their failures are illustrative counterexamples, **not counts of defects in the original game**. The two boolean policies fail different cases, so capturing a reference is not a monotone improvement: capture can target the next occupant after reference reuse whereas current lookup for a closed actor may do nothing. Both failed a same-reference overlap test.

Four deliberately weakened latest-token comparisons all failed their targeted direct scenarios: omit event serial (older completion stops newer), omit binding generation (same object re-bound), omit life (same reference in a new life), omit actor (handoff to different owner). These are narrow falsifying witnesses, not an exhaustive proof of uniqueness. Event completion uses the resolved target as the lookup, so removing a redundant comparison of the stored target alone was not tested as an independent dimension.

Additional capability and lifetime controls:

- On an edge-only target, latest policy issued **one** start command and refused the unsupported second fresh command. Isolated policy declined the fixture entirely when isolation was not established. Visibility remained `unobserved`.
- Three consecutive supported requests in the restart fixture left latest policy with one active lease and three start commands; isolated policy admitted two separate leases and refused one capacity overflow. The toy does not tell us which engine action or asset is capable of either behavior.
- When the second event completed before the first, latest had no active lease; isolated retained the still-pending first lease. This is a semantic tradeoff, not a defect in either contract; if layered effects require independent persistence, latest-only is not equivalent.
- If the current visual owner closes, its registered modeled resources release; closing a distinct authorized owner does not clear another target. If there is only an unconfirmed cancellation notice or no completion arrives, active state remains until something establishes closure. No timer is inferred; eventual callback delivery or release is not guaranteed.

## Decision boundary, not an implementation choice

Start from the least intrusive **qualified latest-pulse contract** as an *evaluation lens* for a simple exclusively owned visual, not as a selected patch. Reject it as an equivalent presentation model if legitimate independent pulses overlap, or if no verified restart behavior exists. Treat isolated resources as another conditional possibility only when existing object/pool authority and lifecycle prove independence; no simulated capacity number establishes performance. No renderer should be added, replaced, toggled or re-triggered based on these fixtures.

The next evidence needs to answer exactly this: **what effect instance does the ordinary selected model actually request, does that object's renderer support the expected visible event, and which helper independently owns its end?** A qualified owner-local metadata record of that one model's typed component→effect reference, descendant/linked renderer/helper, active state and lifetime/ownership is necessary to compare the contracts. Existing runtime requests and file-level counts cannot establish that a streak is part of that effect. Store only class/reference/enable/ownership statuses, not meshes, audio or original media. Use already available ordinary observations if present: same model and framing, quiet first pulse vs repeats, separately note flash/streak/mark/origin. Do not require a new phone test. A transient visible pulse is not proof of a renderer's identity; missing pixels cannot distinguish no trail source, hidden effect, missed frames or premature stop. Keep both visual inaccuracy and the reported missing trail open.

## Reproduction

Only authored synthetic JS, no dependencies, no original asset or APK. Run the test-only comparator from this research branch's [pinned test-only comparator](https://github.com/despairarc000/cfmobileoffline/blob/c3e2241d5eea212e5ec3b0194428f2556ff7c4e0/knowledge-system/evidence/diagnostics/compare_synthetic_visual_pulses.js) using `node` (ordinary Node.js; it has no I/O, game or renderer calls). Actual evaluation here executed its `run()` twice in a JavaScript isolate and compared structured output; this is not a Node/Android execution claim. [Machine-readable receipt](../evidence/manifests/VISUAL_PULSE_CONTRACT_COMPARISON_2026-12-31.json). The checker stays off main; source is pinned at `c3e2241d5eea212e5ec3b0194428f2556ff7c4e0`. [Prior main baseline](https://github.com/despairarc000/cfmobileoffline/blob/51a41dcc55da7bf47c667f709b98431b851a233e/knowledge-system/vault/ORIGINAL_STATE_OWNERSHIP_AND_VERIFICATION_CONTRACTS_2026-12-31.md).
