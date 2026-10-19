# Offline AI audit and E2 scope correction

Date: 2026-10-19. Owner: Codex. Branch: `version3/implementation3`. Research only; no new gameplay patch or APK.

The material correction is controller identity. E1/E1D/E2 target `grAI`, used by the recovered GR family. The user reports an unsuccessful E2 test on **Shanxi, two teams/team scores, respawn on death**. The original team-mode chain selects `TD` and its `GRais` prefabs instead. That is a strong static explanation for no visible change; the phone's installed bytes/live objects are not independently verified.

Read:

1. [Controller/mode routing, claim ledger and full family inventory](../findings/OFFLINE_AI_CONTROLLER_ROUTING.md).
2. [Team movement, sensing, aiming, shots, damage, reload and death](../findings/TEAM_BOT_BEHAVIOR.md).
3. [Function catalog: 176 selected types / 1,194 methods](OFFLINE_AI_FUNCTION_CATALOG.json).
4. [Serialized mode/prefab wiring and agent settings](OFFLINE_AI_MODE_WIRING.json).
5. [Original-byte gate replay results](../experiments/TEAM_BOT_GATE_REPLAY.json) and [read-only reproducer](../evidence/diagnostics/replay_team_bot_gates.py).

The audit indexed 726 application types / 4,076 methods and 92,928 application component records from intact decoded original ranges. Twenty-seven types have NavMeshAgent fields. These counts describe coverage, not complete understanding or live attachment. The method catalog follows bounded ARM control flow, direct edges and recognized switch patterns; indirect/generic/virtual calls and string-dispatched Unity callbacks still require interpretation. Selected field decodes check full byte consumption and resolve serialized references. Do not infer from failed scene ranges or zero-fill repairs.

New findings with practical consequences:

- Team bots schedule `Updates` every 0.1 seconds but additionally require frameCount %5==0; perception runs separately every0.2 seconds. Actual timing is unmeasured.
- `fdis`, `cess`, `AIHP` and `TD` share perception, aim, health and lifecycle ownership. Patching only movement misses important gates.
- Original `GRais.kiddai` asks integer `Random.Range(0,1)` to return1 before bot-vs-bot damage. Original ARM branch replay with valid API returns confirms that this route skips its damage body. Player damage uses a reachable Range(0,2) control. No RNG/damage fix is made here.
- Team respawn waits three seconds, destroys the character and instantiates a replacement; the non-respawn variant decrements team survivors. grAI's retained-object lifecycle is different.
- Knife bots exist under `dz`/`dai` with AIHPs and knife assets. Gun→knife→gun switching on GRais is still unproven. ite3p methods are sounds, not attack APIs.
- `AIBehaviour.Update` is a four-byte branch to FindTarget, not a return; method size alone cannot establish a stub.

Original artifact identities and claim-by-claim boundaries are in the findings. APK/native/metadata remain unchanged. Only original ARM32 libraries exist in this APK; no alternate ARM64 payload was found. Host replay passed activation-prefix, frame-gate and damage-gate controls, while no Android trace or successful gameplay result is claimed.

The next implementation must name the actual mode/controller and provide an activation clue on that owner before asking the user to judge movement. Preserve previous experiments as independently reproducible records. Do not describe their host checks as proof they applied to the user's team mode. Exact internal scene mapping for the user's `Shanxi` label remains open.
