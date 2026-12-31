# ARM32 target-readiness evidence (original synthetic host fixture)

Source basis: 96d0dee288ac66b3f34b4d470a5dd90d3c716bdb portable C11 policy+bridge. Exact unchanged source hashes policy.c `74bd014b08a659003fcaf614032d15e0968a613d558f4b60c8117da57a89dcb2`, bridge.c `645907ae5e5a98bccbf884793b922db66ae63f1f3e4f27cad40cceca8b5130c9`. Authored JS adapter from 85aa953556762cf33417d4913d96534dd9d6ff00 supplied synthetic producer records; no native method bytes or other game inputs. Plan-only amendment: `678a0bf83c548fde16779d7e759e5d3aed011624`.

## Target and build
Project [native contract](../README.md) and shared knowledge-system/NATIVE_IL2CPP_PROJECT_CONTRACT.md identify Android ARM32 armeabi-v7a; reviewed repository metadata does not establish exact original ELF float-call attributes. Chose **ARMv7-A Cortex-A9, A32, little-endian EABI5, base soft-float AAPCS** (`arm-freestanding-eabi -mcpu=cortex_a9 -marm -mfloat-abi=soft`). This integer-only host-reference ABI is not a claim of the game's original linkage or ABI details.

The cloud lacked an installed cross compiler; downloaded the official public Zig 0.14.1 x86_64 Linux compiler archive (49,086,504 bytes), verified SHA-256 `24aeeec8af16c381934a6cd7d95c807a8cb2cf7df9fa40d359aa884195c4716c` before extraction. Public Unicorn 2.1.4 and pyelftools 0.32 installed in isolated temp. Strict freestanding C11 compile with no libc/allocator, no PIC/PIE, no stack protector or unwind flags, standard byte-memory support, and the compiler's standard built-in integer division runtime. Readelf and nm audited output. No hand-written game code or vendor library accessed.

| Object | Allocatable text/read-only bytes (size) | Mutable data/bss |
| --- | ---: | ---: |
| policy object | 9,387 | 0 / 0 |
| observation bridge object | 3,544 | 0 / 0 |
| final freestanding synthetic ELF including fixture/support/compiler runtime | 20,096 | 0 / 0 |

No defined B/b/D/d mutable symbols in these objects. Policy undefined references: `__aeabi_memcpy8`, `__aeabi_uidivmod`, `memmove`, `memset`; bridge undefined references: `__aeabi_memclr8`, `__aeabi_memcpy8`, `memcpy`, `memset`, `pc_policy_tick`. Deliberate standard byte helpers resolve memory references and official Zig compiler-rt supplies unsigned division/remainder. No allocator, OS or engine dependencies. Standard object relocations were
- policy: R_ARM_ABS32 (7), R_ARM_CALL (28), R_ARM_MOVT_ABS (3), R_ARM_MOVW_ABS_NC (3), R_ARM_PREL31 (20)
- bridge: R_ARM_CALL (10), R_ARM_PREL31 (7).
ARM exception index read-only metadata is present despite no-unwind flags; it is part of this standalone linker output, not evidence of interoperability with the original game's unwind table. Final linked synthetic ELF has **no undefined symbols, no relocations, no mutable data/bss**. Code mapping symbols: 20 A32 in the policy object, 7 A32 in the bridge, 36 A32 in linked fixture; no Thumb mappings. ELF header EABI5 soft-float, ARM v7 Application profile. CPU attribute advertises Thumb2/VFPv3 capability, not proof of their use. Final ELF is a standalone freestanding synthetic test executable, not an Android shared object or game-injection artifact.

## Actual CPU emulation
Unicorn ARM32 little-endian mode executed the compiled ELF's authored synthetic entry at 0x13038 with independently mapped fixture records, output memory and stack. There were **553 assertions, zero failures**, and exact 21 ordered symbolic intent offers plus 7 summary fields matched prior Python host trace:
- 4 visible episodes; first verified empty cue at 3000 ms; new cue observed 3100 ms; first abstract response 3500 ms; 8 independently completed fixture actions.
- 20 accepted direct observations and 40 exact negative events in revealed stream; different private hidden trajectories at 45 samples produced zero paired decision differences.
- Mixed data ingress and malformed coordinate/flags controls passed. Actual compiled death/late quiet/handoff checks rejected cross-slot and dead-birth rebind, future/stale/old-token receipt and dead/old scope observations. Valid fresh same-slot birth could not issue work until old exact quiet release; then old receipt could not affect new lease.

Entire output JSON SHA-256 `c261aa0b08a43ed4b0f9054ee56a93d14375b7052327435102f46024d052761f` repeated identically; the published build script was separately used to create a new source-only output and reran the same result. The 553 count is individual fixture assertions, not 553 independent gameplay scenarios. No actual game scene, input, pose, action owner or device measured.

### ARM32 actual C layout
The emulator executed the compiler-derived sizeof/alignof table:
| type | bytes | alignment |
|---|---:|---:|
| policy |2728|8|
| executor port |168|8|
| observation bridge |496|8|
| snapshot |144|8|
| receipt |64|8|
| offer |72|8|
| route view |112|8|
| pointer |4|4|

Fixed per-actor core, port and bridge storage: **3,392 B**, excluding any adapter/engine/platform allocation; 67,840 B for 20 isolated pairs/bridges if so allocated. This is target compiled layout, not measured original game memory.

Compiler static frame report: pc_policy_tick 224 B, pco_step 248 B, pc_policy_receipt 128 B; not complete nested chains. Instrumented the actual synthetic emulation: **1,084,260 A32 instructions**, Thumb count 0. Observed max stack displacement while those calls were active: pco_step 536 B (includes nested policy call), pc_policy_tick 288 B, pc_policy_receipt 176 B, pc_port_receipt 40 B. Entire large test harness 17,040 B (contains multi-world fixture trace arrays); not actor runtime storage or per-call requirement. Counts are for this exercised synthetic path only; no WCET, device CPU cycles, runtime frame budget or battery/performance claim.

## Remaining limits
Actual Unity/Android ELF shared-object linkage, calling convention alongside original code, context ownership, input producer, real route/quiet proof, device startup, timing and player experience remain unverified. Standard static ELF relocations and validated synthetic CPU execution do not authorize patching or prove original runtime compatibility. The source was not integrated into any native game or APK. No compiled ELF, toolchain, fixture binary streams or vendor data are committed.

Sample local ARM object/ELF hashes from this build (debug paths/compiler environment may vary):
- policy object `f4e1b040fdd6a6b5c7719ddf508ad995c754b1c27a748f0651164df46931bd35`
- bridge object `625e1c8d67dfb737bd87599403447faf25dd3bcbfa662989f9cba8b4b7a50c93`
- synthetic ELF `e208be6ba1b41592108c9ea740b0ac3fdba092d4f60e057b166bd283334b3361`
