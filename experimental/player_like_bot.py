"""Testable player-like FPS bot *decision model*, not an IL2CPP game patch.

The host game supplies observations obtained from physics/LOS and reachable
NavMesh candidates, and executes the returned action using its OWN weapon,
animation, movement and damage systems. This module has no APK dependencies.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from math import atan2, degrees, hypot
from random import Random
from typing import Optional, Sequence


@dataclass(frozen=True)
class Point:
    x: float
    z: float

    def distance(self, other: "Point") -> float:
        return hypot(self.x - other.x, self.z - other.z)


@dataclass(frozen=True)
class Target:
    id: str
    position: Point
    alive: bool = True
    visible: bool = False
    line_of_sight: bool = False
    threat: float = 0.0  # host-provided [0,1] based on recent combat events


@dataclass(frozen=True)
class Candidate:
    position: Point
    reachable: bool
    kind: str = "patrol"  # host labels: patrol, flank, cover
    cover: float = 0.0  # host-computed [0,1]; cover from the threat
    path_cost: float = 0.0  # nonnegative NavMesh path cost
    has_shot: bool = False  # line of fire toward the target from this point


@dataclass(frozen=True)
class Observation:
    now: float
    dt: float
    position: Point
    body_yaw_deg: float
    health: int
    max_health: int
    ammo: int
    targets: Sequence[Target]
    candidates: Sequence[Candidate]
    under_fire: bool = False
    can_reload: bool = True
    weapon_ready: bool = True
    path_failed: bool = False


@dataclass(frozen=True)
class Profile:
    sight_range: float = 36.0
    field_of_view_deg: float = 120.0
    effective_range: float = 24.0
    reaction_low: float = 0.25
    reaction_high: float = 0.50
    turn_deg_per_second: float = 160.0
    aim_tolerance_deg: float = 3.0
    aim_jitter_deg: float = 1.0
    shot_interval: float = 0.28
    memory_seconds: float = 4.0
    rethink_seconds: float = 1.25
    stuck_seconds: float = 1.8
    retreat_health_fraction: float = 0.28

    def __post_init__(self) -> None:
        if not (0 < self.field_of_view_deg <= 360):
            raise ValueError("field_of_view_deg must be in (0, 360]")
        if self.reaction_low < 0 or self.reaction_high < self.reaction_low:
            raise ValueError("invalid reaction range")
        if min(self.turn_deg_per_second, self.sight_range, self.effective_range,
               self.shot_interval, self.memory_seconds, self.rethink_seconds,
               self.stuck_seconds) <= 0:
            raise ValueError("timing, ranges and turn rate must be positive")
        if not (0 < self.retreat_health_fraction < 1):
            raise ValueError("retreat_health_fraction must be in (0,1)")
        if self.aim_jitter_deg < 0 or self.aim_tolerance_deg < 0:
            raise ValueError("aim values cannot be negative")


class Mode(str, Enum):
    PATROL = "patrol"
    INVESTIGATE = "investigate"
    ENGAGE = "engage"
    RETREAT = "retreat"
    RELOAD = "reload"


@dataclass(frozen=True)
class Decision:
    mode: Mode
    target_id: Optional[str]
    destination: Optional[Point]
    aim_yaw_deg: float
    fire: bool
    reload: bool
    reason: str


def angle_delta(target_deg: float, origin_deg: float) -> float:
    return (target_deg - origin_deg + 180.0) % 360.0 - 180.0


def bearing(start: Point, end: Point) -> float:
    return degrees(atan2(end.x - start.x, end.z - start.z))


class PlayerLikeBot:
    """Small, deterministic tactical policy. One instance per bot.

    This isn't a weapon or NavMesh replacement. In particular, a host MUST
    compute true line of sight and reachable destinations externally.
    """

    def __init__(self, profile: Profile = Profile(), seed: int = 0):
        self.profile = profile
        self.rng = Random(seed)
        self.target_id: Optional[str] = None
        self.last_known: Optional[Point] = None
        self.last_seen_at = float("-inf")
        self.react_until = float("inf")
        self.aim_offset_deg = 0.0
        self.aim_yaw_deg: Optional[float] = None
        self.next_shot_at = 0.0
        self.destination: Optional[Point] = None
        self.last_goal_at = float("-inf")
        self.last_position: Optional[Point] = None
        self.last_progress_at: Optional[float] = None
        self.mode = Mode.PATROL

    def _visible(self, obs: Observation) -> list[Target]:
        result: list[Target] = []
        for enemy in obs.targets:
            if not (enemy.alive and enemy.visible and enemy.line_of_sight):
                continue
            if obs.position.distance(enemy.position) > self.profile.sight_range:
                continue
            if abs(angle_delta(bearing(obs.position, enemy.position),
                               obs.body_yaw_deg)) > self.profile.field_of_view_deg / 2:
                continue
            result.append(enemy)
        return result

    def _choose_target(self, obs: Observation) -> Optional[Target]:
        visible = self._visible(obs)
        if not visible:
            return None
        def score(t: Target) -> float:
            range_score = 1.0 - min(1.0, obs.position.distance(t.position) / self.profile.sight_range)
            return range_score + 0.7 * max(0.0, min(1.0, t.threat)) + (0.5 if t.id == self.target_id else 0.0)
        return max(visible, key=score)

    def _movement_candidate(self, obs: Observation, mode: Mode,
                            threat_position: Optional[Point], exclude: Optional[Point]) -> Optional[Point]:
        valid = [c for c in obs.candidates if c.reachable and c.path_cost >= 0
                 and (exclude is None or c.position.distance(exclude) > 1.0)]
        if not valid:
            return None
        if mode == Mode.INVESTIGATE and threat_position is not None:
            return min(valid, key=lambda c: (c.position.distance(threat_position), c.path_cost)).position
        if mode == Mode.RETREAT:
            cover = [c for c in valid if c.cover > 0.2]
            if not cover:
                return None
            return max(cover, key=lambda c: 3.0 * c.cover - 0.05 * c.path_cost
                       + (0.02 * c.position.distance(threat_position) if threat_position else 0.0)).position
        if mode == Mode.ENGAGE:
            if threat_position is None:
                return None
            def tactical_score(c: Candidate) -> float:
                distance = c.position.distance(threat_position)
                range_penalty = abs(distance - self.profile.effective_range * 0.65) / self.profile.effective_range
                return (1.3 if c.kind == "flank" else 0.0) + 0.9 * c.cover + \
                    (0.7 if c.has_shot else 0.0) - range_penalty - 0.045 * c.path_cost
            return max(valid, key=tactical_score).position
        return min(valid, key=lambda c: (c.kind != "patrol", c.path_cost,
                                        obs.position.distance(c.position))).position

    def tick(self, obs: Observation) -> Decision:
        if obs.dt < 0 or obs.max_health <= 0:
            raise ValueError("dt must be nonnegative and max_health positive")
        if self.aim_yaw_deg is None:
            self.aim_yaw_deg = obs.body_yaw_deg
        chosen = self._choose_target(obs)
        if chosen is not None:
            if chosen.id != self.target_id:
                self.target_id = chosen.id
                self.react_until = obs.now + self.rng.uniform(self.profile.reaction_low,
                                                                self.profile.reaction_high)
                self.aim_offset_deg = self.rng.uniform(-self.profile.aim_jitter_deg,
                                                        self.profile.aim_jitter_deg)
            self.last_known = chosen.position
            self.last_seen_at = obs.now
        elif obs.now - self.last_seen_at > self.profile.memory_seconds:
            self.target_id = None
            self.last_known = None

        wants_reload = obs.ammo <= 0 and obs.can_reload
        if wants_reload:
            mode = Mode.RELOAD
        elif obs.under_fire and obs.health / obs.max_health < self.profile.retreat_health_fraction:
            mode = Mode.RETREAT
        elif chosen is not None:
            mode = Mode.ENGAGE
        elif self.target_id is not None and self.last_known is not None:
            mode = Mode.INVESTIGATE
        else:
            mode = Mode.PATROL

        aim_at = chosen.position if chosen is not None else self.last_known
        if aim_at is not None:
            target_yaw = bearing(obs.position, aim_at) + (self.aim_offset_deg if chosen else 0.0)
            change = angle_delta(target_yaw, self.aim_yaw_deg)
            max_step = self.profile.turn_deg_per_second * obs.dt
            self.aim_yaw_deg = (self.aim_yaw_deg + max(-max_step, min(max_step, change))) % 360

        # Reset the stuck timer when actual position makes measurable progress.
        if self.last_progress_at is None or self.last_position is None:
            self.last_progress_at = obs.now
        elif self.last_position.distance(obs.position) > 0.12:
            self.last_progress_at = obs.now
        self.last_position = obs.position
        is_stuck = (self.destination is not None
                    and obs.position.distance(self.destination) > 1.0
                    and obs.now - self.last_progress_at >= self.profile.stuck_seconds)
        goal_expired = obs.now - self.last_goal_at >= self.profile.rethink_seconds
        mode_changed = mode != self.mode
        if obs.path_failed or is_stuck or goal_expired or mode_changed:
            previous = self.destination if (obs.path_failed or is_stuck) else None
            self.destination = self._movement_candidate(obs, mode, self.last_known, previous)
            self.last_goal_at = obs.now
            self.last_progress_at = obs.now
        self.mode = mode

        aligned = (chosen is not None and abs(angle_delta(bearing(obs.position, chosen.position),
                                                        self.aim_yaw_deg)) <= self.profile.aim_tolerance_deg)
        in_range = (chosen is not None and
                    obs.position.distance(chosen.position) <= self.profile.effective_range)
        fire = (mode == Mode.ENGAGE and aligned and in_range and obs.weapon_ready
                and obs.ammo > 0 and obs.now >= self.react_until
                and obs.now >= self.next_shot_at)
        if fire:
            self.next_shot_at = obs.now + self.profile.shot_interval * self.rng.uniform(0.85, 1.15)
        reason = ("needs ammunition" if mode == Mode.RELOAD else
                  "hurt and under fire" if mode == Mode.RETREAT else
                  "visible enemy" if mode == Mode.ENGAGE else
                  "searching last sighting" if mode == Mode.INVESTIGATE else
                  "no confirmed enemy")
        if is_stuck or obs.path_failed:
            reason += "; recovering path"
        return Decision(mode, self.target_id, self.destination, self.aim_yaw_deg,
                        bool(fire), wants_reload, reason)
