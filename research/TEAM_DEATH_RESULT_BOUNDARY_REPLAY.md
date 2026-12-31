# Team Deathmatch death credit: the result boundary

**Verified in original ARM32 host replay; Android gameplay remains unverified.** No gameplay source was modified, no APK built and no game bytes are redistributed by this branch.

## What changed in the evidence

The previous [timed-result repair report](https://github.com/despairarc000/cfmobileoffline/blob/b646772d8004bd74cb5d9bfddc9b1895f3adb25e/knowledge-system/vault/TEAM_LETHAL_CREDIT_TIMED_END_SCOPE_REVISION_2026-12-31.md) had executed the revised wrapper but had not run the extended complete receiver/death/score host harness. We located the exact native input in the project's historical source-evidence tree. Replaying the pinned full test now closes that specific gap, not a device acceptance gate.

The unchanged [revised harness](https://github.com/despairarc000/cfmobileoffline/blob/a9d7a338c69d4471f87d43f19c52a60f889b08f2/implementation/test_lethal_hit_guard.py) passed **952 stock/candidate receiver comparisons** (376 intended changes, 576 preserved; includes 12 nonzero result-flag fallbacks and four matched active controls), **32 ordered pairs/64 trajectories**, and **12 mutant rejections**. Five original method/slice fingerprints, the original receiver entry location's expected bytes, the full native size and SHA-256 were checked by the harness before replay. Do not count the previous 936 comparisons as additional independent observations.

## New experiment: when does the later hit count?

This time the fixture **changes the result flag during the sequence**, rather than assigning one value to a whole match. It compares the game's original receiver and its isolated authored candidate under the same fabricated schedule and component state. `before_publish` means the later hit is delivered after the odd-frame death update and before the even-frame admission. `after_publish` means after the even-frame admission **and** separately delivered statistics-slice entry. No hit is inserted between coroutine request and pre-yield statistics; the real Unity scheduler is not modeled.

| Paired histories | Outcome |
|---:|---|
| 112 qualifying repeats before publication, result flag still zero when the repeat arrives | Original uses the later head/body designation; candidate preserves the first lethal hit. Setting the flag after the repeat but before publication does not undo that choice. |
| 96 repeats before publication, result flag had already become nonzero | Candidate follows stock. It **does not** preserve first-hit attribution at every phase of a match. Of these, 32 used 1 and 64 used 2/255 (unknown representations, not extra match states). |
| 208 repeats delivered after publication | Already awarded team points, conditional reward/presentation request and delivered statistics credit stay unchanged. In the still-active subset, the receiver state may differ, not the award that was already made. |
| 208 no-repeat controls | Full tracked results identical; the candidate does not change a lone lethal hit in these fixtures. |

Total: **624 pairs / 1,248 controlled trajectories**. Both team sides and two image bases; both first head/body choices; same 999 sentinel or two distinct invented valid roster indices. Only different indices can move a statistics counter; same-sentinel tests still distinguish head/body feedback. Each paired history checked that exactly one team point was awarded by the included original path and no repeat score/presentation appeared on a second even update. Changing a fixture's flag does not emulate how the actual game reaches result admission, and calling the pre-yield slice is not observing real retirement. Counts are comparisons, not independent matches or rates of occurrence.

[Machine-readable receipt](../evidence/receipts/TEAM_DEATH_RESULT_BOUNDARY_HOST.json) · [Chronology test](../implementation/replay_result_boundary.py)

## Reproduction

Use Python with assertions enabled (`-B` avoids bytecode files), Unicorn 2.1.4, Keystone 0.9.2 and Capstone 5.0.6. `PRIOR` is the prior candidate's `implementation` directory at `a9d7a338c69d4471f87d43f19c52a60f889b08f2`. `NATIVE` is a read-only exact native file; do not use a rebuilt library or an APK path. In this verification, the already-retained project input was read from `b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f:source-evidence/raw/libil2cpp.so`, 16,776,768 bytes, SHA-256 `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`, Git blob `2401fc1c29241fdfddc91938141e3197adf004a2`. No complete APK or external vendor download needed. These are **host developer** test commands, not a phone task.

```sh
python3 -B "$PRIOR/test_lethal_hit_guard.py" "$NATIVE"
python3 -B implementation/replay_result_boundary.py "$NATIVE" "$PRIOR/lethal_hit_guard.py" "$PRIOR/test_lethal_hit_guard.py"
```

The chronological CLI validates the native fingerprint and both prior source SHA-256 digests before using them. Wrong native size/digest and wrong prior source controls were rejected. Actual full-input CLI test paths were backed by private, process-local in-memory files; no original bytes were written to disk, returned or committed here. The original `AIHP.Update`, score/admission and receiver instructions execute inside Unicorn, not on an Android device. Engine queries, tag responses, animation/presentation and coroutine requests remain test stand-ins. No proof of actual frame ordering, actor lifetime, current manager binding, movement, animation completion, physical death or respawn. The fact this candidate preserves credit in specific sequences does not fix the reported visual death or movement problem.

**Decision:** keep the timed-end fallback. The exact original instruction regression requirement is now met for this harness. Do not combine candidates or prepare a release based on these results. The useful next evidence is a source-qualified actual ordinary-team event reaching this lethal→late-hit→admission window, distinguished from movement/animation and replacement symptoms.
