# Review and integration: PR #19 and PR #20

Date: 2026-10-20. Owner: Codex. Target: `version3/implementation3`. Research/diagnostic integration only; no gameplay patch or phone acceptance.

## Reviewed scope and decision

- PR #19 reviewed head: `809c265435dc6e13706475ff06f6c763592c3bab` (Stage 1 observer and dependency audit).
- PR #20 reviewed head: `6e836267153de1c5e790d06c601b1caeb26c10a7` (knife candidates, extractor, rig inspector and real-asset report).
- Common target before integration: `356753ca81ea906440c7d71154873cb9c69b823f`.

**Decision: integrate both as research and conditional diagnostic tooling, with the two guard corrections below.** Preserve their separate heads as merge parents, combine both ICM route additions, and retain the helper branches. This is not acceptance of runtime knife switching or a new patch command.

Review used direct source/evidence inspection, native Node/Python test runners and the preserved original APK. CodeRabbit was not executed: its local-Git-checkout workflow was not used in this connector-based, no-clone review. No automated CodeRabbit result is claimed.

## Review issues corrected in the integration

| Issue | Impact | Correction and check |
|---|---|---|
| Observer verdict could remain positive after libil2cpp unloaded, using old modes/callback counters. | A later status query or reloaded module could reuse stale confirmation. Original snapshot ignored current enabled/guard state. | Require enabled + verified-native for a positive verdict; clear counts, mode observations and pointer identities on module removal. Added an unload/reload regression. Counts still aggregate within a module lifetime; restart for each recorded match. |
| Rig inspector accepted any node with plausible object names/IDs and only printed its hash afterward. | Running it separately from the guarded extractor could label an unrelated or modified node as original evidence. | Verify exact original sharedassets3 SHA-256 before UnityPy parsing. Added wrong-hash and known-digest tests; actual CLI bad-source check refused and produced no report. |

These corrections affect diagnostic evidence quality, not game behavior. The read-only extractor itself reproduced the original node correctly.

## Executed verification

**47 host tests passed:** six observer Node tests, six candidate-manifest Node tests, and 35 Python extractor/rig tests. These include the new guard regressions. Candidate-manifest regeneration exactly matches the committed manifest.

The corrected extractor ran on the genuine original APK. The corrected rig inspector ran on that extracted node. Additional CLI checks confirmed wrong-node refusal without output. No Frida/Android execution, visual attachment, shooting, reload or installed-build verification was performed.

Exact identities:

| Input/result | SHA-256 / value |
|---|---|
| Original APK | `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209` |
| Original native | `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e` |
| Original metadata | `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36` |
| Extracted sharedassets3.assets | `7cebb06bec5f8d34c2eae4912cd3c578749a4901a452b28c8180c9265c08f4bc` |
| Extracted node bytes / bundle blocks | 171,716,668 / 17,388 |

The new node also matches the independently preserved prior extracted node byte identity. Both came from intact original blocks, without substituted data or ZIP/Unity payload edits. No vendor input or generated asset/report binary is committed.

## Independent real-asset corroboration

High / confirmed-static: original GameObjects 10463 (TD 樱-GR), 24789 (melee 樱-GR) and 25852 (屠龙) match the PR. Original AnimatorControllers are 7434 / TD女 and 7439 / 潘多拉. Hierarchy paths are 40 versus 38, with 36 shared. Both Avatar PPtrs are null, which is **not** a shared usable Avatar. The knife root is Transform 42235 with zero local position, identity rotation and unit scale.

Direct original controller reference inspection reproduces the PR's clip lists: TD references m700-idle/reload/run/shoot, hit, jump and overs; melee references Knife, run-knife, kbdown, bdown, Kucri, Shovel, Shovel2, knuck, hit and Axe. These are referenced clip identities, not verified state semantics, transitions or TD-compatible binding paths. The optional TypeTreeGeneratorAPI is not installed in this review environment, so its reported package initialization was not independently rerun. Default UnityPy script type-tree failures were reproduced.

## New static hand-mount result

The default inspector cannot decode the managed script fields. A separate metadata-guided serialized-field walk resolves them without relying on that unavailable type tree. It uses the exact original class field declarations in [the function catalog](OFFLINE_AI_FUNCTION_CATALOG.json), skips nonserialized private/static fields, decodes the public fields in Unity serialized order with 4-byte alignment and PPtr file/path identities, and requires full record consumption and the expected GameObject owner.

| Owner | Complete serialized record | shou serialized byte offset | Declared Unity reference | Resolved mount |
|---|---:|---:|---|---|
| GRais component 54961 on GO 10463 | 136/136 bytes | 84 (0x54) | GameObject | GO 11495, Transform 43495 |
| dai component 54597 on GO 24789 | 180/180 bytes | 128 (0x80) | Transform | Transform 29490, GO 23750 |

These are **serialized record offsets**, not the native managed offsets +0x60 / +0x48. Each PPtr is local fileID0. Both target objects exist, have the declared Unity types and belong to their respective character hierarchies. Both map to:

`/樱-GR/Scene Root/M-bone/M-bone Pelvis/M-bone Spine/M-bone Spine1/M-bone Neck/M-bone R Clavicle/M-bone R UpperArm/M-bone R Forearm/M-bone R Hand`

Their local positions, rotations and scales match: approximately position (-0.30125,0,0), quaternion (0.81767565,-0.14237323,-0.32808360,-0.45110714), scale (1,1,1). They remain distinct objects/pointers.

For a bounded byte cross-check after verifying the exact node hash, use UnityPy's original object readers and check:

```python
import struct
# objects: original sharedassets3 node object readers keyed by path_id
for cid, owner, size, offset, expected in [
    (54961, 10463, 136, 84, 11495),
    (54597, 24789, 180, 128, 29490),
]:
    raw = objects[cid].get_raw_data()
    assert len(raw) == size
    assert struct.unpack_from('<iq', raw, 0) == (0, owner)
    assert struct.unpack_from('<iq', raw, offset) == (0, expected)
```

**Confidence:** high / confirmed-static for this exact candidate and serialized layout, using complete-record decode, native field types, typed Unity objects and hierarchy membership. **Boundary:** matching local hand paths/pose do not establish whole-skeleton, clip, renderer, runtime attachment or controller compatibility. **Falsifier/next test:** independently decode the same original records or read the actual GRais.shou mount on a matched runtime instance; then inspect knife locomotion/attack bindings and original firearm restoration before testing one reversible visual attachment.

The PR real-asset report's unresolved-mount statements describe its default type-tree path; this subsequent independent decode narrows that gap. It does not make the inspector's missing fields magically available or permit copying dai state into GRais.

## Retained limits

Step 1 live mode/controller evidence remains pending. Step 2 now has authentic candidate/rig evidence and a resolved static hand pair, but full animation compatibility remains unverified. No movement, damage fix, knife equip, stab, gun restoration or new APK was introduced. The next experiment must preserve original fire/reload/health/death/replacement ownership and verify the exact live build; these research tests are not gameplay success.
