# Encounter retry liveness follow-up (synthetic host only)

Independent evaluator read back `99bde8b715c6f4db24cd974a3e21aa6b3016c406`; all 29 tests passed and the 45/0 paired-hidden trace remained reproducible. The evaluator then found a distinct issue not covered by those 13 regressions: two transient failed responses at one cue could poison all subsequent encounters at that cue, even after verified new target birth.

Reproduced scenario:
- Fresh direct sight every 100 ms. Abstract response offers at 300 ms and 700 ms fail. Other accepted fixture commands complete.
- From 2000 to 2599 ms verified missed observations replace direct sight.
- From 2600 through 10900 ms fresh direct sight identifies a new target lifetime at the same cue. All subsequent fixture completions succeed.
- Prior result: zero response offers after the new lifetime; observe used instead without explicit exhausted status.
- Revised result: exactly the same two failure offers at 300/700 ms; no further response before the first encounter ends. Twelve sample ticks explicitly report blocked-encounter status during the exhausted interval. At 2900 ms the first new-encounter response occurs (300 ms after new observation, using host fixture time and sample/ownership constraints). The fixture accepts 81 post-2600 response offers and returns ready status. These are synthetic immediate-completion counts, not actual action rates or playable performance.

Budget changes are tied only to a genuinely new observed track birth or a direct return after an explicit miss and meaningful separated interval, not continuous frames, arbitrary callbacks or no-check gaps. Old encounter authority drains before replacement; stale completion cannot clear or poison the replacement. A new test keeps the same track after a no-check-only gap, proving no reset; after a verified separated return, the budget legitimately renews. A third test requires the old lease to release before issuing a new-encounter offer. This does not implement personalized, team, movement or combat mechanics in the game.

Plan update: `9efecfd8a3e8b5a7d4aae0aa0fbbb7ba7e094975`. Main is untouched.

Actual host Python result (two authored modules in memory):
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
Ran 32 tests in 0.045s

OK
```
The existing closed-loop trace regenerates byte-identically to 99bde8b, so the previous fixture evidence remains intact. No Android, real navigation/controller, native code, APK, original content or protected assets used. Synthetic output is not evidence of native release semantics or measured game behavior. Remaining limits are in TECHNICAL_PLAN.md and prior receipts.
