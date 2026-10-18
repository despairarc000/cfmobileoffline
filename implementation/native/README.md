# Native integration area

This directory contains tools and specifications for the ARM32 IL2CPP build. The current JavaScript tracer is read-only and requires a compatible runtime target; it does not modify the game.

Before adding a write patch, record:

- APK SHA-256 and embedded `libil2cpp.so` SHA-256.
- ABI and Unity/IL2CPP build evidence.
- Method name, RVA, file offset, and surrounding disassembly.
- Original bytes and replacement bytes.
- Register/stack ABI assumptions.
- Unity API targets and object/field offsets.
- A rollback or refusal condition.
- A device test scenario and expected result.

For a full adaptive policy, prefer a small native bridge or a mapped control-flow insertion that calls existing methods. Do not replace the entire Unity AI blindly. First establish the live relationships among `grAI`, `NavMeshAgent`, `jiaodu`, Animator parameters, fire/reload coroutines, and health/death state.
