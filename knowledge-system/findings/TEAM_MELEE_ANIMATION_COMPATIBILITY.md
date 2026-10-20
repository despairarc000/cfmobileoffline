# Step 2: original third-person knife/animation candidates for TD/GRais

**Date:** 2026-10-20. **Task:** Identify a *potentially compatible* knife and animation for an existing team bot before any gun/knife switch. **Status:** candidate identities mapped; skeletal/Animator compatibility and phone validation **NOT established**. Research only.

**Scope/parent:** Codex active `version3/implementation3` @ `356753ca81ea906440c7d71154873cb9c69b823f`. Distinct helper branch `helper/version3-implementation3/knife-animation-candidates`. The helper contribution was prepared separately; see the current integration-review status below. APK SHA-256 `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`; bundle SHA-256 `3b6c075214542e7f7b2cd80beaf6f044bccd13d97f749ea30265bbec2a079530`; metadata SHA-256 `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`.

## Current integration-review status (2026-10-20)

The [real-asset report](TEAM_MELEE_ANIMATION_COMPATIBILITY_REAL_ASSET_REPORT.md) supersedes the earlier acquisition-limit checkpoints below. Codex independently reran the selective extractor against the preserved original APK: the 171,716,668-byte node hash matches `7cebb06bec5f8d34c2eae4912cd3c578749a4901a452b28c8180c9265c08f4bc`. The inspector now requires that exact node hash before loading UnityPy; same names/PathIDs cannot stand in for source identity. Original-object inspection reproduced controller IDs 7434/7439 and 40/38 hierarchy paths (36 shared), with managed shou type trees unavailable in the default read path. This is authentic static evidence, not animation/equip or phone acceptance. The integration review records a separate metadata-guided serialized-field cross-check; see the [integration review record](../vault/PR19_PR20_INTEGRATION_REVIEW_2026-10-20.md).

Earlier continuation test counts and unavailable-download notes below are historical checkpoints, not the current asset-access result.

## Claims and evidence boundaries

| Claim | Evidence / confidence | Reasoning | Not proven / next falsifier |
|---|---|---|---|
| Team and melee each have 37 intact decoded scene-registry references. | High / confirmed-static; `OFFLINE_AI_MODE_WIRING.json` manager entries `TD`/`dz` | Same manager family attached to a range of scenes. | Does not establish live Shanxi mode; damaged UnityFS ranges exist. |
| 14 **exact named characters** are present in both TD `GRais` and melee `dai` registries. | High / confirmed-static; [joined manifest](../evidence/manifests/TEAM_MELEE_PREFAB_CANDIDATES.json) | 20 TD entries, 27 melee entries, 14 exact text/name matches in `sharedassets3.assets`; all paired entries have enabled controller components of expected families. | Names are **not** identical prefab IDs, skeleton, Avatar, or mesh bindings. All 14 pairs have different `m_PathID` values. |
| All 14 name-matched TD characters use Animator controller `(FileID 0, PathID 7434)`. | High / confirmed-static; TD `team_agent_and_animator_settings` | Can choose a uniform TD-animation baseline for later investigation; TD root motion is false. | Corresponding `dai` Animator and Avatar asset references were **not captured** in the curated wiring; no same-rig claim is justified. |
| The melee manager exposes **16 third-person weapon model entries** in four arrays. | High / confirmed-static; `dz.knif1/2/3/4` | Counts 6/5/3/2. Asset identities below. | `ite3p` components on models are *sound* helpers, not stabbing or clip evidence. Parent Transform, scale and skin compatibility unknown. |
| `dz.anis` contains strings `k3`, `k2`, `k4`, `k6`. | High for serialized strings; **low** for interpreting them as working TD animation triggers. | Four strings stored alongside knife families; `dai.Start` 0x9F165C contains a recovered four-entry switch. | Do not equate string order with knife-group order or assume these strings resolve on TD controller 7434. A string is not an animation clip. |
| `GRais` can equip the identified knife while roaming and restore gun. | **Unknown / proposed** | Next experiment only. No native GRais code path or existing `qanimayor` call was found to perform this transition. | Must prove hand attachment, Avatar/clip compatibility, gun clone ownership and original firing/reload/death correctness. |

## First bounded candidate

Choose an **asset-inspection** pair, *not an approved runtime equip*:

| Object | Proven identity |
|---|---|
| TD team character `樱-GR` | `sharedassets3.assets`, GameObject `m_PathID 10463`, GRais enabled, Animator controller `0:7434` |
| Melee character `樱-GR` | `sharedassets3.assets`, GameObject `m_PathID 24789`, dai enabled; Animator/Avatar references not yet recovered |
| Third-person knife `屠龙` | `sharedassets3.assets`, GameObject `m_PathID 25852`; member of `dz.knif2` |
| Knife sound helper | `ite3p` component `m_PathID 54504` on that knife; **not** an attack function |
| Animation evidence | `dz.anis = ["k3","k2","k4","k6"]`; no proven group→trigger mapping or suitable TD clip |

**Why this pair?** The same character label on both sides removes an obvious skin/character-name variable, the TD side is one of the 14 with controller 7434, and the knife model is a directly referenced original third-person item. It does **not** mean the visual mesh, rig or Animator matches.

## Remaining source-level checks before Step 3

1. **Inspect two original GameObject identities** (`sharedassets3.assets:10463`, `:24789`) and their Animator components; record each Animator `m_Avatar`, `m_Controller`, renderer/bone and root Transform references. Do not manufacture assets from missing/decompression-failed ranges.
2. **Traverse parent/child Transform hierarchies**, compare rig bone names, binding paths, parent spaces and shared/nonshared Avatars. Confirm the exact original GRais hand/weapon mount behind `GRais.shou` (+0x60 GameObject) and the melee `dai.shou` (+0x48 Transform). Matching object names alone cannot substitute for this.
3. **Inspect the original `dz.knif2` GameObject 25852**, identifying its Transform pivot/scale, renderer dependencies and expected `dai` parent/mount. Do not treat `ite3p` sound functions as stab/damage APIs.
4. **Inspect Animator controller 7434 and the melee character's controller/Avatar**, discover actual knife idle/run, equip and attack clips plus parameters; verify whether an override controller is necessary. Match `k3/k2/k4/k6` to the real Animator states through serialized controller + native method references, **not by array ordering**.
5. **Only once the above are proven**, build a bounded test for one original GRais instance: spawn an attached *visual-only* knife on its verified hand; preserve its original gun clone, firing/reload state, input/combat ownership and animation; revert on enemy detection/reload/death/respawn. Device testing is then still required. This is Step 3/4, not implemented by this research.

Original wider controller/ownership audit: [TEAM_BOT_BEHAVIOR.md](TEAM_BOT_BEHAVIOR.md), [GRAI_WEAPON_SWITCHING_BOUNDARY.md](GRAI_WEAPON_SWITCHING_BOUNDARY.md), and [mode wiring](../vault/OFFLINE_AI_MODE_WIRING.json). `dz.dai` knife AI is a different controller and must not be called with a GRais object pointer. Both original-mode verification on the phone (Step 1) and actual rig/clip compatibility (this Step 2) are still acceptance gates.

## Reproduction and validation

Run from repo root with Node.js (read-only; writes output only if shell redirects it):

```sh
node knowledge-system/evidence/diagnostics/audit_team_melee_candidates.cjs knowledge-system/vault/OFFLINE_AI_MODE_WIRING.json > /tmp/team-melee-recomputed.json
node --test implementation/tests/test_team_melee_candidates.cjs
```

The committed generated manifest at `knowledge-system/evidence/manifests/TEAM_MELEE_PREFAB_CANDIDATES.json` preserves all 14 pairs and each of the sixteen knife identities, with build hashes. The host research pass verified 37/37 scene refs, 20/27 registry members, fourteen paired prefabs, the 7434 controller, and four group sizes; no emulator, Android phone, Unity asset runtime or actual visual compatibility test is claimed. Original decompression failures mean this is intentionally a **partial**, not a universal, asset map. A full rig/animation verdict needs intact authentic relevant serialized object data or a read-only runtime observation. This PR does not include an APK, binary, generated synthetic Unity asset, patch or keystore.

## Continuation: targeted original-asset acquisition (2026-10-20)

The matching-name/knife-ID catalog above is reproducible, but it does **not** contain the actual Unity Animator Avatar references, bone/Transform hierarchies or clip bindings. To narrow this missing dependency, the Helper branch now includes [read-only selective UnityFS node extraction](../evidence/diagnostics/extract_original_unityfs_node.py) and [synthetic-only regression fixtures](../evidence/diagnostics/test_extract_original_unityfs_node.py).

The extractor accepts only the exact original APK SHA-256 recorded above, reads the *stored* UnityFS ZIP entry directly (without treating the original stale ZIP CRC as reconstructed payload), parses the authentic UnityFS block table, and decompresses **only blocks intersecting `sharedassets3.assets`**. This avoids damaged unrelated blocks, if the target node is intact as the prior catalog indicates. Missing/corrupt required blocks fail closed; the tool never substitutes bytes or alters a ZIP, bundle or APK. It publishes only a new extracted local node file, never replaces an existing output, and outputs its SHA-256. Default node-size cap is 256 MiB.

**Host tests:** 9/9 unit scenarios passed using *synthetic fixture-only* UnityFS/ZIP data: blocks-info at start/end, 16-byte alignment, selective extraction while an unrelated block is corrupt, deliberately stale central ZIP CRC, identity guard, output preservation, missing node and size cap. The **six committed Node candidate-audit tests also passed** when executed in a JavaScript isolate with Node builtins mocked; this is not the same as running Node's native test runner. None of these tests used the authentic 1 GB Drive APK or real serialized Animator data. Phone APK signing, runtime attachment and rig compatibility remain untested.

For an authorized local original APK (e.g. the existing user-confirmed `~/storage/shared/cfmobileoffline/cf.apk`), with Python 3 and `lz4` installed, execute from a checkout of this Helper branch:

```sh
python3 knowledge-system/evidence/diagnostics/extract_original_unityfs_node.py /path/to/original/cf.apk /path/to/new/sharedassets3.original.assets
```

The tool verifies the exact original hash and refuses edited APKs. **Do not commit or redistribute the resulting original game asset**. The follow-up is to inspect original GameObjects `10463`, `24789`, `25852` in the extracted node using an asset reader that preserves their source object IDs and type trees, then map `Animator.m_Avatar`, `m_Controller`, parent/child Transform chains, `GRais.shou` / `dai.shou`, clip transitions and knife pivot. Until those are verified, a visual melee switch is unapproved and Steps 3–5 remain blocked by missing compatibility/runtime evidence.

## Continuation: original serialized rig comparator (2026-10-20)

A second **read-only** tool now follows the selective UnityFS extractor: [inspect_original_melee_rigs.py](../evidence/diagnostics/inspect_original_melee_rigs.py) plus [its host-only tests](../evidence/diagnostics/test_inspect_original_melee_rigs.py).

It accepts the extracted authentic `sharedassets3.assets` node (not the damaged UnityFS bundle), uses UnityPy to index serialized objects by their original PathIDs and type trees, and inspects exactly:

- TD `樱-GR` GameObject `10463` and its required Animator/controller `7434`, Avatar pointer, root/child Transforms, bone names, and SkinnedMeshRenderer bone/root/mesh references.
- Melee `樱-GR` GameObject `24789` and its Animator/controller/Avatar/hierarchy.
- Third-person knife `屠龙` GameObject `25852`, root Transform, scale/pivot, child hierarchy and attached component type names.

The comparator checks that referenced local objects exist, component types agree, child parents do not contradict their Transform links, there are no cycles or duplicate Transform paths, and all three expected source names match. It deliberately does **not** decode unknown IL2CPP MonoBehaviour type trees, assume same-name rigs are identical, or claim that equal Avatar IDs prove playable knife animation. Any required missing object/type-tree aborts instead of inventing references. It only prints a static JSON report or writes a **new**, never-overwritten report file; it never changes the assets.

To reproduce after the **exact original APK** has been checked and selectively extracted (see extractor section above), on a compatible development machine:

```sh
python3 -m pip install lz4 UnityPy
python3 knowledge-system/evidence/diagnostics/extract_original_unityfs_node.py \
  /path/to/original/cf.apk /path/to/new/sharedassets3.original.assets
python3 knowledge-system/evidence/diagnostics/inspect_original_melee_rigs.py \
  /path/to/new/sharedassets3.original.assets \
  --output /path/to/new/private-melee-rig-report.json
```

Never commit or upload the original extracted Unity asset; review the JSON for original game IDs and potentially sensitive internal names before sharing it. Run synthetic regression tests locally from `knowledge-system/evidence/diagnostics`:

```sh
python3 -m unittest discover -p 'test_*original*py' -v
python3 -m unittest test_inspect_original_melee_rigs -v
```

**Host check:** 22/22 Python tests passed: 9 extractor ZIP/UnityFS synthetic scenarios and 13 synthetic serialized-object-graph scenarios (including mismatched Avatar, wrong TD Animator controller, unknown scripts, malformed links, missing objects, hierarchy cycles/parent mismatch and duplicate paths). These did **not** use the authentic APK and do not prove UnityPy can decode every required type tree or that the knife is compatible.

**Authenticated asset limitation:** The original 1.063 GB APK is visible in the user's connected Drive, but its connected raw-file download has a 256 MiB provider limit and refused this file. The exact original data could not be obtained for this run; there is **no real Avatar, skeleton, hand, clip or equip test result**. The installed-phone Step 1 trace is separately pending.

The first real comparison should report `same_avatar_local_path_id`, `identical_named_transform_paths`, both controller IDs, and candidate hand Transform paths. If the original controller has external references or required objects cannot be decoded, capture the precise refusal and seek an intact authorized source or runtime observation; do not replace data or promote heuristic similarity to verified compatibility. Even matching static rigs leave AnimatorOverrideController clips, `GRais.shou` attachment and in-game gun/knife restoration unverified. Step 3 is **not** implemented or automatically authorized by this analysis.


## Continuation: original controller `shou` attachment ownership (2026-10-20)

Read-only catalog evidence resolves the **actual serialized controller component IDs** on the specific first candidate: original `TD.樱-GR` GameObject `10463` contains enabled `GRais` MonoBehaviour **`54961`**; original `dz.樱-GR` GameObject `24789` contains enabled `dai` MonoBehaviour **`54597`** (source: `OFFLINE_AI_MODE_WIRING.json`, original bundle/metadata hashes above). Their generated IL2CPP declaration types differ: `GRais.shou` is a **GameObject** at native owner offset `+0x60`; `dai.shou` is a **Transform** at `+0x48` (source: `OFFLINE_AI_FUNCTION_CATALOG.json`). This makes transferring a raw hand/weapon pointer between controllers unsafe.

The offline [original rig inspector](../evidence/diagnostics/inspect_original_melee_rigs.py) now attempts to resolve the *serialized* public `shou` field for exactly these two MonoBehaviour records, checks type and owner linkage, verifies whether the Transform belongs to the matching root character hierarchy, and reports the original mount Transform path. It also records **ordered SkinnedMeshRenderer bone paths**, allowing a more useful same-skeleton comparison than prefab or avatar name agreement alone. If the managed MonoBehaviour type-tree is absent, field missing, or the pointer external, it reports that uncertainty explicitly—never fabricates a matching mount. It fails closed on unexpected owner/type/local-object references. These additions do not alter any original bytes.

The earlier direct Drive file is indeed shared (readable metadata, APK `1,062,994,494` bytes), but this environment cannot connect to `drive.google.com` from its container and the authenticated Google Drive fetch refuses this file because of its **256 MiB** raw-transfer ceiling. The share setting cannot remove either transport limit. The original APK has **not** been recovered in this contribution, so the above are **candidate fields to inspect**, not confirmed hand mount values or game compatibility.

**Executed host tests:** `python -m unittest -q test_extract_original_unityfs_node test_inspect_original_melee_rigs` from the scripts' directory — **27/27 passed**: original 9 synthetic selective extractor cases plus **18 synthetic object graph cases**, including new wrong controller owner, wrong shou PPtr type, unavailable managed type tree, external shou pointer, missing controller, and bone-path normalization. The authentic extracted asset, Unity runtime and phone are **not tested**.

**Next exact dependency:** run the two read-only scripts on the preserved `~/storage/shared/cfmobileoffline/cf.apk` when a compatible Python/UnityPy execution environment with that original file is available; inspect the generated local report to decide whether `GRais.shou` and `dai.shou` reach equivalent hand-bone paths and whether the knife prefab can attach. Match AnimatorOverrideController/knife locomotion clips separately. Keep Step 3 gameplay changes blocked until verified static compatibility and Step 1 runtime mode proof.


## Managed IL2CPP field recovery (2026-10-20)

**New concrete limitation addressed:** Reading the two original `MonoBehaviour` components by path ID alone may produce only the Unity engine fields, because original IL2CPP application fields such as `GRais.shou` and `dai.shou` may require generated managed type trees. A missing `shou` field is now represented by `SHOU_NOT_DECODED_OR_ABSENT`, **not** a proved null pointer or lack of an attachment. UnityPy documents its optional `TypeTreeGeneratorAPI` path for this exact limitation: https://github.com/K0lb3/UnityPy#typetreegenerator ; https://github.com/K0lb3/UnityPy/blob/master/UnityPy/helpers/TypeTreeGenerator.py .

The rig inspector accepts the optional, paired original `--native` and `--metadata` inputs, checks *both* SHA-256 hashes against the repo's original evidence manifest **before** invoking `TypeTreeGenerator`, and calls `load_il2cpp` on those original bytes. The generator is attached to the UnityPy environment only for optional in-memory type-tree reading; no vendor data is edited or exported by the generator. Missing/one-sided inputs, unknown hashes and generator failures fail closed.

The useful local invocation, after getting the intact node via the selective extractor, is:

```sh
# Run on a local host with Python + UnityPy + TypeTreeGeneratorAPI installed
python3 knowledge-system/evidence/diagnostics/inspect_original_melee_rigs.py \
  /path/to/extracted/sharedassets3.original.assets \
  --native /path/to/original/libil2cpp.so \
  --metadata /path/to/original/global-metadata.dat \
  --output /path/to/new/private-rig-report.json
```

With no optional native/metadata the script still collects GameObject/Animator/Transform evidence, but it may be unable to decode script-specific hand fields. `CONFIGURED_UNVERIFIED_DECODING` means the generator was initialized and **does not prove** `GRais.shou` or `dai.shou` decoded successfully. Some Unity version and package combinations may reject the original binary; record the rejection rather than guessing a matching rig.

**Validation status:** 32/32 Python host tests passed at this checkpoint: 9 selective-UnityFS synthetic tests, 23 rig/managed-field synthetic tests including exact SHA-256 guard, optional generator initialization, unknown managed field handling, and original controller/mount checks. Actual package-level `TypeTreeGeneratorAPI` compatibility with this original game, real rig extraction, verified live controller execution and gameplay switching remain **untested**. Repository comparison was read-only; no game APK or device artifacts were changed.

**External evidence (library behavior only):** UnityPy documents `env.objects`, `read_typetree`, and optional IL2CPP type-tree generation. This corroborates the tool's intended API surface, not its successful operation on this exact native build.

