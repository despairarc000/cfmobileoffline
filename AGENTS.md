# CrossFire Mobile Offline — Codex implementation-branch entry point

`version3/implementation3` is Codex’s active working branch. Its workflow is deliberately staged:

1. Review the project and existing findings.
2. Reverse-engineer the authentic IL2CPP/native evidence.
3. Research Unity movement, aiming, firing, animation, health, death, and Android packaging constraints.
4. Study alternatives and identify missing relationships.
5. Write or revise `TECHNICAL_PLAN.md`.
6. Lock the plan only when the evidence supports it, or explicitly revise it when new evidence changes the design.
7. Copy the relevant original file or binary into `implementation/` as a working copy, preserving immutable evidence under `source-evidence/raw/`.
8. Implement, test, package, sign, and document a bounded experiment.

Do not skip directly from a hypothesis to a patch. `TECHNICAL_PLAN.md` is intentionally empty at branch creation so Codex can author it from the review. It is the decision record for the eventual adaptive offline-AI architecture.

## Repository map

- `source-evidence/raw/`: immutable authentic recovered inputs.
- `knowledge-system/evidence/`: curated extracts, diagnostics, manifests, and provenance.
- `knowledge-system/vault/`: research, reviews, decisions, test results, and model handoffs.
- `implementation/`: editable working copies and implementation tooling created after the plan is approved.
- `implementation/` and `knowledge-system/vault/`: experiment records, hashes, rollback, and device results.

## Rules

Treat recovered names as metadata, not original source. Separate confirmed-static, confirmed-runtime, user-observation, inferred, and proposed findings. Preserve the original APK and evidence. Never patch an unexpected build or overwrite the original APK. Any APK-writing or native patching tool must be guarded, reversible, build-pinned, and tested on the phone.

Codex owns the technical plan, implementation branch, scripts, tests, and integration record. Astra/Sol may provide independent architecture reviews. The user validates complete signed APKs on the phone.
