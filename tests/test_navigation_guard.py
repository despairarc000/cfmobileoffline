"""Synthetic NavMeshAgent telemetry tests; no game APK required."""
from dataclasses import replace
import unittest

from experimental.navigation_guard import (
    AgentTelemetry, NavConfig, NavPhase, NavigationGuard,
)
from experimental.player_like_bot import (
    Candidate, Observation, PlayerLikeBot, Point, Profile,
)


class NavigationRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.guard = NavigationGuard(NavConfig(
            start_grace=0.5,
            pending_timeout=2.0,
            stuck_timeout=1.5,
            progress_distance=0.25,
            min_velocity=0.05,
            arrival_radius=0.8,
            goal_match_radius=0.7,
            failed_goal_cooldown=3.0,
        ))
        self.a, self.b = Point(10, 0), Point(0, 10)
        self.candidates = [
            Candidate(self.a, True, "patrol", 0, 1),
            Candidate(self.b, True, "flank", 0.3, 2),
            Candidate(Point(20, 20), False, "cover", 1, 1),
        ]

    def t(self, now=0, pos=None, pending=False, has_path=False, **kwargs):
        return AgentTelemetry(now=now, position=pos or Point(0, 0),
                              path_pending=pending, has_path=has_path, **kwargs)

    def test_no_target_is_idle(self):
        self.assertEqual(self.guard.observe(self.t()).phase, NavPhase.IDLE)

    def test_new_request_is_not_resent_per_frame(self):
        self.assertTrue(self.guard.request(self.a, 0))
        self.assertFalse(self.guard.request(self.a, 0.1))
        self.assertFalse(self.guard.request(Point(10.3, 0), 0.2))

    def test_pending_path_is_not_called_failed_before_timeout(self):
        self.guard.request(self.a, 0)
        self.assertEqual(self.guard.observe(self.t(.8, pending=True)).phase, NavPhase.PENDING)
        self.assertEqual(self.guard.observe(self.t(1.9, pending=True)).phase, NavPhase.PENDING)
        self.assertFalse(self.guard.request(self.b, 1.9))

    def test_pending_timeout_fails_and_excludes_previous_goal(self):
        self.guard.request(self.a, 0)
        self.guard.observe(self.t(.5, pending=True))
        result = self.guard.observe(self.t(2.1, pending=True))
        self.assertTrue(result.path_failed)
        self.assertEqual(result.phase, NavPhase.FAILED)
        self.assertTrue(self.guard.is_blocked(self.a, 2.2))
        self.assertEqual([c.position for c in self.guard.filter_candidates(self.candidates, 2.2)],
                         [self.b])
        self.assertFalse(self.guard.request(self.a, 2.2))

    def test_cooldown_expires(self):
        self.guard.request(self.a, 0)
        self.guard.observe(self.t(2.1, pending=True))
        self.assertFalse(self.guard.request(self.a, 4))
        self.assertTrue(self.guard.request(self.a, 5.2))

    def test_rejected_destination_fails_immediately(self):
        self.guard.request(self.a, 0)
        result = self.guard.observe(self.t(.1, set_destination_accepted=False))
        self.assertTrue(result.path_failed)
        self.assertIn("rejected", result.reason)

    def test_no_path_after_grace_not_before(self):
        self.guard.request(self.a, 0)
        self.assertEqual(self.guard.observe(self.t(.2)).phase, NavPhase.STARTING)
        self.assertTrue(self.guard.observe(self.t(.8)).path_failed)

    def test_partial_path_is_not_accepted_as_complete(self):
        self.guard.request(self.a, 0)
        self.assertTrue(self.guard.observe(
            self.t(.8, has_path=True, path_complete=False)).path_failed)

    def test_valid_path_and_progress(self):
        self.guard.observe(self.t(0))
        self.guard.request(self.a, 0)
        self.assertEqual(self.guard.observe(
            self.t(.6, has_path=True, pos=Point(.2, 0), speed=.5)).phase, NavPhase.MOVING)
        self.assertEqual(self.guard.observe(
            self.t(1.5, has_path=True, pos=Point(.8, 0), speed=.5)).phase, NavPhase.MOVING)
        self.assertEqual(self.guard.observe(
            self.t(2.5, has_path=True, pos=Point(1.6, 0), speed=.5)).phase, NavPhase.MOVING)

    def test_micro_jitter_does_not_reset_progress_timer(self):
        self.guard.observe(self.t(0))
        self.guard.request(self.a, 0)
        self.guard.observe(self.t(.6, has_path=True, pos=Point(.04, 0)))
        self.guard.observe(self.t(1.0, has_path=True, pos=Point(.05, 0)))
        self.assertTrue(self.guard.observe(
            self.t(1.6, has_path=True, pos=Point(.06, 0), speed=0)).path_failed)

    def test_stuck_when_no_displacement_but_path_valid(self):
        self.guard.observe(self.t(0))
        self.guard.request(self.a, 0)
        self.guard.observe(self.t(.6, has_path=True))
        result = self.guard.observe(self.t(1.6, has_path=True))
        self.assertEqual(result.phase, NavPhase.FAILED)

    def test_stopped_for_reload_not_reported_stuck(self):
        self.guard.request(self.a, 0)
        self.assertEqual(self.guard.observe(
            self.t(5, has_path=True, is_stopped=True)).phase, NavPhase.STOPPED)
        self.assertFalse(self.guard.observe(
            self.t(5.1, has_path=True, speed=.2)).path_failed)

    def test_arrives_by_position(self):
        self.guard.request(self.a, 0)
        result = self.guard.observe(self.t(.7, pos=Point(9.5, 0)))
        self.assertEqual(result.phase, NavPhase.ARRIVED)
        self.assertIsNone(self.guard.goal)
        self.assertFalse(self.guard.is_blocked(self.a, 1))

    def test_arrives_by_navmesh_remaining_distance(self):
        self.guard.request(self.a, 0)
        result = self.guard.observe(self.t(1, has_path=True, remaining_distance=.1))
        self.assertEqual(result.phase, NavPhase.ARRIVED)

    def test_no_false_arrival_from_stale_remaining_distance(self):
        self.guard.request(self.a, 0)
        result = self.guard.observe(self.t(.1, has_path=True, remaining_distance=.0))
        self.assertNotEqual(result.phase, NavPhase.ARRIVED)

    def test_never_spam_different_destination_while_pending(self):
        self.guard.request(self.a, 0)
        self.guard.observe(self.t(.1, pending=True))
        self.assertFalse(self.guard.request(self.b, .2))
        self.assertEqual(self.guard.goal, self.a)

    def test_unity_infinite_remaining_distance_is_not_arrival(self):
        from math import inf
        self.guard.request(self.a, 0)
        result = self.guard.observe(self.t(.8, has_path=True, remaining_distance=inf))
        self.assertEqual(result.phase, NavPhase.MOVING)
        self.assertFalse(result.path_failed)

    def test_second_request_in_startup_grace_is_deferred(self):
        self.assertTrue(self.guard.request(self.a, 0))
        self.assertFalse(self.guard.request(self.b, .1))
        self.assertEqual(self.guard.goal, self.a)

    def test_reported_velocity_without_progress_eventually_fails(self):
        self.guard.observe(self.t(0))
        self.guard.request(self.a, 0)
        self.guard.observe(self.t(.6, has_path=True, speed=1.0))
        result = self.guard.observe(self.t(3.1, has_path=True, speed=1.0))
        self.assertTrue(result.path_failed)

    def test_two_bots_do_not_share_failed_goal_blacklist(self):
        second = NavigationGuard(self.guard.config)
        self.guard.request(self.a, 0)
        self.guard.observe(self.t(1, set_destination_accepted=False))
        self.assertFalse(self.guard.request(self.a, 1.1))
        self.assertTrue(second.request(self.a, 1.1))

    def test_filter_rejects_invalid_navmesh_candidates(self):
        bad = [
            Candidate(Point(1, 1), False, path_cost=1),
            Candidate(Point(2, 2), True, path_cost=-1),
            Candidate(Point(3, 3), True, path_cost=float("nan")),
            Candidate(Point(4, 4), True, path_cost=1),
        ]
        self.assertEqual([c.position for c in self.guard.filter_candidates(bad, 0)], [Point(4, 4)])

    def test_reset_clears_cooldowns_and_on_respawn(self):
        self.guard.request(self.a, 0)
        self.guard.observe(self.t(1, set_destination_accepted=False))
        self.guard.reset()
        self.assertTrue(self.guard.request(self.a, 0))

    def test_time_cannot_go_backward(self):
        self.guard.request(self.a, 5)
        with self.assertRaises(ValueError):
            self.guard.observe(self.t(4))

    def test_config_and_telemetry_validate(self):
        with self.assertRaises(ValueError):
            NavConfig(stuck_timeout=0)
        with self.assertRaises(ValueError):
            AgentTelemetry(0, Point(0, 0), False, True, speed=-2)
        with self.assertRaises(ValueError):
            AgentTelemetry(0, Point(0, 0), False, True, remaining_distance=-1)

    def test_guard_can_drive_existing_bot_replan_contract(self):
        bot = PlayerLikeBot(Profile(rethink_seconds=3), seed=9)
        obs = Observation(0, .1, Point(0, 0), 0, 100, 100, 10, [],
                          self.candidates)
        self.guard.observe(self.t(0))
        first = bot.tick(obs)
        self.assertEqual(first.destination, self.a)
        self.assertTrue(self.guard.request(first.destination, 0))
        failed = self.guard.observe(self.t(.2, set_destination_accepted=False))
        next_obs = replace(obs, now=.2, path_failed=failed.path_failed,
                           candidates=self.guard.filter_candidates(self.candidates, .2))
        new = bot.tick(next_obs)
        self.assertEqual(new.destination, self.b)
        self.assertTrue(self.guard.request(new.destination, .2))


if __name__ == "__main__":
    unittest.main()
