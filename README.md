## First playable-bot roaming experiment (source-prepared, not installed)

The user observed bots lingering in local regions. The existing basic botpatch used `Random.insideUnitSphere * 12`, narrower than the original radius 30. The independent [R1 roaming experiment](research/ROAMING_RADIUS_EXPERIMENT_2026-10-18.md) provides an exact-SHA-guarded, local-only [Termux check/build tool](termux/roam_experiment.py) that restores 12→30 **in a separate signed test APK**, preserving the existing fire-timing edit. It now supports the user's existing OpenJDK 17 `keytool` + `jarsigner` **v1-only** workflow, including bounded metadata-only repair of stale CRCs in a temporary staged Unity asset ZIP; official `zipalign` + `apksigner` remains preferred when available. Android 11+ rejects v1-only APKs targeting API 30+, so no installability is claimed. It never modifies installed games or uploads game binaries. This is **not** a working advanced AI/personality integration and cannot improve the original unmodified radius-30 build. There is no on-device A/B result yet.

## Phase 2: static native call decision gates

The [Phase 2 research](research/PHASE2_STATIC_TARGET_GATES.md) identifies a candidate 90-degree angular gate in `grAI.raw` from inspected ARM disassembly. The new [local-only ARM branch tool](termux/phase2_flow.py) and [tests](tests/test_phase2_flow.py) provide method-entry syntactic reachability and conditional branch hints without ADB/Frida, downloads of game files, or native patches. The Phase 2 on-phone result remains pending.

## Low-data GitHub–Termux diagnostic bridge

[Command-only installation and low-data estimates](bridge/README.md) · [restricted worker source](bridge/termux_worker.py) · [mocked security tests](tests/test_termux_bridge.py).

The worker polls a **private GitHub author-filtered issue queue** only while the user runs it in Termux. It has just four permitted read-only actions: health, APK native fingerprint, Phase 1 static call summary, and ADB/Frida availability. It never downloads the game, uploads private APK/ELF bytes, modifies app files, or accepts arbitrary commands from an issue. This is **not an SSH link or automatic 24/7 assistant**; first actual Termux round-trip remains pending.

## Phase 1 native bot diagnostics (existing APK)

**Start here:** [Phase 1 command-only Termux guide](research/PHASE1_COMMAND_ONLY.md). The [one-command bootstrap](termux/phase1_start.sh) downloads only two small research scripts, verifies the already-local `cf.apk` native library hash, maps selected ARM32 function calls through ELF PT_LOAD segments and reports authorized debugging capability. [The Python analyzer](termux/phase1_probe.py) produces a small **local** report and prepares an optional [Frida activity counter template](termux/phase1_activity_template.js). No large APK, native binary, keys or saved data are uploaded, and no game process is attached automatically.

**Not yet a gameplay change:** the generated Frida script is a future read-only diagnostic with only 16-byte prologue guards, NOT a full installed-binary verification. Running it requires compatible authorized native instrumentation; a normal nonroot ADB connection alone is insufficient.

## Command-only Termux quickstart

For downloading the small private toolkit directly using commands, and then locating/reusing the already installed APK without a 1 GB Internet download, follow [termux/COMMAND_ONLY_START.md](termux/COMMAND_ONLY_START.md). The command entry point is `termux/cfbot.sh`; commands include `setup`, `find`, `packages`, `recover`, `inspect`, `patch`, `doctor`, and `update`. The patch is still only the two historical constant edits, not dynamic personality AI in-game.

# CrossFire Mobile Offline — static bot analysis

This private repository contains static-analysis notes and reversible patch documentation for an offline Unity/IL2CPP Android build. The focus is the `grAI` bot behavior: movement, target selection, aiming, firing, and coroutine state transitions.

The repository intentionally does **not** contain the original or patched APK, signing keystore, credentials, or private Google Drive material. The APK is approximately 1 GB and should be transferred privately when needed. Native binaries and full IL2CPP dumps are also kept out of this initial repository upload; the checked-in text extracts and ARM disassembly are the working analysis record.

The initial experimental patch is documented in [`patches/BOT_PATCH_NOTES.md`](patches/BOT_PATCH_NOTES.md). It changes two values in a copy of `libil2cpp.so`: the fire-timing increment from `0.35` to `0.15`, and the random destination radius from `30.0` to `12.0`. These changes are unvalidated until tested on an Android device.

## Analysis files

`analysis/grAI_definition.txt` and `analysis/AIBehaviour_definition.txt` contain recovered IL2CPP type/method definitions. `analysis/bot_classes.txt` contains the broader bot-related class extracts. `analysis/grAI_key_methods_arm.txt` contains ARM32 disassembly around the key routines and their call sites.

All future binary edits should be performed on a copy, verify expected original bytes before patching, preserve the original hash, and record the resulting hash and exact offsets.

## Research: player-like bot behavior and native feasibility

The [2026-10-18 research synthesis](research/BOT_RESEARCH_2026-10-18.md), [tactical and personality architecture](research/BEHAVIOR_ARCHITECTURE.md), [native implementation options](research/NATIVE_IMPLEMENTATION_OPTIONS.md), and [A/B experiments](research/EXPERIMENT_AND_ACCEPTANCE.md) identify what we can and cannot infer about `grAI`. The [source evidence auditor](tools/research_evidence_audit.py) checks known addresses and flags missing native method bodies, while the [Frida 17-compatible read-only probe](tools/frida_trace_grai_movement_v2.js) prepares limited local activity counting. **Neither the Frida trace nor a new real-game native behavior patch has been validated or run on a device.**

```sh
python3 tools/context_router.py research
python3 tools/research_evidence_audit.py --validate
python3 -m unittest discover -s tests -v
```

## Development knowledge and navigation foundation

The active development branch adds a lightweight, **Git-native knowledge system**: [root AGENTS.md](AGENTS.md), [knowledge/CURRENT_STATE.md](knowledge/CURRENT_STATE.md), [knowledge/INDEX.md](knowledge/INDEX.md), [navigation evidence ledger](knowledge/NAVIGATION.md), [function graph](knowledge/GRAPH.json), and [topic route CLI](tools/context_router.py). It is ICM-inspired routing, **not** an installed external knowledge service. Verify with:

```sh
python3 tools/context_router.py navigation
python3 tools/context_router.py --validate
python3 -m unittest discover -s tests -v
```

The new [portable navigation guard](experimental/navigation_guard.py), [personality-to-navigation controller](experimental/bot_controller.py), and [synthetic telemetry tests](tests/test_navigation_guard.py) distinguish pending, accepted, rejected, intentionally stopped, arrived and stuck paths, quarantine failing destination points, and emit only a freshly admissible movement request. See the [native bridge contract](integration/NAVIGATION_BRIDGE_CONTRACT.md) for what remains unverified. These are **not yet installed in the Unity game**, and no new Android APK was generated by this branch.

## Player-like bot research (experimental)

The `feat/player-like-bot-policy-v1` development branch adds an isolated, deterministic Python decision-policy prototype for more human-like bot behavior. It does **not** modify the original APK or `libil2cpp.so`; see [research/PLAYER_LIKE_BOT_PLAN.md](research/PLAYER_LIKE_BOT_PLAN.md) for the evidence, references, integration map, and unresolved Unity/IL2CPP hooks. Read [experimental/player_like_bot.py](experimental/player_like_bot.py) and run `python -m unittest discover -s tests -v` to verify the simulated policy.

No native behavior improvement is claimed until the real APK can be instrumented and tested.

### Native policy slice v0.1

The branch also includes a guarded first native integration slice in [`integration/NATIVE_POLICY_SLICE.md`](integration/NATIVE_POLICY_SLICE.md) and [`tools/apply_grAI_policy_patch.py`](tools/apply_grAI_policy_patch.py). It applies only the validated-build `grAI` fire-timing and destination-radius edits; it does not claim that the full Python policy is embedded in the APK.

### Adaptive personalities and squad tactics

The experimental branch additionally includes [mixed-personality bots](experimental/dynamic_squad.py), [squad-level behavior tests](tests/test_dynamic_squad.py), and [research/integration documentation](research/DYNAMIC_BOT_PERSONALITIES.md). Five reproducibly different bots can dynamically hold, push, flank, reposition, search, retreat, and reload based on context. The optional SquadBrain varies allied tactic/destination choices without revealing hidden enemies. **This is Python proof-of-concept code, not native CrossFire Mobile gameplay integration.** Local tests: 28 passed as of October 17, 2026.


## No-redownload local APK reuse (experimental)

The [Termux local APK reuse guide](termux/LOCAL_APK_REUSE.md) explains how to inspect an APK you already have, or recover a single-file installed APK over authorized local ADB, **without downloading the game again**. [The new safe patcher](termux/local_apk_patch.py) checks exact original/native hashes, patches a local copy, ZIP-aligns before APK signing, and verifies results; unit tests include a mocked-signing APK repack. The old Termux entry point now delegates to it.

**Important:** These packaging tools still apply only the old two constants (fire timing and wander radius). They do not install the dynamic camper/rusher/sweaty/squad Python personalities into the actual Unity IL2CPP game. That requires game-specific native hooks and device tests.
