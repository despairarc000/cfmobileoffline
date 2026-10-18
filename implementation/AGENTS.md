> **2026-10-18 project convention:** `IDEA_PLAN.md` contains the agreed nontechnical vision; `TECHNICAL_PLAN.md` is intentionally **empty** until a design is approved. `implementation/` is the designated workspace for **working copies of original game files that may later be modified**, strictly separate from immutable evidence in `knowledge-system/evidence/`. There is no implemented bot AI yet. A new technical plan must not be invented in agent instructions.

# Reserved implementation directory — no bot code on main

`main/implementation/` is only a placeholder. **Do not add any bot-AI implementation, controller prototype, Python personality, APK injector, native behavior hook, or executable gameplay modification here.**

`version3/implementation3` is also evidence-only, despite its historical branch name. Keep technical findings in `knowledge-system/evidence/extracts/`, `knowledge-system/vault/`, and `knowledge-system/`. A future implementation requires explicit authorization and a separate branch.

Never commit APKs, extracted vendor binaries, original Unity bundles, signing keystores or credentials to `main`.
