> **Current layout (2026-10-18):** All findings, historical patch documentation, recovered extracts, source-evidence records, Graphify relationships and ICM routes are under `knowledge-system/`. `implementation/` is reserved and contains documentation only. Version 3 additionally retains its four unchanged raw recovered artifacts under `knowledge-system/evidence/raw/`. The top-level `knowledge-system/evidence/extracts/`, `knowledge-system/vault/`, and `knowledge-system/evidence/` directories were migrated. See `knowledge-system/README.md` for authoritative paths.

# Technical plan — evidence first, no active AI implementation

`main` and `version3/implementation3` are currently **research-only**. The objective remains genuinely adaptive offline bot AI, but neither branch should contain a standalone executable bot policy or native integration until the user explicitly authorizes a separate implementation branch.

## Evidence work permitted in these branches

1. Inventory the pinned APK, ARM32/IL2CPP library and metadata identity, recovered classes, methods, RVAs, field offsets and disassembly.
2. Establish which bot methods are active or merely potential callers; document game systems including NavMeshAgent, target/aim, weapons, animation, coroutines and health/death.
3. Record bounded, reproducible read-only observations with clear device/source/build identity. A read-only diagnostic helper may be retained as evidence tooling on the version branch.
4. Preserve past parameter-patch **specifications and results as documentation** without rebuilding or shipping an injector here.
5. Audit what is still missing for native control ownership and ABI before proposing a future adaptive-decision interface.
6. Define falsifiable Android A/B tests and performance constraints without representing a proposed AI algorithm as integrated.

**Out of scope on these two branches:** Python bot personality implementations, controllers, injected AI, native hooks that change behavior, APK-writing patch/injection tooling, executable combat behavior, or actual modification/build of the game. A future implementation should be pursued on a separate authorized feature branch and must be build- and byte-guarded, reversible, and tested against the original.

Keep movement, aiming, firing, damage/death, camera and visual effects as separate research concerns. Findings are not working features.
