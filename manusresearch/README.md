# `manusresearch/`

This folder contains the reverse-engineering findings produced for branch `version3/implementation3`. It is deliberately separate from `implementation/`, `source-evidence/raw/`, and the existing knowledge vault. No APK, raw ELF, metadata file, Unity payload, or implementation file was modified.

## Research scope

The goal is to understand the original offline bot systems well enough to support one evidence-gated adaptive behavior while preserving the game’s movement, aiming, weapons, firing, animation, health, damage, death, and Android packaging systems. The current work is static/reproducibility research. It does not claim that adaptive AI exists, that a patch is safe, or that gameplay was improved.

## Confidence labels

- **HIGH:** directly measured from immutable bytes, exact instruction effects, hashes, or explicit repository rules.
- **MID/MEDIUM:** a coherent interpretation supported by multiple static effects, but dependent on generated names, unresolved helper semantics, or unverified ownership.
- **LOW:** hypothesis, proposed architecture, or conclusion blocked by missing runtime/asset/ABI evidence.
- **CONFIRMED-RUNTIME:** reserved for matched device/emulator observations. No adaptive-bot result in this folder currently has this label.

Every report explains how its conclusions were derived and lists falsifiable next tests.

## Reports

1. [`01-movement-navigation.md`](01-movement-navigation.md) — NavMeshAgent ownership, destination sampling, speed-based stopping, and weak timed reselection.
2. [`02-perception-targeting.md`](02-perception-targeting.md) — raycast, hit-GameObject identity, front-hemisphere gate, target fields, and missing memory/search proof.
3. [`03-combat-damage-death.md`](03-combat-damage-death.md) — ammo/action coroutine effects, fire-to-damage routes, health, death, and respawn gaps.
4. [`04-animation-runtime-ownership.md`](04-animation-runtime-ownership.md) — Animator writes, rotation/root-motion uncertainty, controller ownership, and lifecycle gaps.
5. [`05-architecture-and-experiments.md`](05-architecture-and-experiments.md) — adaptive architecture, bounded recovery experiment, controls, and falsifiable gates.
6. [`06-native-apk-evidence.md`](06-native-apk-evidence.md) — ARM32/IL2CPP, hashes, ABI/insertion risks, and complete-APK rebuild constraints.
7. [`07-unity-assets-wiring.md`](07-unity-assets-wiring.md) — exact APK pairing and the confirmed UnityFS payload-integrity failure that blocks safe prefab/scene extraction.
8. [`08-unity-assets-forensic-index.md`](08-unity-assets-forensic-index.md) — reserved forensic-index output; any result must be treated as invalid if generated from synthetic-block data.
9. [`09-native-control-analysis.md`](09-native-control-analysis.md) — new instruction-level analysis of `Start`, `Update`, `add`, and `kii1`/`oves`/`rell` iterator bodies.
10. [`09-grai-control-disassembly.txt`](09-grai-control-disassembly.txt) — reproducible ARM disassembly source for report 09.
11. [`00-MASTER_REVERSE_ENGINEERING_REPORT.md`](00-MASTER_REVERSE_ENGINEERING_REPORT.md) — first-cycle synthesis of reports 01–06 and routed branch evidence.

### Round 2: E1 and implementation-readiness audits

The ten focused audits below challenge the host-verified E1 recovery candidate without treating it as phone-accepted gameplay. [`20-ROUND2-SYNTHESIS.md`](20-ROUND2-SYNTHESIS.md) reconciles them into a prioritized next-stage roadmap.

- [`round2-01-e1-contract.md`](round2-01-e1-contract.md) — E1 predicate, scope, acceptance gaps, and host/runtime evidence boundary.
- [`round2-02-patch-guards.md`](round2-02-patch-guards.md) — exact-byte guards, schema validation, bounds, overlap, rollback, and atomic-output risks.
- [`round2-03-arm-abi.md`](round2-03-arm-abi.md) — ARM state, register/VFP preservation, stack, hidden arguments, ELF padding, and unwind uncertainty.
- [`round2-04-host-tests.md`](round2-04-host-tests.md) — host-test coverage, mocked behavior, false confidence, and deterministic test gaps.
- [`round2-05-apk-workflow.md`](round2-05-apk-workflow.md) — copy-only APK rebuild, CRC, signing, alignment, certificate, and update risks.
- [`round2-06-control-ownership.md`](round2-06-control-ownership.md) — corrected movement/action/rotation/target-loss ownership map.
- [`round2-07-prefab-navmesh.md`](round2-07-prefab-navmesh.md) — provenance of 25 prefab records, manager-edge gap, and conflicting UnityFS counts.
- [`round2-08-lifecycle-coroutines.md`](round2-08-lifecycle-coroutines.md) — `kii1`/`rell`/`oves`, transition ordering, timer staleness, and lifecycle interference.
- [`round2-09-adaptive-next-stage.md`](round2-09-adaptive-next-stage.md) — readiness of complete-path recovery, search, reposition, cover, retreat, personalities, and teamwork.
- [`round2-10-phone-protocol.md`](round2-10-phone-protocol.md) — matched original/candidate/rollback phone acceptance protocol.

## Exact APK verification

The original Drive APK was downloaded read-only to `/tmp/cf_original.apk` because the branch’s manifest listed it as a required local input. Its SHA-256 is:

`96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`

The embedded `lib/armeabi-v7a/libil2cpp.so` and `assets/bin/Data/Managed/Metadata/global-metadata.dat` hashes exactly match `source-evidence/raw/libil2cpp.so` and `source-evidence/raw/global-metadata.dat`. This resolves the native/metadata pairing blocker for static analysis, but not runtime validation.

## Current bottom line

Static evidence now supports `grAI.Update` as the strongest demonstrated per-frame owner of movement-intent speed, target enumeration, path-state checks, timed destination reselection, and action dispatch. The branch contains E1 as a host-verified laboratory candidate: it adds a guarded zero-velocity, non-arrival recovery hook while preserving original action gates. E1 is not phone-accepted gameplay; live controller attachment, serialized prefab/Animator/NavMeshAgent settings, full coroutine/helper semantics, native ABI/storage, Android signing/update compatibility, and a matched phone baseline remain required before claiming improvement.

The APK’s UnityFS `data.unity3d` payload has a stale ZIP CRC and 2,238 independently failing LZ4 blocks, including a large range intersecting `level32`. Therefore no prefab/scene wiring conclusion is promoted from the asset bundle attempt.
