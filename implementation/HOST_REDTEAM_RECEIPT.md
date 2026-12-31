# Adversarial revision: synthetic host evidence only

Initial reference: 32fa7e2b1c90d0dcc69bd14d69efc3cb665ed140. Independent review confirmed the original 16 tests and found flaws missed by the original fixtures. Preserved the original receipt. This new receipt concerns the host reference after contract amendment `58f30da28136f4303433bd7797c6e8695243ac9c`, not the game.

| Previously missed behavior | Regression result |
| --- | --- |
| Malformed seen envelopes refreshed stale sight | Rejected; authoritative sight time remained unchanged. |
| Duplicate same-scope policy could drain or complete another's action | Unregistered second claimant cannot affect the shared executor. |
| Dead scope could reacquire after release | Blocked, even on same-birth ownership increment; new birth required. |
| Denied stock request mutated state | No stop, handoff, owner or lease mutation. |
| Wrong floor completion repeatedly selected same goal | Classified as failure, bounded to two offers; no visit credited. |
| Urgent recovery failure suppressed all activity | Explicit blocked-urgent status, bounded symbolic idle/observe fallback; retry can resume when urgency actually clears then returns. |
| Hint stream continually reset watch window | Watch window expires from original cue evidence; later honest investigation allowed. |
| 40 finite cues exceeded 32 visit records | All 40 visited during the first sweep; last 20 visits distinct, cache bounded. |
| Multiple sight/loss transitions at one time manufactured episodes | A single transition is accepted per ordered timestamp; no zero-time episode churn. |
| Old inspection consumed newer direct sight revision | Exact immutable offer evidence retained even if execution receipt arrives after newer observation. |
| New hint after completion did not admit re-inspection | Source-qualified later evidence permits a distinct inspection. |
| Track replacement inherited unrelated learned pattern | Learned returns are scoped to scene/round/target slot and birth. |
| Missing/wrong observer scope could inject knowledge | Exact observer stamp required; unknown/non-sight does not renew direct sight. |

Reproduction: `python3 -B implementation/test_closed_loop.py`; `python3 -B implementation/test_closed_loop.py --trace`. Python 3.12.16 on cloud CPU, source and tests executed as actual separate Python modules in memory because the private checkout cannot authenticate to Git via the terminal. No changes to main. No device, game engine, APK, assets, audio, paid CI or real game action.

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
test_redteam_dead_scope_cannot_reacquire (__main__.Cases.test_redteam_dead_scope_cannot_reacquire) ... ok
test_redteam_delayed_inspection_does_not_consume_new_revision (__main__.Cases.test_redteam_delayed_inspection_does_not_consume_new_revision) ... ok
test_redteam_denied_stock_is_pure (__main__.Cases.test_redteam_denied_stock_is_pure) ... ok
test_redteam_duplicate_policy_cannot_drain_or_receive (__main__.Cases.test_redteam_duplicate_policy_cannot_drain_or_receive) ... ok
test_redteam_hint_horizon_not_refreshed_by_stream (__main__.Cases.test_redteam_hint_horizon_not_refreshed_by_stream) ... ok
test_redteam_large_route_rotation (__main__.Cases.test_redteam_large_route_rotation) ... ok
test_redteam_malformed_seen_cannot_refresh (__main__.Cases.test_redteam_malformed_seen_cannot_refresh) ... ok
test_redteam_new_hint_revision_allows_reinspection (__main__.Cases.test_redteam_new_hint_revision_allows_reinspection) ... ok
test_redteam_new_tracks_do_not_inherit_pattern (__main__.Cases.test_redteam_new_tracks_do_not_inherit_pattern) ... ok
test_redteam_observer_stamp_required_and_non_sight_freshness (__main__.Cases.test_redteam_observer_stamp_required_and_non_sight_freshness) ... ok
test_redteam_recovery_exhaustion_is_explicit_and_recoverable (__main__.Cases.test_redteam_recovery_exhaustion_is_explicit_and_recoverable) ... ok
test_redteam_wrong_surface_counts_failure (__main__.Cases.test_redteam_wrong_surface_counts_failure) ... ok
test_redteam_zero_time_and_observer_generation (__main__.Cases.test_redteam_zero_time_and_observer_generation) ... ok
test_same_observations_different_hidden_routes (__main__.Cases.test_same_observations_different_hidden_routes) ... ok
test_stuck_bounded (__main__.Cases.test_stuck_bounded) ... ok
test_stuck_cannot_fake_progress (__main__.Cases.test_stuck_cannot_fake_progress) ... ok
test_successful_roam_cannot_repeat_forever (__main__.Cases.test_successful_roam_cannot_repeat_forever) ... ok
test_two_claimants (__main__.Cases.test_two_claimants) ... ok
test_unchecked_does_not_extend_freshness (__main__.Cases.test_unchecked_does_not_extend_freshness) ... ok

----------------------------------------------------------------------
Ran 29 tests in 0.075s

OK
```

## Outcome separation
The 29 passing methods establish the asserted fixture invariants, not actual live actions. Missing quiet receipts deliberately keep ownership unavailable. Wrong floor and exhausted recovery have explicit failure/degraded outcomes. Fixture deaths and old lifetimes reject commands. The closed loop still observes the wrong blue cue, receives a separate empty inspection at 3000 ms, sees amber only at 3100 ms, and emits an abstract response at 3500 ms. The 45 differing hidden samples cause zero paired decision differences. No protected original game code, native method, real map, phone timing or human behavior was exercised. The rotor is a simple synthetic ordered traversal, not a validated navigation strategy.

Remaining limits: trusted serialized single-port model only; explicit scope and receipt authenticity would have to be demonstrated by an independently observed and authorized native adapter. No claims about collision, actual movement, weapon actions, device performance, human likeness, teamwork or tactical realism. No complete production memory architecture. Some memory entries preserve watermarks and decline additional sources when the configured bound is full rather than silently trusting unknown history. See original receipt and technical plan for the initial limits.
