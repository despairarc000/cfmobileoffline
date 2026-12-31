# CrossFire Mobile Offline knowledge system

Start at [current project state](../CURRENT_STATE.md), [advanced bot lineage](vault/ADVANCED_BOT_POLICY_LINEAGE_2026-12-31.md), [latest gameplay development checkpoint](vault/GAMEPLAY_DEVELOPMENT_WAVE_2_2026-12-31.md), or the [branch catalog](vault/BRANCH_CATALOG_2026-12-31.md).

`main` is the documentation-only backup and return point. It holds the shared vision, curated evidence conventions, research navigation, and knowledge-system records. It does not hold an implementation plan or implementation files.

A new AI or technical approach should branch from `main`. The approach branch inherits this knowledge system, starts with an empty `TECHNICAL_PLAN.md` and empty `implementation/`, and then records its own review, design decisions, working-copy provenance, tests, and results. `version3/implementation3` is the historical Version 3 Codex approach, not the only possible approach.

- `vault/`: findings, hypotheses, reviews, decisions, handoffs, and test results.
- `evidence/`: curated extracts, diagnostics, manifests, and provenance.
- `graphify/GRAPH.json`: evidence/function relationships.
- `icm/ROUTES.json`: context routing for Codex/Astra/Sol.

Keep original evidence immutable, distinguish evidence levels, and keep APKs, keystores, and generated implementation payloads out of `main`.
