# CrossFire Mobile Offline knowledge system

`main` is the stable vision/evidence foundation. `version3/implementation3` is Codex’s active review-to-implementation branch. Both use this knowledge system, but Version 3 may add implementation decisions, working-copy provenance, tests, and patch results after `TECHNICAL_PLAN.md` is authored.

- `vault/`: findings, hypotheses, reviews, decisions, handoffs, and test results.
- `evidence/extracts/`: curated recovered class/ARM32 excerpts; not original source code.
- `evidence/manifests/`: hashes, provenance, and raw artifact references.
- `evidence/diagnostics/`: read-only tracing and evidence collection aids.
- `graphify/GRAPH.json`: function/evidence relationships.
- `icm/ROUTES.json`: context routing for Codex/Astra/Sol.
- `source-evidence/raw/` on Version 3 only: immutable authentic recovered inputs.
- `findings/`: claim-level reverse-engineering findings with confidence, provenance, boundaries and falsifiers.
- `experiments/`: planned and completed tests; plans are never runtime results.
- `decisions/`: proposed architecture and evidence gates; proposals are not implementations.
- `vault/legacy/`: exact historical source copies retained for audit, not primary reading.
- `KNOWLEDGE_SCHEMA.md`: required confidence/provenance record format.

Before changing implementation, Codex should read the root `AGENTS.md`, this file, ICM routes, the relevant scoped guidance, and `TECHNICAL_PLAN.md`. After a change, update the vault with evidence level, provenance, hashes, test status, and rollback information.

## Migration rule for mixed research

`vault/BOT_RESEARCH_2026-10-18.md` is a preserved historical synthesis. Its first section is an explicit stop instruction. Do not append new research there. Use the modular findings, decisions and experiment files listed in `icm/ROUTES.json`; update the relevant module and its provenance instead.

The actual `manusresearch/00-MASTER_REVERSE_ENGINEERING_REPORT.md` is also marked **STOP** at its top. It is retained as a historical source; use `GRAI_CONTROL_FLOW_AND_OWNERSHIP.md`, `COMBAT_DAMAGE_DEATH.md`, `ANIMATION_AND_ASSET_EVIDENCE.md`, the E1 decision/results, and `OPEN_QUESTIONS.md` as the current routed system.
