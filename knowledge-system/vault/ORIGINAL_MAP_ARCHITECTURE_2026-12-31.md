# Original map architecture and evidence gaps — 2026-12-31

**Current focus:** understand the existing game's maps, scene loading, layout, navigation, spawn ownership and mode contracts before attempting map changes. This is documentation, not a new implementation plan, a complete atlas, or a report of new gameplay. Six independent review lanes reconciled existing textual and serialized evidence; no APK or game data was modified, no protected payload was fetched during this wave, and no game or device was run. The bot-specific analysis remains available via the [original controller architecture](ORIGINAL_BOT_ARCHITECTURE_2026-12-31.md); do not silently resume that implementation track.

## 1. Source identity and evidence boundaries

| Source | APK SHA-256 | Unity bundle SHA-256 |
|---|---|---|
| Owner's original / October archive (O) | `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209` | `3b6c075214542e7f7b2cd80beaf6f044bccd13d97f749ea30265bbec2a079530` |
| December Softonic analysis (S; separate existing evidence) | `4e4022a14c218d09f3542abb7b3a165e775c8ecd542f7ac7581ea2f3fb4edeeb` | `c1f60c58d768c4d147a03893c0714259221c13047b3aa6378600855edf6ef03c` |

Both research snapshots record the same native and IL2CPP metadata digests ([O manifest][O-manifest], [S receipt][S-receipt]). They therefore share the studied declarations/native routines but **not an interchangeable serialized world**. Exact-file and object-identity matches in the recovered subset do not establish matching geometry, tags, coordinates, per-scene settings or assets in the other bundle.

- **Confirmed-static (O):** archived exact-bundle field decodes and filtered original method catalogs, including decoded component IDs; declaration-only capabilities are explicitly weaker than linked instances.
- **Confirmed-static (S):** previously recorded decoded Softonic data, with separate provenance. Derived counts below are re-computations from the archived inventory, not a new asset scan.
- **Derived / inferred:** arithmetic joins, scope limits, candidate tests and interpretations of static relationships. They are not runtime measurements.
- **User-observation:** the owner said the signed unchanged-gameplay local control works in a match. [Packaging evidence](LOCAL_PACKAGING_CONTROL_2026-12-31.md) records 162 matching retained payloads before signing; the signed artifact's identity, map/mode, full round and independent observations remain open. The different December package was not demonstrated on the phone.

The O UnityFS archive had 17,388 blocks, 2,238 unreadable blocks and 216 directory nodes at the earlier forensic pass ([archive report][O-assets]). The later catalog reports 85 extracted nodes and 45 failed nodes in its attempted scope ([catalog][O-C]); that is **not** an inventory of all 216 nodes. The older `level32` serialized node spans 24,896,456 bytes and intersects the unreadable range; its companion resource node is separate. Claims about levels 32–41 must stay unknown on O, not be filled from S, zero-filled, or treated as absent gameplay.

### 1.1 Exact owner-build node readability checkpoint (owner-supplied terminal receipt, 2026-12-31)

The owner ran the read-only [map node metadata collector at `820419fc`][O-collector] against the existing O APK. **Evidence label: user-observation of a locally generated static receipt**, not an independently loaded APK. The collector branch reports 16 synthetic tests, separate from the owner's observed output. No new game launch, installation, raw-content transfer or map modification is implied.

The receipt reports the exact O APK digest in §1 (1,062,994,494 bytes), and matching O Unity bundle digest (958,070,689 bytes). UnityFS format 7, header flags 0x43, revision `2020.3.12f1c1`, 216 directory nodes and 17,388 total blocks. Decoder: liblz4. Recorded ZIP CRC32 `bdcc3e03`, verified stored-byte CRC32 `57863c9a`, consistent with the earlier original-byte evidence. The source SHA was rechecked after the scan; `raw_content_exported=false`. The bounded scan charged 103,022,592 of 536,870,912 decoded-block bytes (about 19.2%); this includes whole overlapping blocks, not only the 101,694,960 bytes of the 10 listed nodes.

All ten named scene/scene-resource target nodes were reported `fully_decoded` by the collector:

| Internal node | Bytes | SHA-256 of decoded node |
|---|---:|---|
| `level0` | 782,304 | `59e47ed58186404030408b73cc3212e09b78acdc156afd3180c84289198e7845` |
| `level0.resS` | 65,616 | `6b2e021947c65cf92ba72c88cf8037c39b43ff42904df2fefdbe805f78bfff26` |
| `level9` | 19,824,912 | `790d0e029d4376669b7c61ea79982511c50d373669b88e81757ad0f8f7006c1b` |
| `level9.resS` | 1,360,856 | `c8eafca86fe79795e00f593a16506dc9ce5d98f05a6431450930a210c7b95f07` |
| `level28` | 19,615,120 | `3039c8d6a2ff4ed5db0fdb1ee176d54046235706cb52b857d82fffd79c2b762c` |
| `level28.resS` | 1,044,384 | `531957392e329d96da46d75b5992b81b7aac0c32aecf2d48a6ffb324e20c1eaa` |
| `level30` | 22,424,536 | `9613fdc95f070f6a829b21df64c664c162129a6871423f937d1f78291e29e8f9` |
| `level30.resS` | 2,682,192 | `656fdad51babdacc999804a1b26c60c32016ff5db647f6403ebd3ac845247664` |
| `level23` | 27,987,584 | `04b45fa0e7e7fd9ae041f39b41eea2dbbf5012544beba19098f5628fedd9bc1c` |
| `level23.resS` | 5,907,456 | `14809b7030a79a4b6d5ddf5e00b0d2fec7c36174c82c3544cffe513277aad4d2` |

This is meaningful progress: the exact owner source has a viable **bounded local read-only input set** for investigating the menu and the four selected scenes. The separate sharedassets filename candidates were **not scanned**; their names do not prove reference membership. Reference closure was not assessed and object schema/layout was not decoded. These results do not cover the unscanned levels, reconstruct unreadable ranges, map any menu aliases, expose geometry/spawn positions or prove scene loading.

**Next metadata gate:** a bounded parser must separate serialized-file structure, native object records and managed field interpretation. Preserve file-scoped object and script PPtr identities, including unresolved external references. The archived grAI script pointer to `globalgamemanagers.assets` MonoScript path ID 231 ([archived control-flow report][O-script-reference]) is one proven cross-file example, not MapItem's script ID. `globalgamemanagers` and `globalgamemanagers.assets` are not interchangeable. The archived MapItem declaration offsets are managed-memory offsets, not serialized field positions. The prior inspector's optional type-tree generation reports configuration success as `CONFIGURED_UNVERIFIED_DECODING` ([inspector][O-rig]); no exact BuildSettings ordered path list or verified managed menu body layout has yet been recovered from these archived reports. Absence of a trustworthy type tree is an unresolved field, not an empty one; avoid any guessed decode. A later parser may establish menu/scene joins only from verified field schema and exact script-reference identity. Keep the owner's APK in place and export metadata/readback receipts only.

## 2. Menu, scene selection and internal identities (O)

The [function catalog][O-C] and [mode wiring][O-W] support this decomposition of the 51 historical build-level indices (0–50):

| Index set | Decoded record evidence | Boundary |
|---|---|---|
| 0 (1 file) | 47 enabled `MapItem`, one enabled `newMainUI`, one enabled `TDs` | Menu component records, not 47 distinct named maps |
| 1, 2, 45 (3 files) | Three `logse` records total; only one is serialized enabled | Enabled file not identified by aggregate catalog; no inferred routing bijection |
| 3–31, 42–44, 46–50 (37 files) | Exactly one each `stt`, `moskket`, and the scene-local TD, GR, dz manager | Presence/enable metadata, not all modes active/playable |
| 32–41 (10 files) | Unreadable in O archive evidence | No map or mode classification |

Those disjoint sets cover all 51 indices. The arithmetic 51 minus four menu/loading indices also equals 47, but this does not prove that every menu row maps to a different gameplay scene. Neither internal names nor unique per-button target values have been recorded here.

### Selection chain

- `MapItem` exposes a `Text namet`, strings `name` and `target`, booleans `size` and `pro`, and `proUI`. The declarations identify candidate label/routing fields, not their actual component values or exact operand flow.
- `MapItem.click` contains references to `scname` and `loges`, two named preference-string writes, and a `LoadScene` edge. `newMainUI.switchMap` and the `Maps` array are other menu-side selectors; `newMainUI.player` has two preference-count writes (`bls`/`grs` references) and a load edge associated with the `loges` literal. `TDs.pus` separately has `bls`, `grs`, and `type` preference writes.
- `logse.Start` references `scname`, `newmain`, preference reads and the scene-loading coroutine. The coroutine's `MoveNext` has a named `LoadSceneAsync` edge. These are filtered native references, not a complete runtime control-flow proof. `logse.imgss` references **17** distinct strings: 15 numbered `map...` strings, plus `tz0` and literal `8`. These are loading-illustration selector candidates; they are not 17 verified maps.
- The number suffix of a map token is not established as a Unity build index. **Shanxi** remains a user-visible map label from the historical reported team match, with no verified internal target, build index or mode allowlist ([routing report][O-routing]).

### A concrete catalog identity defect to avoid

Nine aggregate assertions across the two archived JSONs held (menu counts, auxiliary menu records, loader aggregate, registry scene sets, mode selectors, uncovered index set, scoped-key uniqueness, ID collision, illustration literals). These are static-record checks, not nine gameplay tests. Among 111 TD/GR/dz manager rows, there are 110 distinct numeric IDs. `133987` is TD in `level26` and GR in `level23` ([first row][O-ID1], [second row][O-ID2]). Expanding to the equipment manager gives 148 distinct file-scoped IDs but only 146 distinct numeric IDs; `133372` occurs in dz/level13 and equipment/level3. A global numeric join silently conflates objects. Use **bundle SHA + serialized file + path ID** for identities and resolve external file references explicitly.

## 3. World geometry, rendering and collision

The original scene geometry remains substantially unmapped. The archived `dump.cs` contains declarations for the following capabilities, at the pinned line ranges. They do **not** establish that each map attaches or enables them.

| Capability | Original declaration evidence | Missing proof |
|---|---|---|
| Decal projection | [DecalMesh, scene-static / explicit filters][O-decal] | actual scene mesh targets and materials |
| Geometry projection | [BoxProjector, mesh/transform/collider/terrain references][O-project] | exact world geometry and collider ownership |
| LOD | [LODSwitcher][O-lod] | LOD renderer sets and switching on each level |
| Water surfaces | [WaterScroll][O-water] | which levels have them, collision or traversal effects |
| Mesh combination | [CombineOpMesh][O-combine] | input objects, transforms, generated geometry |
| Player contact state | [FP_Controller grounded/collision/trigger declarations][O-player] | actual walkable collider set and per-map transitions |

The existing [rig inspector][O-rig] inventories Transform/RectTransform, Animator and SkinnedMeshRenderer on a shared character node, with explicit rejection of unsupported external reference resolution. It is not a map geometry extractor. The December 1,920-ray character-box comparison was a controlled S-based geometry experiment omitting terrain, real scene occluders and dynamic physics ([S evidence](TEAM_BOT_EVIDENCE_2026-12-31.md)); it supplies no map collision/visibility verdict.

No exact scene-wide meshes, terrain surfaces, collider extents, material/texture associations, baked lighting, light probes, occluders, map destructibles or reachable world bounds have been established in this review. A scene metadata audit should preserve each component's owner, parent, transform and file/path identity, reporting unresolved external references explicitly. Visual appearance and collision should be evaluated separately; an attractive map can still contain missing or incorrect contacts.

## 4. Navigation, spawn markers and actual reachability

### Owner archive (O, confirmed-static)

- Archived agent settings cover 20 team characters and 25 FFA components. Their configured agent type is 0, radius approximately 0.40, height 1.85, all-area mask and automatic off-mesh-link traversal. Original FFA sampling uses mask 1 in the mapped routine. A sampling mask and traversal mask need not be identical. See [bot architecture](ORIGINAL_BOT_ARCHITECTURE_2026-12-31.md) and [mode wiring][O-W].
- No decoded baked navigation triangles, islands, adjacency, area costs, off-mesh endpoints or runtime route-status graph is present in the audited owner records. A NavMeshAgent configuration or two geometrically nearby markers does not establish a successful path.
- `TD.Start` refers to `gr_l` and `bl_l` spawn tags, discovering the arrays at runtime. TD roster arrays and spawn arrays are different objects; the documented replacement path retains the selected slot. `GR.Awake` references `bl_l`; `dz.Start` references both tags. `BP.Start` also references spawn tags, but the 37 archived BP components are disabled and no reviewed mode activation prefix proves BP's actual use. GRai and geren have no decoded components in this catalog; neither is proven absent from the full original game.
- The level30 owner-side manager IDs are TD 133901, GR 132057, dz 133359. These identifiers do not supply spawn positions, marker labels or map alias.

### Separate December inventory (S only; static counts rejoined here)

Previously authored scene inventory counted 47 files containing TD. The following is a **saved marker survey**, not a list of team-selectable maps:

| Saved marker combination | Scenes | Observation |
|---|---:|---|
| Both sides' patrol and spawn marker sets | 19 | 422 patrol markers (208 GR, 214 BL); 382 spawn markers (192 GR, 190 BL); 11/19 unequal patrol counts |
| Both sides' spawn markers, no saved patrol markers | 1 | level28; 10 + 10 spawns |
| BL spawn markers only | 5 | 93 saved spawn tags total |
| None of the four marker categories | 22 | no such saved marker evidence |

From those 19 complete-marker rows, two useful deterministic **candidate workload** counts can be derived. For each side in a scene, count spawn-to-own-patrol pairs as S × P and distinct ordered patrol-to-patrol pairs as P × (P−1), then sum across sides/scenes. The totals are **4,244** and **5,424** respectively. They are only candidate comparisons, not navigation paths, distances, route coverage or balance measurements.

| Internal S level | GR/BL patrol | GR/BL spawn | Candidate counts (spawn/route) | Diagnostic role |
|---|---:|---:|---:|---|
| 9 | 3/3 | 10/10 | 60 / 12 | Small bilateral marker case |
| 23 | 28/27 | 10/10 | 550 / 1,458 | Larger route-candidate case; check map geometry separately |
| 28 | 0/0 | 10/10 | 0 / 0 | Missing saved patrol markers, not evidence of a broken map |
| 30 | 12/19 | 12/10 | 334 / 474 | Only bilateral-spawn count asymmetry among the 19 complete-marker rows |

Thirteen of the 19 have matching decoded owner-side TD registry identities documented across inventories; the other six (33, 34, 36, 38, 39, 41) fall in O's unreadable range. Even for the thirteen, the marker counts and positions belong to S. No full per-marker object ID or world coordinate table is currently archived; geometry, dynamic object activation, successful paths, separation and fairness remain unknown. Do not infer a live defect from empty saved arrays, tag asymmetry or the arithmetic workload counts.

## 5. Scene-mode ownership and non-map transitions (O)

The [ordered activation records][O-W] contain 186 reviewed setter rows covering nine selector values. There are 185 distinct (selector, field, operation) cells out of a 9 × 24 grid; 31 combinations are unreported rather than proven false. Selector 2 writes `timees` off and then on, so preserving execution order matters. Selectors 1 and 7 have the same 20 field/operation/value entries, but TD's separate `jm` condition distinguishes replacement versus elimination.

| `stt.sa` | Reviewed enabled managers/system candidates |
|---:|---|
| 0 | sdf, mos, ctte |
| 1 | td, tdhps |
| 2 | ttl, ttlce, tlss |
| 4 | dz, tdhps |
| 5 | TZ, tzhp |
| 6 | zj |
| 7 | td, tdhps |
| 8 | grd, grhp |
| 9 | tdhps |

The archived 37 scene records of TD, GR and dz are serialized disabled; TZ, ZJ and ttl are serialized enabled across the same 37 scene records (ttl has a separate shared asset record). Thus even an enabled serialized manager does not establish the actual selected mode or its objective. `stt.sa`, TD `jm`, and the saved team preference `type` are separate. Selector 3 is unreported, not proven impossible.

Map-related objective capabilities are not yet a mode/map catalog: the recovered `ttl_ce` collision/trigger declarations link `ttl` and `fenst`; ttl exposes `jindu` transform arrays and `guan`, with tlss collider references. Selector-6-related declarations and strings include pens/pensd/zjchuan trigger references and countdown/start/victory/failure messages. The recovered `site` class is UI/image/text/URL-related, not proof of an in-world demolition objective. TZ's numbered `ts1`–`ts29` routines do not prove 29 maps. TZ.chu has scoring/scene-transition references. TD's local `chus` replacement/reset and its result-scene transition are distinct events. Do not infer map count, playable mode, round completion or actual objective from manager names and declarations alone.

## 6. Map authoring feasibility and evidence gates

A read-only review across 16 existing remote branch trees found no working map scene writer/editor. The historical [read-only node extraction utility][O-extract] defaults to sharedassets3 and supports an explicit node target. The unchanged-gameplay local packaging control at [b139b8e][control] deliberately rejects changed payloads; it is useful as a baseline, not a map writer, and its guarantees must not be weakened. A no-change scene serialization/readback and complete reference preservation have not been demonstrated. The owner APK already exists locally. The owner-supplied node-readability receipt in §1.1 confirms the bounded collector output for the five selected scene nodes and their resource-name companions; actual scene-object decoding remains a separate research gate. Do not request a new APK download merely to repeat already documented data.

Prioritize the next independent evidence in this order:

1. **Exact catalog, before gameplay changes.** Bind only the verified O digest; catalog every level0 MapItem by file/path ID, raw name/label, target, parent, selection/visibility fields and unresolved references. Obtain the ordered build-scene paths from original metadata; compare full target or explicitly unique basename. Preserve duplicates, unknown labels and unresolved targets rather than forcing them into one row. Resolve the user's displayed map/mode against this catalog before attaching a level number to any phone report.
2. **Read-only map component census.** On accessible O data, build typed per-scene object/dependency records for geometry, hierarchy, contact, render, scene bounds and navigation inputs. Record available/failed/unattempted per source and reason; no unsupported repair or cross-bundle copying. Compare source-specific results to S marker summaries only as separately labeled observations.
3. **Acceptance observations on a permitted ordinary stock/unchanged session, when the necessary map mapping and environment exist.** Level9 is a compact representative marker case, 28 tests the marker-missing hypothesis, 30 reveals count asymmetry without implying unfairness, and 23 provides a larger candidate case for collision/route checks. These are **internal S indices**, not named O maps until joined. Observe level entry, ordinary movement and surface contact, loading/render correctness, exits and mode identity; only then judge the map-specific runtime outcome. Distinguish missing data, rejected routes, not tested and actual runtime failure.
4. **Authoring decision later.** Establish immutable exact input and read-only evidence first, then a separately authorized branch plan and structural round-trip control before any asset changes. Provenance must cover layout, dependency and serialization compatibility; the current main branch remains documentation-only.

**Status:** the menu/loading/manager architecture and catalog-key requirements are substantially better understood, and the owner reports the ten selected original-build nodes fully decoded locally without source changes. It is not yet possible to provide a reliable complete named map list, perform custom map replacement, claim navigation/geometry correctness, or certify a map's playable modes from these records. The first high-leverage missing artifact is the exact level0 button→build-scene join on the owner's original bundle.

## Sources (pinned)

[O-manifest]: https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/evidence/manifests/MANIFEST.json
[S-receipt]: https://github.com/despairarc000/cfmobileoffline/blob/4ddd80a9c2ada11e8633d82891634be6b10277c0/.ai-cache/diary/0001.md
[O-assets]: https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/manusresearch/07-unity-assets-wiring.md
[O-C]: https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/vault/OFFLINE_AI_FUNCTION_CATALOG.json
[O-W]: https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/vault/OFFLINE_AI_MODE_WIRING.json
[O-routing]: https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/findings/OFFLINE_AI_CONTROLLER_ROUTING.md
[O-ID1]: https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/vault/OFFLINE_AI_MODE_WIRING.json#L1424-L1426
[O-ID2]: https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/vault/OFFLINE_AI_MODE_WIRING.json#L2177-L2179
[O-decal]: https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L177752-L177780
[O-project]: https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L177140-L177176
[O-lod]: https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L195874-L195887
[O-water]: https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L180984-L180993
[O-combine]: https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L202519-L202528
[O-player]: https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L179873-L179984
[O-rig]: https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/evidence/diagnostics/inspect_original_melee_rigs.py
[O-extract]: https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/evidence/diagnostics/extract_original_unityfs_node.py
[control]: https://github.com/despairarc000/cfmobileoffline/commit/b139b8e6a8f01efe2418b7288e992098710bd146
[O-collector]: https://github.com/despairarc000/cfmobileoffline/commit/820419fc2f60caec4f55af9b9f0d426c036326cc
[O-script-reference]: https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/findings/GRAI_ORIGINAL_APK_CONTROL_FLOW.md#L26
