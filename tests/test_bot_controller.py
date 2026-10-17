"""Native integration contract tests: decisions do not directly move game objects."""
import unittest

from experimental.bot_controller import DynamicNavigationController
from experimental.dynamic_squad import DynamicBot, Traits
from experimental.navigation_guard import AgentTelemetry, NavPhase
from experimental.player_like_bot import Candidate, Observation, Point


class DynamicNavigationIntegrationTests(unittest.TestCase):
    def setUp(self):
        bot = DynamicBot("hybrid", Traits(.64, .48, .52, .88, .75, .81, .61), 22)
        self.ctl = DynamicNavigationController(bot)
        self.a, self.b = Point(5, 6), Point(-4, 7)
        self.points = (
            Candidate(self.a, True, "patrol", 0.25, 1, True),
            Candidate(self.b, True, "flank", 0.66, 2, True),
        )

    def obs(self, now=0, position=Point(0, 0), candidates=None):
        return Observation(now, .1, position, 0, 100, 100, 20,
                           [], self.points if candidates is None else candidates)

    def state(self, now=0, position=Point(0, 0), path_pending=False,
              has_path=False, **kwargs):
        return AgentTelemetry(now, position, path_pending, has_path, **kwargs)

    def test_first_tick_issues_one_movement_command(self):
        result = self.ctl.step(self.obs(), self.state())
        self.assertIn(result.set_destination, (self.a, self.b))
        self.assertEqual(result.active_destination, result.set_destination)

    def test_does_not_repeat_same_setdestination_each_frame(self):
        first = self.ctl.step(self.obs(), self.state())
        second = self.ctl.step(self.obs(.1), self.state(.1, path_pending=True))
        self.assertIsNone(second.set_destination)
        self.assertEqual(second.active_destination, first.set_destination)

    def test_rejected_goal_selects_other_safe_candidate(self):
        first = self.ctl.step(self.obs(), self.state())
        failed = self.ctl.step(
            self.obs(.2),
            self.state(.2, set_destination_accepted=False),
        )
        self.assertEqual(failed.navigation.phase, NavPhase.FAILED)
        self.assertNotEqual(failed.set_destination, first.set_destination)
        self.assertIn(failed.set_destination, (self.a, self.b))
        self.assertFalse(self.ctl.guard.is_blocked(failed.set_destination, .2))

    def test_no_reachable_candidates_means_no_command(self):
        result = self.ctl.step(self.obs(candidates=[
            Candidate(self.a, False), Candidate(self.b, False)
        ]), self.state())
        self.assertIsNone(result.set_destination)

    def test_rejects_mixed_time_sources(self):
        with self.assertRaises(ValueError):
            self.ctl.step(self.obs(now=3), self.state(now=2))

    def test_rejects_mismatched_bot_and_nav_agent_location(self):
        with self.assertRaises(ValueError):
            self.ctl.step(self.obs(position=Point(0, 0)),
                          self.state(position=Point(99, 99)))

    def test_resets_guard_on_respawn(self):
        first = self.ctl.step(self.obs(), self.state())
        self.ctl.step(self.obs(.2), self.state(.2, set_destination_accepted=False))
        self.assertTrue(self.ctl.guard.is_blocked(first.set_destination, .3))
        self.ctl.guard.reset()
        self.assertFalse(self.ctl.guard.is_blocked(first.set_destination, 0))


if __name__ == "__main__":
    unittest.main()
