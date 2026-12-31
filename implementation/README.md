# Native lifetime/round witness — Phase4 source-only prototype

This is authored A32 wrapper source and machine-word host verification for one selected ordinary sa1 team-respawn side/slot. No original files, Phase2/3, APK or device are changed. No live arming or controller input exists. It provides a provisional birth/round/death/Destroy-request receipt for a future authenticated producer; **LIVE_READY, removal confirmed and time-valid are always zero**.

```sh
node generate_lifetime.js
node test_lifetime_host.js /path/to/authorized/exact/original/libil2cpp.so
```

The generator emits a text digest/placement receipt, no game file. Test requires exact archived original ELF SHA, valid executable mappings, original inspected ranges and original displaced site hashes. No vendor binary is shipped. Node stdlib only. [Verification](VERIFICATION.md) describes the actual host archive-window comparison run.

## Why one return marker is not sufficient

During the original TD.grss/blss method, r0 initially holds TD, r1 GameObject, r2 spawn slot, r3 Boolean, and native stack carries item/roster arguments. The original prologue saves eight registers and sets fp to sp+24; subsequent original accesses fp+8 and fp+12 recover separate original stack item/roster values. The successful binder terminal's r4 is **the last fdis lookup result**, not the original root GameObject; TD and earlier AIHP/GRais results are no longer all in registers. The original program performs multiple independent component calls. The producer stages only one selected binder invocation, witnesses its native assigned fields, and marks receipt only after its exact normal terminal. No extrapolation to full initialization, duplicate GameObjects or live actor authority.

| Source-backed original seam | Candidate observation |
|---|---|
| TD.chus entry 0x4f9b68, normal return 0x4fa1d8 | One observed initial TD.Start round transaction. Require actual initialized current sa1 and TD/stt nonelimination. Commit candidate round at normal chus return, not on initial call. |
| GR/BL binder entry 0x4fafe0 / 0x4fb298 | Exact incoming manager/root, spawn slot, separate roster index and known initial or replacement caller. |
| GR/BL 0x4fb0a4 / 0x4fb35c | **After** original AIHP slot write at 0x4fb098/0x4fb350; witness the original component result and readback. |
| GR/BL 0x4fb20c / 0x4fb4c4 | **After** original final GRais assignment at 0x4fb208/0x4fb4c0, with original previously assigned independent roster index. |
| GR/BL terminal 0x4fb258 / 0x4fb510 | Capture final fdis and commit only an ordered matching successful candidate. |
| AIHP.Update 0x77dfa4 | **After** original over latch store; original HP<=0, over set and matching selected actor cache witnesses. Death-latched, not destruction or action-neutral. |
| AIHP.s1.MoveNext 0x59e624 | **After** original Destroy request call returns at 0x59e61c, before r7 (original GameObject) is overwritten; r5 is original AIHP. This says Destroy **was requested and returned**, not that the object became neutral, released or gone. |

Original confirmed binary call/return anchors: TD.Start→chus return 0x4f9844; chus→GR binder return 0x4f9e78; chus→BL binder return 0x4fa138; TD.grup→GR return 0x4fb758; TD.blup→BL return 0x4fb97c. Other mode/round callers remain out of scope (e.g. observed elimination bujiss→chus 0xcffd08). Native original mode/manager singleton shape and own TD's round flags are checked before selected bind/round transactions. A later mode change before initial round exit invalidates receipt.

## State and identity contract

- Private configuration is **all disabled by default**, no actual armer/reset or consumer. It requires an externally witnessed manager, boot/scene token and selected side/raw slot. Current TD singleton matches expected manager; actual initialized stt mode is sa1 and jm is false. Scene nonce is externally supplied and is not proven by pointer equality. Selected side/slot captured at round begin; changes within scope refuse.
- Separate round serial and birth serial are incremented without wrap. Initial successful binder is staged until normal chus completion. Interrupted/reentrant/duplicate selected transaction or unknown mode/identity fail closed. Initial round receipt can exist without selected actor; never manufacture a birth for absence.
- Logical slot must distinguish **team side** and raw spawn-slot ID; original roster choice remains separate, even if numbers happen to match. Candidate GameObject, AIHP, GRais and fdis must all be distinct; ignore other normal actors. A repeated bind for the same slot is not a fresh identity. A replacement may stage a new candidate only after the prior matching original death latch and returned Destroy request, and all new root/component references distinct from *every* old root/component reference. This rejects cross-kind same-address reuse. Previous candidate serial and state preserved. Old distinct-object callbacks cannot mark the new candidate.
- No proof of actual destruction completion, original action neutralization or Unity cancellation, and a new actor could be instantiated before old destruction actually completes. This branch never marks the prior lifecycle fully reclaimed. On a changed/unwitnessed scene context or second initial chus, poison the scope; real new scene/reentry arming and durable process epochs are future external requirements, not a pointer-derived assumption.
- To make a live actor, additional **actual** successful Start/root observations must validate same GameObject and initialized caches after bind (known original GRais.Start GameObject lookup 0xd1804c→0xd18050, normal terminal 0xd18590; AIHP.Start root lookup 0x77de74→0x77de78, normal terminal 0x77ded4). Actual order/coverage still unknown. Neither raw binder component identity nor death-request witness accepts a persistent target life. This source does not produce initialized live-generation receipts for the portable policy or prove an accepted target's own lifetime.

Private output fields are defined by [manifest offsets](lifetime-manifest.json); no raw pointers, hidden coordinates or game telemetry are sent to logs or policy. PUB_CLASS 1 = successful provisional bound candidate in committed round; 2 = matching native death-latch witness; 3 = matching normal Destroy-request return. State flags indicate partial, staged, committed, dead-requested and poison states. Always validate current scope and mode. Private staging is serial with quiescent inspection assumed, not an atomic concurrent ring or live tool.

## Placement and rollout

Authored source assumes a **hypothetical** new debug RX two-page region at RVA 0x1087000 (4,424-byte block, no existing mapped segment validated) and private 256 bytes at 0x1085400, separate from previous Phase2 slots/marker and previous passive-perception prototype region. All 12 source-site branches and wrapper hashes are pinned. Each wrapper restores original GPR/APSR and uses only a balanced 64-byte scratch frame; replays original prologue, ordinary LDR/MOV/CMP or terminal POP. No additional game API calls, game-field stores, VFP touches or logs. Actual original prologue stack effects are preserved.

The Phase3 user-facing local APK builder remains untouched. Actual transformed ELF mapping/layout/unwind, current actor/scene/mode, event serialization, device observation, Start/target lifetime proof and real monotonic origin are still necessary before enabling this producer or connecting [Phase4 perception consumer](https://github.com/despairarc000/cfmobileoffline/blob/85aa953556762cf33417d4913d96534dd9d6ff00/implementation/README.md) to gameplay policy. This is not a complete lifecycle implementation or on-device result.
