# Native navigation integration contract (future bridge)

**Status:** Source-backed design and tested Python policy only. No grAI native detour, replacement, bridge, Android APK, or live movement telemetry is implemented by this document. This is not a blind ARM patch specification.

## Source function map, analyzed ARM32 build only

| Function | RVA | Purpose | Evidence |
|---|---:|---|---|
| grAI.Update | 0xCC90F0 | main behavior frame | analysis/grAI_definition.txt |
| grAI.NewDestination | 0xCC9CEC | random wander goal producer | analysis/grAI_key_methods_arm.txt |
| NavMesh.SamplePosition | 0xCC54F4 | project candidate onto NavMesh | ARM source review |
| NavMeshAgent.SetDestination | 0xCC55D4 | submit movement goal | ARM source review |
| NavMeshAgent.get_velocity | 0xCC56DC | movement velocity | research/DYNAMIC_MOVEMENT_TRACE.md |
| NavMeshAgent.get_remainingDistance | 0xCC57B4 | current route distance | research/DYNAMIC_MOVEMENT_TRACE.md |
| NavMeshAgent.get_hasPath | 0xCC5854 | path exists | research/DYNAMIC_MOVEMENT_TRACE.md |
| NavMeshAgent.get_pathPending | 0xCC58A4 | path still calculating | research/DYNAMIC_MOVEMENT_TRACE.md |
| NavMeshAgent.set_isStopped | 0xCC59CC | stop/start movement | research/DYNAMIC_MOVEMENT_TRACE.md |

Class metadata reports grAI.agent at object offset 0x0C. These addresses/layout are not safe for a different game build. **No callsite/path telemetry has been verified on the user's device.**

## Host-to-policy inputs required

For every bot and each decision tick:
1. Actual local game time, position and per-bot identity; no recycled pointer from a despawned bot.
2. Real NavMeshAgent.pathPending, hasPath, isStopped, remainingDistance, velocity, and complete vs partial path *if runtime API confirms it exists*.
3. Real previous SetDestination return (accepted/rejected) for the correct issued goal. Acceptance does **not** prove reachability or path completion.
4. Real NavMesh sampled path candidates, verified complete and reachable, with path costs. Tactical cover/flank tags require actual map geometry, not fabricated coordinates.
5. Other game observations required by bot brain (health/ammo/weapon state, actual visible enemies with physics line-of-sight, objective state, ally destinations).

Unity may give infinity for unknown remainingDistance; do not treat infinity as zero/arrived. The standalone guard explicitly accounts for this and tests the case (https://docs.unity.com/en-us/engine/6000.0/script-reference/unityengine/ai/navmeshagent/remainingdistance).

## Per-bot control handoff

The Python spec composes \`DynamicBot\` + \`NavigationGuard\` in \`experimental/bot_controller.py\`.

\`\`\`text
Native grAI observations + actual NavMesh telemetry
    -> DynamicNavigationController.step(...)
        -> NavigationGuard.observe(...)
        -> filter truly reachable candidates and recently failing goals
        -> DynamicBot.tick(...)       (tactical personality decisions)
        -> NavigationGuard.request(...)  (only fresh / admissible goals)
    -> output.set_destination
        -> [OPTIONAL] one existing game movement writer calls SetDestination
    -> on next tick: report actual accepted bool and path status back
\`\`\`

The \`decision.action.destination\` is a **proposal**. Only \`output.set_destination\` is a new command. While native path calculation is pending, do not overwrite it each tick. The chosen tactic may change in this interval without immediately changing the native path. If movement is purposefully stopped for animation/reload, guard does not report a false stall. Reset a bot's guard on respawn.

**Important:** A Python class being testable does not mean the native APK can execute Python, or that anyone has confirmed safe IL2CPP hooking. A future native implementation must port this state/logic to an approved local test build and ensure the game's original \`grAI.Update\`, coroutines and any replacement policy do not issue conflicting movement, aim, or firing commands.

## Safe next experiment

1. Obtain a read-only **on-device** trace using the repo's \`tools/frida_trace_grai_movement.js\` on a compatible authorized device. The current script has NOT been run successfully and may require root or a Frida Gadget instrumented test build. ADB alone does not make Frida attachable.
2. Capture a blocked-destination case and log calls to \`NewDestination\`, \`SetDestination\` and path-state getters; verify ABI and accepted flag. Distinguish a real failed path from intentional stopping.
3. Confirm original \`grAI.Update\` ownership of movement and whether some coroutine retries paths. Do not disable original behavior before this.
4. Create a tiny native read-only telemetry bridge first, gated by full native library SHA-256 and reversible per-build hooks.
5. Only then implement the one-writer controller port, measure arrival/stuck outcomes and mobile frame budget with 2/5/8 bots, and enable new tactics one at a time.

Everything in this repository's new knowledge/AI source is safe to download to Termux as small text via authenticated \`gh\`. **Do not re-download, publish, or upload the user's 1 GB APK or the proprietary native library.**
