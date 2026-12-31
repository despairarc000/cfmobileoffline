# Exact-old-base map node metadata — local read-only pilot

**Host-tested only.** The preserved original is required, not a re-signed copy or the newer distinct Softonic download. The script reads the existing file, checks its SHA-256 and exact ZIP-stored UnityFS bytes independently, validates the known format, then hashes only selected normal compressed node ranges in memory. It has no game/device/network, extraction-output, APK mutation, or signing code. No actual owner source was opened in these tests.

- Source SHA-256: `83c676a62ee7b857a8203643955281351819ec6f017ad91f71e39e5c7ae9668b`
- Test source SHA-256: `2271d113ceba0f9dc81fca7e39d88d84dd8cbacec0125f31cd4c5c691a52c9ab`
- Owner APK SHA-256: `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`
- Bundle SHA-256: `3b6c075214542e7f7b2cd80beaf6f044bccd13d97f749ea30265bbec2a079530`

## Optional owner-run receipt (once)

Transfer only the small authored Python file from this private branch using the usual authorized local repository/file retrieval workflow. Check the SHA-256 above. It needs Python 3.8+ and a normal LZ4 decoder: existing Python `lz4` module or existing `liblz4` shared library both supported; when missing, the tool refuses rather than attempting any download, install or replacement.

```sh
python3 collect_map_metadata.py "$HOME/storage/shared/cfmobileoffline/cf.apk" --scan level0 level9 level28 level30 level23
```

Send only the printed JSON. No APK transfer, extracted asset, account, keystore or screenshot is required. The script reads the 1.06 GB APK initially and again at the end, and independently checks the ~958 MB stored bundle in between; local I/O can take time, but it creates no intermediate files or new APK. The budget allows at most 512 MiB of decoded selected blocks, 256 MiB per requested node, and bounds the buffers (16 MiB blocks-info, 512 KiB per normal data block). It may stop individual nodes at budget limits. Report a `collection_refused` error exactly rather than attempting to alter the original.

## Receipt interpretation

- `fully_decoded`: the node's full selected block range decoded to its recorded length and was hashed. Does not prove scene/object serialization, intact references, menu identity, rendering, collision, navigation or runtime.
- `unreadable`: a required block did not decode normally or used an unsupported compression type. The receipt reports its block index and reason; no partial hash, fake filler or repair.
- `missing` and `ambiguous`: no unique node basename was identified. `scan_budget` and `node_size_bound` are unattempted due to explicit resource limits.
- `named_resource_candidates`: same-path level resource suffix candidates, hashed independently if within limits. May be none.
- `named_shared_assets_candidates`: similarly named assets, **not scanned**. These are naming clues, not proven reference edges.
- `reference_completeness` and object layout deliberately remain unassessed. The earlier read-only node extractor does not establish an object-layout writer/reader for this map task. Internal level names are not verified menu map labels.

## Host evidence

Python 3.12.16, x86/Linux Dot cloud, normal system liblz4; no vendor files or Android read. 16/16 in-memory synthetic tests passed (0.150s); CLI --help exit 0; wrong-source CLI exit 2 with `apk_size_identity`. All fixture hashes and unchanged-input assertions use wholly invented bytes. Tested normal aligned/unpadded format-7 descriptions, actual and recorded CRC checks, cross-block scene node hashing, resource naming, malformed/duplicate directories, ambiguous basename, unreadable selected and unselected blocks, unknown compression, layout flags, size and digest mismatch, scan budget, and a changed-input refusal.

Reproduce with the ordinary Python test entry point from branch root:

```sh
PYTHONPATH=implementation python3 -B -m unittest discover -s implementation/tests -p test_collect_map_metadata.py -v
```

Tests and source were executed privately in memory because the cloud workspace was read-only; repository readback should match above source bytes. No file has been created on the owner device. Rollback is unnecessary because no game bytes are written.

References: branch's [technical plan](../TECHNICAL_PLAN.md), [canonical map study](../knowledge-system/vault/ORIGINAL_MAP_ARCHITECTURE_2026-12-31.md), [previous strict read-only extractor](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/evidence/diagnostics/extract_original_unityfs_node.py), [separate unchanged control](https://github.com/despairarc000/cfmobileoffline/commit/b139b8e6a8f01efe2418b7288e992098710bd146).
