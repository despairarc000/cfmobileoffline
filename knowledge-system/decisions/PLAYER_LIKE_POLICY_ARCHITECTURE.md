# Player-like policy architecture

Status: **proposed design; not implemented in native gameplay**.

## Core decision

Preserve Unity's existing NavMeshAgent, Animator, weapon, health and death systems. Add one guarded per-bot policy owner only after the live controller and ABI are verified. The policy should choose among context-dependent actions; it must not become a second every-frame movement or damage system.

| Design claim | Confidence | Evidence label | Reasoning | Boundary / falsifier |
|---|---|---|---|---|
| Existing movement and weapon owners should be reused rather than replaced. | Medium | proposed | This minimizes ABI, lifecycle, animation and projectile conflicts in an IL2CPP patch. | If the original owner is proven unusable, compare a bounded bridge experimentally. |
| Personality should be continuous trait bias plus transient state, not five permanent classes. | Low | proposed | Cross-game FPS bot references and the historical synthesis support variation responsive to context. | This is a design goal, not evidence about this game's source. Validate through matched five-bot runs. |
| Perception must distinguish a possible enemy roster from physically visible contact. | Medium | proposed, grounded by confirmed-static `raw` | `raw` contains an occlusion gate, while roster membership alone cannot establish line of sight. | Trace the actual target acquisition and physics layers. |
| Tactical destination selection should generate candidates cheaply, reject invalid/partial routes, then rank a small set. | Medium | proposed | Unity path semantics and standard tactical-position patterns support this staged cost model. | Device profiling may force simpler sampling; `CalculatePath` ABI and allocation are unverified. |
| Squad communication should carry expiring, uncertain intent rather than omniscient enemy state. | Low | proposed | It preserves believable information constraints and avoids hidden-target synchronization. | Add only if team-state access is proven and measurable. |

## Proposed layers

1. **Identity:** verified runtime object plus respawn epoch; stable seeded traits.
2. **Perception:** actual FOV/physics visibility and confirmed audio events only.
3. **Working memory:** last seen position with expiry and increasing uncertainty; never read hidden target transforms into memory.
4. **Tactical utility:** HOLD, PUSH, FLANK, PEEK, REPOSITION, SEARCH, RELOAD or RETREAT, subject to hard validity gates.
5. **Position query:** small candidate set, local NavMesh projection, complete-path check, cover/shot tests only for top candidates.
6. **Navigation guard:** one fresh `SetDestination` writer with request IDs, cooldowns and progress accounting.
7. **Existing aim/fire owner:** bounded turning and original weapon/damage path, only after ownership is proven.
8. **Feedback:** sanitized per-bot metrics and event outcomes.

## Hard gates before scoring

Dead, friendly, occluded or invalid targets cannot be fire targets. No ammo cannot authorize firing. Partial/invalid paths cannot be movement candidates. Intentional stops, reloads, attacks, death, respawn and off-mesh traversal must be excluded from “stuck” detection. A `SetDestination` Boolean means request acceptance, not route completion.

## Implementation gate

Do not port the Python prototypes or inject a new native controller until a live bot identity, lifecycle, method ABI, command owner, target visibility, path state and rollback-capable test build are proven. The first acceptable native experiment is one isolated behavior correction, not full personalities.
