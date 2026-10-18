> **Authoritative correction (2026-10-18):** This is an ARM32 Unity **IL2CPP APK patching** project, not a conventional source-code project. Read `knowledge-system/NATIVE_IL2CPP_PROJECT_CONTRACT.md` and `knowledge-system/vault/TERMUX_APK_UPDATE_WORKFLOW.md` before proposing technical steps. The original APK remains local as `cf_original.apk`. Version 3's authentic raw artifacts are at `source-evidence/raw/`. `jarsigner` signs a rebuilt complete APK; it does not install a standalone `.so`. Previous references to `knowledge-system/evidence/raw/` are superseded. No passwords in Git.

> **2026-10-18 project convention:** `IDEA_PLAN.md` contains the agreed nontechnical vision; `TECHNICAL_PLAN.md` is intentionally **empty** until a design is approved. `implementation/` is the designated workspace for **working copies of original game files that may later be modified**, strictly separate from immutable evidence in `knowledge-system/evidence/`. There is no implemented bot AI yet. A new technical plan must not be invented in agent instructions.

> **Knowledge migration (2026-10-18):** The authoritative research root is `knowledge-system/`. Start with `knowledge-system/README.md`, then `knowledge-system/icm/ROUTES.json` and `knowledge-system/graphify/GRAPH.json`. Historical `knowledge-system/evidence/extracts/`, `knowledge-system/vault/`, and `source-evidence/` top-level content has been consolidated into `knowledge-system/evidence/` and `knowledge-system/vault/`. Both branches remain research-only; `implementation/` is a reserved placeholder.

# CrossFire Mobile Offline — Version 3 research-only agent entry

Read `IDEA_PLAN.md` and `README_VERSION3.md`, then the nearest `AGENTS.md` and the knowledge vault index before exploring a subsystem. Do not scan large raw files by default.

## The current user-approved boundary

**Both `main` and `version3/implementation3` are EVIDENCE/FINDINGS ONLY.** This is a research snapshot, even though the branch name contains `implementation3`.

Do not add a standalone Python bot brain or personality prototype, adaptive controller, combat/movement policy implementation, native gameplay detour, APK-writing patch injector, patched APK, automated gameplay modification, or misleading proof-of-concept presented as working AI. Keep recovered code definitions and previously documented patch offsets as evidence and hypotheses only.

- `main`: clean project vision, curated class extracts/disassembly and concise reports. No raw vendor payload.
- `version3/implementation3`: curated analyses, the **previously committed** original ARM32 `libil2cpp.so`, IL2CPP metadata, recovered `dump.cs`, `script.json`, hashes, read-only diagnostic examples, and a knowledge vault. The original APK itself is **not** committed.
- Read-only evidence collection and diagnostic scripts are allowed but are **not bot AI implementations**. The Frida movement trace lives under `knowledge-system/evidence/diagnostics/`; it has not been validated on a live phone.
- Any later executable bot AI or native patching belongs on an explicitly authorized **different feature branch**. Do not silently merge the separate `feat/*` research/experimental prototype branches into these two archives.

## Evidence and provenance

Follow `knowledge-system/evidence/extracts/AGENTS.md`, `knowledge-system/evidence/AGENTS.md`, `knowledge-system/vault/INDEX.md`, and `knowledge-system/vault/AGENTS.md` where relevant.

Separate `confirmed-static`, `confirmed-runtime`, `user-observation`, `inferred`, and `proposed`. Recovered method names are metadata, not original source code. State exact hashes and original build identity, distinguish original and patched versions, and never claim an untested feature works.

## Source file / legal boundary

`source-evidence/raw/` already contains four recovered vendor/generated artifacts committed in the earlier Version 3 history. Keep them untouched for this requested research snapshot; **do not commit any additional proprietary binaries, Unity bundles, APKs, private keys or credentials**. Existing Git objects will remain retrievable through history even if deleted from a branch tip; no history rewrite is authorized by this task. Review rights/hosting exposure separately before sharing this repository.

Do not modify `main` from Version 3 scripts or execute any APK alteration as part of research-only work.
