# Hourly continuation worktree (2026-10-24)

This checkout is `work/hourly-native-development-2026-10-24`, a continuation branch **forked from** `version3/implementation3` for evidence-led scheduled development of the same native ARM32/Unity IL2CPP approach. It is **not** a new approach forked from `main` and does not reset the Version 3 plan. Use this branch for reviewable changes and a draft PR **back to `version3/implementation3`**; never merge automatically or push implementation artifacts to the protected `main`. The scheduled assistant owns iteration/handoff and must reread the current repository state each run rather than treating its last report as truth.

Start with [the scheduled handoff](knowledge-system/vault/SCHEDULED_NATIVE_DEVELOPMENT_2026-10-24.md) and the inherited rules below. `source-evidence/raw/` and local original APK/native/metadata are **immutable recovered evidence**, while scoped `implementation/` working copies, patch specifications, tests, technical plan and clearly labeled knowledge findings may be changed on this working branch. Exact hashes, provenance, expected behavior, test status and rollback remain mandatory. No signed APK, proprietary binary payload, keystore, token or private device log may be committed. All on-phone testing requires the full signed APK, not a standalone .so; do not claim actual gameplay success from static analysis or mocks. **Live phone acceptance is still pending for E3.**

---

# CrossFire Mobile Offline — Codex implementation-branch entry point

`version3/implementation3` is Codex’s active review-to-implementation branch for studying and improving adaptive offline bots through the original game’s systems. Codex owns this approach; its architecture is not authoritative for other approaches.

`main` remains the protected documentation backup, return point, and clean source for new approaches. Do not push this branch’s implementation, working copies, technical plan, APK patchers, native modifications, or generated gameplay artifacts to `main`. New independent approaches branch from the current `main` tip with their own root instructions, an empty `TECHNICAL_PLAN.md`, and an absent or empty `implementation/`; do not automatically copy Version 3 assumptions.

## Read before editing

Read `IDEA_PLAN.md`, `knowledge-system/README.md`, `knowledge-system/icm/ROUTES.json`, and the relevant scoped `AGENTS.md` before editing. Follow the routes to relevant evidence and vault records. Before implementation changes, also read `TECHNICAL_PLAN.md`. Add scoped `AGENTS.md` files only for significant directories that actually exist.

## Review-to-plan-to-implementation workflow

The workflow is deliberately staged:

1. Review the project and existing findings.
2. Reverse-engineer the authentic IL2CPP/native evidence.
3. Research Unity movement, aiming, firing, animation, health, death, and Android packaging constraints.
4. Study alternatives and identify missing relationships.
5. Write or revise `TECHNICAL_PLAN.md`.
6. Lock the plan only when the evidence supports it, or explicitly revise it when new evidence changes the design.
7. Copy the relevant original file or binary into `implementation/` as a working copy, preserving immutable evidence under `source-evidence/raw/`.
8. Implement, test, package, sign, and document a bounded experiment.

Before another bot-policy patch, name the target mode and controller family and trace its manager, prefab, action gates and respawn owner. `grAI`, `GRai` and `GRais` are distinct classes. Read `knowledge-system/findings/OFFLINE_AI_CONTROLLER_ROUTING.md` and `TEAM_BOT_BEHAVIOR.md` for the team-mode correction; record static inference separately from live controller identity. Any visible activation clue must follow the selected controller, not assume the GR score HUD exists in every mode.

Do not skip directly from a hypothesis to a patch. `TECHNICAL_PLAN.md` is intentionally empty at branch creation so Codex can author it from the review. It is the decision record for the eventual adaptive offline-AI architecture.

## Repository map

- `source-evidence/raw/`: immutable authentic recovered inputs.
- `knowledge-system/evidence/`: curated extracts, diagnostics, manifests, and provenance.
- `knowledge-system/vault/`: research, reviews, decisions, test results, and model handoffs.
- `implementation/`: editable working copies and implementation tooling created after the plan is approved.
- `TECHNICAL_PLAN.md`: branch-owned decision record; E1/E1D and E2 are host-verified grAI laboratory experiments; the user's team-respawn test was unsuccessful. The 2026-10-19 audit maps that scenario to a separate TD/GRais family; E3 now supplies a bounded GR-only knife/chase/height-offset-hop diagnostic with host verification; Android acceptance remains pending.
- `implementation/` and `knowledge-system/vault/`: experiment records, hashes, rollback, and device results.

Raw recovered inputs and the original APK are immutable evidence: never overwrite or patch them. Curated extracts must retain their source references, hashes, and evidence labels; corrections must preserve provenance and distinguish recovered facts from interpretation. The plan, research notes, tooling, and explicitly identified copies under `implementation/` are editable within their scoped instructions.

## Rules

Treat recovered names as metadata, not original source. Separate confirmed-static, confirmed-runtime, user-observation, inferred, and proposed findings. Preserve the original APK and evidence. Never patch an unexpected build or overwrite the original APK. Any APK-writing or native patching tool must be guarded, reversible, build-pinned, and tested on the phone.

Codex owns the technical plan, implementation branch, scripts, tests, and integration record. Astra/Sol may provide independent architecture reviews. The user validates complete signed APKs on the phone.

## Push boundaries

This branch may receive shared documentation, research and review records, the branch-owned technical plan, and—after the plan is supported or explicitly locked and implementation is authorized—reviewable implementation tooling and working-copy changes. Record source/build hashes, provenance, expected behavior, rollback, and test status for every implementation change. Keep untested changes explicitly labeled; static findings and simulations do not establish in-game success.

Never commit keystores, credentials, or other secrets to this branch. Keep generated signed APKs and vendor payloads out of commits; retain artifact references and hashes in experiment records. Never push APKs, Unity bundles, modified vendor payloads, or branch-specific implementation artifacts to `main`. Shared documentation and knowledge-system updates may go to `main` only while preserving its clean backup role.


