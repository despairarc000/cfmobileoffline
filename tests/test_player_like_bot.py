"""Offline decision-policy tests; do not require game binaries or Unity."""
import unittest
from experimental.player_like_bot import (
    Candidate, Mode, Observation, PlayerLikeBot, Point, Profile, Target,
)


class BotPolicyTests(unittest.TestCase):
    def setUp(self):
        self.p = Profile(reaction_low=0.3, reaction_high=0.3,
                         turn_deg_per_second=90, aim_jitter_deg=0)
        self.bot = PlayerLikeBot(self.p, seed=7)

    def observation(self, now=0, dt=0.1, targets=(), candidates=(), **kwargs):
        return Observation(now, dt, Point(0, 0), 0, 100, 100, 10,
                           targets, candidates, **kwargs)

    def enemy(self, id="A", x=0, z=12, **kwargs):
        return Target(id, Point(x, z), visible=True, line_of_sight=True, **kwargs)

    def test_reaction_gate_then_fire(self):
        e = self.enemy()
        self.assertFalse(self.bot.tick(self.observation(0, targets=[e])).fire)
        self.assertFalse(self.bot.tick(self.observation(0.2, targets=[e])).fire)
        self.assertTrue(self.bot.tick(self.observation(0.31, targets=[e])).fire)
        self.assertFalse(self.bot.tick(self.observation(0.32, targets=[e])).fire)

    def test_no_wallhack_or_shooting_after_vision_lost(self):
        e = self.enemy()
        self.bot.tick(self.observation(0, targets=[e]))
        occluded = Target("A", Point(0, 12), visible=True, line_of_sight=False)
        result = self.bot.tick(self.observation(1, targets=[occluded]))
        self.assertEqual(result.mode, Mode.INVESTIGATE)
        self.assertFalse(result.fire)
        self.assertEqual(result.target_id, "A")
        result = self.bot.tick(self.observation(6, targets=[occluded]))
        self.assertEqual(result.mode, Mode.PATROL)
        self.assertIsNone(result.target_id)

    def test_target_behind_fov_ignored(self):
        e = self.enemy(z=-10)
        result = self.bot.tick(self.observation(0, targets=[e]))
        self.assertEqual(result.mode, Mode.PATROL)
        self.assertFalse(result.fire)

    def test_aim_turn_is_speed_bounded(self):
        e = self.enemy(x=12, z=0)
        result = self.bot.tick(self.observation(0, dt=0.1, targets=[e]))
        self.assertEqual(result.mode, Mode.PATROL)  # 90 degrees outside 120-degree FOV
        e = self.enemy(x=8, z=10)
        result = self.bot.tick(self.observation(0.1, dt=0.1, targets=[e]))
        self.assertLessEqual(abs(result.aim_yaw_deg), 9.001)
        self.assertFalse(result.fire)

    def test_reload_and_no_fire_when_empty(self):
        e = self.enemy()
        o = Observation(10, 0.1, Point(0, 0), 0, 100, 100, 0, [e], [])
        result = self.bot.tick(o)
        self.assertEqual(result.mode, Mode.RELOAD)
        self.assertTrue(result.reload)
        self.assertFalse(result.fire)

    def test_retreat_uses_cover_only(self):
        e = self.enemy()
        positions = [Candidate(Point(2, 1), True, "flank", 0, 1),
                     Candidate(Point(-3, 0), True, "cover", 1, 2)]
        o = Observation(0, 0.1, Point(0, 0), 0, 12, 100, 10, [e], positions,
                        under_fire=True)
        result = self.bot.tick(o)
        self.assertEqual(result.mode, Mode.RETREAT)
        self.assertEqual(result.destination, Point(-3, 0))

    def test_unreachable_destination_filtered_and_failure_recovery(self):
        points = [Candidate(Point(1, 1), False, path_cost=0),
                  Candidate(Point(3, 3), True, path_cost=1),
                  Candidate(Point(8, 8), True, path_cost=2)]
        first = self.bot.tick(self.observation(0, candidates=points))
        self.assertEqual(first.destination, Point(3, 3))
        second = self.bot.tick(self.observation(0.2, candidates=points, path_failed=True))
        self.assertEqual(second.destination, Point(8, 8))

    def test_target_hysteresis_prevents_flip_flopping(self):
        a, b = self.enemy(id="A", z=10), self.enemy(id="B", z=12)
        self.bot.tick(self.observation(0, targets=[a,b]))
        result = self.bot.tick(self.observation(0.2, targets=[self.enemy(id="A",z=11),
                                                                self.enemy(id="B",z=9)]))
        self.assertEqual(result.target_id, "A")

    def test_no_navmesh_candidate_no_teleport(self):
        result = self.bot.tick(self.observation(candidates=[Candidate(Point(1, 1), False)]))
        self.assertIsNone(result.destination)

    def test_low_health_without_attack_can_still_fight(self):
        result = self.bot.tick(Observation(0, .1, Point(0,0), 0, 10,100,10,
                                               [self.enemy()], [],under_fire=False))
        self.assertEqual(result.mode, Mode.ENGAGE)

    def test_invalid_profile_raises(self):
        with self.assertRaises(ValueError):
            Profile(reaction_low=0.5, reaction_high=0.2)


if __name__ == "__main__":
    unittest.main()
