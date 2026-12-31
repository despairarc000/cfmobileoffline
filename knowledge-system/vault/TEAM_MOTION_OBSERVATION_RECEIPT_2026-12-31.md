# TDM motion QA: minimal read-only observation receipt and acceptance oracle

**Proposed game QA data contract, not implemented telemetry.** This narrows the existing [original state-ownership finding](TEAM_STATE_OWNERSHIP_2026-12-31.md) and [native feasibility NO-GO](https://github.com/despairarc000/cfmobileoffline/blob/9cb8e9c74d88fbe4cbb0464b52a744bbcb634290/knowledge-system/vault/TEAM_STATE_OWNERSHIP_ORIGINAL_FEASIBILITY_2026-12-31.md): the same stored values do not establish the same admitted callback, movement command, pending wait or visible pose. We need honest, separately scoped observations, not more original-code fixtures supplying imaginary engine outcomes. This proposal acquires no game data, implements no instrumentation or APK/native change, and does not ask the owner to run telemetry.

## 1. Common envelope and evidence authority

Use the common lifetime vocabulary: scope = exact build, sceneEpoch, managerEpoch, roundEpoch, mode, rule; actor life = scoped side/slot and independently authenticated birthEpoch. A runtime object reference is a **separate** field, not a birth identifier. This lane requires ordinary TDM `sa1`, `TD.jm=false`; never use these semantics for another mode. Distinct owner component roles: GRais decision, NavMeshAgent request/result, Animator request/sample, GRais waypoint scheduler. AIHP or TD result/retirement callbacks are separate source authorities.

A real receipt would have its own source/tier, accountable provenance, independently confirmed identity and coverage claims. Evidence tiers:

| Tier | Permitted claim |
|---|---|
| Ordinary play observation | Visible world-relative displacement or animation appearance if visible, observed mode/build description with uncertainty. Cannot infer admitted GRais callback, current route token, confirmed engine application or exact actor life. |
| Exact static/original-derived metadata | Qualified original declarations, fields, call sites, potential request paths. Cannot establish runtime actor identity, current animation, actual command delivery or completion. |
| Original host execution or synthetic fixture | Exact scoped host trace or supplied mock/model values, according to actual inputs. Cannot be silently promoted to Android/live behavior. |
| Independently authenticated original-device event record | Only its observed qualified event(s), source ordering/coverage and outcome. A missing/untrusted channel remains unknown; cross-source causality requires a separate verified origin link. No such record exists here. |

The authored checker explicitly accepts **synthetic fixture authority only**, and refuses a changed tier label pretending to be device proof. These are future record fields; the producer must establish the authority and evidence, not declare it by writing `qualified` in JSON.

## 2. Minimum record layout

The receipt covers one independently identified scoped callback/observation window. Preserve uncertainty; unavailable data uses explicit `UNKNOWN`/null, never fabricated zero, false, prior value or pointer match. Source-specific keys prevent similarly named callbacks from different components being mistaken for one another.

| Field | Required semantics |
|---|---|
| `scope` | `{build,sceneEpoch,managerEpoch,roundEpoch,mode,rule}` tied to observed exact original variant, authoritative current manager/rule and scene/round. A menu label or filename alone is not such proof. |
| `life` | `{side,slot,birthEpoch,objectRef}` with distinct current-life binding evidence. Actor pointer or slot can recur. The real format must state separate provenance for birth and engine object membership. |
| `owners` | Exact component identities for controller, motor, animator and scheduler. Do not confuse GRais.s1, AIHP.s1 or distinct Updates registrations. |
| `route` | `{generation,goalRef}` representing an independently established route issue, not just geometric marker or mus pointer. Unknown route ownership cannot authorize arrival/completion for the current route. |
| `callback` | Distinct admitted-or-skipped callback occurrence id, not raw frame count (or frame modulo) or a previously retained result. |
| `tier,authority` | Provenance of observation and each authority assertion. The synthetic code models the qualification but does not authenticate future evidence. |
| `coverage[]` | Per-source `{source,first,last,closed,lost,authority}`: a known closed interval, each assigned source-local sequence present once, preserved in order with loss known zero, and independently proven producer/scope. Explicit close and complete coverage across all relevant sites needed for a legitimate negative. Sequence allocated at observation boundary **before loss/filtering**, not after collecting selected events. A restated sequence whose gaps were tidied is not coverage. |
| `events[]` | `id,source,seq,kind,scope,life,owner,route,callback` with repeated exact scope keys or independently verified reference to them. For requests specify target component `sink`, unique `operation` and value. For actual result specify owner, operation, status, proof, exact originating scope/life/route/callback/request and verified causal `after` reference. |

For this narrow same-scope oracle, foreign life/route/rule/manager event cannot become evidence of the current scoped outcome. Preserve it in its actual context if independently established elsewhere. Do not discard real old-scope events from a raw archive. A full cross-life causal ledger belongs to the lifecycle lane rather than this single-window checker.

### Event vocabulary and ownership

- **Decision source:** `admission` (admitted/skipped) → actual motor, animation, route or waiter requests → `callback-close`. Every source-local relevant command event must be captured; no post-state reconstruction. Request identity is preserved even when it repeats the same value. A skipped admission with commands in the same claimed scoped callback is contradictory; not evidence of either valid path.
- **Engine acknowledgment source:** `motor-ack`, `anim-ack` status accepted/rejected/partial/applied where meaning is independently measured; `route-result` arrived/unreachable/aborted only with exact originating route evidence. Accepted is not applied, applied is not displacement/visible clip, and no result is not a rejection.
- **Scheduler source:** `wait-terminal` completed/canceled/no-start with exact issuer, operation and independently authenticated terminal outcome. Deadline, Dispose label, local wait flag or silence cannot be terminal proof. Exact-current completion and old operation retirement are distinct; a closed no-request callback says nothing about previously pending work.
- **Motion source:** two verified same scoped motor-owner position samples in the same spatial coordinate frame/units and reliable shared clock with positive interval. Report net displacement (endpoint distance) and interval. Zero endpoint difference is not continuous stillness; neither pair proves causality of a command. Camera movement, actor swap and unknown coordinate frame invalidate that conclusion.
- **Pose source:** distinct direct state/pose sample, owner and sample time. A scalar Animator setter, trigger or returned success does not supply sampled actual animation. Actual visible pose/clip must have its own observation evidence.

Sequence counters are **source-local** and are not comparable across sources (e.g. scheduler seq2 may have been caused by decision seq5). Causal relation to exact request is explicitly proven, never inferred from timestamps or fabricated higher sequence. If events are out of order **within** a claimed producer window, missing, inconsistent or from a different scope, the relevant result is UNKNOWN. The strict oracle refuses rather than sorting away loss/reorder. Partial data can retain independent qualified claims in other sources, not certify a missing domain.

## 3. Read-only acceptance rules

The receipt must keep evidence sufficiency separate from gameplay outcome. In the checker PASS means a syntactically supported scoped **evidence record**, not a game that behaves correctly; INCONCLUSIVE means missing/conflicting quality; INVALID means malformed/ambiguous record identity; individual result UNEXERCISED means no matching request in a closed current callback, not no old pending actor work. A recorded rejected/partial/aborted result can itself be genuine supported evidence, never by itself a failed-or-fixed implementation verdict. A separate behavioral claim FAIL would require a specified expected original invariant and actual contradictory qualified observation; this checker does not score gameplay.

| Evidence question | Sufficient requirement | Otherwise |
|---|---|---|
| Was this decision admitted? | Complete correctly ordered admission/body/close and same controller/callback/scope. | UNKNOWN; no command inference from stored snapshot. |
| Was a new speed / Animator / route / wait request issued? | Positive operation record in fully qualified decision window; separate value/target. For no-request, proven complete closed window with no such event. | UNKNOWN, not zero/false. |
| Did this requested operation terminate or apply? | One unambiguous independently proven matching exact operation result and verified causal link, right component and scope. | UNKNOWN; orphan/duplicate ticket receipts not used. A partial acknowledgement remains PARTIAL. |
| Did the actor actually move? | Same-world verified pair and interval with measured net displacement. | UNKNOWN (not inferred from motor request or acceptance). No continuous stillness proof merely from equal endpoints. |
| What actual pose was sampled? | Separate direct qualified pose observation. | UNKNOWN, regardless of Animator request or applied acknowledgment. |
| Can a movement request be credited with caused motion/pose? | Further original/game-specific causal evidence, not merely same scoped sample. | NOT_ESTABLISHED. |

Exact original seam context is already recorded in [team callback audit](TEAM_DECISION_CALLBACK_2026-12-31.md), [motor audit](TEAM_NAVIGATION_MOTOR_ORDER_2026-12-31.md), [scheduler owner census](TEAM_LIFETIME_SCHEDULER_OWNERSHIP_2026-12-31.md), [state matrix](TEAM_STATE_OWNERSHIP_2026-12-31.md). The GRais.Updates admission/skip, enabled/link precondition, agent request, later lus run intent, and distinct s1 request vs terminal are **different** evidence opportunities; none currently provides verified live producer coverage, scope/operation authority or actual motion/pose acknowledgment. No native code or instrumentation is designed here.

## 4. Authored synthetic evidence-classification challenge

[Machine receipt](../evidence/manifests/TEAM_MOTION_OBSERVATION_ORACLE_2026-12-31.json). The isolated JavaScript checker at [the pinned design branch](https://github.com/despairarc000/cfmobileoffline/blob/cb58f2c191acf88665a0883553cdb4cee473e58d/research-models/team_motion_observation_oracle.js) remains branch-only; it has no dependencies, actual telemetry collection, file access or game interface. Executed in V8 over authored events.

**24/24 named classification cases pass.** The nominal fixture has a positively qualified admission and four distinct requests, separate motor accepted/animation applied/route-arrived/wait-completed receipts, independently sampled displacement and pose. Receipt PASS does not assert that any of these events happened in the game. The tests include:

| Discriminating negative/control | Oracle must produce |
|---|---|
| Dropped command, within-source reorder, open coverage, declared loss | UNKNOWN on affected evidence lane, not “no request” or “no wait.” |
| Wrong receiver birth/rule/owner or prior-route origin, incorrect causal parent, mismatched source role | UNKNOWN for improperly correlated operation or scope. |
| Global cross-source delivery rearrangement with correct source-local order and explicit origin | Same qualified result; cross-source numbers are not one clock. |
| Duplicate event ID; duplicate terminal record on same ticket; orphan claimed current-callback result | INVALID or INCONCLUSIVE according to ambiguity; no fabricated terminal. |
| Complete skipped callback, and skip contradicted by command events | No newly issued current-callback request only in complete legitimate skip; UNKNOWN for contradiction. |
| Motor accepted but motion sample missing; animation applied but pose missing or setter-only | Command evidence retained, actual outcome UNKNOWN. |
| Equal position endpoints; cross-coordinate-frame endpoint | Net zero does not prove continuous stop; incomparable frame UNKNOWN. |
| Partial engine acknowledgment or timeout-only terminal | Partial recorded as such, no causal motion inference; timeout does not terminate reservation. |
| Relabel fixture as device | Refused; all actual claims UNKNOWN. |

This is a thin fail-closed classifier for prescribed trusted synthetic inputs, not a complete production schema validator, data acquisition plan, proof of engine support, or proof that producers can emit complete records. **No original-native or Android trials.** Do not repeat already completed host cases under nominal inputs to fill actual event gaps.

## Stop condition

The exact feasibility blockers are unchanged: authentic current build/mode/scene/round/life binding, complete source-local command coverage, origin-qualified stable operation identity and terminal/acknowledgment evidence, actual position/pose measurement. Ordinary visible observation (e.g. the [existing single-match card](OWNER_SINGLE_MATCH_OBSERVATION_CARD_2026-12-31.md)) may narrow symptoms but cannot establish internal authority. Use available authorized evidence only; if a channel is unavailable, preserve UNKNOWN and leave repair gate blocked rather than requiring more owner work.
