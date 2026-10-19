# Offline AI controller and mode routing

Date: 2026-10-19. Branch: `version3/implementation3`. Evidence: confirmed-static plus separately labeled user-observation/inference. Confidence is high for the native and serialized relationships below, not for the phone's installed build or live objects.

The previous experiments targeted **`grAI`**, while the user's reported scenario is **Shanxi, two teams, team scores, respawn after death**. The original APK has a distinct team controller, **`GRais`**. Case and suffix matter: `grAI`, `GRai`, and `GRais` are three separate classes. The static team-mode chain does not run through E2's three `grAI` hooks. Treat E2 as a reported unsuccessful test for the requested scenario, not an accepted gameplay change.

## Provenance and scope

Original APK SHA-256: `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`.
Native SHA-256: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`.
Metadata SHA-256: `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`.
Bundle SHA-256: `3b6c075214542e7f7b2cd80beaf6f044bccd13d97f749ea30265bbec2a079530`.
Generated declarations: `source-evidence/raw/dump.cs`, Git blob `18e35c9841947b2a511c5f5e0bbf88292ed4a53b`. These are recovered metadata, not original C#.

The audit indexed 726 application types and examined bounded ARM control flow for 4,076 application methods. A navigation-field search identified 27 controller/support types. The [function catalog](../vault/OFFLINE_AI_FUNCTION_CATALOG.json) includes 176 selected controller/helper/iterator types and 1,194 methods, with RVAs, fields, relevant direct edges, string references, and unresolved indirect transfers. This is an expanded index and a focused semantic audit; it is not a claim that every function or all runtime behavior is understood.

[Mode and prefab wiring](../vault/OFFLINE_AI_MODE_WIRING.json) records the decoded managers, component IDs, enable flags and team-agent settings. The serialized pass used 85 successfully extracted original nodes; 45 nodes failed extraction. Failed ranges include `level32` through `level41`. No synthetic replacement data was used. Absence in these decoded ranges does not establish absence from the APK.

## Claim ledger

| Claim | Confidence / evidence | Provenance and reasoning | Boundary / falsifier |
|---|---|---|---|
| `moskket.Start` selects mode systems using `stt.sa`, not a universal bot controller. | High / confirmed-static | Start `0x95E318`; reads `stt +0x10`. `sa=1` enables TD and writes `TD.jm=false`; `sa=7` enables TD with `jm=true`; `sa=8` enables GR/grhp and disables TD. Original-byte activation prefixes also replayed with mocked Unity setters. | A live instance could be configured differently by another writer. Record `stt.sa`, enabled managers and executing controller in the actual match. |
| The decoded TD character registries select `GRais` prefabs. | High / confirmed-static | All 37 decoded scene TD records reference the same ten GR and ten BL character GameObjects. All twenty have enabled GRais, AIHP, fdis, cess and pnst components. Two also carry a **disabled** sbot. `TD.chus` instantiates from `grs/bls`, then calls `grss/blss`. Binder stores match GRais offsets `stag +0x24`, `lutag +0x74`, `id +0x88`, `fus +0x54`, `ites +0x58`. | Prefab presence is not a live trace. An additional sharedassets TD component has empty lists; do not generalize that to scene managers. |
| TD `grf/blf` are spawn points, while `grs/bls` are character prefabs. | High / confirmed-static | TD.Start `0x4F9694` fills `grf +0x24` / `blf +0x28` via tags `gr_l/bl_l`. `chus 0x4F9B68` uses their transforms and selects characters from `grs +0x34` / `bls +0x38`. | Field spelling is misleading. Empty serialized grf/blf arrays are expected before Start; they do not prove missing bots. |
| The GR manager references a different character family, `grAI`. | High / confirmed-static | All 37 decoded scene GR `rl` registries share 24 character references with grAI/grsethp/enemys_gr/jiaodu. Mode `sa=8` activates GR. | This is the scope of the previous grAI studies. It does not describe TD, knife, infection or boss families. |
| E1/E1D/E2 cannot modify a `GRais` instance through their existing hooks. | High / confirmed-static | E2 hooks `grAI.Start 0xCC8B40`, the kd call `0xCC97D4`, and epilogue `0xCC97F4`; E1/E1D also hook grAI methods. GRais has separate Start `0xD17F88` and Updates `0xD187B0`. | Shared engine code still exists, but these payloads do not hook it. Verify the installed APK before attributing every observed symptom to mode mismatch. |
| Wrong controller coverage strongly explains the user's unchanged team-mode test. | High / inferred, using user-observation | User says the change did not work and identifies two-team respawn on Shanxi. Native mode/spawn relationships above match TD's non-elimination branch. | We do not have the phone's APK hash, live controller trace, video or exact internal map identity. Do not invent a crash report or claim this is the only possible cause. |
| The APK contains third-person melee bots in a separate `dz`/`dai` family. | High / confirmed-static | `sa=4` enables dz; 37 scene dz registries reference 14 GR + 13 BL dai/AIHPs characters. Four knife arrays contain 6/5/3/2 references; `anis` is a **string** array (`k3`,`k2`,`k4`,`k6`). dai has its own equipment, attacks and respawn. | This is not a compatible rifle-bot switch API. Safe gun→knife→gun ownership for GRais remains unmapped. |
| No alternate ARM64 game library explains this test. | High / confirmed-static for original APK | ZIP inventory contains game libraries only in `lib/armeabi-v7a/`, including the matched libil2cpp.so. | Does not establish what APK is installed or which mode executes. |

`PlayerPrefs["type"]` is also used in team setup, but it selects team-related state; do not equate it with the `stt.sa` mode selector. Menu `MapItem.click 0x4E6C78` stores `scname`, and `logse` loads that scene. The 47 recovered map menu records and 51 build scenes have not yielded an exact `Shanxi` label. Do not guess its internal map/scene or assume failed scene ranges are irrelevant.

## Controller families found

Counts below are component records in intact decoded assets, **not numbers of active bots**. A zero is an unresolved attachment, not proof of dead code. Only the team/free-for-all/knife ownership above is mapped to this confidence.

| NavMeshAgent field type | Component records | Research boundary |
|---|---:|---|
| GRais | 20 | Team rifle family; detailed [behavior audit](TEAM_BOT_BEHAVIOR.md). |
| grAI | 25 | Free-for-all family; existing native/weapon/E1/E2 studies. |
| dai | 27 | Melee family with AIHPs and dz; separate lifecycle. |
| sbot | 26 | Independent firearm/infection-related controller; some disabled on team prefabs. |
| sfai / sfais | 16 / 5 | Distinct infection-related families; perception/reload/attack methods indexed, full semantic audit pending. |
| TAI / AI_taitan / TZboom | 9 / 3 / 1 | Distinct TZ/boss-related families, not TD rifle bots. |
| killt / zuai | 3 / 3 | Separate controllers; attachment and methods indexed. |
| chickenAI / fesd / guis | 30 / 2 / 1 | Scene/support controllers; not assumed combat agents. |
| AIBehaviour / GRai / bot1 / cte / fai / gensui / geren / knidot / lvbot / tbot / tsui / ctee / PathAgent | 0 each | Generated methods and relevant edges indexed; recovered attachment missing. `AIBehaviour.Update 0x77CFAC` is a four-byte **tail branch to FindTarget**, not an empty return. |

## Corrected next implementation boundary

The next experiment for the reported scenario must use the TD/GRais owner chain and its actual action gates. First provide a visible activation clue tied to the executing **team** controller and the exact candidate build, then test one bounded action. The GR score HUD from E1D is not a universal mode diagnostic. Do not transfer grAI field offsets, retained-instance lifecycle, NavMesh assumptions or weapon dispatch to GRais by renaming symbols.

Before gun→knife travel, map a compatible third-person attachment, controller transition, attack event/damage ownership and firearm restoration across reload, death and replacement. `ite3p.m0/m1/m2` are audio helpers, not knife attack commands. No replacement gameplay patch or new APK is introduced by this research commit.
