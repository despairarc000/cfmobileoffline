# CrossFire Mobile Offline knowledge system

`main` is the stable vision/evidence foundation. `version3/implementation3` is Codex’s active review-to-implementation branch. Both use this knowledge system, but Version 3 may add implementation decisions, working-copy provenance, tests, and patch results after `TECHNICAL_PLAN.md` is authored.

- `vault/`: findings, hypotheses, reviews, decisions, handoffs, and test results.
- `evidence/extracts/`: curated recovered class/ARM32 excerpts; not original source code.
- `evidence/manifests/`: hashes, provenance, and raw artifact references.
- `evidence/diagnostics/`: read-only tracing and evidence collection aids.
- `graphify/GRAPH.json`: function/evidence relationships.
- `icm/ROUTES.json`: context routing for Codex/Astra/Sol.
- `source-evidence/raw/` on Version 3 only: immutable authentic recovered inputs.

Before changing implementation, Codex should read the root `AGENTS.md`, this file, ICM routes, the relevant scoped guidance, and `TECHNICAL_PLAN.md`. After a change, update the vault with evidence level, provenance, hashes, test status, and rollback information.
