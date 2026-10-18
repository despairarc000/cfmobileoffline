# CrossFire Mobile Offline — agent entry point

Start here, then read only the nearest directory-level `AGENTS.md` for the area you will change. Do not scan every file by default.

## Repository map

- `README.md`, `IDEA_PLAN.md`, `TECHNICAL_PLAN.md`: shared project contract on `main`.
- `analysis/`: compact recovered definitions and disassembly excerpts; start with `analysis/AGENTS.md`.
- `patches/`: patch notes, hashes, and rollback records; start with `patches/AGENTS.md`.
- `implementation/`: version-branch tools; start with `implementation/AGENTS.md`, then the relevant `native/` or `termux/` guide.
- `knowledge-system/`: evidence, decisions, tests, and handoffs; start with `knowledge-system/AGENTS.md`, then `vault/AGENTS.md`.
- `source-evidence/`: manifests and scripts for obtaining the original APK/native inputs locally; start with `source-evidence/AGENTS.md`.

## Agent roles

Codex owns repository changes, scripts, tests, and reproducible documentation. Astra/Sol should review the source-evidence manifest, raw recovery outputs, analysis excerpts, and vault handoff before proposing architecture. Device testing remains a separate activity and must record hashes and observations.

## Non-negotiable boundaries

Do not commit APKs, modified APKs, Unity bundles, extracted vendor binaries, private keystores, credentials, or generated caches. Do not treat recovered names as authentic source names. Every native patch must be pinned to the exact build and refuse unexpected bytes. Keep health/death, camera, movement, rotation, strafing, crouch, traces, and bot policy as separate experiments.
