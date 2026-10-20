# Step 2 real-asset result: TD/GRais versus melee knife candidates

**Date:** 2026-10-20  
**Scope:** read-only original-asset inspection; no APK, Unity asset, implementation branch, or gameplay patch was modified.

## Evidence inputs

The original APK was `/tmp/cf_original.apk`, verified against the repository build hash:

`96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`

The helper extractor initially failed because this Unity 2020.3 bundle stores its blocks-info region at aligned offset 64 while the `0x43` header does not advertise the padding through the helper’s previous interpretation. The extractor was corrected to try the declared position and then the next 16-byte boundary only after a strict decompression failure. The original APK bytes were never changed.

The corrected extractor passed **10/10** synthetic regression tests, including the newly added unflagged-aligned-blocks-info case. It then recovered the authentic UnityFS node:

| Item | Result |
|---|---|
| Node | `sharedassets3.assets` |
| Size | `171,716,668` bytes |
| SHA-256 | `7cebb06bec5f8d34c2eae4912cd3c578749a4901a452b28c8180c9265c08f4bc` |
| UnityFS block table | 17,388 blocks |
| APK changed | No |

The authentic node was inspected with UnityPy. The exact original native and metadata hashes were supplied to the optional IL2CPP type-tree decoder. The decoder configured successfully, but the stripped controller MonoBehaviours still failed type-tree generation (`Sequence contains no matching element` / `failed to dump nodes raw`). Extracted original `globalgamemanagers` and `globalgamemanagers.assets` dependencies did not resolve that limitation. Therefore `GRais.shou` and `dai.shou` remain explicitly undecoded, not null.

## Object comparison

The requested objects were found and decoded as authentic serialized Unity objects:

| Object | PathID | Result |
|---|---:|---|
| TD `樱-GR` | `10463` | GameObject; GRais component `54961`; Animator controller `7434`; 40 Transform hierarchy nodes |
| Melee `樱-GR` | `24789` | GameObject; dai component `54597`; Animator controller `7439`; 38 Transform hierarchy nodes |
| Knife `屠龙` | `25852` | GameObject; root Transform `42235`; local position `(0,0,0)`, rotation identity, scale `(1,1,1)`; Transform + MonoBehaviour |

Both character hierarchies contain the same serialized left/right hand names and 36 shared named Transform paths. However, the complete named Transform path sets are **not identical**: TD has 40 named paths and melee has 38. Both Animator components have `m_Avatar` `{m_FileID: 0, m_PathID: 0}` in this node, so no usable local Avatar identity was recovered. Both have `m_ApplyRootMotion: false`.

The team and melee controllers are different. This is confirmed-static from the authentic Animator objects, not inferred from labels:

- Controller `7434` is named `TD女`.
- Controller `7439` is named `潘多拉`.

The serialized controller reference scan found these local AnimationClip references:

| Controller | Referenced clips found |
|---|---|
| `7434` / TD | `hit`, `jump`, `m700-idle`, `m700-reload`, `m700-run`, `m700-shoot`, `overs` |
| `7439` / melee | `Axe`, `bdown`, `hit`, `kbdown`, `Knife`, `knuck`, `Kucri`, `run-knife`, `Shovel`, `Shovel2` |

This establishes that the melee controller contains clips explicitly named `Knife` and `run-knife`, while the TD controller does not reference those clips. It does **not** establish that `Knife` is an attack rather than an idle/equip state, that `run-knife` is correctly bound to the TD skeleton, or that either clip can be played by controller `7434`.

## Hand attachment result

The real serialized controller fields could not be decoded. The native declarations establish that `GRais.shou` is a `GameObject` at native offset `+0x60`, while `dai.shou` is a `Transform` at `+0x48`; those fields must not be copied between controller types. The authentic object graph exposes candidate hand paths, but it does not prove the actual serialized `shou` mount:

- `GRais.shou`: `MANAGED_TYPE_TREE_UNAVAILABLE`.
- `dai.shou`: `MANAGED_TYPE_TREE_UNAVAILABLE`.

No conclusion that either mount is null or valid is permitted from this failed decode.

## Compatibility verdict

**Verified:** the original asset node is recoverable; both character GameObjects and the knife GameObject are authentic; the TD and melee Animator controllers differ; the melee controller references explicit knife-named clips; the character hierarchies share many hand/bone names but are not identical; root motion is disabled on both serialized Animators.

**Not verified:** Avatar compatibility, exact hand mount objects, SkinnedMeshRenderer bone equivalence for the knife attachment, controller transitions/parameters, `k3/k2/k4/k6` mapping, whether the `Knife` clip is an attack/equip/idle state, whether a TD AnimatorOverrideController is required, or whether a visual-only runtime attachment preserves firearm behavior.

**Decision:** do not implement knife switching or copy `dai` state into `GRais`. The evidence supports a future **visual-only** experiment only after resolving the actual `GRais.shou` mount and verifying the clip binding/override path. The smallest next test is a read-only Unity/runtime inspection or an authorized one-bot visual-only attachment using a verified TD-hand mount, with gun clone, firing, reload, death, respawn, and target-loss controls. No gameplay compatibility claim is made here.

## Reproduction artifacts

- Authentic extracted node: `/tmp/sharedassets3.original.assets` (private temporary file; do not commit or redistribute).
- Static rig report without optional decoder: `/tmp/melee-rig-report.json`, SHA-256 `9affec812a520eba24a87474116258e0607a0d01559af68654963fc95db8a788`.
- Static rig report with exact native/metadata decoder configured: `/tmp/melee-rig-report-typetree.json`, SHA-256 `9f4d2a35df3d6c4ffd38129db2009d0f6b913668fe03bb7d5793c367e7eb6278`.
- Dependency-assisted report: `/tmp/melee-rig-report-deps.json`.
- Controller/clip scan: `/tmp/controller-refs.txt`.
- Corrected extractor: `knowledge-system/evidence/diagnostics/extract_original_unityfs_node.py`.
- Regression tests: `knowledge-system/evidence/diagnostics/test_extract_original_unityfs_node.py`.

Confidence labels follow the repository policy: object IDs, controllers, clip references, hierarchy counts, and hashes are **HIGH / confirmed-static**; semantic interpretation of clip names and future attachment design is **MEDIUM/LOW**; Android runtime compatibility remains **UNKNOWN**.


## Codex independent integration review (2026-10-20)

The exact node hash/size, controller names/IDs, referenced clip names and 40/38/36 hierarchy counts were independently reproduced from the preserved original APK. Default UnityPy managed type trees still fail, as reported above. A separate metadata-guided serialized-field walk consumed both complete original component records (136/180 bytes) and resolved GRais.shou to GameObject 11495 / Transform 43495, and dai.shou to Transform 29490 / GameObject 23750. Both resolve inside their own character hierarchy to the same named right-hand path with matching local pose/scale. The earlier unavailable-mount conclusion applies to the default type-tree inspector, not to this later field decode. These are distinct objects, not interchangeable pointers or proved animation compatibility. Read the [review record](../vault/PR19_PR20_INTEGRATION_REVIEW_2026-10-20.md) for offsets, provenance and remaining limits. The inspector now guards the original extracted-node hash before parsing.
