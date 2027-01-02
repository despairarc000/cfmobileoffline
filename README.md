# CrossFire Mobile Offline

**Start here:** [Current state and six gameplay bugs](CURRENT_STATE.md) · [Where the advanced AI lives](knowledge-system/vault/ADVANCED_BOT_POLICY_LINEAGE_2026-12-31.md) · [All 77 side branches, pinned and classified](knowledge-system/vault/BRANCH_CATALOG_2026-12-31.md) · [Earlier implementation work](knowledge-system/vault/HISTORICAL_BRANCH_HANDOFF_2026-12-31.md).

`main` is the shared entry point for findings and decisions. It is not a combined APK or one merged gameplay implementation.

`main` is the project’s documentation-only backup and return point. It preserves the shared bot vision, knowledge-system navigation, curated evidence conventions, and research documentation. It is not an implementation branch.

When starting a new AI approach, branch from `main`. The new branch inherits the documentation and knowledge system but begins with an empty `TECHNICAL_PLAN.md` and empty `implementation/` directory. The branch author then reviews the evidence, chooses an architecture, writes the plan, and creates editable working copies only after the design is justified.

The historical Version 3 Codex approach is [`version3/implementation3`](https://github.com/despairarc000/cfmobileoffline/tree/version3/implementation3). It is one approach, not a permanent definition of the project. Other agents or future approaches should use separate branches from `main` rather than modifying the backup point.

This private repository contains static-analysis notes and reversible patch documentation for an offline Unity/IL2CPP Android build. The initial experiments studied `grAI`; current work distinguishes ordinary team `TD`/`GRais`, FFA `GR`/`grAI`, melee `dz`/`dai`, and the player input and presentation systems. Do not treat the old grAI parameter experiments below as current team AI.

The repository intentionally does **not** contain the original or patched APK, signing keystore, credentials, or private Google Drive material. The APK is approximately 1 GB and should be transferred privately when needed. Native binaries and full IL2CPP dumps remain on the appropriate approach branch or local evidence workspace, not on this backup point.

The historical initial parameter patch is documented in [`knowledge-system/vault/BOT_PATCH_NOTES.md`](knowledge-system/vault/BOT_PATCH_NOTES.md). It changes two values in a copy of `libil2cpp.so`: the fire-timing increment from `0.35` to `0.15`, and the random destination radius from `30.0` to `12.0`. These changes are unvalidated until tested on an Android device.

## Analysis files

`knowledge-system/evidence/extracts/grAI_definition.txt` and `knowledge-system/evidence/extracts/AIBehaviour_definition.txt` contain recovered IL2CPP type/method definitions. `knowledge-system/evidence/extracts/bot_classes.txt` contains the broader bot-related class extracts. `knowledge-system/evidence/extracts/grAI_key_methods_arm.txt` contains ARM32 disassembly around the key routines and their call sites.

All future binary edits should be performed on a copy, verify expected original bytes before patching, preserve the original hash, and record the resulting hash and exact offsets.

## Player-like bot research (experimental)

The `feat/player-like-bot-policy-v1` development branch adds an isolated, deterministic Python decision-policy prototype for more human-like bot behavior. It does **not** modify the original APK or `libil2cpp.so`; see [research/PLAYER_LIKE_BOT_PLAN.md](research/PLAYER_LIKE_BOT_PLAN.md) for the evidence, references, integration map, and unresolved Unity/IL2CPP hooks. Read [experimental/player_like_bot.py](experimental/player_like_bot.py) and run `python -m unittest discover -s tests -v` to verify the simulated policy.

No native behavior improvement is claimed until the real APK can be instrumented and tested.

### Native policy slice v0.1

The branch also includes a guarded first native integration slice in [`integration/NATIVE_POLICY_SLICE.md`](integration/NATIVE_POLICY_SLICE.md) and [`tools/apply_grAI_policy_patch.py`](tools/apply_grAI_policy_patch.py). It applies only the validated-build `grAI` fire-timing and destination-radius edits; it does not claim that the full Python policy is embedded in the APK.

### Adaptive personalities and squad tactics

The experimental branch additionally includes [mixed-personality bots](experimental/dynamic_squad.py), [squad-level behavior tests](tests/test_dynamic_squad.py), and [research/integration documentation](research/DYNAMIC_BOT_PERSONALITIES.md). Five reproducibly different bots can dynamically hold, push, flank, reposition, search, retreat, and reload based on context. The optional SquadBrain varies allied tactic/destination choices without revealing hidden enemies. **This is Python proof-of-concept code, not native CrossFire Mobile gameplay integration.** Local tests: 28 passed as of October 17, 2026.
