> **Current layout (2026-10-18):** All findings, historical patch documentation, recovered extracts, source-evidence records, Graphify relationships and ICM routes are under `knowledge-system/`. `implementation/` is reserved and contains documentation only. Version 3 additionally retains its four unchanged raw recovered artifacts under `source-evidence/raw/`. The top-level `knowledge-system/evidence/extracts/`, `knowledge-system/vault/`, and `knowledge-system/evidence/` directories were migrated. See `knowledge-system/README.md` for authoritative paths.

# CrossFire Mobile Offline — research-only evidence archive

This branch, `version3/implementation3`, contains static-analysis notes and historical reversible-patch documentation for an offline Unity/IL2CPP Android build. The focus is the `grAI` bot behavior: movement, target selection, aiming, firing, and coroutine state transitions.

The repository does **not** contain the original or patched APK, signing keystore, credentials, or private Google Drive material. This Version 3 branch **does include four previously committed raw/recovered files** under `source-evidence/raw/`; see `README_VERSION3.md` for exact contents and provenance. The APK is approximately 1 GB and should be transferred privately when needed. No additional vendor binaries or large dumps should be committed. The checked-in class excerpts and ARM disassembly are the navigation and findings record.

The initial experimental patch is documented in [`knowledge-system/vault/BOT_PATCH_NOTES.md`](knowledge-system/vault/BOT_PATCH_NOTES.md). It changes two values in a copy of `libil2cpp.so`: the fire-timing increment from `0.35` to `0.15`, and the random destination radius from `30.0` to `12.0`. These changes are unvalidated until tested on an Android device.

## Analysis files

`knowledge-system/evidence/extracts/grAI_definition.txt` and `knowledge-system/evidence/extracts/AIBehaviour_definition.txt` contain recovered IL2CPP type/method definitions. `knowledge-system/evidence/extracts/bot_classes.txt` contains the broader bot-related class extracts. `knowledge-system/evidence/extracts/grAI_key_methods_arm.txt` contains ARM32 disassembly around the key routines and their call sites.

All future binary edits should be performed on a copy, verify expected original bytes before patching, preserve the original hash, and record the resulting hash and exact offsets.

**Scope freeze:** Both `main` and this Version 3 branch are findings-and-files only. The old executable Termux injector was removed, and the read-only tracer was moved to `knowledge-system/evidence/diagnostics/`. No working native AI controller exists here. See `AGENTS.md`.
