# Verified result and recovery receipt

**Host-only. No game binary, APK, phone, or actual Android logger was used.**

The original source was executed on Linux x86-64 with Python 3.12.16; installed distributions Unicorn 2.1.4, Keystone engine 0.9.2, Capstone 5.0.9 (the Capstone module reported 5.0.7). The original synthetic source was provided verbatim as the Python input to the host command, with only the subsequently shown memoization changes to the assembly builders. The tool returned exit code zero after its entire 6,144-pair test.

The executor then disconnected while a tighter experimental revision was running. This branch recovers the tested version 1 source text and result from the preserved tool-call transcript. The original run did not record a source digest, so an independently hash-matched original runtime file or a post-recovery rerun is **not claimed**; the v2 completion is also **not claimed**. The receipt records actual v1 results, and repository readback can verify the recovered source is identical to the source staged for publication.

```json
{
  "actual_Android_linked_logger": false,
  "actual_arm_wrapper": true,
  "case_counts": {
    "log_error": 1536,
    "normal": 1536,
    "reentrant": 1536,
    "strex_fail": 1536
  },
  "distinct_status": 32,
  "gameplay_tested": false,
  "mock_logger": true,
  "native_original_body_executed": false,
  "original_prologue_comparison": "exact decoded semantics",
  "pairs": 6144,
  "stock_prologue_semantics_only": true,
  "write_counts": [
    38,
    39,
    54,
    55,
    77,
    109
  ]
}
```

The observer executed assembled ARM32 instructions in Unicorn. Its synthetic stock comparison reproduced the decoded entry's stack save and an authored synthetic continuation. It compared GPR/VFP/status mask/FPSCR, saved frame, resume and final snapshots, private log marker/count, mock reentrancy and a bounded stack write allowlist with canaries (a 1,024-byte scratch bound). The independent 2,844-pair original-method ideal-observer oracle did **not** execute these assembled instructions. Neither experiment proves real Android integration, actual VFP lane availability, all architectural state, real logger behavior, exclusive monitor/thread behavior, whole-game side effects, unwind, or production loader behavior.

Static channel investigation verified ordinary Android native logging is an existing dynamic dependency of the owner-provided native library and that its standard logging import has a matching PLT relocation. This is an available candidate, not a proof of runtime call or log access. Before a future device experiment verify actual ABI and linked/loaded state, page geometry and unwind, one-shot rate and ordinary log access with owner approval, output filtering, no protection changes, and signing-compatible rollback. A marker only proves entry execution, not mode, lifetime, aim recovery or gameplay.

No vendor bytes, patch binary or actual game addresses are stored here. Historical evidence remains separate.
