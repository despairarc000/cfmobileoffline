> **2026-10-18 progress:** The original APK/native/metadata hashes now match, the missing native windows have been decoded, and E1 has host ARM/packaging results. Read [current ownership findings](GRAI_ORIGINAL_APK_CONTROL_FLOW.md) and [E1 result/phone gate](../experiments/GRAI_RECOVERY_E1_RESULTS.md). Remaining P0 work is live-mode identity and Android validation; the older table below records why the initial research gates were opened.

# Open questions and next falsifiable tests

| Priority | Question | Current confidence | Why unresolved | Smallest useful test |
|---|---|---:|---|---|
| P0 | Does the active offline match instantiate and update `grAI`? | Low | Static class presence is not runtime ownership. | Read-only trace of `Start`/`Update` in a fixed offline match. |
| P0 | Who owns movement recovery, turning, fire/reload and death transitions? | Low | Main Update, `jiaodu` and iterator bodies are absent from excerpts. | Obtain bounded disassembly or call/state trace for the listed windows. |
| P0 | What are the exact ARM/Thumb ABI, method pointer and load-bias mappings? | Low | RVA metadata is not a callable native contract. | Verify against the exact native hash and a harmless read-only hook. |
| P1 | Does a sampled destination become a complete connected path? | Low | `SamplePosition` and `SetDestination` semantics alone are insufficient. | Correlate request, pending, path status, velocity and progress. |
| P1 | Does physical body/muzzle yaw agree with Animator direction at firing? | Low | `setAnim` evidence does not establish weapon ownership. | Capture four direction/state values at shot time. |
| P1 | Are target references root objects or child colliders? | Low | `raw` compares hit GameObject equality; prefab hierarchy is unavailable. | Inspect the active prefab/collider relationship or trace actual hits. |
| P2 | Is a bounded recovery patch needed at all? | Low | Existing Update/coroutines may already recover. | First prove repeated failure while movement is intended, then compare control. |
| P2 | Can per-bot state survive respawn/map reset safely? | Low | No verified storage/lifetime scheme. | Observe object identity and lifecycle across one death/respawn. |
| P3 | Which tactical positions are genuinely useful on each map? | Low | No live geometry/candidate provider exists. | Build a small map-specific candidate fixture from authorized observations. |

## Stop conditions

Stop native implementation if the build hash mismatches, the target method is not active, ABI is uncertain, the bot is intentionally stopped, a path is only pending, or a change cannot be rolled back. Record negative results; they are evidence against the corresponding hypothesis.
