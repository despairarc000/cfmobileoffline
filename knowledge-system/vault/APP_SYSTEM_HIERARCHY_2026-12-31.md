# CF Mobile Offline 9.99 system hierarchy

**Scope** · 31 December 2026 · `despairarc000/cfmobileoffline` · Android ARM32 · Unity 2020.3.12f1c1 · `com.gz.cfm`

This is a functional map of the original app, from menus to the components that run a match. Use the [system index](#system-index) for responsibilities, [mode table](#which-controller-runs) for controller identity and [eight paths](#eight-paths-through-the-app) for the order of events. The [evidence section](#evidence-and-limits) identifies the exact inputs.

**The mode is the first thing to establish when debugging a match.** Team deathmatch and elimination share `TD` and `GRais`, then diverge when an actor dies. Free-for-all reuses a `grAI` actor. Melee has a separate `dai` controller and health record. A character name or an animated shot cannot establish the active damage or respawn path.

## System index

Four areas contain 14 systems, 37 subsystems and 95 narrower groups. Each of the 745 recovered type records has one primary location. The boundaries are an analytical grouping. A component may participate in several paths. The counts include compiler helpers, samples and support packages.

| Area | System | Subsystems | Types | Methods | Fields |
| --- | --- | --- | ---: | ---: | ---: |
| Application and menus | [01 · Platform and saved state](#01-platform-and-saved-state) | Android and device access, Shared configuration, Data and bootstrap helpers | 30 | 180 | 184 |
| Application and menus | [02 · Front end and services](#02-front-end-and-services) | Menu and profile, Account and announcements | 57 | 340 | 361 |
| Application and menus | [03 · Inventory and loadouts](#03-inventory-and-loadouts) | Item definitions, Browsing and progression, In-match equipment | 41 | 243 | 381 |
| Match and world | [04 · Scenes and world interaction](#04-scenes-and-world-interaction) | Scene transitions, Space and traversal | 44 | 164 | 129 |
| Match and world | [05 · Match rules and spawning](#05-match-rules-and-spawning) | Session configuration, Mapped rosters, Other selector families | 80 | 496 | 626 |
| Match and world | [06 · Score and round results](#06-score-and-round-results) | Recording and display, Time and exit | 27 | 125 | 231 |
| Players and combat | [07 · Controls, movement and view](#07-controls-movement-and-view) | Input and controls, Character motion, View and feel | 46 | 250 | 453 |
| Players and combat | [08 · Bot decisions and navigation](#08-bot-decisions-and-navigation) | Team perception and actions, Free-for-all and melee, Special encounters, Additional agent families | 101 | 689 | 919 |
| Players and combat | [09 · Weapons and ammunition](#09-weapons-and-ammunition) | Firearm controllers, Melee and abilities, Thrown and special weapons | 80 | 516 | 649 |
| Players and combat | [10 · Hit detection and damage](#10-hit-detection-and-damage) | Shared attack resolution, Family-specific receivers | 19 | 79 | 111 |
| Players and combat | [11 · Health, death and respawn](#11-health-death-and-respawn) | Human player, Bot lifetimes | 22 | 109 | 184 |
| Feedback and shared components | [12 · HUD, animation and sound](#12-hud-animation-and-sound) | HUD and overlays, Character presentation, Sound playback | 30 | 132 | 172 |
| Feedback and shared components | [13 · Rendering and visual effects](#13-rendering-and-visual-effects) | Effects, Scene rendering and quality | 40 | 228 | 170 |
| Feedback and shared components | [14 · Shared UI, tools and unresolved types](#14-shared-ui-tools-and-unresolved-types) | Reusable UI, Utilities and examples, Unresolved ownership | 128 | 643 | 508 |

## Which controller runs?

`moskket.Start` uses `stt.sa` to enable components. The saved `type` preference selects a team. `GRais.type` records a bot decision state. Keep all three separate. The four mapped selector values share three distinct character registries. Descriptions for the other values are provisional.

| Selector | Role | Enabled types in reviewed prefix | What is established |
| ---: | --- | --- | --- |
| 1 | Team deathmatch | `TD + tdhps` | A new bot replaces the removed one. The team binder reuses the spawn slot. The roster contains 10 GR and 10 BL templates. |
| 7 | Team elimination | `TD + tdhps` | The same controllers run with the elimination flag. Removal reduces survivors. The manager can reset the roster for another round. |
| 8 | Free-for-all | `GR + grhp` | 24 character templates. grAI owns roaming and bot life state. The actor can be repositioned and reused by oves. |
| 4 | Melee | `dz + tdhps` | 14 + 13 character templates. dai owns pursuit and the fuset return. AIHPs stores melee health. |
| 0 | Transformation systems | `sdf + mos + ctte` | Transformation and supply calls are present. The exact roster and all objectives remain open. |
| 2 | Trigger and progress systems | `ttl + ttl_ce + tlss` | Trigger and collision callbacks reach ttl. The actor family and exact objective are unresolved. |
| 5 | Staged encounters | `TZ + tzhp` | Timed routines, boss and challenge actors are connected. No complete actor-to-wave mapping has been established. |
| 6 | ZJ events | `ZJ` | Countdown, placement and trigger branches exist. zuai.Update reaches ZJ.se. Full victory conditions remain open. |
| 9 | Partial activation | `tdhps` | Only the player health component is enabled in the reviewed prefix. The rest of the mode is unresolved. |
| 3 | No reviewed prefix | Unknown | The activation table has no entry for 3. Its absence from that subset cannot establish an unsupported mode. |

The 186 ordered activation rows cover nine values. The prefixes for 1 and 7 enable the same components. Check the separate `jm` branch. In the archived registry data, TD, GR and dz each occur in the same 37 scene files. The three character registries contain 20, 24 and 27 distinct templates respectively. Fourteen display names occur in all three, yet no two registries share an exact character identity when joined by serialized file and path ID in the same bundle.

## Reading the hierarchy

Each numbered system contains subsystem headings. Each table row names a smaller responsibility, the types to inspect and what is known. To reach member level, follow a declaration link, then inspect its fields, methods and any generated iterator. A coroutine's later work normally appears in a separate `MoveNext` body. The table assigns those helpers to the enclosing type.

| Label | Interpretation |
| --- | --- |
| Prior replay | Earlier repository studies exercised branches with simulated engine inputs. This pass checked code and records only. |
| Static calls | A direct call or branch supports the main link. Actual use depends on conditions and Unity scheduling. |
| Wiring | The archived mode or component records support the main relationship, often alongside static calls. |
| Declarations | Names, types, fields and method declarations establish a capability. Activation is unresolved. |
| Tentative | This is a tentative grouping or an unresolved helper. Click its name for what is actually present. |

Labels describe the principal relationship in each row. A script’s presence establishes neither menu availability nor a live attachment. The supporting replay and wiring details are linked at the end.

## 01 Platform and saved state

Device integration, startup helpers and preferences support many screens. The first Android activity and the complete launch order are outside the recovered game scripts.

Start with [`seu`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L193010) · [`HideAndroidButtons`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L179620) · [`GyroscopeControl`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L202449)

### Android and device access

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| System UI and focus | `HideAndroidButtons`, `cang`, `jies` | Static calls | HideAndroidButtons uses Android Java calls. The cursor helpers also include desktop behavior. |
| Camera and motion sensors | `AR`, `she`, `GyroscopeControl` | Static calls | AR reaches WebCamTexture.Play. GyroscopeControl exposes calibration and rotation methods. Their presence cannot establish which hardware options are on. |
| Local identifiers and files | `ini`, `misce`, `MIS` | Static calls | MIS has file-writing methods and request continuations. Device identifiers and file paths are referenced. Transmission and successful requests remain unverified. |

### Shared configuration

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Frame cap and saved controls | `seu`, `shui` | Static calls | seu.fpse reaches the target frame rate setter and integer preferences. lingmin writes numeric settings. seu.jifen opens the score display through lists.shua. |
| Adjustment panel | `xius`, `xiuss`, `edititem` | Static calls | xius declares speed and jump controls and references FP_Controller and tdhps. edititem calls its size controls. Menu access is unresolved. |
| Clock and display readouts | `timee`, `FPS`, `fps` | Static calls | timee changes the time scale. fps reads preferences and changes camera FOV. FPS is a separate display class. |

### Data and bootstrap helpers

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Small state and time helpers | `autos`, `zons`, `statica` | Declarations | autos, zons and statica have small or ambiguous roles. PlayerPrefs itself is a shared engine API accessed from many types. |
| Asset and video entry points | `LoadAssetBundle`, `Test`, `shou` | Static calls | Test references a file-based asset loader and async scene loading. shou reads video time and calls the older level loader. Neither establishes the app entry point. |

## 02 Front end and services

The lobby links panels, player appearance, item lists and match selection. Request code is present even in this offline build. Its presence alone cannot establish working online services.

Start with [`newMainUI`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L199270) · [`uis`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L194517) · [`logins`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L191350)

### Menu and profile

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Panel switching and room controls | `newMainUI`, `uis`, `manui`, `pubui`, `switeui1` | Static calls | newMainUI.Start calls switchUI. That method reaches switchType, lodinPlayerIcon and the two item refresh paths. uis also calls back into the menu. |
| Role, icon and character selection | `role`, `jueit`, `mans`, `items`, `tans` | Static calls | newMainUI.lodinPlayerIcon calls role.set. That method reads a saved selection and sets the material texture. jueit.hzuang writes a preference. |
| Model preview and rotation | `RotateControl`, `test`, `hzuan`, `zhuanti`, `AutoRotation` | Tentative | Touch or mouse rotation and model fields suggest a preview. The specific screen remains open. |

### Account and announcements

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Login UI and connection checks | `logins`, `pins`, `下机` | Static calls | logins.Start tests reachability, reads and writes preferences, and calls uis.sa1. A login requirement remains unverified. |
| News, images and links | `gethuos`, `gos`, `shuffling`, `urlimgs`, `wwwimg` | Static calls | gos, gethuos and image routines include request or link operations. shuffling declares paging and timing controls. |
| Social panel and text | `site`, `siteui`, `liao`, `liaot`, `EmojiText.EmojiInfo`, `EmojiText` | Static calls | siteui contains chat scroll and send routines. The panel reads and writes preferences. EmojiText formats glyphs. Delivery remains unknown. |
| Request and image helpers | `geturl`, `url`, `urlimg`, `网络` | Static calls | geturl and 网络 contain WWW calls. url and urlimg are data or helper candidates. No endpoint was contacted. |

## 03 Inventory and loadouts

Item data, menu selection and in-match equipment have different owners. A price, fire rate or damage value in a row is only one input to the gameplay code.

Start with [`itejson`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L198520) · [`bbg`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L186481) · [`bens`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L186670)

### Item definitions

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| JSON reader and stat tables | `itejson`, `itejsons`, `jsonT`, `Info`, `deswens` | Static calls | itejson.Awake calls JsonMapper.ToObject and reads JSON fields. The class declares ammo, capacity, damage and rate arrays. deswens.add reads item data. |
| Alternate item schemas | `saad`, `TestDataItem`, `Root`, `itep`, `itess`, `ListGoods` | Declarations | Multiple records contain weapon names, categories, prices or ammo. Schema declarations do not identify the source of every equipped value. |

### Browsing and progression

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Grid cells and purchases | `DemoCell`, `ContactInfo`, `RecyclableScrollerDemo`, `itemli`, `itemss`, `itemui` | Static calls | DemoCell.ButtonListener can reach purchase, itemss.scc and newMainUI.bgui. Both purchase and itemss.scc write local preferences. The DemoCell name alone would hide this link. |
| Equipment cards and display slots | `Itemid`, `ben`, `iten`, `ssup` | Static calls | ben, iten and ssup use preferences. The item cards expose images, text, prices and categories. |
| Progression and reward draws | `dengji`, `chou`, `goumai` | Static calls | dengji, chou and goumai use saved values. chou also has a random selection path. goumai contains request routines. No actual purchase was tested. |

### In-match equipment

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Load, show and swap equipment | `bbg`, `bens`, `fes` | Static calls | bbg.chu reads JSON and loads resources. It calls bens visibility methods. The rell continuation can also call bens.saa. fes.PlayerTransform is used by TD. |
| Active weapon state and ammo | `wusile`, `yinyong`, `diuqiang` | Static calls | wusile bridges weapon fields, animation and liudan. diuqiang applies a Rigidbody force. The exact pickup and discard rules need a live check. |
| Bot firearm data and mounts | `iteme`, `ite3p` | Static calls | iteme declares interval, sound, magazine and damage. ite3p plays melee audio. Team firearm groups and player inventory rows have different evidence. |

## 04 Scenes and world interaction

A menu selection, a scene file and a reachable map are three different facts. The original archive supports 37 shared manager scenes. It does not resolve every menu label.

Start with [`MapItem`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L180917) · [`logse`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L191508) · [`jiance`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L189636)

### Scene transitions

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Map choice and loading screen | `MapItem`, `logse`, `mains` | Wiring | MapItem.click writes strings and requests a scene load. logse.Start reads a saved string. Its LoadScene continuation requests an asynchronous load. mains also calls TDs.pus. |
| Other scene transitions | `logss`, `mailog`, `stts`, `tiaoss` | Static calls | Separate load sites use SceneManager or the older Application.LoadLevel. A load site alone does not identify a destination. |

### Space and traversal

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Player placement and recovery | `bugce`, `chuans`, `chuansong`, `zhuiluo` | Static calls | Trigger code references movement and colliders. zhuiluo.OnTriggerStay reaches tlss.hus, which writes a transform. The exact world positions are unknown. |
| Volumes, pickups and hazards | `jiance`, `buji`, `nos`, `zhifu`, `cesss` | Static calls | jiance has trigger callbacks and a deferred player response. buji.OnTriggerEnter reaches at4.mas. Which maps attach these volumes is open. |
| Nearby and interactive objects | `ghuan`, `guice`, `boli`, `boliposui`, `carr`, `cart`, `cer`, `men`, `cre` | Tentative | Distance checks, colliders, object activation, glass and vehicle-like names are clues. Exact map mechanics and placement remain unresolved. |
| Target transforms and path helpers | `Target`, `Targets`, `flstt`, `hen`, `lookcame`, `looke`, `lookplayer`, `looks`, `lookss`, `lookz`, `ovees`, `sliss` | Tentative | Several helpers rotate toward an object, adjust scale or compute direction. The active camera or character attachment is usually unknown. |

## 05 Match rules and spawning

The selector chooses a family of managers. Team deathmatch and elimination share TD, while melee and free-for-all have separate rosters and spawn routines.

Start with [`moskket`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L192384) · [`TD`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L183385) · [`GR`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L179228) · [`dz`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L197664)

### Session configuration

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Mode routing and team size | `stt`, `moskket`, `TDs` | Wiring | moskket.Start reads stt.sa and switches components. TDs.pus writes preferences for sides and sizes. The selected team and the bot decision state are separate from the mode. |
| Other manager candidates | `BP`, `JM`, `KNIFE`, `SetC4` | Declarations | BP and JM declare AddAI and team arrays. KNIFE contains a scene transition. SetC4 has timer callbacks. None of these names proves a playable bomb mode. |

### Mapped rosters

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Team start, binding and round reset | `TD` | Prior replay | TD.Start finds spawn tags. chus chooses characters and calls grss or blss. The same binders serve grup and blup after a team death. TD.Update separately decides when to end the round. |
| Free-for-all roster | `GR` | Wiring | GR.rl contains 24 character references. The grAI retirement continuation calls GR.setRls. One additional grAI record lies outside that registry. |
| Melee teams | `dz` | Wiring | dz.Start reaches chus and chusa. Its 14 plus 13 character references are separate from four knife arrays and their animation labels. |

### Other selector families

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Selector 0 and transformations | `mos`, `ctte`, `sdf`, `EnemyTypes`, `diao`, `naoss`, `YOULING` | Wiring | The reviewed prefix enables mos, ctte and sdf. mos has transformation and supply routines. sfais.zhuan calls mos.zhuansheng. The full spawning path is unresolved. |
| Selector 2 and trigger progress | `ttl`, `ttl_ce`, `ttl_wen`, `tlss` | Static calls | ttl_ce handles collisions and triggers through ttl.ove and ttl.yls. tlss manages collider and placement state. No roster is established. |
| Selector 5 and staged encounters | `TZ`, `Tsa`, `bosse`, `tztims` | Static calls | TZ has 29 numbered routines. Several reach Tsa.sas, ts19 reaches tztims.star and bosd reaches bosse.ts. This does not count actual playable waves. |
| Selector 6 and ZJ events | `ZJ`, `pens`, `pensd`, `zjchuan` | Static calls | ZJ.Start calls chus. The countdown reaches zai. zuai.Update calls ZJ.se. Other triggers reference ZJ. Actor counts and win rules are incomplete. |

## 06 Score and round results

Team points, individual statistics, the visible score panel and round transitions occur at different times. Inspect all four when diagnosing an unexpected score.

Start with [`lists`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L198735) · [`slisse`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L200495) · [`sli`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L200474)

### Recording and display

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Roster statistics and scoreboard | `lists`, `slisse`, `listsE` | Prior replay | TD.chus calls lists.add. The AIHP retirement routine updates statistics using saved indices. seu.jifen calls lists.shua, which reaches slisse.ts. |
| Kill notices and counters | `martk`, `killse`, `kilui`, `kisui`, `kisuic`, `killui`, `sli` | Static calls | AIHP.tus, dai.tus and the grAI retirement routine each reach sli.ws1. martk and kisui expose additional kill feedback. A notice alone cannot prove who dealt damage. |
| Team summaries and count displays | `fet`, `ctss`, `daojishi`, `jishiq` | Tentative | fet and daojishi contain two sets of team counters and UI fields. Their exact assignment to scenes remains unresolved. |

### Time and exit

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Round clocks and end panels | `TestTimeBegin`, `fenst`, `fens`, `jie` | Static calls | TestTimeBegin exposes CountDown. fenst.zu, fens.ups and jie.fe request scene changes. Each manager also owns its own end conditions. |

## 07 Controls, movement and view

Touch widgets feed FP_Input. The character controller, camera and weapon scripts read different parts of that input, sometimes in different update loops.

Start with [`FP_Input`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L180046) · [`FP_Controller`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L179873) · [`FP_CameraLook`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L179745)

### Input and controls

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Touch events and input state | `FP_Input`, `Inputs`, `FP_Button`, `FP_Joystick`, `AlphaControll`, `FP_Lookpad`, `Fpss` | Static calls | FP_Joystick handles pointer events. FP_Input.MoveInput reads the joystick coordinates. Inputs holds the touch bindings. Look and fire use separate accessors. |
| Action controls and view switching | `keys`, `ajcz`, `FP_FastTurn`, `tktt` | Static calls | keys links player movement, weapon view and health fields. ajcz references firearm and knife arrays. FP_FastTurn declares left and right turns. |

### Character motion

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Movement, jumping and clearance | `FP_Controller`, `jisu`, `jumpee`, `tiao`, `tiaosj`, `bians` | Static calls | FP_Controller.Update reads movement, crouch, jump and run. Both Update and FixedUpdate can call CharacterController.Move. CanStand uses a sphere cast. CanSlide reads velocity. |
| Walking sounds and landing | `Footsteps`, `FP_FootSteps`, `HeadBob` | Static calls | FP_CameraLook.FixedUpdate calls FP_FootSteps playback and reset routines. Footsteps holds surface tags and clips. HeadBob stores view-motion settings. |

### View and feel

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| First-person look and aim | `FP_CameraLook`, `FPSCamera`, `ArmedWeapon`, `Sway`, `dous` | Static calls | FP_CameraLook.Update reads gyro, look, jump and shot input. It changes transforms. Sway and ArmedWeapon hold separate gun motion controls. |
| Other camera rigs | `SmoothCameraOrbit`, `MoveCamera`, `CameraRotate`, `ZPosition`, `viewzn`, `ceyao` | Tentative | Orbit, mouse pan, finger rotation, depth and view boundaries are present. The current gameplay camera cannot be inferred from a class name. |
| Alternative movement package | `FPCtrl`, `MLook`, `CurveCtrlBob`, `FOVZoom`, `LerpCtrlBob` | Declarations | UnitySA includes a second controller, mouse look, FOV and bob utilities. Its existence does not establish that it drives the offline player. |

## 08 Bot decisions and navigation

Start with the mode and roster. Team AI divides sensing, steering, aiming and acting between components. Free-for-all and melee use other controllers.

Start with [`fdis`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L197777) · [`GRais`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L179461) · [`grAI`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L198205) · [`dai`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L197416)

### Team perception and actions

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Sight, target choice and retained aim | `fdis`, `cess` | Prior replay | fdis.Updates reaches cha and CanSeePlayer1. Raycasts update sight evidence. cess.Update can still aim at a retained target. The player check depends on side assignment. |
| Patrol, combat, firing and reload | `GRais` | Prior replay | GRais.Updates chooses between movement, combat and reset logic. lus sets a destination. fds reaches goji1. Shot and reload routines continue after waits. A waypoint encounter can leave the controller unable to resume patrol. |

### Free-for-all and melee

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Independent target search and roaming | `grAI`, `enemys_gr`, `jiaodu` | Wiring | grAI.Update checks paths and calls raw for visibility. NewDestination samples the NavMesh and submits a point. jiaodu handles directional animation. Sampling cannot prove path completion. |
| Melee pursuit and contact | `dai` | Wiring | dai.zhuan branches to killzhu or killai. The two attack routines use separate continuations and audio. fuset can reposition the actor. It does not use GRais firing. |

### Special encounters

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Transformation and combat candidates | `sfai`, `sfais`, `EnemyTypess`, `killt`, `sbot`, `EnemyType` | Static calls | sfais reaches mos. sfai and sbot have distinct sight and movement logic. Some team prefabs include disabled sbot components. An attachment alone cannot choose the active controller. |
| Boss, challenge and ZJ actors | `AI_taitan`, `TAI`, `TZboom`, `zuai`, `bltz` | Static calls | AI_taitan calls TZ.sheng and zuai calls ZJ.se. TAI and TZboom carry challenge references. The full per-scene roster assignments remain open. |
| Ambient agents | `chickenAI` | Wiring | chickenAI has movement, idle, damage and destination methods. Both main player hit routines can call its hit method. The archive records 30 enabled components. |

### Additional agent families

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Other shooters and pursuers | `AIBehaviour`, `GRai`, `bot1`, `cte`, `fai`, `geren`, `tsui`, `ctee` | Tentative | GRai is a third spelling with its own grget path. Other controllers have navigation or fire methods. The selected archive found no component records for these types in its decoded subset. |
| Other melee and boss candidates | `EnemyTypesd`, `knidot`, `lvbot`, `tbot` | Tentative | knidot, lvbot and tbot expose separate pursuit or attack behavior. No matching decoded attachment is established for these families in the selected catalog. |
| Followers and steering helpers | `gensui`, `fesd`, `guis` | Static calls | gensui, fesd and guis call NavMeshAgent.SetDestination. A destination request alone gives no path, speed or arrival guarantee. |

## 09 Weapons and ammunition

Separate an attack request from the hit test. Firearm timing, ammo, reload and effects can proceed without a successful change to the target’s health.

Start with [`as1`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L185630) · [`as3`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L186094) · [`knif`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L190736)

### Firearm controllers

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Primary shot and cooldown paths | `as1` | Static calls | as1.Update can run the mobile pes or desktop pcs path. pes checks FP_Input.Shoot. tkee calls fire.kus. shee can call fire.tus or fire.liu. Several reload continuations control animation. |
| Alternative fire and reload routines | `as3`, `as4`, `arch`, `autoce` | Static calls | as3.kiee reaches fire.tus. as4 and arch have separate update and reload logic. Exact weapon names for individual scripts require prefab evidence. |
| Examples and auxiliary state | `WeaponExample`, `NanoMedicalGun` | Declarations | WeaponExample declares ammo, reload and shot feedback. NanoMedicalGun holds equipment toggles. Neither name establishes an active weapon preset. |

### Melee and abilities

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Knife attacks and timed strikes | `knif`, `kniFS`, `knif4`, `Ghostbladek`, `knifeFX` | Static calls | knif.attack invokes knifeFX and ttt. knif.ttt and kniFS.ttt reach fire.kus. knif4 has a separate raycast. Ghostbladek is another action path. |
| Mode-specific actions and healing | `twe`, `vipk`, `medical`, `vips`, `vipsked`, `diyuvip`, `yxkill1`, `yxkill2` | Static calls | medical, twe and vipk expose separate attack or healing logic. Their contact checks can use Physics.Raycast. Mode availability and all effect rules require confirmation. |

### Thrown and special weapons

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Launcher and grenade controls | `liudan`, `at4`, `boom`, `boomee`, `fires`, `titanpao` | Static calls | liudan reads an action input. buji can reach at4.mas. Several separate effects handle triggers, timers and destruction. No common projectile controller was established. |
| Projectile contacts and area checks | `bome`, `architem`, `hlh`, `tboom`, `zhuan` | Static calls | bome has its own sight checks. architem and hlh can route contacts to aiges. tboom reaches the player feedback path. These effects need separate damage attribution. |

## 10 Hit detection and damage

A player shot can reach different receivers based on the contact. Team bot fire uses a separate pair of damage paths. A muzzle flash or a reaction can occur without an HP debit.

Start with [`fire`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L188623) · [`aiges`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L196575) · [`grsethp`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L198360)

### Shared attack resolution

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Rays, projectile force and routing | `fire`, `shee` | Static calls | fire.kus and fire.tus both use camera rays and Physics.Raycast. Both can call aiges, grsethp, dhp, shead, thps, tzais and chickenAI handlers. fire.liu applies force. shee is a separate class. |
| Team hitboxes and health forwarding | `aiges`, `pnst` | Prior replay | aiges.hit calls AIHP.hit for reaction. aiges.hps writes health separately. The reviewed team presets distinguish two hitbox multipliers. AIHP.hit also calls pnst.tt. |

### Family-specific receivers

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Free-for-all and melee hitboxes | `grsethp`, `dhp` | Wiring | grsethp points to grAI. dhp points to AIHPs. The player fire dispatcher can reach both. Their owners use different life state. |
| Special and alternate receivers | `shead`, `thps`, `tzais`, `grget`, `NPC_Attacked` | Static calls | shead, thps and tzais cover other targets. tzais.sho calls TZhps.hit. grget links to GRai. NPC_Attacked exposes a trigger-based response. |
| Other reactions and collision effects | `cxk`, `mabaoguo`, `hse`, `sove`, `sshp`, `hpss` | Tentative | These helpers use contact, visual, audio or health-related fields. Their exact effect on scored damage is incomplete. |

## 11 Health, death and respawn

Lethal health, displayed death, movement stop, removal, replacement and round completion are separate events. The owner depends on the actor and match rules.

Start with [`AIHP`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L178895) · [`tdhps`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L193631) · [`yhps`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L195252)

### Human player

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Team health and player return | `tdhps`, `yhps` | Wiring | tdhps is enabled in several selectors. Its shang method controls feedback. yhps has HP, revive, camera and actor-list state. TD.runse reaches yhps.ce. The exact human death sequence remains open. |
| Free-for-all and challenge health | `grhp`, `tzhp`, `Thp` | Static calls | grhp.fuse can move the player and call bens.saa and gose.play. tzhp has a separate transform-restoring continuation. Thp is another health class with unresolved assignment. |

### Bot lifetimes

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Team death and retirement | `AIHP` | Prior replay | AIHP.Update checks health and over. It calls zes, starts the death presentation and schedules s1. GRais independently stops navigation. After the wait, TD replaces a bot or counts a survivor down. |
| Other health owners | `AIHPs`, `TZhps` | Wiring | AIHPs holds floating-point melee health. dai owns the update and return behavior. TZhps has a separate hit reaction. Free-for-all stores bot HP and reactivation inside grAI. |
| Additional health and return state | `daop`, `duhp`, `fuhuo`, `hp`, `cien`, `faii` | Tentative | hp, duhp, cien and related classes hold separate state. fuhuo uses random selection. Mode-specific admission and retirement behavior remain unresolved. |

## 12 HUD, animation and sound

The player and bots use overlapping presentation components. A visible animation, a sound and a registered hit have different owners and should be observed separately.

Start with [`we3p`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L194882) · [`qanimayor`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L192532) · [`gose`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L198057)

### HUD and overlays

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| World labels and indicators | `uigest`, `ui3d`, `UI_FollowObj`, `shang`, `trak`, `yu` | Static calls | World-to-screen conversions position labels and indicators. yu also tests viewport coordinates. |
| Health and progress displays | `HealthBar`, `LookAtCamera`, `texts`, `tise` | Declarations | HealthBar and LookAtCamera expose current and target values. Display values do not identify the authoritative HP field. |
| Movable screen controls | `DragUI`, `DragUIs`, `sou1`, `soui`, `getui` | Static calls | Pointer and drag handlers move UI elements. Assignment to a specific HUD or customization page needs scene data. |

### Character presentation

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Third-person animation and rig | `we3p`, `qanimayor`, `qiangxian`, `plent`, `que` | Static calls | we3p has trigger, reload and inverse-kinematics callbacks. qanimayor switches animation controllers. qiangxian.gs1 triggers an animation from firearm paths. |
| Color changes and material feedback | `AIclo`, `clor`, `tbs`, `tt`, `ziss` | Static calls | AIclo, clor and tbs store renderer or material state. Color and texture changes alone do not establish damage immunity. |

### Sound playback

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Action and event audio | `audios`, `audioss`, `gose` | Static calls | gose.play and audioss.play use one-shot audio. Other sound calls occur inside controllers, weapon routines and animation continuations. |

## 13 Rendering and visual effects

Rendering includes impact decals, transient effects, water and detail controls. These libraries can be present without being used on a particular map.

Start with [`CFX_SpawnSystem`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L181667) · [`huazhi`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L189136) · [`LODSwitcher`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L195874)

### Effects

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Impacts, sparks and cleanup | `Buttonss`, `EffectSelfDestruct`, `CFX_AutoDestructShuriken`, `CFX_LightIntensityFade`, `WFX_BulletHoleDecal`, `WFX_LightFlicker`, `WFX_ParticleMeshBillboard`, `CFX_SpawnSystem`, `huoguang`, `huohua`, `SparksExecutioner`, `des` | Static calls | CFX_SpawnSystem exposes preload and pooling routines. Other scripts handle particle life, decal fading, muzzle light and cleanup. |
| Decals, trails and lightning | `CandidateFilter`, `InfoBubble`, `RuntimeDecalCombiner`, `trail_test`, `LightningBoltAnimationMode`, `LightningBoltScript` | Static calls | RuntimeDecalCombiner merges meshes. LightningBoltScript updates a line renderer. Several of these classes have demonstration roles. |

### Scene rendering and quality

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Water surfaces and reflection | `WaterScroll`, `Water.WaterMode`, `Water`, `Displace`, `GerstnerDisplace`, `MeshContainer`, `PlanarReflection`, `SpecularLighting`, `WaterQuality`, `WaterBase`, `WaterTile` | Static calls | Firstpass contains water rendering, reflection cameras, mesh storage and lighting. WaterScroll changes material texture offsets. |
| Quality and level of detail | `huazhi`, `LODMaker`, `LODSwitcher`, `CombineOpMesh`, `Resolution` | Static calls | huazhi calls QualitySettings.SetQualityLevel. LODMaker builds meshes. LODSwitcher computes a display level. Active device settings and performance are unknown. |

## 14 Shared UI, tools and unresolved types

Reusable packages, demonstrations and uncertain scripts are kept visible so the inventory is complete without inflating the list of confirmed gameplay systems.

Start with [`LoopScrollView`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L179685) · [`RecyclableScrollRect`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L204546) · [`FBXExporter`](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L204920)

### Reusable UI

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Lists, grids and cell pooling | `LoopScrollView`, `UIExtension`, `ScrollBehaviour`, `UIHorizontal.UpdateListItemEvent`, `UIHorizontal`, `fan`, `ICustomGridItem<T>`, `MyLoopList<DataType, ItemType>`, `ScrollGridCell`, `ScrollGridHorizontal`, `ScrollGridHorizontalTest`, `ScrollGridVertical`, `ScrollGridVerticalTest` | Declarations | Multiple grid and scroll frameworks exist. uis declares ScrollGridVerticalTest references. A Test suffix does not prove a class is unused. |
| Circular lists, pages and slides | `ExpandCircularScrollView.ExpandInfo`, `ExpandCircularScrollView`, `ExpandTipsCircularScrollView`, `FlipPageCircularScrollView`, `UIUtils`, `e_Direction`, `UICircularScrollView.CellInfo`, `UICircularScrollView`, `Slideshow.MovementType`, `Slideshow.MoveDir`, `Slideshow.SlideshowEvent`, `Slideshow` | Declarations | Reusable cells, expand and drag behavior, page switching and slideshow events. |
| Recycling and data sources | `ICell`, `IRecyclableScrollRectDataSource`, `RecyclableScrollRect.DirectionType`, `RecyclableScrollRect`, `HorizontalRecyclingSystem`, `RecyclingSystem`, `VerticalRecyclingSystem` | Declarations | Interfaces, reusable cell layout and horizontal or vertical recycling. Compiler-generated closures are nested with their owners. |

### Utilities and examples

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Geometry and numeric helpers | `FloatExtensions`, `GameObjectExtensions`, `MeshExtensions`, `RectExtensions`, `Texture2DExtensions`, `TransformExtensions`, `Vector3Extensions`, `Vector2Extensions` | Declarations | OrbCreation extensions implement common vector, mesh, transform and texture operations. |
| Export, captures and scene gizmos | `ExportIPAHelper`, `tu2d`, `ImageExporterController`, `FBXExporter`, `FBXUnityMaterialGetter`, `FBXUnityMeshGetter`, `CameraGizmoListener`, `CameraMovement`, `GizmoComponent`, `SceneGizmoController`, `ComponentClickedEvent`, `SceneGizmoRenderer` | Declarations | FBX helpers, capture routines and runtime gizmos exist as scripts. There is no verified in-game editor. |
| Demonstrations and tests | `Painting`, `WFX_Demo`, `WFX_Demo_DeleteAfterDelay`, `WFX_Demo_RandomDir`, `WFX_Demo_Wall`, `FireFirework`, `TestInput`, `SimpleLODClickObject`, `SimpleLODDemo`, `SimpleLODDemoCamera`, `SimpleLODShowInfo`, `SimpleLODTredMill`, `TestLoopScrollView`, `UIListTest`, `test1`, `TestOtherScrollTypeDemo`, `TestScrollDemo`, `AdvancedBulletHoles`, `BasicBulletHoles`, `BezierUtil`, `LineUtil`, `PathAgent`, `ProxyRegister`, `Sinoid` | Declarations | Demonstrations cover effects, mesh detail, scroll lists and path drawing. PathAgent belongs to a decal demonstration namespace. |
| Platform and build support | `ToolControlTaskBar`, `DecryptReferenceType`, `MessUpReferenceType`, `DoNotMakeClassUnDecompileAbleAttribute`, `DoNotObfuscateClassAttribute`, `DoNotObfuscateMethodBodyAttribute`, `DoNotRenameAttribute`, `DoNotUseClassForFakeCodeAttribute` | Declarations | Desktop taskbar helpers and build-related attributes are present. Their inclusion does not establish Android execution. |
| Module records and compiler data | `<Module>`, `<PrivateImplementationDetails>.__StaticArrayInitTypeSize=12`, `<PrivateImplementationDetails>.__StaticArrayInitTypeSize=24`, `<PrivateImplementationDetails>.__StaticArrayInitTypeSize=76`, `<PrivateImplementationDetails>`, `<Module>` | Declarations | Two module markers and compiler data have no separate gameplay role. Other compiler-generated classes are nested under the type that declares them. |

### Unresolved ownership

| Responsibility | Types | Evidence | Detail |
| --- | --- | --- | --- |
| Small or ambiguous helpers | `ui`, `shoubi`, `tongsi`, `tool1`, `tts`, `wens`, `cc`, `AI3P`, `ccxks`, `ceyan`, `chus`, `play`, `qus`, `runs`, `teshu`, `yao`, `ShXk`, `getss`, `pvza`, `sec`, `sfaiss`, `what` | Tentative | The declarations do not give enough context to assign each of these scripts to a specific mode, panel or actor. Their members remain searchable. |

## Eight paths through the app

Each step names an owner. Steps can communicate through stored values, callbacks and timers. Consecutive rows do not imply an unconditional direct call.

### 1 From the lobby to the first spawn

1. **Choose a room and side** · Static calls · `newMainUI`, `TDs`, `mains`  
   newMainUI.player and TDs.pus write saved integers. The size keys are bls and grs. The saved type selects the human side.
2. **Choose a map** · Wiring · `MapItem`, `logse`  
   MapItem.click writes strings and requests a scene. logse.Start reads scname. Its loader resumes in MoveNext and calls LoadSceneAsync. The exact Shanxi destination remains unknown.
3. **Enable the selected rules** · Wiring · `stt`, `moskket`  
   Scene activation is a Unity boundary. moskket.Start reads stt.sa. Values 1 and 7 both enable TD and tdhps. stt.jm separates team replacement from elimination.
4. **Choose actors and places** · Prior replay · `TD`, `lists`  
   TD.Start discovers gr_l and bl_l into grf and blf. chus selects from grs and bls. The latter hold character prefabs. Swapping these two pairs would confuse where a bot appears with what it looks like.
5. **Bind both sides** · Prior replay · `TD`, `GRais`, `fdis`, `AIHP`  
   grss assigns GR health, BL opposition and GRF patrol. blss reverses those and uses BLF. A saved type of zero places the player on BL. The GR sensor then checks the player.

### 2 From an inventory row to a held weapon

1. **Read the data** · Static calls · `itejson`, `jsonT`, `deswens`  
   itejson.Awake uses LitJson. It has separate arrays for ammo, maximum ammo, damage and fire rate. The parser and the firing routine have different responsibilities.
2. **Show a cell** · Static calls · `newMainUI`, `uis`, `DemoCell`, `itemli`  
   newMainUI.shuac calls uis.loaditems. The menu also calls DemoCell.setDate. Both DemoCell and itemli reference Resources.Load.
3. **Save a selection** · Static calls · `DemoCell`, `itemss`  
   DemoCell.ButtonListener has branches to purchase and itemss.scc. Both contain PlayerPrefs writes. This proves local operations, without establishing the meaning of every key.
4. **Activate equipment** · Static calls · `bbg`, `bens`, `wusile`  
   bbg.chu reads JSON, loads resources and calls bens visibility routines. wusile.OnEnable handles presentation. The exact saved-key handoff to a particular prefab is still open.
5. **Separate bot equipment** · Declarations · `iteme`, `GRais`, `grAI`  
   Bots have a distinct firearm record and controller setup. Do not infer bot damage or cooldowns from a player inventory row.

### 3 From a touch to movement and aim

1. **Receive a gesture** · Static calls · `FP_Joystick`, `FP_Lookpad`, `FP_Button`, `Inputs`  
   Joystick pointer events update its state. The look pad stores drag input. Separate button fields represent shooting, crouching, jumping and reloading.
2. **Read movement** · Static calls · `FP_Input`, `FP_Controller`  
   FP_Controller.Update reads FP_Input.MoveInput, Run, Jump and Crouch. MoveInput reads joystick coordinates. Calls point from the consumer to the input provider.
3. **Apply movement** · Static calls · `FP_Controller`  
   Update and FixedUpdate both reach CharacterController.Move. CanStand uses a sphere cast and CanSlide reads velocity. A frame trace would show which paths run together.
4. **Update the view** · Static calls · `FP_CameraLook`, `GyroscopeControl`  
   FP_CameraLook.Update reads look and shot deltas as well as gyro state. The class has separate LookSensitivity and ShootSensitivity fields.
5. **Play steps** · Static calls · `FP_CameraLook`, `FP_FootSteps`, `Footsteps`  
   FP_CameraLook.FixedUpdate reaches the footstep player and its reset routine. Walking sound is one way to check whether the view and motion updates agree.

### 4 From a player shot to bot health

1. **Request a shot** · Static calls · `FP_Input`, `as1`  
   as1.Update can run pes, which reads FP_Input.Shoot. Its primary shot routines also read time and animation state. A button press alone does not establish a fired shot.
2. **Route the attack** · Static calls · `as1`, `as3`, `knif`, `fire`  
   as1.tkee calls fire.kus. as1.shee can call fire.tus or fire.liu. as3.kiee also reaches tus and knif.ttt reaches kus. A change to fire can affect multiple weapons.
3. **Resolve the contact** · Static calls · `fire`, `aiges`, `grsethp`, `dhp`, `tzais`  
   Both kus and tus have camera-ray and physics calls. Depending on their branches, both reference team, free-for-all, melee and other target handlers. liu has a separate force path.
4. **Process a team hit** · Prior replay · `aiges`, `AIHP`, `pnst`  
   The earlier team study found a reaction call through aiges.hit before the debit through aiges.hps. The studied child hitboxes use normal or sixfold damage according to tou. The preset layout was examined on the separate Softonic bundle.
5. **Check lethality** · Prior replay · `AIHP`  
   AIHP.Update checks HP and over in a later callback. A trigger animation is evidence of a reaction. Confirm the HP change and the score separately.

### 5 When a team bot sees an enemy

1. **Scan the opposing side** · Prior replay · `fdis`  
   The sensor requests scans about every 0.2 seconds. cha reaches CanSeePlayer1, which casts a ray. A successful bot or player sighting sets a different flag. An empty candidate list can retain old flags.
2. **Choose patrol or combat** · Prior replay · `GRais`  
   GRais requests a 0.1 second callback with a frame filter. In state 0, lus can submit a waypoint. Contact near arrival can enter state 1. During travel the bot can shoot while keeping its route.
3. **Check for stale aim** · Prior replay · `cess`, `GRais`  
   cess turns independently. On the player-checking side the state 1 exit needs both sight flags. Ordinary scans never wrote both in the earlier fixtures. The controller can keep requesting an attack after sight is lost.
4. **Select a victim** · Prior replay · `GRais`, `tdhps`, `AIHP`  
   goji1 selects kii1 for the player or kii2 for a bot. The continuations call kidd or kiddai. The replayed bot-to-bot guard expects 1 from an integer draw that only returns 0. A static call to AIHP.hit therefore does not guarantee a legal damage path.
5. **Finish or reload** · Prior replay · `GRais`, `iteme`  
   The shot continuation clears busy after waiting. In prior fixtures the reload condition allowed one more shot at zero ammo. These branch results do not measure how often a live match reaches them.

### 6 Team death, removal and respawn

1. **Admit the death and award the point** · Prior replay · `AIHP`, `TD`  
   On an eligible even frame, hp at or below zero and over clear allow AIHP.Update to call zes. The score uses the opposing sensor tag. The method then sets over and requests animation and presentation.
2. **Stop the moving actor** · Prior replay · `GRais`, `cess`  
   On a separate admitted decision, GRais.Updates disables the navigation agent and calls qin. The gap before that decision is distinct from the retirement timer. Physical displacement and root motion need device evidence.
3. **Save statistics and wait** · Prior replay · `AIHP.<s1>d__19`, `lists`  
   AIHP.s1 stores the roster index and updates individual statistics. Attribution 999 is treated specially. The continuation waits about three scaled seconds before requesting destruction.
4. **Replace in team deathmatch** · Prior replay · `TD`, `AIHP`  
   With jm false, the continuation calls TD.grup or TD.blup. Each draws another character and calls the matching binder. AIHP.id is a spawn slot. GRais.id is a roster index. Neither uniquely identifies a life.
5. **Retire in elimination** · Prior replay · `TD`  
   With jm true, decrement the corresponding survivor count. TD.Update can then request the round-ending path. There is no individual replacement on this branch.
6. **Keep the human separate** · Declarations · `tdhps`, `yhps`  
   The human path includes tdhps and yhps. A camera list, revive flag and health fields exist. The complete transition through human death, spectating and control return has not been established.

### 7 What changes outside team play

1. **Choose the free-for-all roster** · Wiring · `GR`, `grAI`, `enemys_gr`  
   Selector 8 enables GR and grhp. The GR registry contains 24 character references. A separate grAI component on level43 explains the 25th recovered record.
2. **Find a target and route** · Static calls · `grAI`, `jiaodu`  
   grAI.Update checks path state and calls raw for ray-based checks. NewDestination uses NavMesh.SamplePosition and SetDestination. The steering rules differ from team patrol markers.
3. **Reuse the free-for-all actor** · Wiring · `grsethp`, `grAI`, `GR`  
   grsethp forwards to grAI state. The oves continuation reaches GR.setRls and reinitializes health, placement and collider state on the same actor. A persistent object can represent a new life.
4. **Switch to melee** · Wiring · `dz`, `dai`, `AIHPs`  
   Selector 4 enables dz and tdhps. dz has 27 characters and four knife groups of 6, 5, 3 and 2 references. dai uses AIHPs, with floating-point HP.
5. **Follow the melee return** · Static calls · `dai`, `ite3p`  
   dai separates player and bot pursuit. Its attack continuations use ite3p audio. fuset handles a wait and reposition sequence. Sharing a model name grants no shared state or weapon contract.

### 8 From score to a new round

1. **Track separate counters** · Prior replay · `AIHP`, `lists`, `TD`  
   Team points are handled in zes. Individual kill and death indices are handled in the s1 retirement routine. In elimination the survivor change comes after the wait.
2. **Display statistics** · Static calls · `seu`, `lists`, `slisse`, `sli`  
   seu.jifen calls lists.shua, which calls slisse.ts. Separately, sli.ws1 is reached by AIHP.tus, dai.tus and the grAI return routine.
3. **Evaluate the end rule** · Prior replay · `TD`  
   The timed team branch has clock and 150-point checks. The two score conditions use different lock tests in earlier fixtures. Elimination evaluates exhausted survivor counts. These are requests to end a round.
4. **Clean up before the next spawn** · Prior replay · `TD`, `GRais`  
   The studied elimination path waits about four seconds, raises cleanup for about half a second, clears it and waits another half second before chus. A skipped decision can miss that interval. Actual timing remains open.
5. **Change scenes only on the relevant branch** · Static calls · `TD`, `GR`, `dz`, `TZ`  
   TD.jie and TD.jiesd contain scene loads. GR, dz and TZ have other load paths. A roster reset alone does not prove a scene reload or completed match.

## Evidence and limits

### Static verification

- This pass verified the full native library and generated declaration dump against both Git blob IDs and the manifest SHA-256 values. The method catalog and mode table also matched their Git blobs. The APK, full metadata binary and Unity bundle were not re-extracted here.
- The dump lists 42 assemblies and 4,593 type records. The app census covers `Assembly-CSharp` (indices 3848–4573, 726 types, 4,096 methods) and `Assembly-CSharp-firstpass` (4574–4592, 19 types, 98 methods). Totals are 4,194 declared methods, 5,078 fields including constants and compiler storage, and 578 properties. Of 745 type records, 472 are named types outside compiler support, 261 are iterator helpers, 6 are closures, 4 hold compiler data and 2 are module markers. The other 40 assemblies include the managed runtime, Unity modules, JSON support and decal packages.
- A bounded ARM32 control-flow walk started at each of 4,174 unique addressed methods. Twenty declarations lacked native addresses. The walk bounded each window by the next mapped address, followed local branches and recognized 68 relative switches. It stopped at return or transfer boundaries and two modeled exception helpers. The branch walk was checked against the archived catalog. Reusing that catalog for comparison is a consistency test on the same build.
- LLVM 19 decoded all 16,258 retained direct call or branch sites with named destinations. Of those sites, 1,666 target the two app assemblies, with 914 crossing type boundaries. Counting each generated iterator or closure with its containing type leaves 550 sites between different owners, spanning 189 directed owner pairs. Among the catalog subset, all 1,494 previously listed direct sites were recovered and bounded instruction counts agreed for all 1,194 methods.
- This is an inventory of possible direct transfers. It includes conditionally unreachable actions and tail branches. It omits unresolved destinations, reflection, event dispatch, string callbacks, data-only dependencies and other indirect execution. For example, `moskket` changes enabled state and may never directly invoke the controller callback that Unity schedules later.

### Questions for runtime checks

1. On the signed control, capture the exact map, selector, side, manager and controller when entering a match. Which of the candidate scripts are active?
2. For a team death, record the HP debit, `over` write, point, final agent motion, final transform motion, actor destruction, spawn slot and new actor identity in order. Compare a bot and the human.
3. At round end, distinguish a survivor decrement, a local roster reset and a scene change. Check the next round and re-entry.
4. In the original archive, link the 47 menu rows in level0 to actual scene targets. Levels 32–41 were missing in the older extract. Keep the separate Softonic package’s collider and marker counts out of the original scene inventory.

The owner reported playing a match on a signed control. No new phone run, host replay, game change, APK or install was produced in this review.

### Pinned sources

The Version 3 archive is `b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f`. Main research was read at `4b43cd57d747069b232edf7e92ebebfe7799fb71`.

- [Metadata declarations](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs)
- [Build manifest](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/evidence/manifests/MANIFEST.json)
- [Method catalog](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/vault/OFFLINE_AI_FUNCTION_CATALOG.json)
- [Mode and roster data](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/vault/OFFLINE_AI_MODE_WIRING.json)
- [Controllers](https://github.com/despairarc000/cfmobileoffline/blob/4b43cd57d747069b232edf7e92ebebfe7799fb71/knowledge-system/vault/ORIGINAL_BOT_ARCHITECTURE_2026-12-31.md)
- [Scenes](https://github.com/despairarc000/cfmobileoffline/blob/4b43cd57d747069b232edf7e92ebebfe7799fb71/knowledge-system/vault/ORIGINAL_MAP_ARCHITECTURE_2026-12-31.md)
- [Team behavior](https://github.com/despairarc000/cfmobileoffline/blob/4b43cd57d747069b232edf7e92ebebfe7799fb71/knowledge-system/vault/TEAM_BOT_BEHAVIOR_2026-12-31.md)
- [Replay scope](https://github.com/despairarc000/cfmobileoffline/blob/4b43cd57d747069b232edf7e92ebebfe7799fb71/knowledge-system/vault/TEAM_BOT_EVIDENCE_2026-12-31.md)
- [Death and retirement](https://github.com/despairarc000/cfmobileoffline/blob/4b43cd57d747069b232edf7e92ebebfe7799fb71/knowledge-system/vault/TEAM_BOT_DEATH_SYSTEM_2026-12-31.md)
- [Control build](https://github.com/despairarc000/cfmobileoffline/blob/4b43cd57d747069b232edf7e92ebebfe7799fb71/knowledge-system/vault/LOCAL_PACKAGING_CONTROL_2026-12-31.md)

| Verified input | Git blob | SHA-256 |
| --- | --- | --- |
| `source-evidence/raw/libil2cpp.so` | `2401fc1c29241fdfddc91938141e3197adf004a2` | `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e` |
| `source-evidence/raw/dump.cs` | `18e35c9841947b2a511c5f5e0bbf88292ed4a53b` | `8c51f2d02ad6502646ee6e461c51bda3823cf54c354b2bb199eee7eff490a172` |
