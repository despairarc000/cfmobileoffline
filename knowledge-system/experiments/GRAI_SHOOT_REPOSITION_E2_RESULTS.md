# E2: two-shot / cover-seeking reposition experiment

Date: 2026-10-18. Branch: version3/implementation3. Owner: Codex. Status: host checks passed; user reports unsuccessful phone test in Shanxi two-team respawn mode. No gameplay acceptance. See the dated scope correction below. User could not confidently distinguish E1 and asked for visible combat movement, shoot/hide, and melee travel/stabs. No successful E1/E1D phone result was supplied.

## Phone report and controller correction (2026-10-19)

**User-observation:** the user says the change did not work, then identifies Shanxi, respawn after death, two teams/team scores. A specific crash, installed APK/native hash, internal scene name and live controller snapshot were not supplied; do not invent them. Existing host signing/byte-policy results below remain valid within their stated scope.

**Confirmed-static / inferred diagnosis:** [the wider controller audit](../findings/OFFLINE_AI_CONTROLLER_ROUTING.md) maps original team respawn to TD and its twenty GRais character prefabs. E2 hooks only grAI.Start/Update. The team owner chain and distinct respawn explain why this candidate would not change those bots. This strongly supports controller-scope mismatch; it does not prove which exact APK was installed or exclude every other cause. The expected sequence below describes the grAI policy, not an observed phone result.

Next work is a visible diagnostic tied to the actual team controller and its build, followed by a separately specified bounded experiment. This research update does not publish another APK. Melee infrastructure in dz/dai is now indexed, but switching the TD rifle bot safely remains unresolved.

## Observable behavior and scope

A bot with an originally accepted visible target shoots through original kd/kii1. The policy watches original ammo decreases and, after two shots, waits for shot/reload gates, then tries a position roughly six metres backward/lateral from the last-seen enemy. It admits only sampled same-floor positions with a complete calculated NavMesh path and an accepted SetDestination call. It prefers a candidate with a shortened chest-height ray occluded from the observed enemy position. If none has that occlusion, it can take the first complete retreat route. It suppresses new firing while repositioning, moves for at most 2.5 scaled seconds (or until within 0.7 m), then resumes original firing decisions. Destination searches are limited to once per bot per four scaled seconds, at most four candidate evaluations per search.

This is a deliberately visible shoot/reposition laboratory test. It does not guarantee useful solid cover, peeking, a route around every obstacle, or tactical intelligence. Other character colliders may occlude the cover ray. An unoccluded fallback is retreat, not hiding. Current enemy coordinates are read only at the original raw-accepted/LookAt-completed seam; subsequent movement uses a remembered position with a three-second freshness boundary. It never adds damage, consumes ammo itself, teleports, or changes weapon cadence.

Melee switching/travel/random double stabs are NOT implemented. See [weapon boundary](../findings/GRAI_WEAPON_SWITCHING_BOUNDARY.md). The reviewed grAI registry has firearm models/controllers only; the separate qanimayor switch is not a proven bot API. E2 is independent of E1/E1D and does not include the E1 recovery patch or green retry HUD.

## Native/build identity

Original APK SHA-256: 96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209.
Original native: ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e.
E2 native: 464f4293ad1f36b6377f18142e097c3d71fadd2f6a158d4014c8d0ea7953006c.

The guarded specification is implementation/native/grai_shoot_reposition_e2.json. Six ranges change: branch replacing original kd BL at 0xCC97D4; 3,315 bytes of verified zero padding at 0xF60040 (exclusive end 0xF60D33); RX file/memory sizes at 0x64/0x68; Update epilogue branch at 0xCC97F4; Start prologue branch at 0xCC8B40; writable LOAD p_memsz at 0x88 extended by 4,096. The next LOAD's file offset is 0xF60ED0, beyond the payload. No ELF section, appended segment or vendor asset changes are needed.

The added BSS begins exactly after the original writable LOAD memory end at RVA 0x107F900. It owns 64 entries of 64 bytes, keyed by Unity GetInstanceID, with scalar phase/ammo/timers and observed positions only. No managed pointer is retained. Active table saturation falls back to original behavior; entries untouched for ten seconds can be reclaimed. Start clears any matching earlier entry. Health/death/over/reload and off-mesh checks reset the phase. A move interrupted by another shot gate also resets. A temporarily pending path defers a new search; normal pending resolution after a submitted destination is permitted.

ARM stubs preserve r0-r12/lr, VFP d0-d7 and stack alignment; the C functions preserve their own AAPCS callee-saved registers. They resume original instructions, including the original Start push and Update epilogue stack adjustment. All code/data accesses are relative or use runtime base plus exact-build RVA. Compiler is Zig 0.13.0/LLVM 18.1.6, ARM Cortex-A8 softfp, -Oz/-fPIC, no libc. build_grai_e2_spec.py reproduces the exact bytes from the supplied immutable original. Host tests reproduced the whole specification exactly. No new unwind entry is provided. Unity runtime call, class-image/path allocation, conservative GC-root and exception behavior remain phone-validation limits.

NavMeshPath is created through the original IL2CPP class/object API and original constructor, used locally for the bounded candidate search, then left to the original managed lifecycle. Original NavMesh.SamplePosition/CalculatePath/get_status/SetDestination, original Physics.Raycast and original agent/Animator/direction methods perform the work. Class/image and all method RVAs are pinned to the exact original metadata/native build. Generated declarations are evidence, not original C#.

## Completed checks

Confidence high within static/host scope. Evidence labels confirmed-static plus host ARM execution; no confirmed-runtime gameplay.

34 tests pass, comprising 17 existing E1/E1D tests and 17 E2 tests. E2 checks include two real ARM-byte hooks plus Start, native/relocated execution, caller/VFP/stack preservation under clobbering mocked callees; two-shot sequencing and move suppression/resumption; arrival and cover preference; failed sampling, NaN/other-floor/too-close samples, missing path class/allocation, partial/invalid/failed routes and rejected destinations; pending/off-mesh/death/reload/over gates, original score/ammo ownership, no unseen target reads, TTL/rate limiting, independent bots/full table/expiry/Start reuse; exact hashes/ranges/rollback/load geometry and reproducible source compilation. Mocked Unity calls do not emulate actual physics, NavMesh, assets, garbage collection or Android.

Complete unsigned APK rebuilding passed CRC/readback/unaltered-entry checks. The complete APK was then signed with a fresh temporary host-only verification key, which was deleted and is not distributed. jarsigner verification, full ZIP integrity, four-byte native alignment, and independent native/metadata/bundle hashes passed after signing. Host signed APK SHA-256 e537bb28b83f59ab6de58f4c3ecd86c0c54510dd6bd1592948b946a362590264; size 1,063,002,783 bytes. Metadata remains cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36 and bundle remains 3b6c075214542e7f7b2cd80beaf6f044bccd13d97f749ea30265bbec2a079530. Known bundle ZIP CRC metadata is corrected in the output; payload bytes are preserved. No host key/APK/native library/vendor bundle is committed.

## Phone test and rollback

The user confirmed the local original is ~/storage/shared/cfmobileoffline/cf.apk. Download only patch/tooling files, build with --shoot-reposition into cf_shoot_reposition_e2.apk beside that original, using the existing persistent cfmobileoffline-test.keystore/alias. Manually install the complete signed APK. No game download, root, ADB or Frida is required. Stop on signature conflict without uninstalling or deleting saves.

Use a mode actually running grAI. Record map/mode, weapon and bot count, and a 20–30 second video of one visible bot engaging you near an obstacle. Compare to the preserved original with similar conditions. Look for a short burst followed by a clear backward/sideways move, then resumed fire. A move into open space is fallback retreat, not verified hiding. If no movement changes, first establish active controller identity rather than assuming a policy failure. Check ordinary roaming, shooting/reload, a second bot, death/respawn, damage and frame responsiveness. An unsuccessful user-reported two-team respawn test is now recorded above; no accepted grAI gameplay comparison exists.

Reject/revise on crash, stuck cycling, altered damage/ammo/weapon ownership, unwanted stopping, firing during the intended movement phase, invalid route churn, missing respawn behavior or unacceptable performance. E2 allocates a path object at search time and performs bounded path/ray checks; mobile cost is unprofiled. Restore the preserved known-good complete APK through a signing-compatible data-preserving path. Native rollback --shoot-reposition restores exact original bytes into a separate output; a loose .so is not installable.

