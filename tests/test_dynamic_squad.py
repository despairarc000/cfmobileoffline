"""Trait heterogeneity, contextual tactics, and original combat safety gates."""
import unittest

from experimental.dynamic_squad import (
    DynamicBot, Situation, SquadBrain, Tactic, Traits, create_squad,
)
from experimental.player_like_bot import Candidate, Observation, Point, Target, Mode


class DynamicSquadTests(unittest.TestCase):
    def setUp(self):
        self.squad = create_squad(5, 88)
        self.enemy = Target('opponent', Point(0, 12), visible=True,
                            line_of_sight=True, threat=.4)
        self.places = (
            Candidate(Point(0, 6), True, 'patrol', 0, 2, True),
            Candidate(Point(4, 8), True, 'flank', .6, 4, True),
            Candidate(Point(-4, 1), True, 'cover', .96, 3, False),
            Candidate(Point(9, 7), False, 'flank', 1, 1, True),
        )

    def obs(self, now=0, enemies=None, hp=100, ammo=10, under_fire=False,
            places=None, dt=.1, **kwargs):
        return Observation(now, dt, Point(0, 0), 0, hp, 100, ammo,
                           [self.enemy] if enemies is None else enemies,
                           self.places if places is None else places,
                           under_fire=under_fire, **kwargs)

    def test_five_unique_personalities_not_five_clone_bots(self):
        self.assertEqual(len(self.squad), 5)
        self.assertEqual(len({b.label for b in self.squad}), 5)
        self.assertEqual(len({b.traits for b in self.squad}), 5)
        self.assertTrue(any(b.traits.patience > .7 for b in self.squad))
        self.assertTrue(any(b.traits.aggression > .7 for b in self.squad))
        self.assertTrue(any(b.traits.precision > .8 for b in self.squad))

    def test_repeatable_personalities(self):
        self.assertEqual([(b.label,b.traits) for b in create_squad(5, 88)],
                         [(b.label,b.traits) for b in create_squad(5, 88)])
        self.assertNotEqual([(b.label,b.traits) for b in create_squad(5, 88)],
                            [(b.label,b.traits) for b in create_squad(5, 89)])

    def test_emergency_reaction_overrides_camper_personality(self):
        bot = DynamicBot('cautious', Traits(.15, .96, .93, .5, .5, .7, .2), 2)
        decision = bot.tick(self.obs(hp=15, under_fire=True))
        self.assertEqual(decision.tactic, Tactic.RETREAT)
        self.assertEqual(decision.action.mode, Mode.RETREAT)
        self.assertEqual(decision.action.destination, Point(-4, 1))

    def test_zero_ammo_overrides_rusher_personality(self):
        bot = DynamicBot('rush', Traits(.99, .02, .1, .4, .3, .6, .9), 3)
        decision = bot.tick(self.obs(ammo=0))
        self.assertEqual(decision.tactic, Tactic.RELOAD)
        self.assertTrue(decision.action.reload)
        self.assertFalse(decision.action.fire)

    def test_no_shots_at_occluded_enemy(self):
        bot = self.squad[0]
        bot.tick(self.obs(now=0))
        enemy = Target('opponent', Point(0, 12), visible=True, line_of_sight=False)
        decision = bot.tick(self.obs(now=2, enemies=[enemy]))
        self.assertFalse(decision.action.fire)
        self.assertEqual(decision.action.mode, Mode.INVESTIGATE)

    def test_no_illegal_navmesh_destinations(self):
        bot = self.squad[0]
        decision = bot.tick(self.obs(places=[Candidate(Point(9, 7), False)]))
        self.assertIsNone(decision.action.destination)

    def test_urgent_objective_can_change_push_destination(self):
        b = DynamicBot('objective', Traits(.9, .1, .1, .5, .5, .7, .3), 7)
        o = self.obs(now=0)
        b.tactic = Tactic.PUSH
        b.next_tactic_at = 100
        result = b.tick(o, Situation(objective=Point(-4, 1), objective_urgency=1))
        self.assertEqual(result.tactic, Tactic.PUSH)
        self.assertEqual(result.action.destination, Point(-4, 1))

    def test_flanker_uses_flank_tag_not_unreachable_candidate(self):
        b = DynamicBot('flanker', Traits(.6, .4, .4, .95, .9, .8, .5), 12)
        b.tactic = Tactic.FLANK
        b.next_tactic_at = 100
        d = b.tick(self.obs())
        self.assertEqual(d.action.destination, Point(4, 8))

    def test_avoid_teammate_same_cover_when_alternative_exists(self):
        b = DynamicBot('team', Traits(.5, .5, .5, .8, .9, .8, .5), 13)
        b.tactic = Tactic.RETREAT
        b.next_tactic_at = 100
        candidates = [Candidate(Point(-3, 2), True, 'cover', .9, 2),
                      Candidate(Point(3, 2), True, 'cover', .84, 2)]
        d = b.tick(self.obs(hp=20, under_fire=True, places=candidates),
                   Situation(teammate_destinations=[Point(-3, 2)]))
        self.assertEqual(d.action.destination, Point(3, 2))

    def test_mood_changes_after_damage_and_kills(self):
        bot = self.squad[0]
        base = bot.tick(self.obs(now=0))
        hurt = bot.tick(self.obs(now=1), Situation(damage_taken=.8))
        self.assertLess(hurt.confidence, base.confidence)
        self.assertGreater(hurt.pressure, base.pressure)
        kill = bot.tick(self.obs(now=2), Situation(eliminations=2))
        self.assertGreater(kill.confidence, hurt.confidence)

    def test_squad_diversifies_urgent_objective(self):
        leader = SquadBrain(create_squad(5, 88))
        observations = [self.obs(now=0) for _ in leader.bots]
        results = leader.tick_all(observations,
                       Situation(objective=Point(0, 6), objective_urgency=1,
                                 ally_advantage=.6))
        self.assertGreaterEqual(len({r.tactic for r in results}), 2)
        self.assertGreaterEqual(len({r.action.destination for r in results}), 2)
        self.assertTrue(any(r.tactic == Tactic.PUSH for r in results))

    def test_team_coordinator_rotates_priority(self):
        group = SquadBrain(create_squad(5, 88))
        group.tick_all([self.obs() for _ in range(5)])
        self.assertEqual(group.priority, 1)
        group.tick_all([self.obs(now=1) for _ in range(5)])
        self.assertEqual(group.priority, 2)

    def test_squad_coordinator_requires_per_bot_observations(self):
        group = SquadBrain(create_squad(5, 88))
        with self.assertRaises(ValueError):
            group.tick_all([self.obs()])

    def test_camper_eventually_changes_tactic_while_idle(self):
        b = DynamicBot('camper', Traits(.14, .96, .95, .6, .5, .6, .4), 2)
        first = b.tick(self.obs(now=0, enemies=[]))
        history = [first.tactic]
        for second in range(1, 40):
            d = b.tick(self.obs(now=second, dt=1, enemies=[]))
            history.append(d.tactic)
        self.assertIn(Tactic.HOLD, history)
        self.assertIn(Tactic.REPOSITION, history)

    def test_invalid_traits_rejected(self):
        with self.assertRaises(ValueError):
            Traits(1.1, .5, .5, .5, .5, .5, .5)

    def test_temporal_commitment_without_emergency(self):
        bot = self.squad[0]
        first = bot.tick(self.obs(now=0))
        second = bot.tick(self.obs(now=.5))
        self.assertEqual(first.tactic, second.tactic)

    def test_low_health_without_fire_does_not_force_retreat(self):
        bot = self.squad[0]
        d = bot.tick(self.obs(hp=10, under_fire=False))
        self.assertNotEqual(d.tactic, Tactic.RETREAT)


if __name__ == '__main__':
    unittest.main()
