# CrossFire Mobile Offline knowledge system

**Stable foundation.** `main` contains the shared vision and evidence conventions. Codex develops the reviewed implementation on `version3/implementation3` after authoring `TECHNICAL_PLAN.md`.

- `vault/`: authoritative Markdown findings, hypotheses, historical patch reports, reviews and decisions.
- `evidence/extracts/`: curated recovered class/ARM32 excerpts; **not original source code**.
- `evidence/manifests/`: hashes, source provenance and raw artifact references.
- `graphify/GRAPH.json`: evidence/function relationships with explicit node and edge IDs.
- `icm/ROUTES.json`: topic-to-file context routing for Codex/Astra/Sol.
- `icm/README.md`: root-first context retrieval procedure.

On Version 3 only, `source-evidence/raw/` holds four **already tracked** recovered artifacts (original ARM32 library, IL2CPP metadata, dump.cs and script.json). Their relocation preserves exact Git blobs; no new vendor files are uploaded. Do not copy them to `main`.

Before research: read root `AGENTS.md`, this file, `icm/ROUTES.json`, then relevant scoped instructions. After research: update vault finding, graph edges, routing entries, provenance and evidence level. Validate all paths and do not mistake a proposal for an implementation.
