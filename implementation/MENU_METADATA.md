# Phase 2 — menu serialized metadata

**An optional owner-run static metadata receipt, not a scene editor or a game test.**

The first exact-old-base pilot at 820419f was run by the owner. Its level0 node was fully decoded, 782304 bytes, SHA-256 59e47ed58186404030408b73cc3212e09b78acdc156afd3180c84289198e7845. The same receipt found all requested scene/resource ranges readable; this does not establish serialized object layout or menu identity. See canonical map study on main c04d20a.

This separate script reuses the original `collect_map_metadata.py` unchanged. It checks the preserved exact APK and stored bundle again, checks level0 digest/size independently, and scans only level0, globalgamemanagers and globalgamemanagers.assets, if uniquely present and under limits. No game data is saved or exported. It validates supported inner SerializedFile headers and tables, rather than guessing managed object offsets.

## Local use

Keep the previously retrieved `collect_map_metadata.py` in the same folder as the new `collect_map_object_metadata.py`. Transfer only the new ~16 KiB authored script using the normal authorized repo/file retrieval path.

| File | SHA-256 |
|---|---|
| collect_map_metadata.py (existing unchanged) | 83c676a62ee7b857a8203643955281351819ec6f017ad91f71e39e5c7ae9668b |
| collect_map_object_metadata.py | 2929d21d70149869170fca24b16cedcde7c58616c3f7a524c65189a35bd2873b |
| test_collect_map_object_metadata.py (host test, not needed on phone) | d0bd81b915c29379d49e6a04efdba7bdd0b4e811df345e4a48d050b05f3d96ba |

```sh
python3 -B collect_map_object_metadata.py "$HOME/storage/shared/cfmobileoffline/cf.apk" --menu
```

Send only the JSON. A `collection_refused` or a node-specific refusal is a valid result, not an invitation to alter the APK. Use the already working normal LZ4 library. No new dependencies beyond previous pilot. This reads original APK and bundle twice for verification (~3 GB local I/O) and selectively decodes small normal ranges in memory; no large downloads or disk output. Maximum per selected node 16 MiB, total charged decompression 48 MiB, 8 MiB metadata, 100,000 object rows, output limited to 128 KiB.

## Meaning and limitations

- `fully_decoded` is still a node-byte observation.
- `metadata_status: validated` means supported inner v22 little-endian metadata passed range, type-index, path-identity, uniqueness, embedded-tree-extent (where present), and complete table checks. No object body is decoded. Unknown layouts/versions/types are explicitly refused or represented by raw numeric class IDs rather than guessed.
- For level0, report native class census and **type index** groups of MonoBehaviours (count, bounded path-ID sample, nullable serialized script reference). A script reference identifies a file index and path ID from metadata; it does not establish a managed class name. Local file vs external exact path name is distinguished; basename matches are only hints. A resolved candidate MonoScript is still only a native class-115 table entry.
- Native BuildSettings (141), MonoScript (115), and TagManager (78) are counted and sampled when present. **The actual BuildSettings scene paths, MapItem fields, script class names, hierarchy, geometry, movement and reference closure remain unassessed.** A count matching archived MapItem totals does not prove class identity. Native class ID is not an object layout.
- Inner header support is version 22 with known 2020.3.12f1 / c1 strings, or recognized version-stripped 0.0.0 (explicitly labeled). Both embedded and absent type-tree tables can be structurally parsed; embedded common-string IDs and contents are not interpreted as schemas. Unsupported formats, malformed tables, missing/ambiguous companions and scan budgets remain visible.

## Host validation

21/21 new synthetic tests passed in 0.050s on Python 3.12.16 / Linux with normal liblz4. CLI help succeeded, /dev/null was rejected with exit code 2. Tests include a made-up full UnityFS+SerializedFile bundle, native class census, exact menu digest guard, truncation, duplicate/null path IDs, invalid type indices, overlapping/out-of-range object payload extents, invalid/endian/version flags, type-tree size/string/depth failures, metadata tail checks, source digest failure, optional companion refusal, and cross-file same-ID misattribution prevention. All fixtures are invented data; no original game file or Android run in this test wave.

```sh
PYTHONPATH=implementation python3 -B -m unittest discover -s implementation/tests -p test_collect_map_object_metadata.py -v
```

Tests ran from source staged in memory on a read-only cloud workspace, not from original game assets. Scope remains no writes to source, no map replacement, no game/ADB/install, no asset exports or protected-format handling.

## Structural references

- Unity-Technologies UnityDataTools [SerializedFileDetector.cs](https://github.com/Unity-Technologies/UnityDataTools/blob/main/UnityBinaryFormat/SerializedFileDetector.cs) and [metadata command docs](https://github.com/Unity-Technologies/UnityDataTools/blob/main/Documentation/command-serialized-file.md): official v22+ header layout, script-type table, local/external file-ID semantics, native class ID and type-index distinction. Its v22 modern metadata-size offset and endian flag clarify the small little-endian header observed by older parsers.
- UnityPy [SerializedFile](https://github.com/K0lb3/UnityPy/blob/master/UnityPy/files/SerializedFile.py), [ObjectReader](https://github.com/K0lb3/UnityPy/blob/master/UnityPy/files/ObjectReader.py), [TypeTreeNode](https://github.com/K0lb3/UnityPy/blob/master/UnityPy/helpers/TypeTreeNode.py): independent format cross-check and full metadata-tail/body distinction.
- Historical [rig inspector](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/evidence/diagnostics/inspect_original_melee_rigs.py) used a richer UnityPy stack and optional but unproven managed type-tree generation; it is not a general C1 map object schema.
- [Technical plan](../TECHNICAL_PLAN.md).

The next gate is one actual owner receipt. Only after the exact inner table and MonoScript/BuildSettings records exist should a separate supported per-object schema be investigated.
