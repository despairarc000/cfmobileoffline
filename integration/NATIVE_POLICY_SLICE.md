# Native policy slice v0.1

This branch adds the first deployable slice of the player-like policy work. It is intentionally conservative: it does not replace `grAI`, add a new hidden-information system, or invent a parallel weapon/damage path.

## What is implemented

`tools/apply_grAI_policy_patch.py` applies two guarded edits to a private copy of the ARM32 `libil2cpp.so` from the analyzed build:

1. `grAI` fire-decision increment: `0.35 -> 0.15` at file offset `0xCC961C`.
2. `grAI` random destination radius: `30.0 -> 12.0` at file offset `0xCC9D64`.

The tool checks the exact original bytes before writing and refuses to overwrite its input. It records SHA-256 hashes and a post-patch verification manifest.

This corresponds to the first narrow goals of the Python prototype: re-engage sooner and reduce invalid or overly long movement goals. It does **not** yet implement Python-level target hysteresis, line-of-sight sensing, cover scoring, personalities, or squad coordination inside the APK.

## Usage

From the repository root:

```sh
python3 tools/apply_grAI_policy_patch.py inspect /path/to/libil2cpp.so
python3 tools/apply_grAI_policy_patch.py apply \
  /path/to/libil2cpp.so \
  /path/to/patched_libil2cpp.so \
  --manifest native-patch-manifest.json
```

The resulting library must be placed back at the same ABI path in a copy of the APK, normally `lib/armeabi-v7a/libil2cpp.so`, then the APK must be rebuilt and signed. The APK and signing key are intentionally not stored in this repository.

## Safety and compatibility

- Only the analyzed build is accepted by the byte guards.
- A different game version or modified binary will fail closed rather than being patched blindly.
- This is an experimental offline build change and has not been live-validated on an Android device in this repository.
- Keep the original APK and original `libil2cpp.so` unchanged.
- Install a rebuilt APK only after verifying its archive and signature; it may require uninstalling a copy signed with a different certificate.

## Next integration gate

Before porting the larger Python policy, instrument and validate the real runtime values for target visibility, physical facing, muzzle direction, NavMesh path completion, ammo state, and fire/reload coroutine ownership. The original `grAI.Update` must not compete with a replacement policy for movement or firing commands.
