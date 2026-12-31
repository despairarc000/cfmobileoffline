# Death-lifecycle adapter review (synthetic fixture only)

The independent evaluator reviewed `2bfe2f4cd5cc237e7eab2bc07e40dd4c01967f99` and confirmed 56/56 host death/cancel/replacement permutations, 18 simultaneous synthetic ports, 392 late receipt rejections and 168 obsolete nonquiet outcomes in that separate evaluation. These are prior evaluator results, not repeated or inflated in this change.

Two additional fixture flaws were isolated:
1. A dead policy's timestamp stopped at 100 ms. Relaying a correct 300 ms quiet receipt through that policy rejected it as future, though the separate executor could accept it without itself validating current time. The model did not define a single surviving authoritative clock.
2. A dead birth at actor slot A could bind to B then bind back to A's prior birth with a larger ownership epoch. The old per-comparison slot gate did not persist across a cross-slot hop.

## Contract and test results
- One executor has immutable scene, round and actor slot. New ownership epochs within the same slot may bind legitimately; birth is monotone and a dead birth cannot reacquire, even after the lease is quiet. Cross-slot, cross-scene and cross-round binds fail. No global native resource allocator is implied.
- A serialized fixture adapter independently advances the executor's integer nondecreasing time. Live policy ticks synchronize with it; death does not freeze that external time. A receipt's timestamp is never trusted to advance the horizon itself. Wrong token, malformed timestamp, stale timestamp and future timestamp do not release the lease.
- The reproduced receipt remains blocked while executor time is 100 ms and the event claims 300 ms. After the adapter explicitly advances to 300 ms, exact quiet release routes directly through the surviving executor and is classified obsolete for the dead policy. The dead policy stays dead at its frozen 100 ms local timestamp. An optional old-policy relay only works if the surviving executor independently validated the horizon. Nonquiet late events cannot release the lease.
- A→B→old-A binds both fail. Valid same-slot birth 2 can bind but cannot issue an action until the previous exact quiet receipt. Late old-token callbacks cannot clear the new lease. New controller cannot rewind the persistent executor clock. Four dedicated new tests include these cases plus the direct surviving-adapter route.

Plan amendment: `e01383144f253ff6a98e95a97224337aacdddcef`. Actual Python 3.12.16 host result, separate authored modules executed in memory:
```text
test_closed_loop (__main__.Cases.test_closed_loop) ... ok
test_completion_not_arrival_guarantee (__main__.Cases.test_completion_not_arrival_guarantee) ... ok
test_continuous_and_distinct_episodes (__main__.Cases.test_continuous_and_distinct_episodes) ... ok
test_cumulative_progress_receipt (__main__.Cases.test_cumulative_progress_receipt) ... ok
test_dead_birth_cannot_escape_through_other_slot (__main__.Cases.test_dead_birth_cannot_escape_through_other_slot) ... ok
test_death_adapter_receipt_drains_without_live_policy (__main__.Cases.test_death_adapter_receipt_drains_without_live_policy) ... ok
test_death_and_unknown_route (__main__.Cases.test_death_and_unknown_route) ... ok
test_death_receipt_horizon_and_relay_are_independent (__main__.Cases.test_death_receipt_horizon_and_relay_are_independent) ... ok
test_executor_cannot_cross_scene_round_or_regress_time (__main__.Cases.test_executor_cannot_cross_scene_round_or_regress_time) ... ok
test_fresh_sight_reappearance (__main__.Cases.test_fresh_sight_reappearance) ... ok
test_late_old_life_and_toggle (__main__.Cases.test_late_old_life_and_toggle) ... ok
test_missing_release_blocks (__main__.Cases.test_missing_release_blocks) ... ok
test_old_and_duplicate_report (__main__.Cases.test_old_and_duplicate_report) ... ok
test_pause_no_timeout (__main__.Cases.test_pause_no_timeout) ... ok
test_previous_encounter_lease_drains_before_retry (__main__.Cases.test_previous_encounter_lease_drains_before_retry) ... ok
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
test_redteam_transient_failure_does_not_poison_new_lifetime (__main__.Cases.test_redteam_transient_failure_does_not_poison_new_lifetime) ... ok
test_redteam_wrong_surface_counts_failure (__main__.Cases.test_redteam_wrong_surface_counts_failure) ... ok
test_redteam_zero_time_and_observer_generation (__main__.Cases.test_redteam_zero_time_and_observer_generation) ... ok
test_retry_budget_needs_actual_verified_separation_not_no_check (__main__.Cases.test_retry_budget_needs_actual_verified_separation_not_no_check) ... ok
test_same_observations_different_hidden_routes (__main__.Cases.test_same_observations_different_hidden_routes) ... ok
test_stuck_bounded (__main__.Cases.test_stuck_bounded) ... ok
test_stuck_cannot_fake_progress (__main__.Cases.test_stuck_cannot_fake_progress) ... ok
test_successful_roam_cannot_repeat_forever (__main__.Cases.test_successful_roam_cannot_repeat_forever) ... ok
test_two_claimants (__main__.Cases.test_two_claimants) ... ok
test_unchecked_does_not_extend_freshness (__main__.Cases.test_unchecked_does_not_extend_freshness) ... ok

----------------------------------------------------------------------
Ran 36 tests in 0.049s

OK
```

The 32 previously established cases remain passing. The existing wrong-cue trace regenerates byte-identically; no play or behavior change in that synthetic scenario. Regenerate with `python3 -B implementation/test_closed_loop.py --trace`.

This is host-model evidence only. The trusted adapter clock and quiet receipts are stipulated fixture inputs, not observed native lifecycle signals. Scoped port creation and real cross-scene shared-resource ownership must be established by a separately authorized adapter before any integration. No APK/native code/device, original assets, external content, or game execution were involved. Main remains unchanged.
