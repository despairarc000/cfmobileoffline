# Version 3 bot-AI implementation workspace

This branch is the build-specific implementation workspace for the analyzed CrossFire Mobile Offline ARM32 Unity IL2CPP build. It is intentionally separate from `main`, which contains only the shared project contract.

## Workspace map

- `../analysis/`: recovered class definitions, bot relationships, and ARM disassembly excerpts.
- `native/`: read-only dynamic tracing and future native integration tools.
- `termux/`: guarded, reproducible APK patching tools. The injector modifies only the known native library entry and refuses unexpected bytes.
- `../patches/`: existing patch notes and hashes.
- `../knowledge-system/vault/`: research, decisions, test plans, and limitations.

## Target architecture

The intended long-term integration is an adaptive bot policy that reuses the game’s existing Unity systems:

1. Sense: current target, distance, visibility/angle, health, ammo, path state, velocity, grounded state, and nearby obstacles.
2. Decide: pursue, reposition, strafe, crouch/duck when supported, shoot, reload, retreat, or recover from a failed path.
3. Act: call existing NavMeshAgent movement, existing aim/rotation components, existing weapon/fire methods, and existing Animator parameters.
4. Recover: detect no-path, no-velocity, blocked, stale-target, and competing-coroutine states, then select a bounded fallback action.

The first implementation milestone is one adaptive bot in the actual APK, not a complete replacement AI for every bot. Every new native edit must be isolated, reversible, build-pinned, and tested against the original.

## Current status

Confirmed static work exists for `grAI`, `fire`, `shead`, `grsethp`, `hp`, `FP_Controller`, and `FP_CameraLook`. The current Termux patch is parameter-only: fire re-engagement `0.35 -> 0.15` and wander radius `30 -> 12` or `12 -> 30` depending on the selected experiment. It does not yet implement path recovery, physical rotation, strafing, ducking, or a new decision loop.

## Do not commit

Do not commit the original APK, modified APKs, `libil2cpp.so`, `global-metadata.dat`, Unity bundles, extracted vendor assets, private keystores, or device credentials. Store hashes and local paths in reports instead.
