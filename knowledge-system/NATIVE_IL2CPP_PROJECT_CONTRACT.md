# Native IL2CPP APK research contract

This is a **Unity Android ARM32 IL2CPP APK patching project**. Original gameplay C# was compiled into `lib/armeabi-v7a/libil2cpp.so`; there is no original Unity/C# project. The original approximately 1 GB APK is a **local immutable input** named `cf_original.apk`, not a repository deliverable.

The research inputs are the exact-build original `libil2cpp.so`, `global-metadata.dat`, generated `dump.cs`, `script.json`, ARM32 disassembly, Unity asset inspection, and controlled phone tests. **Version 3 preserves four authentic raw evidence files at `source-evidence/raw/`.** Main contains curated evidence but not those raw files.

Keep these separate: immutable raw source evidence; curated knowledge/vault/Graphify/ICM; guarded native patch specifications; local Termux APK rebuilding; runtime tracing; phone test results; proposed adaptive-bot architecture. `implementation/` is reserved for **editable working copies** of the original native files and approved implementation scripts, never the authoritative original evidence.

**Current status (2026-10-18):** `main` remains the shared documentation backup. On the user-directed `version3/implementation3` branch, `TECHNICAL_PLAN.md` now supports the bounded E1 laboratory candidate. Native source, exact-byte guards, host ARM tests and complete APK tooling exist under `implementation/`; no in-game adaptive AI success is established. Read `findings/GRAI_ORIGINAL_APK_CONTROL_FLOW.md` and `experiments/GRAI_RECOVERY_E1_RESULTS.md`.

A patch must pin exact APK/native build hashes, ARM32 RVA/file offset, expected original bytes, replacement bytes and behavior hypothesis. Refuse mismatches. Do not treat generated metadata as original C# source. Do not copy a modified `.so` into an installed app. The installable artifact is the **entire rebuilt and signed APK**, manually installed and tested on the phone. `jarsigner` signs; it does not install. Preserve Unity asset bytes; document any required stale ZIP CRC metadata repair and signature limitations.

Use `knowledge-system/vault/TERMUX_APK_UPDATE_WORKFLOW.md` for the complete 17-step procedure. Keep APKs, Unity bundles, keys and passwords out of Git. Astra/Sol audit reverse engineering and missing relationships; Codex implements guarded branch-owned tooling under the current root technical plan; the user validates signed APKs on the phone.
