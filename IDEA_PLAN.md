# CrossFire Mobile Offline — Idea Plan

## Vision

Improve the existing offline CrossFire Mobile bots so they behave like believable, adaptive FPS opponents instead of predictable, easily stuck or stationary targets.

Use the **original game as the foundation**. Preserve its maps, Unity movement/navigation, aiming, weapons, firing, animation, health, damage, death and other gameplay systems wherever possible. The goal is to improve the bots' choices and coordination, not rebuild CrossFire Mobile or merely change a few constants.

## Desired player experience

- Bots move throughout reachable areas of the map instead of camping indefinitely or repeatedly wandering in a tiny radius.
- Bots notice relevant threats, pursue when appropriate, react to danger, reposition, and search intelligently when enemies disappear.
- Bots use cover, reload, retreat, strafe, flank, or change tactics when their situation calls for it, rather than performing a single repetitive pattern.
- Bots have varied, believable tendencies and skill levels without rigid personalities that force them to be permanent rushers or campers.
- Bots make decisions based on information they could reasonably perceive or remember; no unexplained knowledge of hidden enemies.
- Bots navigate around obstacles, recover from failed movement, and continue acting after interruptions.
- Bots aim, shoot, animate, take damage and die through the original game's systems, preserving familiar gameplay.
- Later improvements may include teammate cooperation, squad behavior, coordinated movement and tactical variety.
- Keep gameplay stable, responsive and suitable for the original Android device's performance constraints.

## Development philosophy

1. **Study before changing:** understand the original bot lifecycle and relevant game functions, fields and relationships.
2. **Reuse before replacing:** connect improved decisions to existing game systems rather than creating disconnected controllers.
3. **Small, verifiable progress:** first prove one genuinely adaptive behavior in one live bot, then expand.
4. **No fake progress:** static findings, Python simulations, and parameter patches are not proof of integrated bot intelligence.
5. **Preserve originals:** keep immutable research/source evidence separate from copies modified in implementation work.
6. **Clear branch roles:** `main` remains the research/idea foundation; `version3/implementation3` retains deeper recovered evidence and a reserved implementation workspace. Implementation begins only after an approved technical plan.

## Project organization

- `knowledge-system/`: Markdown vault, original/recovered evidence, function graph (Graphify-style), and context routing (ICM-style).
- `implementation/`: the future working copies of game files and modification/build tooling, separate from original evidence. Empty of actual bot AI until development is authorized.
- `TECHNICAL_PLAN.md`: intentionally empty until the technical approach is chosen.
- `AGENTS.md`: root-first navigation and evidence discipline.

## First meaningful milestone

Demonstrate one bot **inside the actual offline game** making and executing a new context-dependent decision through the original movement and combat systems, with a reproducible before/after observation and no major regression.

This document states *what we want*, not how native integration will be implemented.
