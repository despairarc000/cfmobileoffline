# CrossFire Mobile Offline: original gameplay mechanics atlas

**Read this first when analyzing the original 9.99 offline game.** This is an evidence-based system → subsystem → mechanism navigator, not a mod release, an architecture we propose to replace the original with, or proof every gameplay branch is understood. Six gameplay research lanes were published on isolated branches and integrated here as documentation only. For the broader 14-system / 37-subsystem / 95-group full declaration inventory, also read the [app system hierarchy](APP_SYSTEM_HIERARCHY_2026-12-31.md). That whole-app inventory and these six deeper gameplay lenses are complementary, not competing counts of engine modules. All gameplay implementation work is **paused** at the owner's direction.

## 1. Know the source and the evidence tier

Owner-local APK: `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`. Original library: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`. Metadata: `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`. Owner Unity bundle: `3b6c075214542e7f7b2cd80beaf6f044bccd13d97f749ea30265bbec2a079530`. Android ARM32 Unity IL2CPP; recovered declarations and bounded native code are not the original C# project. [Pinned source manifest](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/evidence/manifests/MANIFEST.json).

The second historical 9.99 APK has matching native/metadata digests but a different bundle. Its geometry, marker data and **712 catalog rows** are not verified owner-build facts. [Map provenance and owner-local readability receipt](ORIGINAL_MAP_ARCHITECTURE_2026-12-31.md).

| Tier | What is established | What is not established |
|---|---|---|
| D — declaration | Exact class, method or managed field exists | Component attached, enabled, or exercised |
| S — serialized/static code | Scoped file/object record; original named call, instruction/write, or verified join | Complete engine behavior, actual invocation rate, live object identity |
| H — bounded host original-code replay | Original instruction behavior in a controlled fixture with explicitly substituted engine calls | Real Android/game states, Unity physics, actual timing or device performance |
| U — user-observation | The owner reported an unchanged-gameplay signed control worked; later **zero-speed diagnostic worked** | Exact map, signed artifact identity, full native trace, untested patch effects |
| ? — unknown/inferred | Candidate mechanism or uncovered area | May not be treated as absent, correct, broken or safe |

No new phone/game session was executed by these six review lanes. Do not add static counts to executable tests or double-count earlier results.

## 2. Where to find each system

| Stable ID / gameplay research lens | Subsystems → representative original leaves | Detailed evidence and source branch |
|---|---|---|
| **WORLD** · scene/world | Map picking → `MapItem` / `newMainUI`; async loading → `logse`; mode-selected scene setup → `moskket`; spawn/patrol data → tags and owner registries; geometry → distinct render, collider and NavMesh owners; contact/objective interfaces → `ttl_ce`, `tlss`, `pens*`; world actors → `chickenAI`, `fesd`, `guis`; render surfaces → LOD, decal and water classes | [World and environment atlas](ORIGINAL_MECHANICS_MAP_WORLD_2026-12-31.md) · [source](https://github.com/despairarc000/cfmobileoffline/commit/e82e82cf60534b0a094b64fe7fee492ffbd8d7b1) |
| **MATCH** · mode and life cycle | Mode routing → `stt.sa` and separate `jm`; clocks → `TestTimeBegin`, `fenst`, `tztims`, ZJ iterator; score/win/result → distinct manager predicates; spawn/bind/retire/rebirth → TD, GR, dz and specialized mode owners; player health lifecycle separate from bot health | [Rules, rounds and actor lifecycle atlas](ORIGINAL_MATCH_LIFECYCLE_ATLAS_2026-12-31.md) · [49-window static receipt](../evidence/manifests/ORIGINAL_MATCH_ATLAS_STATIC_RECEIPT_2026-12-31.json) · [source](https://github.com/despairarc000/cfmobileoffline/commit/04f20ac186beac51c12fe4ea901025569c34d2c3) |
| **PLAYER** · avatar mechanics | Input gate/facade → `FP_Input`, `FP_Controller`; state sampling vs FixedUpdate; ground/air, posture, jump and special motion; contacts, capsule, stand clearance and trigger state; camera motion/footsteps vs actual displacement; mode-specific life/control handoff | [Player mechanics atlas](PLAYER_AVATAR_MECHANICS_2026-12-31.md) · [taxonomy](../evidence/manifests/PLAYER_AVATAR_MECHANICS_2026-12-31.json) · [replay](../evidence/diagnostics/PLAYER_AVATAR_REPLAY_2026-12-31.md) · [source](https://github.com/despairarc000/cfmobileoffline/commit/0ca75173dfb0be103e2adba1cbf44e74112ad115) |
| **ACTOR** · character controllers/AI | Manager-specific controller/roster → TD/GRais, GR/grAI, dz/dai; non-team families → sfais/sfai/sbot/killt, AI_taitan/TAI/TZboom, zuai, unresolved others; callback/iterator scheduling; sensing/selection; NavMesh requests; Animator/presentation; health/retire callbacks and ownership | [Cross-mode controller atlas](ORIGINAL_CONTROLLER_MECHANICS_2026-12-31.md) · [machine index](ORIGINAL_CONTROLLER_MECHANICS_INDEX_2026-12-31.json) · [prior canonical owner map](ORIGINAL_BOT_ARCHITECTURE_2026-12-31.md) · [source](https://github.com/despairarc000/cfmobileoffline/commit/057378e5c02c8a31e54510dcdfe5e16e00a0753f) |
| **ITEM** · equipment/stats/progression | Definitions → `itejson`; player inventory/bank → `itemss`, `itemli`; resource and selected-item presentation → `bbg`; action dispatch vs effect/health consequence; separate bot spawn-time registries; match score vs player rank → `dengji`; appearance and shop-path candidates | [Equipment and progression atlas](ORIGINAL_EQUIPMENT_AND_PROGRESSION_2026-12-31.md) · [original-code bank/rank replay](ORIGINAL_LOADOUT_AND_RANK_REPLAY_2026-12-31.md) · [source](https://github.com/despairarc000/cfmobileoffline/commit/aa39b82280ca63673847a28b028d0519843b005b) |
| **VIEW** · interface/presentation | Front-end/room/loading; selection displays; touch/pointer/gyro adapter; camera; HUD/feedback/result; settings/render/performance; audio/effect/animation lifecycle. P01–P07 with 30 indexed subgroups | [Presentation atlas](ORIGINAL_PRESENTATION_ATLAS_2026-12-31.md) · [declaration/native-reference receipt](../evidence/ORIGINAL_PRESENTATION_ATLAS_2026-12-31.json) · [source](https://github.com/despairarc000/cfmobileoffline/commit/f74e3e0c56c06f0d3ae0824a6364359293c55238) |

The table describes where an agent should look, not six isolated modules in the compiled game. For cross-navigation to the 14-system app inventory: WORLD → 04; MATCH → 05, 06, 11; PLAYER → 07, 11; ACTOR → 08, 10, 11; ITEM → 03, 09, 10; VIEW → 01, 02, 07, 12–14. Shared platform/bootstrap, services, and unresolved support types are broader app topics, not verified in-match mechanics. The 14-system inventory is the broader declaration-level taxonomy. Cross-cutting event timing, actor identity, scene ownership and persistence require explicit joins.

## 3. Cross-system contracts (do not conflate requests with results)

```text
VIEW / WORLD: menu selection → requested scene name → asynchronous activation
                                  ↓
MATCH: actual scene + stt mode → manager and current round/scene state
                   ↓                           ↓
PLAYER: admitted input → avatar state       ACTOR: birth → controller state
                   ↓                           ↓
WORLD:        displacement requests → actual contacts/path/arrival
                   ↓                           ↓
ITEM + MATCH:   local action/result → mode-specific health/death/score owner
                                  ↓
MATCH: retire or reinitialize → new lifetime/roster; round/result/scene transition
                                  ↓
VIEW: feedback and UI; ITEM: persistence/rank/reward candidates (separate)
```

| Boundary | Required distinction |
|---|---|
| Scene identity | Bundle digest + serialized file + path ID; menu label ≠ scene name ≠ mode ≠ scene-ready. |
| Mode identity | `stt.sa` ≠ TD.jm ≠ team preference `type`. Shared scene prefabs do not imply all modes are available on all maps. |
| Actor identity | Roster slot, native/managed pointer, current life and outstanding callback are different. A destroy request is not completed retirement/rebirth. |
| Movement | Stored input/target request, physical Move/path result and presentation must be observed separately. Animation is not displacement. |
| Result | Health change/death admission, score write, result notification, cleanup and actual match exit are independent events. No universal end flag. |
| Items | Catalog definition ≠ ownership ≠ loadout selection ≠ active instance ≠ action consequence. |
| Presentation and persistence | HUD score, effect, rank display and saved reward have separate evidence requirements. |

## 4. Mode routing: native codes, not claimed menu labels

| Selector | Reviewed owner/family | Status |
|---|---|---|
| 0 | sdf / mos / ctte; associated sfai/sfais/sbot family candidates | Partial joins; actual role rules open |
| 1 | TD/tdhps + GRais/AIHP; ordinary timed-team candidate with jm=false | Strong scoped static/host evidence; live lifecycle trace missing |
| 2 | ttl, ttl_ce, tlss, fenst-related contacts and progress | Candidate objective semantics; full topology unknown |
| 3 | No reviewed prefix | Unknown, not “unsupported” |
| 4 | dz/tdhps + dai/AIHPs | Melee-family static ownership, incomplete live rules |
| 5 | TZ/tzhp; AI_taitan/TAI/TZboom candidates | Partial wave/health/actor joins |
| 6 | ZJ; zuai and trigger candidates | Partial; actual trigger progression open |
| 7 | TD/tdhps; elimination when jm selects it | Static separation from ordinary team respawn |
| 8 | grd/grhp; GR/grAI/grsethp | Different retained-actor lifecycle |
| 9 | tdhps activation | Primary gameplay owner unknown |

See [detailed match mode table](ORIGINAL_MATCH_LIFECYCLE_ATLAS_2026-12-31.md#mode-routing-table-native-selector-not-guessed-menu-labels) and [controller appendix](ORIGINAL_CONTROLLER_MECHANICS_2026-12-31.md).

## 5. Significant evidence from this analysis wave

- **World and actor navigation (S):** 47 enabled menu MapItem records, not a verified named map list. 45 distinct named SetDestination sites across 39 methods / 27 declaring types in the filtered catalog; only its demo `PathAgent` reads full path status/corners with CalculatePath, and that class has zero recovered instances. Thirty enabled `chickenAI` records across seven owner files, with separate `fesd`/`guis` users. Agent settings, sampled points, actual successful routes and world geometry are not equivalent. The catalog is bounded.
- **Controller coverage (S):** 27 NavMesh-field types, 14 with recorded attachments (171 total, 164 enabled), 13 without recovered attachments. The prior original-method catalog indexed 726 application types/4,076 methods and retained 176 types/1,194 method records; coverage is not completeness. Distinct health, movement, async and manager owners prevent a universal drop-in assumption.
- **Match rules (S):** 49 bounded original A32 windows reviewed. Timed TD result latch `kes` and elimination `jiess` differ; current health, death admission, per-side result and scene transition have different paths. TD creates/replaces while GR repositions retained actors; melee has separate ownership. One result screen need not imply all deferred work is complete.
- **Avatar movement (H):** 312 disjoint controlled checks. Among 120 complete FixedUpdate fixtures, 56 disabled-control cases still requested nonzero movement from stored axes. Eight of 128 mobile input fixtures produced forward value 2 under an eligible run combination. These are conditional native-code counterexamples, **not** proof of observed sliding/running bugs on a phone. Actual scene bindings and Unity physics remain open.
- **Inventory/rank (H):** 276 original-routine host calls; seven banks × four addressed cells, 28 isolated selections, one preserved startup fixture, three rejected bank selectors (invalid slot positions not exercised), 240 rank comparisons and four successive sample calls. Only one crossed tier was processed for a changed sampled score; unchanged samples did not catch up in the constructed history. No entitlement, payment or device-save claims.
- **Presentation (D/S):** 745 consecutive declarations (726 Assembly-CSharp + 19 firstpass), 32 bounded original method ranges with 198 matched direct/external-branch reference words (not full reachable CFG). Distinct touch, camera, renderer, audio, UI and result presentation are identified; active scene attachment and effective graphics/frame-rate settings are not established.

## 6. Paused implementation checkpoint (resume only on renewed gameplay instruction)

The **temporary stationary test** [72b7b40](https://github.com/despairarc000/cfmobileoffline/commit/72b7b400072fb728cbd4b763713f381219538173) intentionally set ordinary TDM movement speed to zero. Owner reported “The zero speed worked.” This is U evidence of conspicuous diagnostic behavior only, not confirmation of Phase 2 death/stale-target fixes, every bot/mode, map connectivity or complete dynamic intelligence. Normal movement must be retained in later ordinary builds; preserve original and local diagnostic separately.

| Work | Exact checkpoint and disposition |
|---|---|
| New death-credit guard | [c342c3e](https://github.com/despairarc000/cfmobileoffline/commit/c342c3e10d576f370d0757e0d8d750069b3e9f3e) — preserved first lethal hit in controlled histories; **HOLD**, independent review found 12/12 unexpected interventions under ended/unknown match scope bytes. [QA 5d0a19a](https://github.com/despairarc000/cfmobileoffline/commit/5d0a19a9c1b9dad053cc4f140f4e66fdf58daaa6). |
| Late spawn guard | [f3e94fe](https://github.com/despairarc000/cfmobileoffline/commit/f3e94fe119c63a3f72dfd44dc4bb66cc9f342f49) — author reports 624 paired host checks, including 64 post-result replacement suppressions and 560 preserved outcomes; independent QA tested its own fixture set. No phone, no combined package. Initial binder caller identity defect belongs to previous **unshipped** witness, not proven stock gameplay failure. |
| Combined local patch | [0f3e5ba](https://github.com/despairarc000/cfmobileoffline/commit/0f3e5ba85952167bad20751627fdf0075fc7ec33) — branch is plan-only, paused, no combined patch or APK released. |

## 7. Investigation sequence to avoid duplicate work

1. **Resolve identities once:** owner exact scene label→MapItem→build-scene path, scene/mode/prefab/instance ownership; use the existing owner-local original and metadata receipts. Do not download game material, guess menu labels, or transplant S data. Class/interface inventory isn't attachment proof.
2. **Follow one ordinary complete cycle when runtime evidence is available and authorized:** menu/selected mode→scene readiness→control input and actual motion→one health/death/score lifecycle→next actor or round→result→exit/re-entry. Preserve active family, exact build, scene/round/life identity and distinct ordered events. Do not attribute all movement or score changes to a single guard.
3. **Complete the missing original ownership maps:** non-team modes (0, 5, 6, 2, 9, unreported 3); exact usable map/trigger geometry and navigation connectivity; player admission/control and special-motion reset; actual loadout/catalog data, persistence and rank/reward end-to-end; effective UI, camera, settings, effect/audio bindings. For each, identify the unresolved join before writing another audit.
4. **Keep scope evidence-only** until the owner asks for implementation again. Future records must specify exact source, original code assumptions, fixture substitution, actual device result if any, failed and unattempted paths, and reproduction. Main remains docs-only; new implementation work on isolated branches.

**Current completeness:** six mapped gameplay investigation scopes, detailed original interfaces and selected executed host counterexamples. No full map catalog, complete per-mode behavior graph, whole-game runtime coverage, performance baseline or proof of all ownership transitions. The atlases and machine-readable indexes are navigational tools; ask for the relevant leaf rather than treating all game mechanics as mastered.
