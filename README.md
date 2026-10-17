# CrossFire Mobile Offline — static bot analysis

This private repository contains static-analysis notes and reversible patch documentation for an offline Unity/IL2CPP Android build. The focus is the `grAI` bot behavior: movement, target selection, aiming, firing, and coroutine state transitions.

The repository intentionally does **not** contain the original or patched APK, signing keystore, credentials, or private Google Drive material. The APK is approximately 1 GB and should be transferred privately when needed. Native binaries and full IL2CPP dumps are also kept out of this initial repository upload; the checked-in text extracts and ARM disassembly are the working analysis record.

The initial experimental patch is documented in [`patches/BOT_PATCH_NOTES.md`](patches/BOT_PATCH_NOTES.md). It changes two values in a copy of `libil2cpp.so`: the fire-timing increment from `0.35` to `0.15`, and the random destination radius from `30.0` to `12.0`. These changes are unvalidated until tested on an Android device.

## Analysis files

`analysis/grAI_definition.txt` and `analysis/AIBehaviour_definition.txt` contain recovered IL2CPP type/method definitions. `analysis/bot_classes.txt` contains the broader bot-related class extracts. `analysis/grAI_key_methods_arm.txt` contains ARM32 disassembly around the key routines and their call sites.

All future binary edits should be performed on a copy, verify expected original bytes before patching, preserve the original hash, and record the resulting hash and exact offsets.

## Player-like bot research (experimental)

The `feat/player-like-bot-policy-v1` development branch adds an isolated, deterministic Python decision-policy prototype for more human-like bot behavior. It does **not** modify the original APK or `libil2cpp.so`; see [research/PLAYER_LIKE_BOT_PLAN.md](research/PLAYER_LIKE_BOT_PLAN.md) for the evidence, references, integration map, and unresolved Unity/IL2CPP hooks. Read [experimental/player_like_bot.py](experimental/player_like_bot.py) and run `python -m unittest discover -s tests -v` to verify the simulated policy.

No native behavior improvement is claimed until the real APK can be instrumented and tested.

### Native policy slice v0.1

The branch also includes a guarded first native integration slice in [`integration/NATIVE_POLICY_SLICE.md`](integration/NATIVE_POLICY_SLICE.md) and [`tools/apply_grAI_policy_patch.py`](tools/apply_grAI_policy_patch.py). It applies only the validated-build `grAI` fire-timing and destination-radius edits; it does not claim that the full Python policy is embedded in the APK.

### Adaptive personalities and squad tactics

The experimental branch additionally includes [mixed-personality bots](experimental/dynamic_squad.py), [squad-level behavior tests](tests/test_dynamic_squad.py), and [research/integration documentation](research/DYNAMIC_BOT_PERSONALITIES.md). Five reproducibly different bots can dynamically hold, push, flank, reposition, search, retreat, and reload based on context. The optional SquadBrain varies allied tactic/destination choices without revealing hidden enemies. **This is Python proof-of-concept code, not native CrossFire Mobile gameplay integration.** Local tests: 28 passed as of October 17, 2026.
