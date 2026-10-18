> **Correction:** Version 3's four authentic raw native/IL2CPP artifacts live at repository root `source-evidence/raw/` (unchanged blobs). They are immutable research inputs, not editable implementation copies. See `knowledge-system/NATIVE_IL2CPP_PROJECT_CONTRACT.md`.

> **Current layout (2026-10-18):** All findings, historical patch documentation, recovered extracts, source-evidence records, Graphify relationships and ICM routes are under `knowledge-system/`. `implementation/` is reserved and contains documentation only. Version 3 additionally retains its four unchanged raw recovered artifacts under `source-evidence/raw/`. The top-level `knowledge-system/evidence/extracts/`, `knowledge-system/vault/`, and `knowledge-system/evidence/` directories were migrated. See `knowledge-system/README.md` for authoritative paths.

# Version 3 — original-source evidence and bot research only

`version3/implementation3` is an **evidence archive**, despite its historical name. It is two initial commits ahead of the old clean `main` foundation and is intended to preserve investigation material for later Codex/Astra/Sol reviews. Neither this branch nor current `main` should contain runnable bot AI.

## Included: source evidence

- `knowledge-system/evidence/extracts/`: the recovered `grAI` and related class definitions, ARM32 method excerpts and **read-only** optional movement tracer under `knowledge-system/evidence/diagnostics/`.
- `source-evidence/raw/libil2cpp.so` — original ARM32 IL2CPP native library (16,776,768 bytes).
- `source-evidence/raw/global-metadata.dat` — recovered IL2CPP metadata (3,550,160 bytes).
- `source-evidence/raw/dump.cs` — generated class/method dump (7,160,449 bytes).
- `source-evidence/raw/script.json` — generated address/method index (17,723,232 bytes).
- `knowledge-system/evidence/manifests/MANIFEST.json` — SHA-256 identities, local provenance and extraction details.
- `knowledge-system/vault/`: movement, targeting, damage/death research, integration-readiness questions, and previous proposed AI architectures.
- `knowledge-system/vault/BOT_PATCH_NOTES.md`: **historical** two-constant test notes, not a new bot decision system.

The original ~1 GB APK, any locally rebuilt APKs and local signing keys are **not** committed on this branch.

## Removed from the Version 3 tip

The legacy APK writer `implementation/termux/inject_grai_patch.sh`, its `grai_patch.json` and the stale duplicate implementation-handoff README were removed. The read-only tracing file was relocated into `knowledge-system/evidence/diagnostics/`. The `implementation/` directory now contains explanatory placeholder documentation only.

**There was never a working adaptive bot AI controller in this branch.** Historical Python decision prototypes live on other development branches and have not been merged here.

## Current branch rule

Research and original-file preservation only. Do not write an AI controller or patch/inject the game here. Work toward a single testable native integration milestone only in a future **separate, explicitly authorized implementation branch**.

**Caution:** the four raw files above are already in Git history despite a `.gitignore` that would block new additions; this is not a rights or hosting-policy clearance. No repository-history rewrite was performed.
