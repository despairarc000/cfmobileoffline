# Astra/Sol technical handoff

## Mission

Review whether the recovered ARM32 Unity IL2CPP evidence is sufficient to design and implement one adaptive offline bot. The branch is Codex’s active implementation branch, but implementation is intentionally gated behind review and `TECHNICAL_PLAN.md`.

## Review sequence

Study the authentic raw inputs under `source-evidence/raw/`, the curated extracts under `knowledge-system/evidence/extracts/`, the Graphify relationships, ICM routes, and the current vault reports. Distinguish confirmed-static, confirmed-runtime, user-observation, inferred, and proposed findings.

Answer which class is live, which coroutines own wandering/pursuit/attack/reload/death, whether physical rotation exists, what causes NavMesh stalls, which Animator parameters implement locomotion/strafe/crouch, which projectile owns bullet traces, and whether one bot can receive separate policy state without corrupting shared state.

## Codex handoff

Codex should use the review to author `TECHNICAL_PLAN.md`. Once the plan is supported or explicitly locked, Codex should copy the selected original file or binary into `implementation/`, preserve the original hash, implement a bounded first milestone, and create guarded tests and APK packaging steps. Do not modify `source-evidence/raw/` in place.

A proposed patch must name the method/RVA, object fields, Unity APIs, ABI assumptions, expected bytes or editable asset fields, rollback, and falsifiable phone test. The output is not considered working until a complete signed APK has been tested on the phone.
