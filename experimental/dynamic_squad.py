"""Individual personalities + context-driven tactics for the *offline prototype*.

No APK hook here: world state, LOS, cover and paths must come from the game.
Each bot may use every tactic; named presets are biases, never locked roles.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from enum import Enum
from math import inf
from random import Random
from typing import Optional, Sequence

from experimental.player_like_bot import (
    Candidate, Decision, Mode, Observation, PlayerLikeBot, Point, Profile,
)


def clamp(x: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, x))


@dataclass(frozen=True)
class Traits:
    aggression: float
    patience: float
    caution: float
    adaptability: float
    teamwork: float
    precision: float
    curiosity: float

    def __post_init__(self):
        if any(not (0 <= v <= 1) for v in vars(self).values()):
            raise ValueError("each personality trait must be in [0, 1]")


@dataclass(frozen=True)
class Situation:
    """Host-supplied event deltas and known tactical context, not hidden game data."""
    objective: Optional[Point] = None
    objective_urgency: float = 0.0
    ally_advantage: float = 0.0  # estimated, normalized [-1,1]
    damage_taken: float = 0.0   # fraction max HP since previous tick
    eliminations: int = 0       # count since previous tick
    teammate_destinations: Sequence[Point] = ()
    teammate_tactics: Sequence[str] = ()  # allies already committed to known tactics

    def __post_init__(self):
        if not (0 <= self.objective_urgency <= 1 and -1 <= self.ally_advantage <= 1
                and 0 <= self.damage_taken <= 1 and self.eliminations >= 0):
            raise ValueError("invalid tactical context")


class Tactic(str, Enum):
    HOLD = "hold"                 # anchor or defend an angle
    PUSH = "push"                 # press toward opponent
    FLANK = "flank"               # take a side route
    REPOSITION = "reposition"     # relocate to a new angle
    SEARCH = "search"             # investigate last confirmed position
    RETREAT = "retreat"           # recover at cover
    RELOAD = "reload"             # safely reload


@dataclass(frozen=True)
class DynamicDecision:
    action: Decision
    tactic: Tactic
    label: str
    confidence: float
    pressure: float
    rationale: str


# Starting biases only. A cautious bot can push; a rusher can defend.
_STARTING_BIASES = (
    ("Ace",       Traits(.84, .22, .43, .82, .48, .92, .69)),  # sweaty, reactive
    ("Stone",     Traits(.31, .88, .78, .51, .66, .77, .31)),  # anchor/camper lean
    ("Flash",     Traits(.91, .15, .28, .58, .42, .63, .83)),  # rusher lean
    ("Specter",   Traits(.53, .74, .66, .86, .73, .84, .72)),  # flank/lurk lean
    ("Relay",     Traits(.49, .50, .55, .90, .94, .78, .61)),  # teamplay lean
)


class DynamicBot(PlayerLikeBot):
    def __init__(self, label: str, traits: Traits, seed: int = 0):
        profile = Profile(
            reaction_low=0.17 + (1 - traits.precision) * .24,
            reaction_high=0.34 + (1 - traits.precision) * .30,
            turn_deg_per_second=105 + traits.precision * 115,
            aim_jitter_deg=0.4 + (1 - traits.precision) * 3.3,
            shot_interval=0.25 + (1 - traits.precision) * .18,
            rethink_seconds=0.85 + traits.patience * .9,
        )
        super().__init__(profile, seed)
        self.label = label
        self.traits = traits
        self.style_rng = Random(seed ^ 0x5F3759DF)
        self.confidence = .5
        self.pressure = 0.0
        self.tactic = Tactic.REPOSITION
        self.next_tactic_at = float("-inf")
        self.tactic_since = 0.0
        self.context = Situation()
        self._current_obs: Optional[Observation] = None
        self._rationale = "initializing"

    def _utilities(self, obs: Observation) -> dict[Tactic, float]:
        t, s = self.traits, self.context
        hp = clamp(obs.health / obs.max_health)
        enemies = self._visible(obs)
        threat = max((e.threat for e in enemies), default=0)
        danger = clamp(.48 * (1 - hp) + .28 * self.pressure +
                       .24 * threat + (.2 if obs.under_fire else 0))
        opportunity = max(0, s.ally_advantage)
        usable = [c for c in obs.candidates if c.reachable and c.path_cost >= 0]
        has_flank = any(c.kind == "flank" for c in usable)
        has_cover = any(c.cover > .25 for c in usable)
        u = {
            Tactic.HOLD: .20 + .85 * t.patience + .27 * t.caution + .16 * danger,
            Tactic.PUSH: .30 + .9 * t.aggression + .32 * self.confidence +
                        .42 * opportunity + .45 * s.objective_urgency - .93 * danger,
            Tactic.FLANK: .18 + .55 * t.adaptability + .38 * t.teamwork +
                         .26 * t.aggression + .2 * opportunity - .38 * danger,
            Tactic.REPOSITION: .24 + .58 * t.curiosity + .36 * t.adaptability +
                               .25 * danger - .15 * t.patience,
        }
        if not has_flank:
            u[Tactic.FLANK] = -inf
        if not enemies and not self.target_id and s.objective_urgency < .6:
            # Never rush/"flank" a non-existent known enemy.
            u[Tactic.PUSH] -= .48
            u[Tactic.FLANK] = -inf
        # Prefer complementary team actions; no central fixed rusher/camper roles.
        for tactic in u:
            allies_using = sum(str(a) in (tactic.value, str(tactic))
                               for a in s.teammate_tactics)
            u[tactic] -= allies_using * (.46 + .2 * t.teamwork)
        if not usable:
            u[Tactic.PUSH] -= .3
            u[Tactic.REPOSITION] -= .3
        if not has_cover and danger > .4:
            u[Tactic.HOLD] -= .24
        # Small seeded variation ONLY on reevaluation; never per-frame twitching.
        for tactic in u:
            if u[tactic] != -inf:
                u[tactic] += self.style_rng.uniform(-.12, .12)
        # A soft commitment bonus prevents flicker between nearly equal scores.
        if self.tactic in u and u[self.tactic] != -inf:
            dwell = max(0.0, obs.now - self.tactic_since)
            boredom = max(0.0, dwell - (4 + 7 * t.patience)) * .14
            u[self.tactic] += .24 + .20 * t.patience - boredom
        return u

    def _choose_tactic(self, obs: Observation) -> None:
        # Critical states override personalities; can't stubbornly camp at 0 ammo.
        if obs.ammo <= 0 and obs.can_reload:
            chosen = Tactic.RELOAD
            reason = "out of ammunition"
        elif obs.under_fire and obs.health / obs.max_health < self.profile.retreat_health_fraction:
            chosen = Tactic.RETREAT
            reason = "critical health and incoming fire"
        elif self._choose_target(obs) is None and self.target_id and self.last_known:
            chosen = Tactic.SEARCH
            reason = "checking last observed enemy location"
        elif obs.now < self.next_tactic_at and self.tactic not in (Tactic.RELOAD, Tactic.RETREAT, Tactic.SEARCH):
            return
        else:
            utilities = self._utilities(obs)
            chosen = max(utilities, key=utilities.get)
            reason = "weighted personality and tactical context"
        if chosen != self.tactic:
            # Force base movement choice on next tick after changing tactical intention.
            self.last_goal_at = float("-inf")
            self.tactic_since = obs.now
        self.tactic = chosen
        self._rationale = reason
        self.next_tactic_at = obs.now + 1.3 + self.traits.patience * 1.8

    def _movement_candidate(self, obs: Observation, mode: Mode,
                            threat_position: Optional[Point], exclude: Optional[Point]) -> Optional[Point]:
        candidates = [c for c in obs.candidates if c.reachable and c.path_cost >= 0
                      and (exclude is None or c.position.distance(exclude) > 1)]
        if not candidates:
            return None
        s = self.context
        def teammate_penalty(c: Candidate) -> float:
            # Spatial spacing is advisory, not magical shared enemy vision.
            return sum(max(0, 3.0 - c.position.distance(p)) * .45
                       for p in s.teammate_destinations)
        def score(c: Candidate) -> float:
            cost = min(c.path_cost, 150) * .045 + teammate_penalty(c)
            cover = clamp(c.cover)
            if self.tactic in (Tactic.RETREAT, Tactic.RELOAD):
                if cover < .2:
                    return -inf
                return cover * 3.5 - cost
            if mode == Mode.INVESTIGATE and threat_position is not None:
                return -c.position.distance(threat_position) - cost
            if self.tactic == Tactic.SEARCH:
                return (-c.position.distance(threat_position) - cost) if threat_position else -cost
            if self.tactic == Tactic.HOLD:
                return 1.8 * cover + (.75 if c.has_shot else 0) - .30 * obs.position.distance(c.position) - cost
            if self.tactic == Tactic.FLANK:
                if c.kind != "flank":
                    return -inf
                return 1.6 * cover + (1.2 if c.has_shot else 0) - cost
            if self.tactic == Tactic.PUSH:
                if s.objective is not None and s.objective_urgency > .65:
                    return -c.position.distance(s.objective) + (.2 if c.has_shot else 0) - cost
                if threat_position is not None:
                    return -c.position.distance(threat_position) + (.6 if c.has_shot else 0) + .2 * cover - cost
                return (1.1 if c.kind == "patrol" else 0) - cost
            if self.tactic == Tactic.REPOSITION:
                return (.75 if c.has_shot else 0) + .8 * cover + .3 * obs.position.distance(c.position) - cost
            return -cost
        selected = max(candidates, key=score)
        if score(selected) == -inf:
            return None
        # Holding with a viable shot doesn't require running around.
        if self.tactic == Tactic.HOLD and (selected.position.distance(obs.position) < 1.0):
            return None
        return selected.position

    def tick(self, obs: Observation, situation: Situation = Situation()) -> DynamicDecision:
        if obs.dt < 0 or obs.max_health <= 0:
            raise ValueError("invalid timing or health")
        self.context = situation
        self._current_obs = obs
        # Fast but bounded mood response to events, gradual decay to baseline.
        decay = min(1.0, obs.dt * .25)
        self.confidence += (.5 - self.confidence) * decay
        self.pressure *= (1 - decay)
        self.confidence = clamp(self.confidence + .12 * situation.eliminations -
                                .35 * situation.damage_taken)
        self.pressure = clamp(self.pressure + .95 * situation.damage_taken)
        self._choose_tactic(obs)
        decision = super().tick(obs)
        # The base class makes reload/retreat priority decisions; preserve those safety gates.
        if decision.mode == Mode.RELOAD:
            self.tactic = Tactic.RELOAD
        elif decision.mode == Mode.RETREAT:
            self.tactic = Tactic.RETREAT
        return DynamicDecision(decision, self.tactic, self.label,
                               round(self.confidence, 3), round(self.pressure, 3),
                               self._rationale)


def create_squad(count: int = 5, seed: int = 0) -> list[DynamicBot]:
    """Sample varied humans from mixed traits. No role is exclusive or permanent."""
    if count < 1:
        raise ValueError("count must be positive")
    rng = Random(seed)
    squad = []
    starts = list(_STARTING_BIASES)
    rng.shuffle(starts)
    for i in range(count):
        nickname, base = starts[i % len(starts)]
        # Each trait receives its own reproducible variation, not one shared slider.
        variant = Traits(*(clamp(v + rng.uniform(-.12, .12), .05, .95)
                           for v in vars(base).values()))
        suffix = f"-{i // len(starts) + 1}" if i >= len(starts) else ""
        squad.append(DynamicBot(nickname + suffix, variant, rng.randrange(2**31)))
    return squad


class SquadBrain:
    """Optional team coordinator. Each member still makes its own decisions.

    Shared information is limited to intended ally destinations/tactics provided
    by the caller. Enemy locations are NOT automatically shared or revealed.
    """
    def __init__(self, bots: Sequence[DynamicBot]):
        if not bots:
            raise ValueError("squad cannot be empty")
        self.bots = list(bots)
        self.priority = 0

    def tick_all(self, observations: Sequence[Observation],
                 situation: Situation = Situation()) -> list[DynamicDecision]:
        if len(observations) != len(self.bots):
            raise ValueError("one observation required per bot")
        result: list[Optional[DynamicDecision]] = [None] * len(self.bots)
        ally_destinations = list(situation.teammate_destinations)
        ally_tactics = list(situation.teammate_tactics)
        # Rotating order avoids granting the first bot permanent priority.
        n = len(self.bots)
        for j in range(n):
            i = (self.priority + j) % n
            context = replace(situation, teammate_destinations=tuple(ally_destinations),
                              teammate_tactics=tuple(ally_tactics))
            decision = self.bots[i].tick(observations[i], context)
            result[i] = decision
            ally_tactics.append(decision.tactic.value)
            if decision.action.destination is not None:
                ally_destinations.append(decision.action.destination)
        self.priority = (self.priority + 1) % n
        return [decision for decision in result if decision is not None]
