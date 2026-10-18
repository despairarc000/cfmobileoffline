# E1 results and phone acceptance protocol

Date: 2026-10-18. Owner: Codex. Branch: version3/implementation3.

## Completed host results

Confidence: high within the stated host scope. Evidence label: confirmed-static for native/asset findings; host-execution result for ARM replay and tooling checks, **not confirmed-runtime in the Android game**. Provenance: exact hashes and observations in [evidence receipt](GRAI_RECOVERY_E1_EVIDENCE.json), source/guards in implementation/native/, tests in implementation/tests/.

- Original APK, native and metadata SHA-256 identities verified after Drive download. Corrected APK size: 1,062,994,494 bytes.
- Missing controller, add, three iterator bodies, jiaodu and grsethp lifecycle disassembled from the original native input.
- Eight original ARM movement-gate scenarios replayed with mocked Unity returns. Non-arrival cases never reached hasPath/velocity/retry; arrival controls did.
- Eleven host tests passed: refusal/rollback; three allowed changed ranges; source reassembly; RX segment coverage; stalled original versus candidate; motion/action/path/link exclusions; unchanged arrival/pending controls; timer reset; register/stack preservation under clobbering callees; and APK input/output refusal.
- In the six-second mocked stationary-far scenario, original: zero destination retries. E1: two retries, first after two seconds, with at least two seconds between requests. These counts are not a live-game measurement.
- Complete unsigned APK built: 1,079,771,103 bytes, SHA-256 78ec49836f9a6d66bdf6436020ecce319117e478128ea90e4143bb89fa8a3b6a.
- Complete APK signed and verified with a **local verification-only key**, excluded from Git and the Termux package: 1,063,002,775 bytes, SHA-256 adaf59df7d88b72b531e2a9ebc407e07ece445af5e1245480bb2d0249f50226e. This smoke test does not use the user's phone key.
- Full ZIP CRC checks passed. Independently read back the signed APK: candidate native hash matched; original metadata hash matched; bundle payload SHA-256 remained 3b6c075214542e7f7b2cd80beaf6f044bccd13d97f749ea30265bbec2a079530. Native payload remained four-byte aligned. Original inputs were not modified.

The package builder repairs only the demonstrated stale bundle ZIP CRC metadata, from bdcc3e03 to 57863c9a. It does not alter/decode that payload. Standard Unity LZ4 parsing still rejects some original blocks; this was not presented as repaired or used as evidence for those ranges.

## Not completed

No Android install, live grAI instance trace, in-game movement improvement, frame-time measurement, or device crash/respawn test. Architecture/gameplay acceptance is pending. A complete signed archive plus host tests is not proof of the adaptive-bot milestone.

## Planned matched phone comparison

Use the original local cf_original.apk and existing persistent local test key. Build/sign through [Termux instructions](../../implementation/termux/README.md); transfer the small source package instead of downloading the original APK again. Never commit keys/passwords, install a loose library, or silently uninstall a differently signed installation.

1. Record device/Android, mode/map, weapon, difficulty, bot count and a repeatable position/obstruction. Observe the original for a fixed duration, including a clearly roaming bot blocked short of its goal.
2. Manually test the complete signed E1 APK using a data-preserving, signing-compatible installation path. A signature conflict is a stop condition.
3. Repeat the same scenario and duration. Does the non-combat stationary bot choose another destination and resume useful movement? Compare repeated runs and negative controls; include failures, not just a successful clip.
4. Check unobstructed movement, an unaffected second bot, active combat, reload, target loss, death/respawn and ordinary bot-count performance. E1 should not request its recovery while the original action gates exclude it.
5. Record original/candidate APK/native hashes, expected/observed results, test counts, failures and rollback. Ordinary video/notes are user-observation; internal timing/state claims require actual telemetry. No ADB/Frida requirement is imposed.

Falsifier: original already recovers in the same scenario, E1 has no effect, failures are deliberate stops or pending paths, the selected mode does not use grAI, a retry fails to produce movement, or any regression outweighs recovery. Roll back rather than accepting those results as success. If the comparison passes, record only that bounded in-game action; wider adaptive behavior remains future work.
