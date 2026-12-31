# Synthetic host test receipt

Base main: `bb316bc3d22ad399a2500f7cca6619a8ec2b24ed`; separate scope/plan commit: `7e7207cb486566cb64bff29a6d9221eade00c415`. Original host study only. No game/APK/device work.

Executed both authored file strings as separate Python modules using Python 3.12.16, `-B`, in a read-only cloud environment (no filesystem writes required). Exact file entry point is in README.md. Final local result:
```text
test_closed_loop (__main__.Cases.test_closed_loop) ... ok
test_completion_not_arrival_guarantee (__main__.Cases.test_completion_not_arrival_guarantee) ... ok
test_continuous_and_distinct_episodes (__main__.Cases.test_continuous_and_distinct_episodes) ... ok
test_cumulative_progress_receipt (__main__.Cases.test_cumulative_progress_receipt) ... ok
test_death_and_unknown_route (__main__.Cases.test_death_and_unknown_route) ... ok
test_fresh_sight_reappearance (__main__.Cases.test_fresh_sight_reappearance) ... ok
test_late_old_life_and_toggle (__main__.Cases.test_late_old_life_and_toggle) ... ok
test_missing_release_blocks (__main__.Cases.test_missing_release_blocks) ... ok
test_old_and_duplicate_report (__main__.Cases.test_old_and_duplicate_report) ... ok
test_pause_no_timeout (__main__.Cases.test_pause_no_timeout) ... ok
test_same_observations_different_hidden_routes (__main__.Cases.test_same_observations_different_hidden_routes) ... ok
test_stuck_bounded (__main__.Cases.test_stuck_bounded) ... ok
test_stuck_cannot_fake_progress (__main__.Cases.test_stuck_cannot_fake_progress) ... ok
test_successful_roam_cannot_repeat_forever (__main__.Cases.test_successful_roam_cannot_repeat_forever) ... ok
test_two_claimants (__main__.Cases.test_two_claimants) ... ok
test_unchecked_does_not_extend_freshness (__main__.Cases.test_unchecked_does_not_extend_freshness) ... ok

----------------------------------------------------------------------
Ran 16 tests in 0.027s

OK
```

Closed-loop trace is in trace.json. It records simulated cues/actions and distinct observation and execution receipts, not an APK modification or an existing game's methods.

- Three distinct blue-cue episodes, then continued expectation at blue after a route change. At simulated 2800 ms inspect-blue is offered; the fixture independently completes and reports empty at 3000 ms. Only then the test environment supplies fresh amber observation at 3100 ms; first abstract response at 3500 ms. Later, another independent activity cycle. This demonstrates the expected ordering in the fixture, not human reaction calibration.
- Different hidden trajectories gave the same policy decision trace before reveal (45 samples had different hidden truth, zero paired decision differences with observations held equal). Distinct actual revealed cues lead to distinct traces. The test explicitly checks the earlier paired prefix.
- Dead/stale receipt, same-actor ownership toggle, new-life stamp, dual claimant, missing quiet receipt, and unknown floor scenarios are included. Some missing-release cases intentionally remain blocked; passing a test is not equivalent to completing an action.
- Stationary goal receives at most two failed motion offers in its 12 s scenario, then no additional offer for that exact goal. Slow measured motion progresses across four sample spacings; reiterating a request/zero progress does not.
- The first exploratory test run failed on a reappearance fixture: its continued-sighting assertion omitted fresh samples for longer than the expiry window. Fixed the fixture to supply actual continued observations, and retained the separate no-check expiry test. Also observed repeated successful roam to one cue in early traces. Added receipt-based revisit bookkeeping and a distinct non-repetitive-roam test. Existing tests reran; 16 pass. Earlier prior-branch grid/dynamic-squad tests were not rerun by this implementation.
- Timing reported by unittest is test runtime on host, not the phone's frame time.

Remaining unexercised: native ownership and quiescence semantics, real navigation/geometry/perception, multiplatform Android execution, actual controller repair, per-person pressure, collaboration, player evaluation. The simple synthetic fixture doesn't establish a human-like strategy or map behavior; it guards key correctness contracts before building anything more.
