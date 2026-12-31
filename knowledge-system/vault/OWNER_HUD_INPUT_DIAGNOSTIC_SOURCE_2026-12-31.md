# Owner-local read-only HUD/input module candidate probe

**Source available; owner's data run not yet done.** This tool addresses the distinction established by [original dispatch entry evidence](https://github.com/despairarc000/cfmobileoffline/blob/1eb9016c2f1b5d1098e736c84f24a99412e61bdd/knowledge-system/vault/ORIGINAL_TOUCH_INPUT_ROUTE_ENTRY_2026-12-31.md): legacy TouchInputModule selects fake mouse input when its provider reports no touch support; StandaloneInputModule has a different touch-first fallback. Neither was proven active on Android. We need the actual serialized scene/UI binding rather than another callback-policy simulation.

The tool reads a selected, previously checksummed internal owner scene (level0, level9, level23, level28, level30). These are node names, **not menu labels or proof of the failing map**. All APK and bundled-content fingerprints must match the exact preserved owner original before any content is inspected. A whole archive read is required for those hash checks, but no full APK download, extracted file, modified copy, or game data output is produced. Source is rechecked before a receipt is emitted.

## Evidence emitted

- Exact scene node and hash, verified v22 Android SerializedFile object extents, exact script PPtr resolution through the file-qualified table (never by numeric ID alone or name basename fallback).
- Only MonoBehaviour records with fully decoded and namespace/assembly-class-confirmed script identity for EventSystem, TouchInputModule, StandaloneInputModule, EventTrigger, GraphicRaycaster, FP_Input, FP_Joystick, FP_Lookpad, FP_Button. The supported standard prefix reads GameObject PPtr, aligned enabled byte, MonoScript PPtr; target GameObject must independently list that exact component in its parsed component array. These are conditional *field-prefix/schema* observations until real owner records are validated; unknown extents/layout fail closed.
- A legacy or Standalone enabled **serialized candidate** exists only with an enabled EventSystem on the same exact GameObject, the component enabled and that GameObject's serialized active-self true. Multiple candidates, none confirmed, and partial coverage are distinguished. A candidate is not selected runtime module; an active-self true owner can have an inactive ancestor. No claim "no module" if the scan is incomplete, the HUD lives in referenced prefab content, or dynamic creation occurs. Runtime input provider overrides, Input.touchSupported, contact IDs, actual raycasts, EventTrigger listener events, and move/look correctness remain unknown.
- Limit to four node attempts, 32 MiB individual node, 64 MiB retained decoded node data (plus transient copies and parsed metadata), 96 MiB charged block decompression, 12,000 MonoBehaviour records in one scene, 80 rows and bounded result. Every unresolved dependency/reverse-link is counted; budget limits never silently become absence. A large/unsupported referenced file or an archive path without a verified exact match remains unresolved.

This is deliberately a pilot, not a generic Unity decoder. It reuses unchanged `collect_map_metadata.py`, `collect_map_object_metadata.py` and `probe_visual_sample.py` from [pinned prior source](https://github.com/despairarc000/cfmobileoffline/tree/891e6c91cd1f4346fb6cb270b593615d8991c45d/implementation). Their own root sample functions are not run; shared Node/Table/field readers are reused. The local scan retains bounded node data to avoid re-decompressing each object's block separately. No vendor bytes committed.

## Verification and reproducibility

[Source implementation](../../implementation/probe_hud_input.py).

```sh
PYTHONPATH=implementation python3 -B -m unittest discover -s implementation/tests -p 'test_*.py'
```

All 24 test methods passed: 10 new HUD methods (legacy, Standalone, duplicate candidate, disabled/inactive, exact script identity, five unresolved cases including missing external/reverse reference/bad prefix, owner hash mismatch, budget, row cap and owner-file identity) and 14 unchanged prior visual parser regression methods. Cases run through generated compressed UnityFS, serialized and ZIP fixture paths. No original owner HUD data was read, no independent game observation. No unsupported script assembly identified as a matching class; arbitrary display names and same numeric IDs do not collapse identity.

`probe_hud_input.py` uses only the three exact pinned dependency files and Python with a normal LZ4 decoder (`python-lz4` or existing Termux `liblz4`). The code accepts the exact owner original directly. From a folder containing those four source files, an optional explicitly chosen internal scene can be read using

```sh
python3 -B probe_hud_input.py "$HOME/storage/shared/cfmobileoffline/cf.apk" --scene level9
```

**No new owner action required by this report.** This is an optional source-only diagnostic available when source evidence is needed; no install/patch/signing. Do not assert which internal scene is relevant until identified. If owner receipt later reports an enabled legacy candidate, the remaining first live question is whether that instance actually selected fake input; if Standalone is present, its actual reported touch-processing status remains needed. If partial/unresolved, use the precise reason and source-qualified node names to narrow next inspection instead of attempting to replace input logic.

## Source SHA-256 (exact UTF-8 bytes)

- collect_map_metadata.py: `83c676a62ee7b857a8203643955281351819ec6f017ad91f71e39e5c7ae9668b`
- collect_map_object_metadata.py: `2929d21d70149869170fca24b16cedcde7c58616c3f7a524c65189a35bd2873b`
- probe_visual_sample.py: `eb9de52dd41003fab720fbbd4102afce3f24ff5431b9dbc6d90b89ea82516408`
- probe_hud_input.py: `ad922d9f13e95ac36dab9e8cbe69fe674af3b1f3222bddb48cf4face180f2f02`
