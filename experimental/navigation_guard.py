"""Host-independent navigation monitor for a *future* Unity/IL2CPP adapter.

This code does NOT run inside the Android game or set a Unity destination.
The game host must call NavMeshAgent.SetDestination itself, report reliable
telemetry and supply truly path-complete reachable candidates. Per-bot
instances keep failed goals quarantined for a short time rather than looping.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from math import isfinite
from typing import Optional, Sequence, TypeVar

from experimental.player_like_bot import Point

CandidateT = TypeVar("CandidateT")


class NavPhase(str, Enum):
    IDLE = "idle"
    STARTING = "starting"
    PENDING = "pending"
    MOVING = "moving"
    STOPPED = "intentionally_stopped"
    ARRIVED = "arrived"
    FAILED = "failed"


@dataclass(frozen=True)
class NavConfig:
    start_grace: float = 0.75
    pending_timeout: float = 3.0
    stuck_timeout: float = 2.8
    progress_distance: float = 0.25
    min_velocity: float = 0.05
    arrival_radius: float = 0.9
    goal_match_radius: float = 1.0
    failed_goal_cooldown: float = 5.0

    def __post_init__(self):
        fields = vars(self)
        if any(not isfinite(value) or value <= 0 for value in fields.values()):
            raise ValueError("all navigation config thresholds must be finite and positive")


@dataclass(frozen=True)
class AgentTelemetry:
    """Telemetry measured on the game side; no unobserved enemy/nav shortcuts."""
    now: float
    position: Point
    path_pending: bool
    has_path: bool
    is_stopped: bool = False
    remaining_distance: Optional[float] = None
    speed: float = 0.0  # measured world units / second
    path_complete: Optional[bool] = None  # None if game API not yet verified
    set_destination_accepted: Optional[bool] = None  # most recently submitted goal

    def __post_init__(self):
        if not isfinite(self.now):
            raise ValueError("now must be finite")
        if not isfinite(self.speed) or self.speed < 0:
            raise ValueError("speed cannot be negative or nonfinite")
        # Unity can report infinity when the remaining path distance is unknown.
        # Only NaN/negative values are invalid. An infinite value is NOT arrival.
        if self.remaining_distance is not None and (
            self.remaining_distance != self.remaining_distance or self.remaining_distance < 0
        ):
            raise ValueError("remaining distance cannot be negative or NaN")
        if not all(isfinite(v) for v in (self.position.x, self.position.z)):
            raise ValueError("position must be finite")


@dataclass(frozen=True)
class NavFeedback:
    phase: NavPhase
    path_failed: bool
    goal: Optional[Point]
    reason: str


class NavigationGuard:
    """One instance PER bot; call observe after every native movement state read.

    Typical host flow:
      1. guard.observe(AgentTelemetry(...)) -> NavFeedback
      2. safe_candidates = guard.filter_candidates(host_candidates, now)
      3. bot.tick(replace(observation, candidates=safe_candidates,
                          path_failed=observation.path_failed or feedback.path_failed))
      4. Only if guard.request(destination, now) returns True: have the sole
         native movement writer call SetDestination(destination).
      5. Report that call's actual Boolean result on the next observation.

    Do not call request for an unchanged goal every frame. No native hook exists.
    """

    def __init__(self, config: NavConfig = NavConfig()):
        self.config = config
        self.goal: Optional[Point] = None
        self.goal_since: Optional[float] = None
        self.progress_position: Optional[Point] = None
        self.progress_since: Optional[float] = None
        self.last_now: Optional[float] = None
        self.last_position: Optional[Point] = None
        self.pending = False
        self.phase = NavPhase.IDLE
        self._blocked: list[tuple[Point, float]] = []

    def reset(self) -> None:
        """Use when a bot respawns, the NavMesh is rebuilt or a match restarts."""
        self.goal = None
        self.goal_since = None
        self.progress_position = None
        self.progress_since = None
        self.last_now = None
        self.last_position = None
        self.pending = False
        self.phase = NavPhase.IDLE
        self._blocked.clear()

    def _clock(self, now: float) -> None:
        if not isfinite(now):
            raise ValueError("now must be finite")
        if self.last_now is not None and now < self.last_now:
            raise ValueError("navigation time cannot move backwards")
        self.last_now = now
        self._blocked = [(point, until) for point, until in self._blocked if now < until]

    def is_blocked(self, position: Point, now: float) -> bool:
        if not all(isfinite(v) for v in (position.x, position.z)):
            raise ValueError("goal must be finite")
        return any(now < until and position.distance(point) <= self.config.goal_match_radius
                   for point, until in self._blocked)

    def filter_candidates(self, candidates: Sequence[CandidateT], now: float) -> list[CandidateT]:
        """Accept existing host-confirmed reachability, never invent it."""
        return [
            c for c in candidates
            if getattr(c, "reachable", False)
            and isfinite(getattr(c, "path_cost", float("nan")))
            and getattr(c, "path_cost", -1) >= 0
            and not self.is_blocked(c.position, now)
        ]

    def request(self, destination: Optional[Point], now: float) -> bool:
        """True = a fresh request may be issued by the *external* native owner."""
        self._clock(now)
        if destination is None:
            return False
        if not all(isfinite(v) for v in (destination.x, destination.z)):
            raise ValueError("goal must be finite")
        if self.is_blocked(destination, now):
            return False
        if self.goal is not None:
            if self.goal.distance(destination) <= self.config.goal_match_radius:
                return False  # don't spam SetDestination each frame
            if self.pending or (
                self.goal_since is not None and now - self.goal_since < self.config.start_grace
            ):
                return False  # prevent racing a previous request before Unity has processed it
        self.goal = destination
        self.goal_since = now
        self.progress_since = now
        self.progress_position = self.last_position
        self.pending = False
        self.phase = NavPhase.STARTING
        return True

    def _failure(self, now: float, reason: str) -> NavFeedback:
        failed_goal = self.goal
        if failed_goal is not None:
            self._blocked.append((failed_goal, now + self.config.failed_goal_cooldown))
        self.goal = None
        self.goal_since = None
        self.progress_since = None
        self.progress_position = None
        self.pending = False
        self.phase = NavPhase.FAILED
        return NavFeedback(self.phase, True, failed_goal, reason)

    def _arrive(self) -> NavFeedback:
        goal = self.goal
        self.goal = None
        self.goal_since = None
        self.progress_since = None
        self.progress_position = None
        self.pending = False
        self.phase = NavPhase.ARRIVED
        return NavFeedback(self.phase, False, goal, "arrival confirmed")

    def observe(self, t: AgentTelemetry) -> NavFeedback:
        self._clock(t.now)
        self.last_position = t.position
        if self.goal is None or self.goal_since is None:
            self.phase = NavPhase.IDLE
            return NavFeedback(self.phase, False, None, "no active destination")

        age = t.now - self.goal_since
        if t.set_destination_accepted is False:
            return self._failure(t.now, "SetDestination rejected the requested goal")

        arrived_by_position = t.position.distance(self.goal) <= self.config.arrival_radius
        # A zero remainingDistance can belong to a PREVIOUS destination before
        # Unity has accepted/processed the new path. Wait for startup grace.
        arrived_by_engine = (age >= self.config.start_grace
                             and t.remaining_distance is not None
                             and t.remaining_distance <= self.config.arrival_radius
                             and t.has_path and not t.path_pending)
        if arrived_by_position or arrived_by_engine:
            return self._arrive()

        if t.is_stopped:
            # Stopped by weapon/reload/death/animation code is not a nav failure.
            # Suspend both the pending and displacement timeout clocks.
            self.goal_since = t.now
            self.progress_since = t.now
            self.progress_position = t.position
            self.pending = False
            self.phase = NavPhase.STOPPED
            return NavFeedback(self.phase, False, self.goal, "agent intentionally stopped")

        if t.path_pending:
            self.pending = True
            if age >= self.config.pending_timeout:
                return self._failure(t.now, "path request exceeded pending timeout")
            self.phase = NavPhase.PENDING
            return NavFeedback(self.phase, False, self.goal, "path still calculating")
        self.pending = False
        if age < self.config.start_grace:
            self.phase = NavPhase.STARTING
            return NavFeedback(self.phase, False, self.goal, "within movement startup grace")
        if t.path_complete is False:
            return self._failure(t.now, "path is partial or invalid")
        if not t.has_path:
            return self._failure(t.now, "no usable path after startup grace")

        if self.progress_position is None:
            self.progress_position = t.position
            self.progress_since = t.now
        elif t.position.distance(self.progress_position) >= self.config.progress_distance:
            self.progress_position = t.position
            self.progress_since = t.now
        elif (self.progress_since is not None
              and t.now - self.progress_since >= self.config.stuck_timeout
              and (t.speed < self.config.min_velocity
                   or t.now - self.progress_since >= 2 * self.config.stuck_timeout)):
            return self._failure(t.now, "no measurable progress despite usable path")

        self.phase = NavPhase.MOVING
        return NavFeedback(self.phase, False, self.goal, "movement in progress")
