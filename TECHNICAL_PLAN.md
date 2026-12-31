# Technical plan: one fictional actor, closed-loop host reference

## Purpose
Demonstrate an AI's ability to learn which abstract cue it has observed, to remain mistaken rather than access hidden state, to reconsider when directly observed evidence changes, and to recover under an independently simulated action owner. This is NOT a game implementation or permission to exercise its binary.

## Starting evidence and review
- Original waypoint-arrival target-loss issue differs from ordinary transit-loss; see knowledge-system/vault/TEAM_BOT_BEHAVIOR_2026-12-31.md. The archived controlled instruction replay and the actual device observation are different evidence classes.
- The old authored Python policy `f17a878c57166f90724e1703099e5784933d0441` resets its progress clock on goal reconsideration, and its squad label may be chosen from a different observation revision than base action. Main's diary entry at `8790090` records the existing 4,320-case illustrative grid and additional counterexamples. Do not rerun those tests and report them as new.
- Consolidated six-lane design review: main at `bb316bc3d22ad399a2500f7cca6619a8ec2b24ed`. Need a temporal one-actor closed-loop reference, not additional disconnected static grids.

## Contract
1. External snapshot carries simulated monotonic time, fresh firsthand sight / verified miss / no check, individually stamped coarse hints with their original time, and explicitly granted route/surface pairs. No hidden target transform or implicit route connectivity.
2. Belief uses bounded per-origin hints and per-cue records. Genuine direct episodes, not frames, contribute to short-lived pattern expectation; only a fresh direct episode satisfies reaction readiness. Inspection completion is evidence of an empty cue only when the executor explicitly attests it on the matching surface.
3. Produce one authoritative intention (observe, notice, respond, watch, inspect, roam, recover); scores and times are illustrative host constants, not a proven game or player model. Gates first, stable tie, hold and persistence, expiry and urgency, progress and immutable deadline, bounded retry.
4. Sole serialized executor reserves a lease before returning an offer. Tokens include scene/round/actor/birth/ownership epoch/serial/channel; binding a new owner invalidates old eligibility but cannot itself release an active lease. Acceptance, measured progress, outcome and matching quiescent receipt are independent. Timeouts are not release. Stock handoff is explicitly gated and only a symbolic host transition.
5. Fixture environment has private truth. Its motion and receipts are separate from the policy; changes in hidden truth must not change output before permitted observations. No connection to game engines, assets, devices or network.

## Evaluation
- Closed loop: repeated blue cue, silent change, understandably wrong estimate, measured virtual route progress, inspected empty independent result, actual new cue visible, delayed response, return to independent activity.
- Counterfactual pairs: same observations and distinct hidden trajectories, compare every output before reveal and verify differing outputs when revealed. Compare continuous sight against distinct episodes.
- Delayed/deduplicated hints, no-check expiry, old-life/same-life re-enabled owner stamps, double claims, missing release, explicit quiet handoff, clock pauses, bounded stuck-goal recovery, slow cumulative progress at different sample rates, wrong floor rejection, and nonrepetitive visited cues.
- Record successful, failed, blocked, and unexercised outcomes separately. Do not infer Android speed from host timings.

## Stop conditions and limits
The branch's initial acceptance gate is a passing deterministic standard-library host suite plus reproducible receipt and trace. It is deliberately one actor, no shared combat model, no personalization, no real map, no native controller hooks, no integration, no claims of human likeness or fun. A real-game adapter would require independent observation and reliable owner receipts, not inferred field values. Standard repair, map qualification, device performance, perception limits, and real play remain unverified here.

## Red-team revision after 32fa7e2
The independent reviewer confirmed all 16 initial tests but exposed actual host-model defects missed by those tests. Correctness gates now precede any expansion:
- Require exact observer scope and direct track (scene/round/slot/birth); reject malformed or stale sensory samples without refreshing sight; permit at most one ordered sensor transition per simulated timestamp. Patterns belong to a target lifetime, not an actor slot or global cue.
- A shared serialized executor grants one claimant capability per live owner scope. A duplicate Policy cannot alter an existing lease, relay its receipts, claim stock, or kill its owner. Life termination is recorded at executor authority; reincarnation requires an explicit monotonic birth bind. Denied stock requests do nothing. A successful handoff still needs matching quiet release.
- Route completion on a wrong surface is a failed outcome, even if it establishes quiescence. An exhausted urgent action reports `blocked_urgent`, admits only a symbolic observe fallback, and can attempt recovery again after the urgent condition genuinely clears. Never fabricate a usable action or ownership grant.
- Continuous fresh hints at one cue cannot restart its initial watch window. Keep explicit source/time/revision for each inspect offer. A later-delivered receipt cannot consume future evidence. A later report or direct observation can support a new inspection. The rotor traverses verified candidates without requiring an unbounded visited cache; no synthetic connectivity.
- Independently reproduce each finding. Keep the original fixture, counterfactual controls and ownership tests, amending their asserted contracts for the newly mandatory scope/claim stamps. Validate on Python host only, document both successful and blocked outcomes. Do not infer native behavior, controller repair, physical-device performance, or human-like tactics from the revised model.

## Follow-up retry-liveness review after 99bde8b
The evaluator reran all 29 methods and confirmed the 13 repairs. A new counterexample revealed two failed responses could permanently prevent response at the same cue, even after a different target generation was genuinely observed. Scope the retry budget to a validated encounter revision: a newly observed target lifetime or direct return after an explicit miss and a separated interval. Neither continuous samples nor temporary no-check expiry may refresh the budget. Keep the illustrative two-failure bound per eligible response/notice goal in that encounter. Report `blocked_encounter` once exhausted, with only the abstract fallback eligible. An old encounter's active lease drains; stale evidence/outcomes cannot contaminate a new revision. Preserve the exact synthetic closed-loop trace and all previous regression invariants. Other hypothetical edge cases belong to later bounded review, not broad redesign.
