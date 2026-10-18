# Version 3 Codex implementation workspace

This branch is where Codex turns the recovered evidence into a practical offline-AI implementation. The workspace starts empty by design. Codex should first review, reverse-engineer, research, and study the original behavior, then author `TECHNICAL_PLAN.md`.

`source-evidence/raw/` is immutable. Once the plan selects a target, copy the relevant original file or binary into `implementation/` and modify the copy there. Keep a manifest linking the working copy to its original hash. The final patching workflow must rebuild and sign a complete APK; a loose modified `.so` is not an installable result.

The plan should explain the intended sense/decide/act/recover loop, how it reuses the original NavMeshAgent, aim, weapon, animation, health, and death systems, what native or asset integration is required, and how one adaptive bot will be tested before expanding the change.

Use `implementation/native/` for mapped native integration, `implementation/termux/` for guarded APK packaging, and `knowledge-system/vault/` for research and results. Do not begin with a large unbounded rewrite.

## Current E1 candidate

[Native source and exact-byte guards](native/README.md) and [complete APK workflow](termux/README.md) now implement one bounded non-arrival recovery experiment. Eleven host checks and complete APK signing passed. This is not phone-accepted adaptive AI; see the [result record](../knowledge-system/experiments/GRAI_RECOVERY_E1_RESULTS.md).
