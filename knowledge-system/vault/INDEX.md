# Version 3 knowledge vault

## Evidence labels

- **confirmed-static**: directly supported by recovered metadata, bytes, or disassembly.
- **confirmed-runtime**: observed on the phone or a compatible instrumented runtime, with build identity recorded.
- **user-observation**: behavior reported from device testing but not independently instrumented.
- **inferred**: a reasoned interpretation that still needs runtime confirmation.
- **proposed**: a design or patch idea, not an implemented fact.

## Current evidence set

- `../analysis/grAI_definition.txt`: recovered grAI fields and method declarations.
- `../analysis/grAI_key_methods_arm.txt`: ARM disassembly around movement and action routines.
- `DYNAMIC_MOVEMENT_TRACE.md`: static movement map and read-only trace plan.
- `DAMAGE_DEATH_REVIEW.md`: health, feedback, and death-path review.
- `PLAYER_LIKE_BOT_PLAN.md`: proposed adaptive-policy direction.
- `DYNAMIC_BOT_PERSONALITIES.md`: proposed behavior variation ideas.
- `NATIVE_POLICY_SLICE.md`: current guarded native integration limits.

## Open architectural questions

1. Does `grAI` physically rotate its Transform, or only update Animator blend values?
2. Which coroutine owns wandering, pursuit, reload, and attack transitions?
3. What exact condition causes a bot to remain stopped after a failed NavMesh sample or path?
4. Which existing Animator parameters represent strafe-left, strafe-right, crouch, hit reaction, and death?
5. Which projectile/effect prefab owns bullet traces for each weapon?
6. Can one bot be given a separate policy state without changing global lists or shared singleton state?

All future changes should close one question at a time and include a device test result.
