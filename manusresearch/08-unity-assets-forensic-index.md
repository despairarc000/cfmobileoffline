# Unity asset forensic-index attempt

## Result

A temporary forensic copy of the UnityFS bundle was created with one size-matched synthetic LZ4 block at the first known failure (`block 11840`) to test whether unaffected assets could still be indexed. The attempt was stopped when independent validation found another failing block at `block 659`, which occurs earlier in the bundle. The synthetic copy was not used to make any asset or wiring claims.

## Confidence

- **HIGH:** the attempt cannot support a clean Unity asset graph because the original bundle has multiple failing compressed blocks.
- **HIGH:** the temporary filler and `/tmp/data_filled.unity3d` are not original evidence and must not be used for patching or runtime packaging.
- **LOW/unknown:** prefab, scene, Animator, and NavMeshAgent wiring remains unresolved from assets.

## Reproduction

- Original extracted bundle: `/tmp/data.unity3d`.
- Temporary synthetic copy: `/tmp/data_filled.unity3d` (not in Git and not suitable as a game asset).
- Direct scan: 2,238 failing blocks out of 17,388, with isolated early failures including blocks `659`, `832`, `1927`, and `4063`, and a large failing range `11840..14029`.
- The original APK and the tracked raw evidence were not modified.
