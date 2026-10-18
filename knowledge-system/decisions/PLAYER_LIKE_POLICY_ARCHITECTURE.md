# Player-like policy architecture

Status: **proposed design; not implemented as full adaptive native gameplay**. The bounded E1 movement-recovery laboratory candidate is host-verified and separately documented; Android acceptance is pending.

## Current evidence boundary

The new `manusresearch/` analysis strengthens the seam: `grAI.Update` is the demonstrated static per-frame owner, it already calls `LookAt` for accepted combat targets, and it already performs timed non-arrival reselection. Therefore the next policy must augment this owner rather than compete with it. The old “missing physical rotation” and “Update body unavailable” narratives are superseded for static analysis.

| Design claim | Confidence | Evidence label | Reasoning | Boundary / falsifier |
|---|---|---|---|---|
| Existing Update/agent/action/weapon owners should be reused. | High as design constraint | proposed, grounded by confirmed-static ownership | New control-flow evidence shows one owner already writes movement state, target state, LookAt and action dispatch. | A live trace could reveal another active co-owner. |
| E1 is the appropriate first bounded experiment before personalities. | High as sequencing decision | proposed / host-verified experiment | It changes one non-arrival stationary gate, preserves original destination/action paths and has host controls. | Phone comparison can reject it for no effect, deliberate-stop mismatch or regression. |
| Personality should remain continuous trait bias plus transient state, not five permanent classes. | Low | proposed | Historical FPS design references and the goal support responsive variation. | This remains future work after runtime state/lifecycle evidence. |
| Perception must distinguish roster membership from visible contact. | Medium | proposed, grounded by confirmed-static `raw` | `raw` raycasts and checks hit identity plus hemisphere, but range/mask/caller semantics remain incomplete. | Prefab/collider and runtime target traces may alter the implementation. |
| Candidate selection should later use bounded local path-valid queries. | Medium | proposed | `NewDestination` still ignores route completion; E1 deliberately does not solve that. | ABI/allocation/path-status and phone performance must be proven first. |

## Layer boundary

1. **Original owner:** `grAI.Update`, `add`, `raw`, `LookAt`, action coroutines, damage/death paths.
2. **E1 recovery seam:** only when `hp`, action, reload, pending and off-mesh gates permit; reuse existing `dao`/`nextfire` scheduler.
3. **Future perception:** verified visible contacts and expiry, never hidden transforms.
4. **Future tactical utility:** HOLD/PUSH/FLANK/SEARCH/RETREAT only after a valid observation provider and path/command owner.
5. **Future personality/squad layer:** low-frequency, per-bot state with explicit respawn/map resets and measured mobile cost.

## Hard gates

Dead, friendly, occluded or invalid targets cannot be fire targets. No ammo cannot authorize firing. Partial/invalid paths cannot be movement candidates. Intentional stops, reloads, attacks, death, respawn and off-mesh traversal must be excluded from stuck detection. `SetDestination` acceptance is not route completion. Direct health writes are never a substitute for original firing.

## Implementation gate

Do not port the Python prototypes or add a second native controller until E1 has a matched phone result and the exact native ABI/storage/lifecycle is proven. The first accepted milestone is one isolated, reversible in-game action; full adaptive personalities remain future work.
