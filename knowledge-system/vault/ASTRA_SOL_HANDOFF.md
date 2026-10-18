# Astra/Sol technical handoff

## Mission

Audit whether the recovered ARM32 Unity IL2CPP evidence is sufficient to integrate one adaptive bot policy into the actual APK. The goal is not another isolated constant patch. The desired integration should reuse the original NavMeshAgent, target/aim components, weapon/fire routes, Animator parameters, and action coroutines.

## Authentic inputs

The original APK and extracted binary inputs are listed in `source-evidence/MANIFEST.json`. The original APK is approximately 1 GB and is intentionally local-only rather than committed to ordinary Git history. The exact original `libil2cpp.so` and `global-metadata.dat` are also local-only and hash-pinned. Use `source-evidence/collect_static_evidence.sh` to create a local package when exact binary inspection is required.

For most architecture review, start with the repository’s raw/curated evidence in this order:

1. `analysis/AGENTS.md` and `analysis/grAI_definition.txt`.
2. `analysis/grAI_key_methods_arm.txt`.
3. `analysis/bot_classes.txt`.
4. `knowledge-system/vault/DYNAMIC_MOVEMENT_TRACE.md`.
5. `knowledge-system/vault/ADAPTIVE_BOT_IMPLEMENTATION_CHECKLIST.md`.
6. `knowledge-system/vault/DAMAGE_DEATH_REVIEW.md`.

The repository excerpts are not the original source code; they are recovered metadata/disassembly outputs and must be labeled accordingly. The manifest is the authority for authentic artifact hashes.

## Questions to answer

1. Is `grAI` definitely the live bot controller in the tested scenes, and which alternate classes are dead/demo paths?
2. Which compiler-generated coroutine `MoveNext` methods own wandering, pursuit, attack, reload, death, and state cleanup?
3. Does the bot physically rotate its Transform, or does `checkTargetDirForMe` only update Animator blend values?
4. What causes a valid destination to become no-path, stopped, or near-zero velocity, and where is the safest bounded recovery insertion?
5. Which existing Animator parameters and serialized states implement locomotion, strafe-left/right, crouch/duck, hit reaction, and death?
6. Can one bot receive a separate policy state without corrupting shared singleton/list state?
7. Which existing weapon/projectile object owns bullet traces, and can it be enabled without changing hit registration?

## Expected review format

Separate each result into `confirmed-static`, `confirmed-runtime`, `user-observation`, `inferred`, or `proposed`. For every proposed patch, name the exact method/RVA, object fields, Unity API calls, register/ABI assumptions, expected original bytes, and a falsifiable phone test. Reject any architecture that requires guessing unknown offsets or blindly replacing large native regions.

## Codex responsibility

Codex should not repeat the architecture audit. Codex owns repository structure, scripts, guarded patch specifications, test harnesses, and integrating a narrowly scoped change after Astra/Sol identify the missing evidence. Codex should update the vault with what was actually tested and keep implementation branches separate from `main`.
