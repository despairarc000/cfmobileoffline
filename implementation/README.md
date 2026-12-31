# Source-only scene / original-frame witness

**Not a gameplay patch or Android build. No live scope/clock evidence.**

Inputs: pinned owner original ELF and generated metadata (manifest provenance), previous passive perception c61cc0d and lifetime witness 3a33f16. The current phase 3 stationary diagnostic is unrelated and unchanged.

## What the original routines prove

| Site | Original observation |
|---|---|
| SceneManager.Internal_SceneLoaded, RVA 429428 | Scene.m_Handle in r0 and LoadSceneMode in r1, before possible callback delegate |
| SceneManager.Internal_SceneUnloaded, 429518 | Scene.m_Handle in r0; r1 unrelated |
| SceneManager.Internal_ActiveSceneChanged, 429600 | previous/new Scene.m_Handle in r0/r1 |
| TD.Update 4fa270 → 4fa274 | original Time.get_frameCount result r0, TD self r8 |
| GRais.Updates d187f8 → d187fc | original Time.get_frameCount result r0, GRais self r4 |

Pinned dump.cs TypeDefIndex 2928 (UnityEngine.Time, lines 148485–148539), 2982 (Scene, int m_Handle at offset 0), 2985 (SceneManager), 4009 (TestTimeBegin). Scene callbacks carry raw integer handles and are marked RequiredByNativeCode; the original methods can invoke registered delegates or return without delegates. Recording entry is not successful scene loading, map identity, manager membership, or a complete loop.

The fdis.Start InvokeRepeating arguments are initial delay 0 and repeat 0.2 (float bits derived from original instructions; nominal scheduler configuration only). The original fdis.Updates, cha and CanSeePlayer1 spans have no direct calls to the original Time wrappers. TD and GRais read frameCount for modulo gates. GRais.CameraRotateToLookAt conditionally reads deltaTime at d19830. TestTimeBegin countdown methods do not supply query-origin timestamps. Same-frame ordering between callbacks, pause/time-scale/frame behavior, native-scene event ordering/availability, and actual monotonic simulation milliseconds are not established. A previously observed frame count or receipt timestamp cannot stand in for the original query time.

## Proposed passive mechanics

Five hypothetical site branches (no ELF writer in this branch), original prologue push or MOVW displacement replayed, no new engine calls. Hypothetical RX 0x1089000, independent 256-byte private RW 0x1085500; mapping compatibility, executable permissions, unwind/device ABI and runtime callbacks are not proven. Default zero magic, no armer. All mutation only in observer private state and balanced scratch stack, except original prologue stack itself. This records only raw scene events and raw frame stamps; it never reads coordinates or hidden entities. HP/FDS cache **pointer values** on the current GRais receiver are compared with configured tokens; pointees are never dereferenced. The configured manager must match the initialized original TD singleton and supported sa1 mode. The round/birth inputs are opaque unvalidated tokens, not validated life IDs.

A scene event increments a nonwrapping event sequence, invalidates both frame stamps, and records raw event type and arguments. A genuine changed callback may establish a last reported nonzero active handle, not scene membership. Duplicate/zero active change clears active observation; active-handle unload clears it; other events conservatively invalidate frame stamps. Any later stamp refers to the current **scene-event interval**, not a verified world identity. Both TD and GR clocks record independently; no assumed equal frames. Frame count can repeat or jump (including loading/pause effects). Backward/negative count and counter overflow poison; no time extrapolation. All configuration tokens latched and immutable during armed boot. Token change poisons. No disable/re-enable or rearm of reused state is supported. Future armer must establish new zero state and unique boot nonce and a supported serialization/quiescent-read contract.

Private SCENE_READY and ORIGIN_TIME_VALID remain zero, not a PCO1 record. Do not feed policy or infer milliseconds, actor life, scene map, live target, successful scene load, callback threading, or owner device compatibility. Before integration, need actual callback stream and native manager/scene binding, actual life generation and target registry, and a trusted original simulation clock directly attached to each query invocation. New clock calls require explicit separate ABI/thread/lifecycle validation and are not in this prototype.

## Verification

On Node 24+ with an already authorized exact local original ELF (read-only, not provided here), `node test_context_host.js /path/to/libil2cpp.so`. Optional LLVM19 independent authored decode: `python3 verify_context_llvm.py`. No input or generated game content is written. Harness verifies full original SHA then exact spans, displacement digests, direct clock edges, wrapper digest and site-level fixture ABI. Private archived-range harness independently exercised exact authenticated slices without downloading full binary to environment. See VERIFICATION.md. 
