> **Current layout (2026-10-18):** All findings, historical patch documentation, recovered extracts, source-evidence records, Graphify relationships and ICM routes are under `knowledge-system/`. `implementation/` is reserved and contains documentation only. Version 3 additionally retains its four unchanged raw recovered artifacts under `source-evidence/raw/`. The top-level `knowledge-system/evidence/extracts/`, `knowledge-system/vault/`, and `knowledge-system/evidence/` directories were migrated. See `knowledge-system/README.md` for authoritative paths.

# CrossFire Mobile Offline — static bot analysis

**Branch status:** `main` is an evidence-and-findings archive, not a bot implementation. The `version3/implementation3` branch is also currently research-only; it contains recovered source-evidence artifacts that are not on `main`. Neither branch should contain a new executable AI controller or APK-writing patch injector. See `AGENTS.md` and `TECHNICAL_PLAN.md`.

This private repository contains static-analysis notes and reversible patch documentation for an offline Unity/IL2CPP Android build. The focus is the `grAI` bot behavior: movement, target selection, aiming, firing, and coroutine state transitions.

The repository intentionally does **not** contain the original or patched APK, signing keystore, credentials, or private Google Drive material. The APK is approximately 1 GB and should be transferred privately when needed. Native binaries and full IL2CPP dumps are also kept out of this initial repository upload; the checked-in text extracts and ARM disassembly are the working analysis record.

The initial experimental patch is documented in [`knowledge-system/vault/BOT_PATCH_NOTES.md`](knowledge-system/vault/BOT_PATCH_NOTES.md). It changes two values in a copy of `libil2cpp.so`: the fire-timing increment from `0.35` to `0.15`, and the random destination radius from `30.0` to `12.0`. These changes are unvalidated until tested on an Android device.

## Analysis files

`knowledge-system/evidence/extracts/grAI_definition.txt` and `knowledge-system/evidence/extracts/AIBehaviour_definition.txt` contain recovered IL2CPP type/method definitions. `knowledge-system/evidence/extracts/bot_classes.txt` contains the broader bot-related class extracts. `knowledge-system/evidence/extracts/grAI_key_methods_arm.txt` contains ARM32 disassembly around the key routines and their call sites.

All future binary edits should be performed on a copy, verify expected original bytes before patching, preserve the original hash, and record the resulting hash and exact offsets.
