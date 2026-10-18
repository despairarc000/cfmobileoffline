# CrossFire Mobile Offline — main branch entry point

`main` is the protected documentation backup, return point, and clean branch source. Documentation and knowledge-system updates may be pushed here. Implementation code, working copies, technical plans, APK patchers, native modifications, and generated gameplay artifacts must not be pushed to `main`.

A new AI or technical approach should branch from `main`. Every new approach starts with the shared documentation/knowledge system, an empty `TECHNICAL_PLAN.md`, and an empty `implementation/` directory. The approach branch then owns its plan and working copies without changing the backup point.

The current Codex approach lives on `version3/implementation3`. Other agents may create separate branches from `main` for independent designs. Do not assume Version 3’s plan or implementation is the only possible architecture.

Read `IDEA_PLAN.md`, `knowledge-system/README.md`, `knowledge-system/icm/ROUTES.json`, and the relevant scoped `AGENTS.md` before editing. Keep evidence labels, provenance, hashes, and uncertainty explicit. Never push APKs, keystores, credentials, Unity bundles, or modified vendor payloads to `main`.
