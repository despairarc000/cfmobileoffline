# ARM32 position-independent callable source validation

Basis: exact previously authored policy/bridge at 96d0dee288ac66b3f34b4d470a5dd90d3c716bdb and ARM32 synthetic fixture at 1f4e55a6f7cfa54cbb09e2377a1095c32b2c813d; fresh documentation main `4b43cd57d747069b232edf7e92ebebfe7799fb71`, plan-only `2c58cc6fe1fa31b1af0bc4ce12742311bf33593e`. No original game native, APK, vendor assets or device. Core C source unchanged; published branch contains only source and synthetic authored reference trace.

## Build and interface proof
Official pinned Zig 0.14.1 archive previously SHA-verified (`24aeeec8af16c381934a6cd7d95c807a8cb2cf7df9fa40d359aa884195c4716c`); reused existing isolated compiler, Unicorn 2.1.4 and pyelftools 0.32. Strict C11 source compiled as freestanding PIC objects for ARMv7-A Cortex-A9 A32 little-endian EABI5 soft/base AAPCS. Zig's freestanding target does not support dynamic linking, so only final ordinary ET_DYN link uses `arm-linux-gnueabi -shared -nostdlib`. The resulting independently callable artifact has no libc/allocator/OS/runtime game dependency; standard compiler-rt handles division and narrow original standard byte helpers handle memory operations. No original game linking or instruction insertion was attempted. Exact original game float ABI is not independently established; prior metadata identifies armeabi-v7a and this exercise chooses conservative integer-only base AAPCS.

Single exported symbol `p4_call_v1@@P4_1`. Request version 1 and operation checked, exact reported C layout required; caller provides writable aligned nonoverlapping policy/port/bridge storage, no allocation or static mutable policy state. Initial storage must be fresh zeroed; reject populated port reset, undersized/overlapping storage, wrong version. Layout query verified against the independently compiled caller, including **184 B request and 176 B response on tested ARM32**. Persistent core/port/bridge unchanged from previous ARM32 layout: 2728+168+496=3392 B, all align8. Caller-provided valid mapped pointers are a trust boundary; this is not arbitrary-memory authentication or a sandbox. API own stack/storage distinct from persistent state.

## Position independence and artifact audit
Readelf verifies ELF32 little-endian ET_DYN, EABI5 soft-float, no PT_INTERP, no DT_NEEDED, no DT_REL/DT_RELA/DT_JMPREL/DT_TEXTREL, no relocations, no undefined symbols. Only dynamic global export P4_1 dispatcher. Artifact code mapping symbols: 39 A32, no Thumb. Allocation metadata:
- .text 14,968 B; .rodata 96 B; .ARM.exidx 32 B; .ARM.extab 12 B.
- BFD size read-only/text total 15,288 B including ordinary ELF metadata; no .data/.bss program state. .dynamic 96 B and RELRO padding 692 B are linker metadata, not mutable policy/global state. No published binary.
- Prior PIC policy input object retained seven R_ARM_ABS32 references exclusively in its unused diagnostic pc_kind_name string-pointer table; the final link's section GC removes that table and function. Other object references are conventional R_ARM_CALL/R_ARM_REL32/R_ARM_PREL31. Final zero relocations and actual two-bias no-relocation execution verify the exercised callable paths do not depend on a fixed load address. Not a blanket proof of every possible input/loader.
- Unwind audit: .ARM.exidx contains four entries; core range marked cantunwind, compact model for compiler division runtime, finish/unwind runtime descriptor, trailing cantunwind. A32 fixture traverses no C++ exception path or game stack. This is explicitly not unwind compatibility across original game frames.

Actual independent Unicorn A32 execution of unchanged ELF load-segment bytes at two biases (synthetic virtual addresses only):
| | bias 0x900000 | bias 0x1400000 |
|---|---:|---:|
| exported entry |0x913454|0x1413454|
| prior reference assertions |553|553|
| ABI entries/returns verified |820|820|
| observed max nested exported-call stack |792 B|792 B|
| executed artifact A32 instructions (full fixture) |2,648,398|2,648,398|

All 128 fixture output words **identical**; 21 ordered offer events and seven summary fields match the prior reference (4 distinct visible episodes; first verified empty 3000 ms; revealed cue 3100 ms; first abstract response 3500 ms; 8 independent fixture completions; 45 private hidden-truth differences / 0 paired decision differences). Death and mixed observation tests pass. Each exported call preserved r4–r11, exact SP and entry 8-byte alignment; outer caller canaries and all input/output boundary guards preserved. Artifact segment bytes mapped read/execute and compared unchanged throughout; no relocation processing. Guard tests verified all 18 layout words and rejection of undersized, overlapping and populated-reinit storage plus wrong version; no writes to guard regions. Alignment check is implemented; exercised real valid aligned caller objects, not all malformed pointer cases.

Static compiler frame report for dispatcher: 256 B, inner pco_step previously 248 B, policy_tick 224 B. Observed nested-call stack 792 B includes dispatcher and exercised callees, distinct from earlier large full synthetic harness stack. Instruction count is the entire synthetic artifact workload including guard/lifecycle calls, not cycles, WCET, frame time, real Android or an APK size estimate. Inputs and contexts remain externally supplied; no production sensor authenticity, route proof, actual game actuator ownership/cancellation or native unwind behavior validated.

Original local tested artifact SHA-256 `e212587ad05e624e6cc93200858411510106974cbf2321328e27cd79da04a5ca` (file includes tool/debug metadata; paths/compiler environment can vary). Do not publish executable. Use the exact published sources and README to recreate synthetic fixture. No external game/protected data, APK, device, native game hook, DRM/auth bypass or paid CI.

A separate rebuild using the authored build script reran both independent loads and reproduced the result JSON exactly, SHA-256 `f6cc207869603e184ade513db65e5c80638a3192717fd0a85027c94a2f0d72a8`.
