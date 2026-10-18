# CrossFire Mobile Offline knowledge system

`main` is the documentation-only backup and return point. It holds the shared vision, curated evidence conventions, research navigation, and knowledge-system records. It does not hold an implementation plan or implementation files.

A new AI or technical approach should branch from `main`. The approach branch inherits this knowledge system, starts with an empty `TECHNICAL_PLAN.md` and empty `implementation/`, and then records its own review, design decisions, working-copy provenance, tests, and results. `version3/implementation3` is the current Codex approach, not the only possible approach.

- `vault/`: findings, hypotheses, reviews, decisions, handoffs, and test results.
- `evidence/`: curated extracts, diagnostics, manifests, and provenance.
- `graphify/GRAPH.json`: evidence/function relationships.
- `icm/ROUTES.json`: context routing for Codex/Astra/Sol.

Keep original evidence immutable, distinguish evidence levels, and keep APKs, keystores, and generated implementation payloads out of `main`.
