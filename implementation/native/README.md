# Native implementation — intentionally empty

**No native AI integration exists on `version3/implementation3`.** The original Unity/IL2CPP runtime methods are evidence to study, not reimplemented source code.

Read-only tracer (not validated on a device): `../../analysis/diagnostics/frida_trace_grai_movement.js`.

Known research topics include `grAI.Update`, `NewDestination`, `jiaodu`, `NavMeshAgent`, target ownership, physical orientation, shooting, Animator and action coroutines. Those are documented in `../../analysis/` and `../../knowledge-system/vault/`.

A future native controller must be explicitly approved on a different branch, built for the exact original SHA/ABI, avoid competing command writers and show a real device behavior change. Nothing of that sort is present here.
