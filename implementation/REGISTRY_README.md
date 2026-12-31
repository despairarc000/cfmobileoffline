# Scene-qualified model → effect probe

**New milestone:** an executable registry-selection and prefab-identity check is added to the previously [one fixed sample reader](https://github.com/despairarc000/cfmobileoffline/blob/2e415c96b1246bf7423870150a2a1db9c2d90864/implementation/README.md). The evidence class remains static/host. No original owner scene or Android run was available, no APK was created, and no missing visual effect was fixed.

## Why this is narrower and more useful

- Four scenes (`level9`, `level28`, `level30`, `level23`) already have exact owner-supplied node SHA-256 and size records, [preserved here](https://github.com/despairarc000/cfmobileoffline/blob/7632645/knowledge-system/vault/ORIGINAL_MAP_ARCHITECTURE_2026-12-31.md#11-exact-owner-build-node-readability-checkpoint-owner-supplied-terminal-receipt-2026-12-31). The new probe requires these plus the full APK/bundle identities and archived `gose` component PathID for the requested scene. One file selected per invocation. These internal names are not verified menu labels or actual match modes.
- The [existing registry manifest](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/evidence/manifests/GRAI_E2_WEAPON_REGISTRY.json) supplies 20/4/8 archived model slot identities, not a live selected model. The [generated field catalog](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/vault/OFFLINE_AI_FUNCTION_CATALOG.json) supplies the candidate gose serialized public-field order. Require MonoBehaviour native class, reciprocal GameObject owner, exact resolved MonoScript identity (`gose`, namespace, assembly) and full record consumption before interpreting the 12 array fields. The static Singleton and private audioSource are not inferred serialized members. Actual compatible original field layout still requires the first real receipt.
- For each of the three arrays report all its observed slots and separate exact raw tuple comparisons, target-resolution status, and archived length. The 37 historical instances did not establish identical model arrays; a peer slot mismatch does not invalidate a separately authenticated selected slot. The tool verifies **only the selected root body** with exact source-relative FileID/PathID and directory match, root hash, class and archived name corroboration. Other rows are reference/tuple diagnostics, not independently verified GameObjects.
- Once the selected root is qualified, use the prior typed `iteme`/effect/subtree reader. A complete registry record with unresolved script/name/reference remains incomplete, not a known visual model. A same basename in a different archive namespace is never substituted. If unresolved, report native component, owner/script reference progress and bounded existing directory basename candidates separately, so the next actual receipt can identify the exact failure without another broad scan.
- No claim is made about selected bot equipment at runtime, renderer settings, actual rendering, effect owner callbacks, pixel visibility, separate producers or game behavior. No protected source payload or raw body is emitted or saved.

## Run exactly one scene/slot

The pinned source commit is [`907dd77`](https://github.com/despairarc000/cfmobileoffline/tree/907dd7719d8ad136764cd31b90f9270377731f5f/implementation). Default `level9`, bank `nanwen1`, slot `0` is an archived sample; not claimed to be the user's current match. To choose another archive model, `--list` needs no APK. It reports only the archived 32 model names/qualified slots and four known scene-node names. Then use `--scene`, `--bank`, and zero-based `--slot`. The CLI enforces bank slot range, only the four scene choices, exact source digest and the earlier lookup limits. One unknown external path is not permission to guess a replacement or change the APK.

```sh
(
set -eu
D=$(mktemp -d "$HOME/cf-visual-registry.XXXXXX")
cd "$D"
R=907dd7719d8ad136764cd31b90f9270377731f5f
for F in collect_map_metadata.py collect_map_object_metadata.py probe_visual_sample.py probe_visual_registry.py; do
  gh api -H 'Accept: application/vnd.github.raw+json' "repos/despairarc000/cfmobileoffline/contents/implementation/$F?ref=$R" > "$F"
done
printf '%s\n' \
  '83c676a62ee7b857a8203643955281351819ec6f017ad91f71e39e5c7ae9668b  collect_map_metadata.py' \
  '2929d21d70149869170fca24b16cedcde7c58616c3f7a524c65189a35bd2873b  collect_map_object_metadata.py' \
  '21956bde15fbc22912f18aa31d5b8349aa976596b746fbbb3c9bfb921c9a3c62  probe_visual_sample.py' \
  'bc434f5d657a7086b804156fc2dcb36b76f89d6f0a32638659a34b4e7ce29810  probe_visual_registry.py' | sha256sum -c -
python3 -B probe_visual_registry.py "$HOME/storage/shared/cfmobileoffline/cf.apk" --scene level9 --bank nanwen1 --slot 0
)
```

The four files for a fresh folder total 58,127 bytes. If both map helpers are already present with exact hashes, retrieve only the new registry script and updated backward-compatible sample script (26,413 bytes). Requires only the Python and normal system liblz4 decoder already used in the map receipt. No key, ADB, install, signing, build, cloud download, network operation from the probe, or extraction. Three GB approximate local reads plus bounded normal decode/hash verification; 320 MiB decode work, 16 MiB metadata, four files, 96 visited objects/12 effect hierarchy edges. One actual receipt may refuse due to unsupported layout, external namespace or resource limit; preserve that refusal reason. The earlier one-sample read-only probe can still be invoked independently if scene registry prerequisites are unresolved.

| Source/test | Bytes | SHA-256 |
|---|---:|---|
| `collect_map_metadata.py` | 15502 | `83c676a62ee7b857a8203643955281351819ec6f017ad91f71e39e5c7ae9668b` |
| `collect_map_object_metadata.py` | 16212 | `2929d21d70149869170fca24b16cedcde7c58616c3f7a524c65189a35bd2873b` |
| `probe_visual_sample.py` | 14930 | `21956bde15fbc22912f18aa31d5b8349aa976596b746fbbb3c9bfb921c9a3c62` |
| `probe_visual_registry.py` | 11483 | `bc434f5d657a7086b804156fc2dcb36b76f89d6f0a32638659a34b4e7ce29810` |
| `tests/test_visual_sample.py` | 11023 | `50057a9a714d5e1205c9961a4d025cdc9cc14186d4518169c9b296692198e2b1` |
| `tests/test_visual_registry.py` | 8423 | `e5b1a865967b90e256623a6ae0f7c67634c1d284847de4499b4e7a355b7a9834` |

## Test evidence

**11 new host test groups** and **14 prior regressions**, total **25/25**, passed before and after byte-identical readback of all six source/test files. Python 3.12.16/Linux normal liblz4. New fixtures exercise compressed UnityFS with separately serialized scene, script and model assets; two distinct model slots traced all the way to a declared renderer, exact scene digest, class/assembly/namespace and owner identity, source-local FileID collisions, a plausible wrong archive basename, raw tuple reorder/null/truncation, independent valid slot vs bank drift, missing/wrong root name, the separate archive-only listing, both refusal and successful CLI on a synthetic memory-file APK. No original APK/node/body was read and no Android test occurred.

```sh
PYTHONPATH=implementation python3 -B -m unittest discover -s implementation/tests -p 'test_visual_*.py' -v
```

The next actual observation remains a first original-file receipt and, independently, one same-apparent-model first/repeated visual event in a normal match. Do not request a repeated download or compare incompatible package hashes to force a result. A static model join cannot identify which model appeared in that match.
