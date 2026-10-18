> **2026-10-18 project convention:** `IDEA_PLAN.md` contains the agreed nontechnical vision; `TECHNICAL_PLAN.md` is intentionally **empty** until a design is approved. `implementation/` is the designated workspace for **working copies of original game files that may later be modified**, strictly separate from immutable evidence in `knowledge-system/evidence/`. There is no implemented bot AI yet. A new technical plan must not be invented in agent instructions.

# Reserved implementation area — evidence only in Version 3

The user has designated **both `main` and `version3/implementation3` as research-only**. This directory exists as a historical navigation placeholder; no bot decision implementation, injected/native gameplay hook, APK injector, standalone simulated AI or behavior-changing executable is permitted here.

The old Termux injector and config were intentionally deleted. Consult `../knowledge-system/vault/BOT_PATCH_NOTES.md` for their **historical** byte-level findings. The read-only trace was moved to `../knowledge-system/evidence/diagnostics/frida_trace_grai_movement.js`, and remains unvalidated in-game.

Future bot AI code belongs on a separately authorized branch, not under this directory on Version 3.
