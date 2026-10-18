> **2026-10-18 original-APK correction:** Full matched native coverage shows the literal at `0xCC961C` is used by the running-effect timer, not the weapon firing cooldown. Preserve the edits below as historical bytes, but do not infer faster firing from that constant. See [verified ownership findings](../findings/GRAI_ORIGINAL_APK_CONTROL_FLOW.md) and [current E1 results](../experiments/GRAI_RECOVERY_E1_RESULTS.md).

> **Historical research record only.** The `tools/apply_grAI_policy_patch.py` mentioned below is **not on this Version 3 branch**. An earlier experimental Python tool existed on a separate feature branch; the two 4-byte edits are not a functional adaptive policy. The Version 3 Termux injector and JSON were removed from the current tip at the user's request. This document preserves patch findings, not executable bot AI.

# Native policy slice v0.1

Earlier experimental branches contained a guarded two-constant patch slice described here as historical evidence. It is intentionally conservative: it does not replace `grAI`, add a new hidden-information system, or invent a parallel weapon/damage path.

## What was explored in the earlier experiment

`tools/apply_grAI_policy_patch.py` applies two guarded edits to a private copy of the ARM32 `libil2cpp.so` from the analyzed build:

1. `grAI` fire-decision increment: `0.35 -> 0.15` at file offset `0xCC961C`.
2. `grAI` random destination radius: `30.0 -> 12.0` at file offset `0xCC9D64`.

The earlier guarded tool checked exact original bytes before writing and refused to overwrite its input. It is not included or run on the research-only Version 3 branch. It records SHA-256 hashes and a post-patch verification manifest.

This corresponds to the first narrow goals of the Python prototype: re-engage sooner and reduce invalid or overly long movement goals. It does **not** yet implement Python-level target hysteresis, line-of-sight sensing, cover scoring, personalities, or squad coordination inside the APK.

## Historical usage (not a command to run on Version 3)

From the repository root:

```sh
python3 tools/apply_grAI_policy_patch.py inspect /path/to/libil2cpp.so
python3 tools/apply_grAI_policy_patch.py apply \
  /path/to/libil2cpp.so \
  /path/to/patched_libil2cpp.so \
  --manifest native-patch-manifest.json
```

The historical workflow rebuilt and signed a separate local test APK. Version 3 no longer contains a builder; do not attempt to execute this snippet on the research archive. The APK and signing key are intentionally not stored in this repository.

## Safety and compatibility

- Only the analyzed build is accepted by the byte guards.
- The historical patch tool checked the original byte context to refuse unexpected builds.
- This is an experimental offline build change and has not been live-validated on an Android device in this repository.
- Keep the original APK and original `libil2cpp.so` unchanged.
- Install a rebuilt APK only after verifying its archive and signature; it may require uninstalling a copy signed with a different certificate.

## Next integration gate

Before porting the larger Python policy, instrument and validate the real runtime values for target visibility, physical facing, muzzle direction, NavMesh path completion, ammo state, and fire/reload coroutine ownership. The original `grAI.Update` must not compete with a replacement policy for movement or firing commands.
