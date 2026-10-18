> **2026-10-18 project convention:** `IDEA_PLAN.md` contains the agreed nontechnical vision; `TECHNICAL_PLAN.md` is intentionally **empty** until a design is approved. `implementation/` is the designated workspace for **working copies of original game files that may later be modified**, strictly separate from immutable evidence in `knowledge-system/evidence/`. There is no implemented bot AI yet. A new technical plan must not be invented in agent instructions.

> **Current layout (2026-10-18):** All findings, historical patch documentation, recovered extracts, source-evidence records, Graphify relationships and ICM routes are under `knowledge-system/`. `implementation/` is reserved and contains documentation only. Version 3 additionally retains its four unchanged raw recovered artifacts under `source-evidence/raw/`. The top-level `knowledge-system/evidence/extracts/`, `knowledge-system/vault/`, and `knowledge-system/evidence/` directories were migrated. See `knowledge-system/README.md` for authoritative paths.

# Reserved implementation folder — **no running bot AI**

This branch is currently a research archive only, matching `main`.

**No adaptive bot controller has been implemented in this branch.** There is no native policy bridge, standalone personality module, behavior tree, Unity source project, or tested gameplay integration here.

The previous legacy Termux APK writer and configuration were removed to avoid mistaking a constant patch for artificial intelligence. Keep its exact original/patched offsets and hashes as research in `../knowledge-system/vault/BOT_PATCH_NOTES.md` and `../knowledge-system/vault/NATIVE_POLICY_SLICE.md`.

The earlier read-only Frida movement trace was moved to `../knowledge-system/evidence/diagnostics/frida_trace_grai_movement.js`. It is diagnostic only, not a functional AI module; no device-side trace is proven.

Go to `../source-evidence/` for original recovered inputs and hashes, `../knowledge-system/evidence/extracts/` for disassembly, and `../knowledge-system/vault/` for findings and proposed architectures.

Only a newly authorized implementation branch may introduce actual bot behavior code.
