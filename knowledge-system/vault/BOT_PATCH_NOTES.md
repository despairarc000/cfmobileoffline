> **2026-10-18 original-APK correction:** Full matched native coverage shows the literal at `0xCC961C` is used by the running-effect timer, not the weapon firing cooldown. Preserve the edits below as historical bytes, but do not infer faster firing from that constant. See [verified ownership findings](../findings/GRAI_ORIGINAL_APK_CONTROL_FLOW.md) and [current E1 results](../experiments/GRAI_RECOVERY_E1_RESULTS.md).

# CrossFire Mobile Offline — bot patch experiment

> **Evidence/archive only (2026-10-18).** This describes an earlier two-constant APK experiment, **not an adaptive bot AI implementation**. Both `main` and `version3/implementation3` are currently source-evidence/findings-only. The legacy Version 3 injector and patch JSON were removed from the current branch tip; the original native evidence and previous parameter values are retained as research. No new gameplay change is made by this Markdown file. Previous local test artifacts are not part of these branches.

This is a reversible first-pass native patch for the offline Unity/IL2CPP APK.

## Changes

1. `grAI.Update` fire-timing increment:
   - Native address/file offset: `0xCC961C`
   - Original float: `0.35`
   - Patched float: `0.15`
   - Effect intended: bots can re-engage sooner instead of waiting as long between firing decisions.

2. `grAI.NewDestination` random destination radius:
   - Native address/file offset: `0xCC9D64`
   - Original ARM instruction: `eeb30a0e` (`vmov.f32 s0, #30.0`)
   - Patched ARM instruction: `eeb20a08` (`vmov.f32 s0, #12.0`)
   - Effect intended: shorter NavMesh goals should reduce failed/unreachable destinations and standing still.

## Artifacts

- Original APK: `CrossFire_Mobile_Offline_9.99_.apk`
- Patched native library: `patched_libil2cpp.so`
- Patched unsigned APK: `CrossFire_Mobile_Offline_botpatch_unsigned.apk`
- Patched signed test APK: `CrossFire_Mobile_Offline_botpatch.apk`

The original APK is never overwritten.

## Hashes

- Original `libil2cpp.so`: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`
- Patched `libil2cpp.so`: `fc459343673783a836536b1f03400d0f62a0bc2a16e3379407c7b2cb7b5eabcd`

## Verification

- Patched library remains a 32-bit ARM ELF.
- Patched APK archive passes `unzip -t`.
- Embedded library hash equals the patched library hash.
- APK is signed with a new local test key, not the original certificate.

## Limitations

This sandbox has no Android emulator/device bridge, so the patch has not yet been validated in live gameplay. The APK must be installed as a separate package/build where possible; a new signing key may prevent an in-place update over an existing installation signed with another key. If the bot behavior is still poor, the next targets are `grAI.checkTargetDirForMe`, `grAI.raw`, and the `oves`/`kii1` state-machine coroutines.
