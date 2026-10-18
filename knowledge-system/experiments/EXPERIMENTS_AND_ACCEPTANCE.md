# Experiments and acceptance gates

All items are **planned** unless a dated result is explicitly labeled. Static analysis, Python tests, host ARM replay, or a rebuilt APK do not prove in-game adaptive behavior.

## E1 current status

`GRAI_RECOVERY_E1` is a narrow host-verified laboratory candidate. It extends the original `grAI.Update` non-arrival stationary gate at `0xCC9528`, uses the existing scheduler and `NewDestination`, and excludes action/reload/pending/off-mesh/death states. Host scope includes eight ARM replay scenarios, eleven tests, guarded changed ranges, source/output hashes, complete APK assembly/signature smoke checks, native/metadata/bundle readback and CRC validation. **No Android installation, live grAI trace, gameplay improvement, frame-time measurement or device respawn test has passed.**

## Baselines and phone gate

- **B0:** original unchanged APK.
- **B1:** original with bounded read-only tracing, if authorized and compatible.
- **B2:** E1 complete signed APK using a signing-compatible, data-preserving installation path.
- **B3+:** one further behavior change only after E1 phone acceptance.

Keep mode, map, weapon, difficulty, bot count, obstruction, position and duration comparable. Record negative controls and failures.

## Required phone acceptance

1. Record device/Android, mode/map, weapon, difficulty, bot count and original behavior.
2. Repeat a non-combat stationary-far case with E1; verify a new destination request and useful movement rather than a merely accepted request.
3. Check unobstructed movement, another bot, combat, reload, target loss, death/respawn and performance.
4. Stop on crash, signature conflict, persistent stalls, request flooding, wrong-mode effects or regression.
5. Record original/candidate APK/native hashes, result, confidence, rollback and all negative outcomes.

## Later gates

Only after E1 phone acceptance: complete-path recovery; target-root/collider validation; last-seen memory; contextual tactics; personalities and squad intent. Every feature remains one experiment at a time.
