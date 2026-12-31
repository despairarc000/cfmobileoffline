# One-model visual-effect diagnostic (read-only)

**Milestone:** the previously unfilled [one-model receipt specification](https://github.com/despairarc000/cfmobileoffline/blob/b646772d8004bd74cb5d9bfddc9b1895f3adb25e/knowledge-system/vault/SELECTED_VISUAL_METADATA_RECEIPT_SPEC_2026-12-31.md) now has an executable, narrowly scoped **static sample** reader. **No run on the original scene was completed in this wave; no trail was diagnosed or fixed.** No APK was built or installed. No model, texture, audio, geometry, raw object payload or APK is written. No upload or network activity occurs in the reader.

It checks one original TDM-compatible equipment **sample**, the archived registry's `nanwen1[0]`, not the model selected by a specific bot in a match. It authenticates the original APK, stored bundle and exact 171,716,668-byte `sharedassets3.assets` node, then checks the recorded native class and exact identity of root 26751 with a second name check. It reads native class/field tables and bounded object ranges; neither counts by file nor a bare PathID count as a relationship. The 171.7 MB root is **streamed in blocks**, not expanded onto disk.

## What one receipt can establish

1. Full GameObject component list → a particular MonoBehaviour → reciprocal GameObject owner → resolved MonoScript of class `iteme`, empty namespace, in Assembly-CSharp. A filename match, model display name or same-number ID in another serialized file cannot stand in for these links. Exact external node names only. An unreadable second candidate prevents an overall unique-item claim even if another candidate has a verified individual relation.
2. Only after those checks: consume the complete candidate's six serialized fields in their archived declared order. Do not treat the IL2CPP RAM offset as a serialized field offset. Explicitly separate a null `火花` field, unresolved reference, wrong class, incompatible record length, duplicate item and a resolved target GameObject.
3. For a resolved effect, inspect typed component slots and the bounded effect subtree. For every followed Transform require its owner backlink, the child's parent reference, the child's owner component list and matching transform. A recognized particle/renderer component must name the GameObject containing it. Return its full node digest + PathID and depth. Unknown/missing/unsupported transforms, unresolved targets, repeats and budget exhaustion leave coverage incomplete. Only class presence and static layer/activeSelf are reported. No renderer enable state, trails module settings, material, camera visibility, emitter behavior, actual draw or runtime state is inferred.

An item binding can be positive while renderer inspection is incomplete. No recognized line/trail components in a completely visited subtree does **not** rule out script-instantiated visual effects, particle Trails modules, pools or world-space producers. Even a matching class does not imply that it drew a streak. `actual_selected_model`, `runtime_activation` and `visible_streak` stay null on purpose.

## Reproduction / optional low-bandwidth use

Source pin: [`891e6c9`](https://github.com/despairarc000/cfmobileoffline/tree/891e6c91cd1f4346fb6cb270b593615d8991c45d/implementation). Use your preserved **original** `cf.apk`, not a stationary test or rebuilt package. The three tool files total 46,518 bytes, including two unchanged helpers from the earlier [metadata collector](https://github.com/despairarc000/cfmobileoffline/tree/9a66b4e5ffb373d6a17e8de332c45a7f742b63e8/implementation). Already verified copies of those two may be reused. Only the 14,804-byte new probe is needed if you have both unchanged imports. No keystore, ADB or install. Hash verification means roughly 3 GB local reads plus selected compressed ranges, so no need to run the check during a match. Runs locally with Python 3 and normal liblz4/python-lz4. No new APK, gameplay changes, image files or code injections.

```sh
(
set -eu
D=$(mktemp -d "$HOME/cf-visual-reader.XXXXXX")
cd "$D"
R=891e6c91cd1f4346fb6cb270b593615d8991c45d
for f in collect_map_metadata.py collect_map_object_metadata.py probe_visual_sample.py; do
  gh api -H 'Accept: application/vnd.github.raw+json' "repos/despairarc000/cfmobileoffline/contents/implementation/$f?ref=$R" > "$f"
done
printf '%s\n' \
  '83c676a62ee7b857a8203643955281351819ec6f017ad91f71e39e5c7ae9668b  collect_map_metadata.py' \
  '2929d21d70149869170fca24b16cedcde7c58616c3f7a524c65189a35bd2873b  collect_map_object_metadata.py' \
  'eb9de52dd41003fab720fbbd4102afce3f24ff5431b9dbc6d90b89ea82516408  probe_visual_sample.py' | sha256sum -c -
python3 -B probe_visual_sample.py "$HOME/storage/shared/cfmobileoffline/cf.apk"
)
```

A reason-only refusal is a meaningful limit; **do not force a fallback or change the APK**. Maximum four serialized files, 96 distinct objects, 12 hierarchy edges, 320 MiB charged block decoding, 16 MiB metadata per file, 64 KiB per full object read; an external serialized file over 64 MiB is left unresolved. No arbitrary paths for nodes or roots accepted on the CLI. Separate public-facing model labels, runtime selection, camera visibility and cleanup by another service remain unverified. No rollback required because the probe never changes any input.

| File | Bytes | SHA-256 |
|---|---:|---|
| `collect_map_metadata.py` | 15502 | `83c676a62ee7b857a8203643955281351819ec6f017ad91f71e39e5c7ae9668b` |
| `collect_map_object_metadata.py` | 16212 | `2929d21d70149869170fca24b16cedcde7c58616c3f7a524c65189a35bd2873b` |
| `probe_visual_sample.py` | 14804 | `eb9de52dd41003fab720fbbd4102afce3f24ff5431b9dbc6d90b89ea82516408` |
| `tests/test_visual_sample.py` | 11023 | `50057a9a714d5e1205c9961a4d025cdc9cc14186d4518169c9b296692198e2b1` |

## Actual verification and outstanding evidence

- Fixed-size owner and bundle fingerprints from the [existing original manifest](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/evidence/manifests/MANIFEST.json); owner-authorized archive entry's stored SHA-256 and size were independently found matching in metadata only. Direct authenticated raw-file retrieval exceeded the available 256 MiB connector limit. No media was republished. The historical [rig inspection](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/findings/TEAM_MELEE_ANIMATION_COMPATIBILITY_REAL_ASSET_REPORT.md) documents the exact node, but its temporary working copy was not present in this test environment. No owner phone action requested to complete the host tests.
- Linux, Python 3.12.16 and system liblz4: **14/14** new test groups passed before publication and on a byte-identical readback of all four source files from the above pin. The acceptance path includes the CLI on a synthetic in-memory APK with a genuine compressed UnityFS block table + two synthetic serialized files, plus the unchanged identity guard on an empty input (returns 2). This is not Android or original-file execution. To rerun in a checkout:
  `PYTHONPATH=implementation python3 -B -m unittest discover -s implementation/tests -p test_visual_sample.py -v`.
- Tests distinguish two different objects with identical numeric IDs, null vs unresolved/malformed refs, name-only class collisions, unconsumed bytes, missing owner/child/renderer backlinks, duplicate components/Transforms, cycles, malformed node/whole-archive fingerprints, budget stops and a real typed child renderer *in the fixture*. The expected exact production hashes cannot be overridden on the CLI.
- Schema provenance: [Unity 2020.3.12f1 release type layout snapshot](https://github.com/AssetRipper/TypeTreeDumps/blob/8fc32ee50216acbffed63d4158b177df151e55e2/StructsDump/release/2020.3.12f1.dump); [original iteme declaration (fields only)](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L189314-L189323); [serialized sample registry](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/evidence/manifests/GRAI_E2_WEAPON_REGISTRY.json). f1 is a candidate basic release schema for c1, **not independent verification of all c1 layouts**: identity, reciprocal relationships, exact byte consumption for the decoded structured objects and source checks constrain the reader. Unsupported cases return uncertainty or refusal.
- **Open:** one actual metadata receipt for this sample, and separately an identified bot's own first/repeated event in one ordinary match. Do not equate the two without a model selection binding. No current evidence establishes why any reported pixels were missing.

## Follow-on source selection

The later [registry-qualified probe](REGISTRY_README.md) authenticates an archived scene registry and narrows the sample using a chosen typed slot. This original fixed-sample source pin and its 14-test baseline remain intact; the follow-on reports separate new test groups.
