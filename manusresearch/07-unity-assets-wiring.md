# Unity asset wiring and payload-integrity investigation

## Result

The original APK contains a UnityFS bundle at `assets/bin/Data/data.unity3d` with a stale ZIP CRC. The entry is stored (not ZIP-compressed), has size 958,070,689 bytes, and was extracted read-only without changing the APK. UnityFS block-table validation confirms multiple damaged/unreadable LZ4 blocks, so a complete Unity asset graph could not be loaded.

- APK SHA-256: `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209` (matches repository manifest).
- Bundle SHA-256: `3b6c075214542e7f7b2cd80beaf6f044bccd13d97f749ea30265bbec2a079530`.
- Recorded ZIP CRC: `0xbdcc3e03`; actual CRC: `0x57863c9a`; mismatch confirmed.
- UnityFS header: format 7, Unity `2020.3.12f1c1`, archive flags `0x43`, 17,388 LZ4 blocks, 216 directory nodes.
- Direct validation found 2,238 failing blocks out of 17,388. The first failures are blocks 659, 832, 1,927, and 4,063; the largest contiguous failing range is 11,840..14,029. Block 11,840 has uncompressed size 131,072, compressed size 43,682, and compressed payload offset 684,291,302.
- The damaged block’s uncompressed range is `1551892480..1552023552` within the UnityFS data stream.
- The first large failing range intersects the serialized `level32` node, whose range is `1,543,348,970..1,568,245,426` and size 24,896,456 bytes. Its companion resource node is `level32.resS` at `1,568,245,426..1,572,398,098`. Other isolated failures affect additional UnityFS data ranges.

## Confidence

- **HIGH, confirmed-static:** the APK/native/metadata pairing is exact; ZIP CRC mismatch and the failing UnityFS blocks are independently measured from the downloaded APK.
- **HIGH, confirmed-static:** the failure is not merely UnityPy’s high-level parser: direct `lz4.block.decompress` found 2,238 failures across the block table, including isolated blocks and a large contiguous region.
- **HIGH, confirmed-static:** the damaged block intersects the serialized `level32` node, not the native library or metadata. This identifies the affected scene/data node but does not identify which GameObject inside the node is damaged.
- **LOW/unknown:** which live scene or prefab uses the damaged range, because the directory graph cannot be safely materialized until the block is recovered.

## Consequence

No prefab/scene/Animator/NavMeshAgent wiring claim is promoted from this bundle attempt. The original APK remains unchanged. A future asset pass needs an independent intact copy, a known-good bundle repair, or runtime/asset extraction from another authorized source; it must not silently patch this source APK.

## Reproduction

The validation used the UnityFS header, block table, and direct LZ4 decompression. The temporary extraction script bypassed only Python ZIP CRC verification; it did not alter any bytes.
The UnityFS block table itself was readable, and all blocks before the failing block were independently decompressed and length-checked.
