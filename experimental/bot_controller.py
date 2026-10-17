"""Compose a dynamic bot decision and navigation guard into ONE movement request.

This is a Python-only integration CONTRACT, not a native Unity plugin.
Only the host/native game controller may execute SetDestination or fire/reload.
The output separates "suggested policy destination" from an actual *new*
movement command. An existing path is not resent on every frame.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Optional

from experimental.dynamic_squad import DynamicBot, DynamicDecision, Situation
from experimental.navigation_guard import AgentTelemetry, NavFeedback, NavigationGuard
from experimental.player_like_bot import Observation, Point


@dataclass(frozen=True)
class ControllerOutput:
    decision: DynamicDecision
    navigation: NavFeedback
    set_destination: Optional[Point]
    active_destination: Optional[Point]


class DynamicNavigationController:
    """One policy + one navigation guard per bot.

    Production host contract:
      * use actual timestamps from the same game simulation tick;
      * validate candidate complete NavMesh paths and true cover/LOS in Unity;
      * call only the game's original movement command owner with set_destination
        IF it is not None; preserve original animation/firing ownership;
      * on the next tick report the actual bool SetDestination return for that
        dispatched goal (otherwise None);
      * when respawning, construct a new DynamicBot and reset the guard.
    """

    def __init__(self, bot: DynamicBot, guard: Optional[NavigationGuard] = None):
        self.bot = bot
        self.guard = guard if guard is not None else NavigationGuard()

    def step(self, obs: Observation, nav: AgentTelemetry,
             situation: Situation = Situation()) -> ControllerOutput:
        if abs(nav.now - obs.now) > 1e-4:
            raise ValueError("observation and nav telemetry must use the same tick timestamp")
        if nav.position.distance(obs.position) > self.guard.config.goal_match_radius:
            raise ValueError("nav position and bot observation differ; refusing mixed-entity telemetry")

        feedback = self.guard.observe(nav)
        safe_candidates = self.guard.filter_candidates(obs.candidates, obs.now)
        safe_observation = replace(
            obs,
            candidates=safe_candidates,
            path_failed=bool(obs.path_failed or feedback.path_failed),
        )
        tactical = self.bot.tick(safe_observation, situation)
        wanted = tactical.action.destination

        command = wanted if self.guard.request(wanted, obs.now) else None
        return ControllerOutput(tactical, feedback, command, self.guard.goal)
