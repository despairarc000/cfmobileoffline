# Match/lifecycle atlas — analysis-only branch

Branch: `work/original-match-lifecycle-atlas-2026-12-31`. Owner: Dot's match/lifecycle research lane. Start from the documentation-only main at `4b43cd57d747069b232edf7e92ebebfe7799fb71`.

Workflow: read inherited routes and canonical mode, map, bot and death reports; write the branch analysis plan; verify original-build metadata/catalog and selected control-flow windows; record a system/subsystem/sub-subsystem atlas with scoped evidence, precise provenance, known gaps and links. No modification to actual gameplay, no APK building, no new vendor payload, credentials, device actions, or implementation edits. Preserve existing candidates and archived originals as immutable evidence. Only research documentation and navigation records are editable. If an implementation follows later it requires separate authorization and branch review. Main stays the documentation backup. A later integration owner may import the resulting knowledge records into the shared atlas.

# CrossFire Mobile Offline — main branch entry point

`main` is the protected documentation backup, return point, and clean branch source. Documentation and knowledge-system updates may be pushed here. Implementation code, working copies, technical plans, APK patchers, native modifications, and generated gameplay artifacts must not be pushed to `main`.

A new AI or technical approach should branch from `main`. Every new approach starts with the shared documentation/knowledge system, an empty `TECHNICAL_PLAN.md`, and an empty `implementation/` directory. The approach branch then owns its plan and working copies without changing the backup point.

The current Codex approach lives on `version3/implementation3`. Other agents may create separate branches from `main` for independent designs. Do not assume Version 3’s plan or implementation is the only possible architecture.

Read `IDEA_PLAN.md`, `knowledge-system/README.md`, `knowledge-system/icm/ROUTES.json`, and the relevant scoped `AGENTS.md` before editing. Keep evidence labels, provenance, hashes, and uncertainty explicit. Never push APKs, keystores, credentials, Unity bundles, or modified vendor payloads to `main`.

## Instructions for a new AI or new approach

This is a clean branch for documentation, shared project knowledge, and safe return. If you are new to the repository, do not assume that an existing branch’s architecture is authoritative. Read the project vision and knowledge-system routing first.

If you are instructed to create a branch for a new AI or technical approach, branch from the current `main` tip. Preserve the inherited documentation, leave `TECHNICAL_PLAN.md` empty until your own review supports a design, and keep `implementation/` absent or empty at the beginning. Do not copy Version 3 implementation assumptions into the new branch automatically.

Immediately after branching, update the **new branch’s root `AGENTS.md`**. Its root instructions must state the branch name and purpose, identify the AI or approach owner, describe the review-to-plan-to-implementation workflow, define which files are immutable evidence and which are editable working copies, and state what may and may not be pushed to that branch. Add scoped `AGENTS.md` files only for significant directories that actually exist.

The new branch’s first work should be review, reverse engineering, research, and study. The branch owner then authors or revises `TECHNICAL_PLAN.md`. Only after the plan is supported or explicitly locked may the branch create `implementation/` and copy original files into it. Record hashes, provenance, expected behavior, rollback, and test status for every implementation change.

Never rewrite `main`’s role to accommodate a branch-specific implementation. If a branch is abandoned, `main` remains the clean place from which to start again.
