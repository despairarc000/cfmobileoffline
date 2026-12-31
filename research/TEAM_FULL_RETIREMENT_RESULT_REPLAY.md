# Full original team retirement iterator: timed-result guard

**Original-instruction host verification; device/release HOLD.** This closes one specific missing replay, not the reported general spawn bug. No package or original native changes. [Earlier narrowed guard](https://github.com/despairarc000/cfmobileoffline/blob/f3e94fe119c63a3f72dfd44dc4bb66cc9f342f49/implementation/spawn_manifest.json) and [independent 5d0a19a QA](https://github.com/despairarc000/cfmobileoffline/blob/5d0a19a9c1b9dad053cc4f140f4e66fdf58daaa6/implementation/CANDIDATE_QA.md) already cover the exact late call prefixes and candidate predicate. The new test does not count those earlier 1,024 comparisons again.

## Newly exercised

Replay complete original AIHP.s1.MoveNext initial-entry and resume, then invoke the completed iterator again, for both logical sides and two load biases. Both stock and candidate use the original exact library and candidate authored manifest fingerprint, including both original entry digests.

Initial entry uses the supplied controller/health/TD objects and writes the original two statistic counters (+1 each), requests a three-scaled-second wait, sets iterator state 1 and returns true. Resume requests original Destroy before the late decision, forwards unchanged arguments to the **mocked** side-specific replacement callee or decrements original Elimination survivor count, sets terminal state −1 and returns false. Re-entering this terminal iterator does not repeat statistics, Destroy request or replacement request. Each comparison checks these actual encoded program paths in the fabricated world and the complete tracked state.

| Conditions | Pairs | Outcome |
|---|---:|---|
| Timed result flag set via exact original TD.jies two-instruction store before first entry | 4 | Candidate omitted only late individual replacement request |
| Same original timed latch store while fixture suspended between original calls | 4 | Same |
| Flag set at mock Destroy return | 4 | Same; **injected control**, not actual TD callback observed |
| Running ordinary team match | 4 | Identical stock requests |
| Unknown 2 / 255 result encodings | 8 | Identical stock requests |
| Elimination fixture with `jm=true`, selector 7, same result flag | 4 | Identical stock survivor-counter decrement, no individual replacement |
| Current singleton changes to distinct supplied TD before resume | 4 | Identical stock late request to cached original TD (not suppression) |

**Total 32 stock/candidate pairs / 64 trajectories.** Twelve admitted omissions preserve the prior Destroy request and both ledger updates. Twenty controls retain stock outcome. A resulting request can still be delayed, stale or rejected by the actual game; this test isolates the candidate's call-transfer choice, not final spawn admission. Current-singleton mismatch preserves stock intentionally, not proof that foreign-manager spawn is safe.

This test executes original method instructions through their encoded return, including state selection and the original Destroy call site; the callee, component/tag lookups, allocation, wait construction, GameObject return and both replacement methods are deliberately bounded stand-ins. The actual engine wait duration, coroutine delivery, destruction, result admission scheduling, actor generation/round, native unwind, replacement body/creation and Android runtime are **not** exercised. The original latch store is not the whole result method. No inference about live late request frequency or actual reported spawn symptom.

## Reproduction

Python 3.12.16 and Unicorn 2.1.4. Exact source-native input retrieved only from the existing project evidence branch `b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f`, verified 16,776,768 bytes / SHA-256 `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`. Existing authored manifest `f3e94fe119c63a3f72dfd44dc4bb66cc9f342f49:implementation/spawn_manifest.json` has SHA-256 `7cf5a0a9e13c3874d43088305f3a1dcd15f44dff60746590746393841f7fbdf6`. No complete APK or phone task.

```sh
python3 -B implementation/replay_full_retirement.py /path/to/exact/native /path/to/pinned/spawn_manifest.json
```

[Read-only replay](../implementation/replay_full_retirement.py) · [Receipt](../evidence/receipts/TEAM_FULL_RETIREMENT_RESULT_HOST.json)

Keep the guard and its isolation gates, do not merge into the stationary variant. Source/host coverage now includes the actual iterator chronology rather than only assumed arrival at the late call. Actual normal-speed device baseline and genuine result-transition/late callback observation remain separate requirements; no release is admitted by the tests alone.
