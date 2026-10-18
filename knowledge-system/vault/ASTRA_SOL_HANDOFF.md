# Astra/Sol technical handoff — **research-only Version 3**

## Mission

Audit whether the recovered ARM32 Unity IL2CPP evidence is sufficient to integrate one adaptive bot policy into the actual APK. The goal is not another isolated constant patch. The desired integration should reuse the original NavMeshAgent, target/aim components, weapon/fire routes, Animator parameters, and action coroutines.

## Authentic inputs

The original APK and extracted binary inputs are listed in `knowledge-system/evidence/manifests/MANIFEST.json`. The ~1 GB original APK is **not** committed. **On this exact Version 3 branch,** the original `libil2cpp.so`, `global-metadata.dat`, `dump.cs` and `script.json` are **already tracked** under `source-evidence/raw/` and hash-pinned. Do not claim they are only local, and do not move them to `main` or upload additional vendor files. Their presence in Git does not determine redistribution rights. Use `knowledge-system/evidence/tools/collect_static_evidence.sh` only for locally authorized extraction.

For most architecture review, start with the repository’s raw/curated evidence in this order:

1. `knowledge-system/evidence/extracts/AGENTS.md` and `knowledge-system/evidence/extracts/grAI_definition.txt`.
2. `knowledge-system/evidence/extracts/grAI_key_methods_arm.txt`.
3. `knowledge-system/evidence/extracts/bot_classes.txt`.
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

On `main` and `version3/implementation3`, Codex must preserve **research-only** scope: maintain evidence, provenance, analysis, and documentation, but **must not add** a Python bot policy, APK patch injector, or native AI integration. Any later executable implementation requires an explicitly authorized **separate branch**. Astra/Sol should independently audit evidence and identify exactly what is missing for a single actual adaptive bot.
