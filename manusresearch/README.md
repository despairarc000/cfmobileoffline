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

## Exact APK verification

The original Drive APK was downloaded read-only to `/tmp/cf_original.apk` because the branch’s manifest listed it as a required local input. Its SHA-256 is:

`96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`

The embedded `lib/armeabi-v7a/libil2cpp.so` and `assets/bin/Data/Managed/Metadata/global-metadata.dat` hashes exactly match `source-evidence/raw/libil2cpp.so` and `source-evidence/raw/global-metadata.dat`. This resolves the native/metadata pairing blocker for static analysis, but not runtime validation.

## Current bottom line

Static evidence now supports `grAI.Update` as the strongest demonstrated per-frame owner of movement-intent speed, target enumeration, path-state checks, timed destination reselection, and action dispatch. `NewDestination` still makes one sampled NavMesh candidate and ignores `SetDestination`’s result. A movement-recovery experiment remains a proposal only: live controller attachment, serialized prefab/Animator/NavMeshAgent settings, full coroutine/helper semantics, native ABI/storage, and a matched phone baseline are still required before patching.

The APK’s UnityFS `data.unity3d` payload has a stale ZIP CRC and 2,238 independently failing LZ4 blocks, including a large range intersecting `level32`. Therefore no prefab/scene wiring conclusion is promoted from the asset bundle attempt.
