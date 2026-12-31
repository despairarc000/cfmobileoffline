# Compare death and respawn repair contracts before writing code

**Verdict: retain separate actor-life, callback-operation and manager-disposition authorities. Reject a single “dead ⇒ stop everything” switch.** The most important design boundary is preserving legitimate retirement and bookkeeping while preventing a delayed event from editing another life or the next round. This is an executable **synthetic contract comparison**, not a gameplay implementation, not an ARM replay, not proof of a working repair.

Baseline `51a41dcc55da7bf47c667f709b98431b851a233e`; original owner APK `96bbd6f3…e5209`, prior documentation only. [Team lifetime/scheduler census](TEAM_LIFETIME_SCHEDULER_OWNERSHIP_2026-12-31.md) distinguishes same-name timers and coroutine owners; [original match lifecycle atlas](ORIGINAL_MATCH_LIFECYCLE_ATLAS_2026-12-31.md) distinguishes manager paths; [retained life audit](ORIGINAL_BOT_LIFETIME_DEEP_AUDIT_2026-12-31.md) already demonstrated conditional FFA and melee old callbacks; [cross-mode oracles](CROSS_MODE_STATE_OWNERSHIP_ORACLES_2026-12-31.md) establishes what observations distinguish models. The prior team [death candidate](https://github.com/despairarc000/cfmobileoffline/commit/c342c3e) is held after [QA](https://github.com/despairarc000/cfmobileoffline/commit/5d0a19a) disagreed on 12 ended/unknown scope cases, and [spawn candidate](https://github.com/despairarc000/cfmobileoffline/commit/f3e94fe) remains unshipped. No prior host cases rerun. No game modification, raw vendor content, APK, Android or live performance experiment.

> **Independent follow-up:** [feasibility and adapter review](CHARACTER_LIFETIME_CONTRACT_FEASIBILITY_2026-12-31.md) identifies unproven runtime authority and three additional synthetic interface gaps; no deployment is justified by the authored 1,312-case suite.

## Competing contracts and why they differ

| Contract | Problem it claims to solve | Counterpressure |
|---|---|---|
| Blanket dead gate | Stop work on death. | The native life/retirement owner has valid work after death; closing the gate also silences legitimate original retirement and old-life bookkeeping. |
| Slot-only or address-only identity | Reuse the identifiers already available. | An old callback may match a new occupant on the same slot or retained object address. Neither proves its ticket is pending rather than canceled or delivered. |
| Life-only gate | Disambiguate old and new actor lives. | A matching life alone does not authorize a manager operation, duplicate operation, wrong component, wrong rule, unknown evidence, or the old round. |
| Fixed elapsed wait | Assume a brief delay establishes cleanup/new-life readiness. | The engine's request, actual cleanup and health-ready evidence can be reordered or never arrive; a delay is neither necessary nor sufficient. |
| Role-separated contract | Preserve independent liabilities and reject stale generation, owner, ticket and manager writes. | More expensive to establish authority; model assumes trustworthy lifecycle observations, no usable live source for all required evidence yet. |

No global cancellation of a root or every coroutine is proposed. In Unity 2020.3 the script-instance and GameObject cancellation boundaries are different; prior audit documents this. A death presentation may also outlive a voluntary movement gate. The appropriate response to an unknown original event is **unresolved evidence and escalation**, not quietly suppressing original code or pretending the event completed.

## Minimal contract under study (logical, not engine field names)

- Actor life key: authenticated manager identity, round identity, slot, object, and birth occurrence. Proven incompatible objects/lives must not alias. A distinct birth reusing the entire supposedly unique key is ambiguous; a repeated report of the same bind is not birth or HP reset.
- Operation key: distinct callback/registration ticket, origin actor or manager-scope subject, invoking owner role, intended operation role, admitted receiver context, and state pending/canceled/delivered. Semantic role names stand for ownership proved outside this model: `behavior`, `lifeOwner`, `ledger`, `manager`. They **are not** class names or mappings executable in the original game. The model cannot authenticate roles from memory or callsites.
- For unique lifecycle obligations, also remember outcomes: a delivered ticket is not proven committed. A different ticket for the same obligation while the first outcome is unknown is **UNRESOLVED**. Confirmed completion rejects another disposition ticket. A known canceled ticket is never assumed delivered. Retry only after evidence reconciles the former outcome; a real retry/rollback mechanism remains outside this model.
- New-life disposition permission is separate from health, actor rendering, removal request and confirmed removal; **open / closed / unknown** in this model denotes an externally established disposition permission, **not raw TD.kes, TD.start, result-panel visibility or manager enable bits**.
- Distinguish initial actor closure, authored round control and actual terminal scene transition. A whole-round rollover belongs to a manager/round subject, not one selected dead actor. The candidate needs exact intermediate-round eligibility, independent of whether that actor has been removed. A terminal round is not a roster reset.
- Original scores, presentation, counters, activation and destruction are **observations**, not values fabricated by the comparison. Keep the original event stream intact, including duplicate notices; a repeated receipt and a genuine repeated mutation need different proof.

For a delayed actor-local retirement ticket, closed replacement permission does not make the genuine original retirement invalid. It remains eligible if its original receiver and owner are authenticated and no confirmed destruction/rebind invalidates its authority. Do not use a late actor callback to mutate a new life. Bookkeeping into an old shared ledger after a manager/round change is unresolved until actual ledger binding is proved. Nothing here authorizes rewriting original scoring or canceling legitimate engine code.

## Mode-specific expectations (prospective acceptance, not a claimed run)

| Mode | Distinct original owner path | Evidence to distinguish valid continuation from stale work |
|---|---|---|
| Team Deathmatch (sa1) | AIHP death/retirement; TD individual replacement. | Original retirement accepted; original removal **request** can precede new bind before engine removal is separately confirmed. New actor separately authenticated and healthy; only one correct-slot manager disposition per authorized original life. |
| Elimination (sa7) | AIHP death/retirement; TD survivor accounting and whole-round progression. | No individual successor for a death. Applicable survivor debit remains distinct from result and whole-round reset. Intermediate round needs independently authorized rollover; terminal does not. Neither the manager nor round operation belongs to GRais. |
| Free-for-all (sa8) | GR/grAI same-object retirement/reactivation. | Repeated object address allowed, but original life must become closed and new birth occurrence separately authenticated. A prior-life completion is neither a current-life reset nor permission to mutate retained object fields. |
| Melee (sa4) | dz/dai and AIHPs retained reactivation. | Same logical separation; actual contact and health ownership differ from FFA. Do not import an old contact or operation into a fresh life merely because object address/life slot is stable. |

In other modes, the same questions are useful, not the same controller/field/operation schema.

## Reproducible synthetic comparison

[Fixture runner](https://github.com/despairarc000/cfmobileoffline/blob/f31f64d20cd015c2d9758bf65c93b995481f5cd5/knowledge-system/evidence/diagnostics/compare_character_lifetime_contracts_2026_12_31.cjs) needs only Node.js. Run from a checkout of the pinned research commit `f31f64d20cd015c2d9758bf65c93b995481f5cd5` (the docs-only main need not contain the runner):

```sh
node knowledge-system/evidence/diagnostics/compare_character_lifetime_contracts_2026_12_31.cjs
```

[Complete receipt](../evidence/manifests/CHARACTER_LIFETIME_REPAIR_CONTRACT_COMPARISON_2026-12-31.json). V8 evaluated the script; the runner asserts reference agreement and that every simplified control differs on at least one case. These six candidates consume the same **synthetic observation stream**, which is deliberately independent of the simulated decisions. Role-separated output is checked against explicit fixture oracles (permutation rank or independently authored expected result). All alternative shortcuts are deliberately weakened in their disputed domain and reuse the reference logic elsewhere; this is a **counterexample suite**, not a measured comparison of six actual implementations. No originals or engine inputs.

| Family | Scenarios | Probes per candidate | Distinction |
|---|---:|---:|---|
| Event ordering | 96 | 480 | All 24 orders of death, candidate work delivery, cancellation, end permission for each of 4 modes. Positive unrelated-actor and valid retirement/bookkeeping witnesses. |
| Aliasing | 64 | 384 | Same/different address, slot, round and manager; old/new unrelated work and retirement. Some combinations are adversarial identity controls, not claimed stock behavior. |
| Disposition | 48 | 288 | Per mode open/closed/unknown permission, removal request present/absent, current/stale scope; replacement/debit/reactivation/rollover distinguished. |
| Readiness | 48 | 48 | Threshold proxy versus independently corroborated birth and health; unknown stays unresolved. |
| Edge cases | 4 | 44 | Wrong component, wrong ticket, wrong role, unauthenticated input, canceled original retirement, unrelated actor, request/removal distinction, terminal/manager-only rollover. |
| Cross-ticket unique disposition | 13 | 52 | First eligible; second distinct ticket while earlier outcome unknown; after committed receipt; wrong owner registration. |
| Full-key reuse | 4 | 16 | Duplicate birth observation cannot revive death; incompatible new birth with identical full key leaves identity unresolved. |
| **Total** | **277** | **1,312** | Counts are model probes, not gameplay trials. |

| Candidate | Match | Mismatch | Erroneous allow / reject / unknown |
|---|---:|---:|---:|
| Role-separated | 1,312 | 0 | 0 / 0 / 0 |
| Blanket dead gate | 862 | 450 | 0 / 450 / 0 |
| Slot-only | 1,220 | 92 | 88 / 4 / 0 |
| Address-only | 1,220 | 92 | 88 / 4 / 0 |
| Life-only | 716 | 596 | 542 / 4 / 50 |
| Fixed wait | 1,272 | 40 | 24 / 16 / 0 |

The immutable fixture original-event stream retained 204 observations (200 distinct, four intentionally repeated notices recorded as anomalies). This demonstrates the comparison did not hide its input notices. It **does not** establish correct native score totals, presentation timing, legitimate score idempotence or absence of duplicate native events.

Three decisive counterexamples:

1. An actor dies, the match's replacement permission closes, and the original retirement arrives. The blanket dead gate falsely rejects it; permitting the matching old-life retirement is independent of allowing a replacement.
2. A retained actor has a new authenticated birth at the same address and slot. An old callback passes slot/address-only comparisons; the same receiver cannot inherit prior-life operation authority. A conflicting reuse of the *full* logical key is also unresolved rather than a resurrection.
3. A unique, valid retirement/manager operation is delivered; the outcome has not yet been observed. A second ticket is not proof the first failed and is not authorized to repeat its action. Once commitment is observed, the distinct ticket cannot repeat that obligation. Conversely, lack of observation is not not-delivered evidence or reason to indiscriminately shut down original work.

## Risks and remaining prerequisites

This intentionally small model is **not** a total engine implementation. It has no real actor or manager token producer; no concurrent memory synchronization, durable storage, scheduling or Unity lifetimes; observer history is trusted and fixture sequencing is serial; the symbolic keys are assumed unambiguous strings; manager and round epochs must be non-reused and authenticated. An observed binding event is not itself proof of correct prefab, initialized HP or readiness; logs may be incomplete. Delivery outcome reconciliation, authorized retries, true duplicate death admission, actual manager ledger persistence and release/unwind behavior require separate proof. The state maps are bounded fixture memory, not a production long-running storage design.

Before considering any repair, establish the actual original component identity and authenticated life/round keys through an admitted observation, then obtain original event-by-event score/retirement/manager evidence. In particular:
- Capture old-life retirement/bookkeeping and original score/presentation independently; compare control and candidate even if actor visually stops.
- Demonstrate that closing one action owner would neither cancel nor skip the original retirement and that an unresolved old-ledger delivery cannot edit the new round.
- Compare actual ordinary TDM replacement, elimination non-final/terminal, and FFA/melee retained same-object reactivation against their own rules.
- Verify completed removal separately from Destroy request; verify a new binding and health/collider/motion readiness independently. Observe old unrelated actors and late callbacks, including duplicate receipt vs duplicate state effect, and mark unobserved/canceled/unknown distinctly.
- Never infer a working fix from these fixture counts. The held team candidate scope discrepancy and existing no-device gate remain unchanged.

Recommended next action is an independent adversarial review of this contract and source/Android evidence prerequisites, **not** building or patching the game.
