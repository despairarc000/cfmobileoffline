# Do the bots’ flash effects actually own a visible streak?

**Not established.** In the original offline game the ordinary team and free-for-all bot controllers ask a component on the selected visual model to turn on an effect object. We can identify 32 candidate visual model roots and one team character’s hand mount. The archived records do not yet connect any one selected model to its effect object and the components that draw it. A flash near the character, a streak across the view, a mark on a surface and the pose of the held model are separate observations. This audit does not change any of them.

## What the records resolve

| Relationship checked | Result | Limit |
|---|---|---|
| Equipment registry → candidate model | The [original registry](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/evidence/manifests/GRAI_E2_WEAPON_REGISTRY.json) reports 37 registry instances in 37 scene files, and publishes three model banks of 20, 4 and 8. All 32 model-root IDs are distinct within `sharedassets3.assets`. | The records expose name, resolved file, PathID, FileID and type, not components or children. The cross-scene consistency flag compares controller names, **not** full per-scene model lists. They do not identify the selection in a recorded match. |
| Serialized `iteme` → candidate model | The [scoped component catalog](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/vault/OFFLINE_AI_FUNCTION_CATALOG.json) counts 114 `iteme` records (all serialized enabled): 35 in `sharedassets3.assets`, 3 in `resources.assets`, 76 across 37 scene files. | No per-instance component ID, owner GameObject or `火花` reference in that catalog entry. The 35 and 32 are **different populations**; the difference of three is not a count of missing/extra effects. Coverage was 85 serialized nodes recovered, 45 unreadable. |
| Manager prefab lists → candidate models | The [mode wiring](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/vault/OFFLINE_AI_MODE_WIRING.json) has 91 array entries: 87 uniquely identified objects, with 268 application-component annotations; the remaining four (`anis`) are labels only, without a resolved file/PathID. The intersection with the 32 model-root keys is **zero**. | Annotated character/manager rows cannot substitute for the 32 model-root records. This is a coverage result, not evidence that the visual models lack components. |
| Character → visual attachment | A [later rig integration check](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/vault/PR19_PR20_INTEGRATION_REVIEW_2026-10-20.md) resolves one team prefab in `sharedassets3.assets`: character GameObject 10463 / `GRais` 54961 → hand GameObject 11495, Transform 43495. The paired melee prefab has different IDs (character 24789 / `dai` 54597 → hand GameObject 23750, Transform 29490). | The hand anchor is **not** unknown for that pair. It is not the live mount, model orientation, clip selection or renderer. Matching hand names/local pose do not make the two mode controllers interchangeable. |

The [previous native visual audit](ORIGINAL_BOT_VISUAL_EVENT_AUDIT_2026-12-31.md) established the component-side activation request. It also identified general line-animation, particle-lifetime and visual-pool helpers; none has a proven link to this selected effect. This pass checked archived book-keeping, not those call sites again. Even controller names collide: e.g. two `m4a1` entries resolve to 8145 and 8148 in this same file. Match by the full resolved object identity, not a name or guessed numeric offset.

## Smallest discriminator: one model, one reference chain

1. Start with one identified model from the exact owner build. For an inexpensive **sample**, `nanwen1[0]` is `sharedassets3.assets:26751`. Without independently knowing what the bot equipped, classify it as a sample, not *the* model Carlo saw.
2. For that root, record its component object IDs, then one matching `iteme` script identity and its back-reference to the root. Read the **serialized typed reference** for `火花` and resolve its file and target GameObject. The managed field offset in the code audit is not a byte offset into a serialized object.
3. For that target only, record its ancestor active states, transform children, component class IDs, renderer enabled state, material-reference presence and camera-layer compatibility, if known. Identify links to any visually triggered sibling, external object or pooled instance. A native `TrailRenderer`, a `LineRenderer` with a producer, a particle Trails module, or a separately activated visual can look alike. A `ParticleSystem` type without its module settings does not establish trails. Distinguish explicit null, verified absence in a completely enumerated subtree, unresolved external reference, unreadable field and unlisted candidate.
4. Look for who starts and ends **that same effect**, not whether `huohua`, `huoguang` or `trail_test` exists somewhere in the build. A local effect subtree without a line cannot rule out a separate world-space producer. Existence on one prefab likewise cannot establish a visible streak on this device or across all models.

Only qualified IDs, class names, enable flags and reference statuses are needed; no meshes, textures, audio or original APK transfer. The prior map receipt established node readability, not relationships with scene objects. The [menu metadata collector](https://github.com/despairarc000/cfmobileoffline/blob/9a66b4e5ffb373d6a17e8de332c45a7f742b63e8/implementation/MENU_METADATA.md) targets menu/global structural tables; rerunning it does not supply this chain.

## What ordinary play can distinguish

Without a new build, compare the **same visible bot** after a quiet interval and across repeated events, on the same map and camera view. Record separately: flash near the model; distinct line through space; surface mark; visual origin/pose. A first pulse followed by missing repeats supports checking retrigger/deactivation; a flash or mark without a line directs attention to the streak producer or its visibility; a consistently displaced flash points toward attachment/pose. None identifies a specific renderer. A subtle or subframe effect may be missed in screen recording, and a first-person player view is not a matched control for a third-person bot. No phone observation was performed in this analysis.

## Reproduce the cross-check without game data

Pin the three linked JSON files to `b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f`; [receipt, hashes and full qualified candidate list](../evidence/manifests/ORIGINAL_BOT_VISUAL_BINDING_COVERAGE_2026-12-31.json). `G`, `W`, `C` below are the parsed registry, mode wiring and component catalog respectively.

```python
key = lambda row: (row['file'], row['path_id'])
models = {key(r) for bank in G['weapon_categories'].values() for r in bank}
entries = [r for m in W['manager_wiring'] for group in m['prefab_registries'].values() for r in group]
rows = [r for r in entries if isinstance(r, dict) and 'file' in r and 'path_id' in r]
assert (len(models), len(entries), len(rows), len(set(map(key, rows)))) == (32, 91, 87, 87)
assert sum('application_components' in r for r in rows) == 87
assert models.isdisjoint(map(key, rows))
item = next(c for c in C['classes'] if c['class'] == 'iteme')
assert (item['recovered_component_records'], item['files']['sharedassets3.assets']) == (114, 35)
```

Original owner APK `96bbd6…e5209`; exact bundle/node identifiers are in the receipt. No fresh asset-body read, gameplay test, renderer fix, gameplay modification or APK build occurred.
