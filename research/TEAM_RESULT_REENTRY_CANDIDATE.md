# TDM duplicate result admission: two isolated source candidates

**Decision: source/host verified; HOLD delivery. Prefer same-Update candidate as the first reviewable slice.** [Original result-path test 6c3e2a0](https://github.com/despairarc000/cfmobileoffline/blob/6c3e2a0296655c78639f1cd33c2b28126e4ddea0/research/TEAM_RESULT_REENTRY_HOST.md) executed the actual late score/re-entry paths. Here we generate two mutually exclusive source candidates and check those paths with the original ARM code on both sides, without modifying any game file.

## What each option changes

Both use an authored readback-verified A32 payload in a *provisional* RX+0x800…+0xA40 reservation. They must not coexist in one image. This interval overlaps the stationary diagnostic's declaration. Separate slot capacity is **not** executable placement or loader/unwind proof, nor authorization to compose with phase2, spawn or credit. See [manifest](../implementation/result_guard_manifest.json) and [generator](../implementation/result_guard.py).

- **Tail option** (384 bytes): change the original threshold-tail branch `TD.Update@0x4fa7b4` into a tail transfer to the guard. Exactly current owner, initialized metadata, ordinary timed selector 1, non-staged flags (jm/jiess/qings clear), kes exactly 1, first faction counter >=150 and nonzero native handle allow no new `jies` call. All nonmatching or unknown supplied states follow the original branch.
- **Same-Update option** (400 bytes): change only the original conditional timer call `TD.Update@0x4fa79c` to a same-condition call to an authored wrapper. It calls original `jies` exactly once; only if that returns *in the same invocation* and the same recognized conditions still hold, continue to the original return epilogue instead of immediately using the threshold tail. Otherwise follow the original post-call continuation. Threshold-only first admission and followups from later Update invocations are untouched. No new mutable global, allocation, timer, artificial score, action or game-engine call.

This does not claim successful rendering or scheduling merely because `jies` returned. It specifically prevents the second *request* in the same returned timer-triggered invocation. Scoring, death, original result-call decisions on first admission, post-wait persistence and scene choice remain stock. The original game can legitimately still deliver a qualifying death after result admission; both variants intentionally keep its score and ledger writes.

## Original-instruction comparison

Pinned the exact prior [result fixture](https://github.com/despairarc000/cfmobileoffline/blob/6c3e2a0296655c78639f1cd33c2b28126e4ddea0/research-models/team_result_reentry.py) and [lethal fixture](https://github.com/despairarc000/cfmobileoffline/tree/a9d7a338c69d4471f87d43f19c52a60f889b08f2/implementation). Reused the verified class from that authored result fixture instead of forking independent engine substitutions. All original bounded-window and changed site digests matched the archived owner's native hash identity/record; this archive-window run did not fetch or rehash the full native. Local CLI requires the exact full original native digest. Full original `TD.Update`, `jies`, `bujis.MoveNext`, and relevant death callbacks ran in Unicorn with the existing engine stubs. Payload exists only in host emulated memory.

**360 histories, 240 candidate-stock comparisons.** 15 scenario types × 2 biases × 2 side assignments × 2 supplied preference values; each history run unchanged, tail, same-Update. Initial timer/score admissions, unknown result flags, mode 7/8, wrong manager, unavailable metadata, cleanup/round gate and dead handle are separate controls. All tracked score counters, actor state, result latch and TD.Update return stack/callee-saved registers match stock in every comparison. The same expected behavior on distinct bases is a relocation test only, not Android ABI/unwind validation.

| Groups | Stock / tail / same-Update |
|---|---|
| 100 unchanged three-way groups, including first score threshold without elapsed timer and scope mismatch | Same original result-call sequence |
| 8 timer and first-faction threshold satisfied in the **same** Update | 2 / 1 / 1 requests; first sprite/audio, persisted score and scene arguments preserved |
| 4 initially timed, first faction reaches 150 via delayed death in a **later** Update | 2 / 1 / 2 requests; score still advances as stock; tail preserves first presentation request |
| 8 partial-admission counterexamples: latch already set but no completed result request in supplied state, score threshold triggers original fallback | 1 / 0 / 1 request |

### Why the tail solution is withheld

The original `TD.jies` writes kes **before** requesting result presentation/coroutine. The eighth-group injected pre-set latch with no prior result request is a deliberate counterexample to the claim that every kes=1 implies duplicate admission. The original threshold retry can supply the only result request in that state; tail option blocks it. We have not observed such a partially failed original admission in Android. Without authenticated previous request completion and manager/round scope, do not release the cross-frame tail guard. Removing every post-admission death or score update would hide this rather than fix admission.

Same-Update option preserves the original partial-latch retry and never blocks later-Update logic; it is much narrower, not a general repeated-result fix. Unknown flags route through stock. A valid result method return proves the call returned, not that a real Unity coroutine completed; a production adapter still needs scope and ABI/rollback review. The two options are intentionally not combined.

Scope beyond this correction remains unresolved: real result consumer activation/scene attachments, whether a later authorized settlement should use fixed or live score, identity of rendered sprite/audio/experience/payout, and whether repeated actual late updates are possible. No proposal to freeze all scores. Confirm presentation and settlement contract before extending the guard.

[Receipt](../evidence/receipts/TEAM_RESULT_REENTRY_CANDIDATE.json). Reproduction using Python/Unicorn/Capstone/Keystone already installed:
```sh
python3 -B implementation/test_result_guard.py /path/to/exact/native /path/to/a9d7a338/implementation /path/to/6c3e2a0/research-models/team_result_reentry.py
```
No original game bytes, install or APK are produced.
