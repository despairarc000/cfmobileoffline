> **Current layout (2026-10-18):** All findings, historical patch documentation, recovered extracts, source-evidence records, Graphify relationships and ICM routes are under `knowledge-system/`. `implementation/` is reserved and contains documentation only. Version 3 additionally retains its four unchanged raw recovered artifacts under `source-evidence/raw/`. The top-level `knowledge-system/evidence/extracts/`, `knowledge-system/vault/`, and `knowledge-system/evidence/` directories were migrated. See `knowledge-system/README.md` for authoritative paths.

# CrossFire Mobile Offline — clean documentation foundation

`main` is the project’s documentation-only backup and return point. It preserves the shared bot vision, knowledge-system navigation, curated evidence conventions, and research documentation. It is not an implementation branch.

When starting a new AI approach, branch from `main`. The new branch inherits the documentation and knowledge system but begins with an empty `TECHNICAL_PLAN.md` and empty `implementation/` directory. The branch author then reviews the evidence, chooses an architecture, writes the plan, and creates editable working copies only after the design is justified.

The current Codex branch is [`version3/implementation3`](https://github.com/despairarc000/cfmobileoffline/tree/version3/implementation3). It is one approach, not a permanent definition of the project. Other agents or future approaches should use separate branches from `main` rather than modifying the backup point.

This private repository contains static-analysis notes and reversible patch documentation for an offline Unity/IL2CPP Android build. The focus is the `grAI` bot behavior: movement, target selection, aiming, firing, and coroutine state transitions.

The repository intentionally does **not** contain the original or patched APK, signing keystore, credentials, or private Google Drive material. The APK is approximately 1 GB and should be transferred privately when needed. Native binaries and full IL2CPP dumps remain on the appropriate approach branch or local evidence workspace, not on this backup point.

The initial experimental patch is documented in [`knowledge-system/vault/BOT_PATCH_NOTES.md`](knowledge-system/vault/BOT_PATCH_NOTES.md). It changes two values in a copy of `libil2cpp.so`: the fire-timing increment from `0.35` to `0.15`, and the random destination radius from `30.0` to `12.0`. These changes are unvalidated until tested on an Android device.

## Analysis files

`knowledge-system/evidence/extracts/grAI_definition.txt` and `knowledge-system/evidence/extracts/AIBehaviour_definition.txt` contain recovered IL2CPP type/method definitions. `knowledge-system/evidence/extracts/bot_classes.txt` contains the broader bot-related class extracts. `knowledge-system/evidence/extracts/grAI_key_methods_arm.txt` contains ARM32 disassembly around the key routines and their call sites.

All future binary edits should be performed on a copy, verify expected original bytes before patching, preserve the original hash, and record the resulting hash and exact offsets.
