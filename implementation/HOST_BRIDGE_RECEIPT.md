# Phase 4 observation ingress integration receipt (synthetic host only)

Source bases:
- Original independent C11 reference `6e15e63bce5fa91bdb53e6cf3c56ad0557a6710d`.
- Separate authored passive JS Adapter at `85aa953556762cf33417d4913d96534dd9d6ff00`; exact JS source SHA-256 `2402e34f590813989d9241859d9b93fa5f274b1db558731ebac6c13fc551927c`. Used unchanged in private host fixture run; not duplicated in this branch.
- Contract/plan amendment `cc0eefbbb9bdde5e3ea5461cd8519b6a015ef02b`.

## Interface
Canonical little-endian version 1, exactly 112 bytes; no raw struct casts or pointer payloads. See phase4_observation_bridge.h for offsets. Only a complete accepted tracked positive may carry its independently finite, range-bounded quantized observation and verified cue/surface. The Node encoder rejects nonfinite, overflow, unresolved cue/life and raw-address-like fields. C validates bounds, permits coordinate fields only for accepted positives and discards those coordinates before calling the unchanged policy. Native sample interpretation is not implemented.

Unknown, empty, incomplete/aborted and ephemeral-player records can advance trusted policy time but cannot renew sight, manufacture a negative or establish persistent player identity. Confirmed native-no-match is only evidence for the actually queried live target lifetime that matches the policy's last tracked target. No global negative based on an empty list. One scoped bridge per registered policy claimant, monotonic completed invocation ids and original observation clocks; unsupported/future/malformed or duplicate/reordered envelopes do not drive the policy. A separate trusted target registry preserves slot-birth tombstones and revokes exact retired positive permission without synthesizing a miss. Capacity bounded to the C core's 16 slots; does not evict tombstones to manufacture eligibility. Trusted route view has own version, scope, immutable revision, freshness, unique surface-bearing cues and fixed capacity of 8; invalid/missing/stale grants supply zero routes, not silently reused grants. No actual spatial route/engine adapter or path execution. The original port remains the only action executor; the bridge calls existing C policy functions, not a duplicate policy.

## Actual verification
Host GCC 14.2.0 x86_64, Node 24.24.0, Python 3.12.16; strict C11 warning build. The scripted producer invokes the actual authored JS `Adapter.completeTrace` on fully synthetic ordered trace objects and writes three bounded streams. No original game inputs. The C executable reads those records and exercises the existing policy/executor with separate simulated receipts.

```text
PASS 11 encoder rejection cases from actual authored Adapter
PASS 890 bridge checks; wire=112 bridge=504 bytes x86 host ABI
MATCH 21 offers and 7 summary fields through actual JS-to-C bridge
PASS 523 checks; sizeof policy=2728 port=168 snapshot=152 receipt=64
```

The 890 checks include repeated scripted fixture samples and assertion guards (not 890 independent scenarios). Mixed stream exercises accepted, empty, nontracked complete miss, partial/aborted, ephemeral player, second accepted cue, pre-ray unknown and exact tracked negative. Mutation/edge checks include bad version/size/flags/observer/lifetime/coordinates, malformed/future timestamps, duplicate scan, stale query origin, nontracked negative, expired/retired target, registry saturation, changed route revision/owner/cap/duplicates, and dead/old-life observer plus pending receipt ownership. The additional native C test of the unchanged baseline reran all 523 assertions. ASan+UBSan with leak checking disabled passed 890 bridge checks; prior host LSan is incompatible with tracing, so no leak-clean claim.

Original and bridge trace outputs produced identical SHA-256 `babaa6932a165c924edd5e505d06acbe59fd5ff863e4c4f517c7fd2b246b3300`, including all 21 ordered offers and all 7 comparison fields (4 direct-sight episodes, verified empty at 3000ms, fresh revealed cue at 3100ms, first symbolic response at 3500ms, 8 independently completed fixture actions, 45 differing hidden samples / 0 decision differences when observations match). Same two hidden streams were replayed under different private truth. Scripted reveal times are from the prior fixture, not a new dynamic gameplay result.

Extra bridge fixed storage **504 B** on this x86_64 host, plus original 2,896 B policy+port = 3,400 B per independent actor before real runtime/adapter memory. Wire byte count 112 is canonical and does not depend on that struct size. These are host storage measurements, not Android ABI, throughput, FPS or gameplay claims.

## Limits
This is a trusted serialized fixture ABI, not proof that raw native source events are authentic or that a hostile transport cannot forge a flag. Maintain one retained bridge per active claimant; do not reinitialize to discard its scan watermark. No concrete authenticated native producer, actual accepted visibility/timestamp capture, game cue mapping, engine route grants, path execution, action permission or quiescence verifier has been implemented. Coarse teammate hints, personality/team cooperation and actual player lifetime remain unsupported. Positive coordinates exist only in the accepted wire record for range validation and are discarded by the policy bridge; no hidden transform lookup. The test imports prior authored JS source, not original method bytes. Reproduce only this source fixture with README instructions. No APK, vendor assets, actual game, Android/device, native hook, DRM/auth bypass, paid CI or personal machine used.

Source SHA-256:
- phase4_observation_bridge.h 7367bd85309f56e9acb9e28159da5ef0092ddc73863f67c9227ed68f0a387560
- phase4_observation_bridge.c 645907ae5e5a98bccbf884793b922db66ae63f1f3e4f27cad40cceca8b5130c9
- producer_fixture.js 3005093f84010dbc9fa69d50899259395e4ff98078c6a4a23ab3fcd49ee06b7f
- test_phase4_observation_bridge.c 1bff54012b36e96af32702b6fdb4791d999de8463db92c8efb9abe3d6c548e6f
- compare_bridge.py 8464c49c55b3147a28d6ec4844bbe53b270d1967ef0c891c7d6c8a0518ff2930
