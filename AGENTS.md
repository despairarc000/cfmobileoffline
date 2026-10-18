> **Authoritative correction (2026-10-18):** This is an ARM32 Unity **IL2CPP APK patching** project, not a conventional source-code project. Read `knowledge-system/NATIVE_IL2CPP_PROJECT_CONTRACT.md` and `knowledge-system/vault/TERMUX_APK_UPDATE_WORKFLOW.md` before proposing technical steps. The original APK remains local as `cf_original.apk`. Version 3's authentic raw artifacts are at `source-evidence/raw/`. `jarsigner` signs a rebuilt complete APK; it does not install a standalone `.so`. Previous references to `source-evidence/raw/` are superseded. No passwords in Git.

> **2026-10-18 project convention:** `IDEA_PLAN.md` contains the agreed nontechnical vision; `TECHNICAL_PLAN.md` is intentionally **empty** until a design is approved. `implementation/` is the designated workspace for **working copies of original game files that may later be modified**, strictly separate from immutable evidence in `knowledge-system/evidence/`. There is no implemented bot AI yet. A new technical plan must not be invented in agent instructions.

> **Knowledge migration (2026-10-18):** The authoritative research root is `knowledge-system/`. Start with `knowledge-system/README.md`, then `knowledge-system/icm/ROUTES.json` and `knowledge-system/graphify/GRAPH.json`. Historical `knowledge-system/evidence/extracts/`, `knowledge-system/vault/`, and `source-evidence/` top-level content has been consolidated into `knowledge-system/evidence/` and `knowledge-system/vault/`. `main` remains research-only; Version 3 evolves after its plan is approved; `implementation/` is a reserved placeholder.

# CrossFire Mobile Offline — agent entry point

Read `IDEA_PLAN.md`, `TECHNICAL_PLAN.md`, and this file before changing the project scope.

## Research-only branch contract (2026-10-18)

**`main` is the stable vision/evidence foundation. `version3/implementation3` is Codex's active review-to-implementation branch.** Do not add implementation work to `main`. Codex may add implementation work on Version 3 only after reviewing the evidence and authoring `TECHNICAL_PLAN.md`. Existing patch specifications and observed outcomes may be documented as *historical findings*, but must not be described as a working adaptive AI.

- `main`: clean project goals, compact recovered class/ARM excerpts, analysis reports, reference patch notes, agent rules, and research scaffolding. No APKs, third-party vendor binaries, full generated dumps, or keystores.
- `version3/implementation3`: Codex's build-specific review and implementation workspace with curated and previously committed raw reverse-engineering inputs, hash manifests, findings, hypotheses, and optional *read-only* diagnostic/evidence collection aids. Raw files already committed on this version branch are not present on `main`, and new proprietary uploads remain prohibited.
- Separate experimental branches (if explicitly authorized in the future) may host executable bot policies, injectors or runtime modifications; they do **not** make either research branch a working implementation.

Treat recovered method names as metadata, not authenticated original source. Distinguish `confirmed-static`, `confirmed-runtime`, `user-observation`, `inferred`, and `proposed`. Keep precise build hashes, source paths, uncertainty, device validation status, and rollback information. Never claim a gameplay improvement from static analysis or Python tests alone.

Do not delete or rewrite historical commits, or upload APKs, keys, credentials, Unity bundles, or extracted vendor artifacts. Any source-file cleanup in a branch tip does not purge old Git objects.
