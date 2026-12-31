# Original offline bot architecture — canonical evidence map (2026-12-31)

## Start here

**Scope:** understanding the existing fictional game's bots, not a redesign, implementation, or gameplay change. This is the current cross-controller navigation map for the independently implemented bot systems in the original `com.gz.cfm` Unity 2020.3.12f1c1 ARM32 IL2CPP build. The user asked to study existing behavior before changing it. The archived binary/metadata analyses are historical `confirmed-static` evidence; this wave independently rejoined the **existing textual catalog, serialized wiring and documented original ARM excerpts**, not the original APK or a running game. Some original-instruction host replays in the archive provide stronger but bounded branch evidence. Method declarations, tags, names and filtered edges alone do not establish complete control flow or gameplay. We make new distinctions where the documented evidence is insufficient.

**Latest playable control (user-observation):** the owner subsequently reported successfully entering and playing a match on the signed unchanged-gameplay local control. This supersedes the earlier *unknown launch/match* status, but we have neither the signed-output receipt/hash nor independent viewing, controller trace, exact map/mode label, completed round/re-entry, action telemetry or performance measurements. The earlier [unsigned receipt](LOCAL_PACKAGING_CONTROL_2026-12-31.md) remains true for that unsigned artifact; do not promote its 162 matching payload entries to independent signed/runtime validation. The host packaging tests (16/16, [b139b8e](https://github.com/despairarc000/cfmobileoffline/commit/b139b8e6a8f01efe2418b7288e992098710bd146)) are separate from the phone report. No native bot behavior has changed or been established by this wave.

### Evidence identity and source register

- Owner-reported exact retained original APK: SHA-256 `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`. Archived native `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`, metadata `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`, Unity data `3b6c075214542e7f7b2cd80beaf6f044bccd13d97f749ea30265bbec2a079530`. [Manifest (M)](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/evidence/manifests/MANIFEST.json).
- Every archive link below pins historical Version 3 commit `b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f`. [Function and field catalog (C)](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/vault/OFFLINE_AI_FUNCTION_CATALOG.json), Git blob `067514266643ce88bd1957ca2c3a7a871f59f6b7`; [mode/prefab wiring (W)](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/vault/OFFLINE_AI_MODE_WIRING.json), blob `44ff816eb108e752af52276a6c40cabf61634287`. Review joins are on exact serialized (file, path_id) identities where recovered, not names. Generated metadata names and offsets do not prove complete field semantics.
- [Controller routing (R)](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/findings/OFFLINE_AI_CONTROLLER_ROUTING.md); [team behavior (T)](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/findings/TEAM_BOT_BEHAVIOR.md); [team perception/async owners (P)](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/findings/TEAM_PERCEPTION_AND_ASYNC_OWNERS.md), [annotated ARM excerpt (PA)](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/evidence/extracts/TEAM_PERCEPTION_LIFECYCLE_ARM.txt) and [32 historical host branch receipts (PH)](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/experiments/TEAM_PERCEPTION_LIFECYCLE_REPLAY.json). [Team gates historical host replay (TH)](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/experiments/TEAM_BOT_GATE_REPLAY.json).
- [FFA original controller and ownership (F)](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/findings/GRAI_ORIGINAL_APK_CONTROL_FLOW.md); [FFA control-flow summary (FC)](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/findings/GRAI_CONTROL_FLOW_AND_OWNERSHIP.md); [combat/damage/death (D)](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/findings/COMBAT_DAMAGE_DEATH.md); [equipment boundary (E)](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/findings/GRAI_WEAPON_SWITCHING_BOUNDARY.md), [weapon registry (EW)](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/evidence/manifests/GRAI_E2_WEAPON_REGISTRY.json), [actual asset compatibility (EA)](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/findings/TEAM_MELEE_ANIMATION_COMPATIBILITY_REAL_ASSET_REPORT.md), [E3 diagnostic receipt (E3)](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/experiments/TEAM_MELEE_CHASE_E3_RESULTS.md).
- Previous new synthetic experiments are already archived at [dd77285](https://github.com/despairarc000/cfmobileoffline/commit/dd77285e05f9dcc1e9f265be29ac1c3a08fd0725) in [separate model receipts](TEAM_BOT_MODEL_RECEIPTS_2026-12-31.md). They remain hypotheses/model-only, and are not rerun or duplicated in this document. The [December Softonic study](../../.ai-cache/diary/0001.md) used a distinct APK/bundle; matching native/metadata hashes do not transfer its serialized scene or item counts to this base.

## 1. Entry, mode routing, roster and actual controller identity

**Evidence: confirmed-static activation prefixes + serialized identities; source C/W/R.** Modes come from `moskket.Start` reading `stt.sa`; `PlayerPrefs["type"]` is separately used for team-related setup and is not the mode selector. The documented 186 reviewed activation-prefix rows group into nine values; this is not complete scene lifecycle or proof of menu availability.

| sa | Enabled systems in reviewed prefix | Bot family or evidence boundary |
|---:|---|---|
| 0 | sdf, mos, ctte | sfais.zhuan directly references mos.zhuansheng; sfai/killt tags and mos-related references are weaker clues. sbot mode unproven. |
| 1 | td, tdhps | TD `jm=false` (replacement/respawn), GRais roster mapped. |
| 2 | ttl, ttlce, tlss | Bot owner unknown. |
| 4 | dz, tdhps | dz/dai/AIHPs melee roster mapped. |
| 5 | TZ, tzhp | TAI, AI_taitan and TZboom candidates; owner references, including AI_taitan.Update→TZ.sheng. Full manager-to-character joins unresolved. |
| 6 | zj | zuai.Update→ZJ.se; manager-to-character runtime link unresolved. |
| 7 | td, tdhps | TD `jm=true` (elimination), GRais roster mapped. |
| 8 | grd, grhp | GR/grAI/grsethp family mapped. |
| 9 | tdhps | Bot owner unknown. |

No prefix for sa3 in the audit is not proof it is unsupported. A mode name or character appearance alone is not a controller identity.

The exact decoded scene sets for each mapped TD/GR/dz manager are the same **37 levels**: 3–31, 42–44, 46–50. Manager records are initially disabled in those scenes; mode logic activates them. No exact Shanxi menu-to-internal-scene alias is established. The 47 intact scene observation from the distinct Softonic data does not replace these 37 records.

| Family | Registry identity | Recovered attachments and relationship |
|---|---|---|
| TD | grs/bls: 10+10 exact character prefabs | 20 enabled GRais, AIHP, fdis, cess, pnst records; each team GO/file matches its NavMeshAgent/Animator. Two also have disabled sbot. grf/blf are separate runtime-populated spawn-point arrays. |
| GR | rl: 24 character references | 25 enabled grAI component records (including extra level43 record outside registry), 25 enemys_gr/jiaodu; grsethp 50 records are not 50 bots. |
| dz | grs/bls: 14+13 characters | 27 dai/AIHPs component records. |

The roster cross-join finds **zero shared exact (file, path_id) prefab identities** across any pair of these three families, despite 14 exact names appearing in all three. Hence the same-looking character cannot identify which controller runs. Serialized counts are not unique live bots or a proven complete asset census.

### Catalog coverage (read-only recomputation of C)

726 application types indexed; 4,076 application native methods scanned; selected catalog 176 types and 1,194 method records with nonzero recorded bounded instruction reachability: 498 methods have filtered named direct edges, 233 have string references, 46 record indirect transfers. This describes audit coverage, not percentage understood. Bounded CFG, filtered direct edges, virtual/generic dispatch, string dispatch and Unity callbacks mean a missing named edge is not a proof of absence. Original serialized decode: 85 extracted nodes, 45 failed; 92,928 recovered application component records.

27 types carry metadata NavMeshAgent fields (271 ordinary method records). 14 types with recovered attachments account for 171 component records (164 enabled), 141 ordinary methods. 13 types with no recovered attachment account for 130 methods; zero in decoded ranges is not dead code. The primary method inventories include generated iterator methods, whose display count is not the number of actions:

| Owner | Ordinary methods | Iterator types × generated methods |
|---|---:|---:|
| GRais | 16 | 5 × 6 |
| grAI | 14 | 3 × 6 |
| dai | 17 | 5 × 6 |
| TD | 18 | 4 × 6 |
| GR | 5 | 1 × 6 |
| dz | 5 | 0 |
| fdis / cess | 5 / 5 | 0 |
| AIHP | 7 | 1 × 6 |
| grsethp / enemys_gr / jiaodu | 4 / 3 / 5 | 0 |
| AIHPs | 1 constructor | 0 |

## 2. Team frame, perception, movement, combat and retirement owners

**Evidence: confirmed-static C/T/P/PA, plus previously executed scoped original ARM branches PH/TH.** This is a network of original asynchronous owners, not a demonstrated monolithic behavior tree or state machine. Connections below mean the mapped original calls/field relationships; actual scheduling, all branch predicates and concurrent ordering remain to be measured.

```mermaid
flowchart TD
  Mode["moskket.Start / stt.sa"] --> M["TD.Start / chus / grss / blss"]
  M --> B["GRais.Start"]
  B --> U["GRais.Updates: timer + frame gate"]
  P["fdis.Start / Updates / cha"] --> S["CanSeePlayer1 + cached fields"]
  S --> U
  U --> R["lus: waypoint etc."]
  U --> A["fds: aim + goji1"]
  U --> Q["qin: immediate field and aim reset"]
  U --> J["jump: animation"]
  R --> N["NavMeshAgent / run animator"]
  R --> W["GRais.s1 (waypoint wait), jus (effect)"]
  W --> I["cess.ce: delayed reset"]
  Q --> I
  A --> I
  I --> Y["cess.Update / yaos"]
  A --> F["kii1 / kii2 / rell"]
  F --> H["Own flags, animation, waits, separate game health owner"]
  K["AIHP.Update / score / over"] --> L["AIHP.s1 (retirement wait)"]
  L --> M2["TD.grup / blup or survivor decrement"]
  M2 --> M
  M3["TD.Update / round routines"] --> M
  K -. "Alive/dead gate" .-> U
```

### Binding and decision phase

TD.Start discovers `gr_l/bl_l` into spawn arrays `grf/blf`; `chus` selects serialized character arrays `grs/bls`, then `grss/blss` bind team/route/enemy tags and roster state. Replacement `grup/blup` returns to the same binders. GRais.Start caches its components, chooses one equipment/Animator instance and original item data, and schedules `Updates` every approximately 0.1s. A frame-count divisible-by-five condition further gates execution. The independent sensors and coroutine continuation timings do not share that gate. Do not turn timer/filter arithmetic into a guaranteed device decision frequency.

| GRais data (metadata offsets) | Mapped writer/reader and limit |
|---|---|
| gam +0x0C; ss +0x18; isjump +0x10 | Agent/Animator and jump state. `jump` reads off-mesh condition, writes jump/run animation. Not an independently mapped traversal owner. |
| Roadpoint +0x1C, DI +0x20, stag +0x24, lutag +0x74, type +0x2C, fus +0x54, ites +0x58, id +0x88 | Roster/route/branch fields. TD binders write stag/lutag/id/fus/ites; exact full type truth table, DI/fus/ites meanings and propagation to fdis.tag/sd unresolved. |
| ove +0x30, speed +0x34, sui +0x38, mus +0x3C, ingss +0x40, kes +0x41, juss +0x78 | `lus` route choice, speed/wait/turn/effect state; `qin` resets ove/ingss/kes and aim; `s1` can later reset ove and aim; `jus` clears juss. Names alone do not establish all external readers/writers. |
| zhu +0x44, cess +0x48, fdis +0x4C, AIHP +0x50 | Component/target references; health sampling via AIHP is distinct from GRais public float HP +0x28 (exact role unresolved). |
| clone +0x5C, shou +0x60, amme +0x64, dehp +0x68, ammee +0x6C, se +0x6D, gose +0x7C, nan +0x80, item +0x84 | Selected equipment and original action state. `se` and `ammee` action/reload gate state; not fdis.se. |

Passing Updates checks alive AIHP health; dead branch disables agent and clears aim. Alive-side direct edges call jump, agent.speed setter, lus, fds, qin. Speed is applied near start, so a later field write may take effect on another admitted callback. The exact branch ordering/truth table of GRais.type and all fdis flag combinations, and full `goji1` admission predicate, are not established by the filtered catalog. Preserve this gap rather than constructing a guessed exhaustive transition table.

### Perception and aiming (separate from decision cadence)

| Owner/fields | Known flow |
|---|---|
| fdis.sde +0x0C, zhu +0x10, bls +0x14, tag +0x18, se +0x1C, pl +0x1D, player +0x20, sd +0x24, tdhpss +0x28 | Start schedules Updates ~0.2s; Updates refreshes tagged candidates and tail-calls cha. Only two named CanSeePlayer1 callsites, both in cha. Inside each iteration, try that bot, then eligible player. First accepted visibility, not globally nearest; ray hit GameObject must equal stored candidate. Bot health >=1 accepted. Player branch checks hp>=0 and byte +0x39 clear. |
| cess.yao +0x0C, shen +0x10, zhu +0x14, des +0x18, zs +0x1C | fds calls cess.ce with enabled and fdis's cached target and dispatches goji1; cess.ce stores aim activation/target; independent cess.Update conditionally calls yaos. qin and delayed GRais.s1 also call ce for reset. C records exactly these three named callers of ce; remaining indirect/other routes not excluded. |

Original PH covers prior `cha` behavior with mocked visibility/component calls: empty array leaves previous se/pl and sde, skips player gate; nonempty misses clear flags but retain pointer; earlier player may win before later visible bot. These are cached samples, not a continuously refreshed or demonstrated memory contract. No established last-seen search memory. A separate cross-owner window is newly documented from original PA lines 26–80 and 151–162: the fdis.Updates player-null rebind path at 0x9FD82C/830 bypasses later health-reference lookup at 0x9FD890–94 for that callback. This allows a *conditional reference-coherence window*, not proof of a null-pointer crash or stale-health incident. The historical 32 replay cases exercise mocked `cha` and some wait resumes, not this full Updates rebind.

**Correction to older P:** the numeric gate at `tdhps+0x39` remains confirmed. Generated tdhps metadata in C names that byte **`wudi`**, not `over`. Its exact meaning is not independently established; do not claim a verified dead/alive player gate from that byte name. AIHP.over +0x10 is a different field. This correction annotates the archived claim, not the original evidence.

Roster propagation matters: 20 TD prefabs all have id=0, type=0, speed=6, fus=false; initial stag=GR 18 / BL 2 despite a ten/tenth team roster split. Runtime binders alter team/route/identity fields. The relation from GRais fields to independent fdis.tag/sd is not proven. Prefab default != bound role. nan=true 6 / false 14; semantics not proven to be bot personalities.

### Movement and animation

Serialized exact GO/file join for all 20 TD roster characters in W: agent radius ~0.4, height ~1.85, initial speed3.5, stoppingDistance0, autoRepath, autoBraking and autoTraverseOffMeshLink true, Animator applyRootMotion false. Breakdown:

| Agent acceleration / angularSpeed / avoidance | Count | Side |
|---|---:|---|
| 8 / 120 / 1 | 14 | 7 GR + 7 BL |
| 8 / 120 / 4 | 4 | 2 GR + 2 BL |
| 20 / 500 / 4 | 2 | both GR, controllers 7443 / 7444 |

`lus` chooses Roadpoint when ove=false, stores mus and ove; far-waypoint sets speed6/run and uses original SetDestination. It checks geometric distance about 1.8m rather than complete path; result is not tested within that far-route branch. Near arrival sets speed0, selects turn/wait; older P establishes repeated kes branch can reuse Roadpoint[0] rather than initial random look target. `fds` writes speed3 and delegates aim/action; `qin` immediately clears ove/ingss/kes and aim. `lus` string-dispatches s1 (wait sui, resume clears aim and ove without a demonstrated current health/type/mode guard) and jus (temporary instantiated effect, waits and clears juss; not jump). `qin` does not establish cancellation of the outstanding s1. Agent off-mesh automatic settings and jump/run animation writes do not prove a separate manual jump/obstacle controller.

### Equipment, action and effects (source C/T/D/E/EW/EA)

`gose` 37 decoded registries reference groups of 20+4+8=32 firearm models across nanwen1/2/3, four distinct Animator override array families `nananim/nvanim/tdanm/tdavm`, 3 entries each, 12 exact override identities (same names can differ). Team `nan=false` 14 base Animator7434, nan=true6 use 7442/7443/7444 two each; startup chooses one clone; a live equipment switch is not mapped. qanimayor two recovered instances both disabled; no verified compatible GRais switching call.

`iteme` is the bot-data component carrying interval at +0x0C, effects/audio fields +0x10/+0x14/+0x18, capacity +0x1C, damage +0x20. 114 enabled recovered records (35 sharedassets3, 3 resources, 76 scene); Start/Update no identified gameplay logic. **These are not the 712 player item records from the distinct December Softonic bundle study.**

`GRais.fds→cess.ce→goji1` (separate direct calls, not a ce-to-goji1 call) and `goji1` string dispatch to kii1, kii2 and rell. Shot coroutine entries share `ki`/audio/action flags/ammo/effects, invoke separate original consequence routes and yield the iteme interval. Team kii1→kidd→tdhps.shang and kii2→kiddai→AIHP.hit are distinct; shared `ki` cue proves neither consequence nor present visibility. The prior TH scoped result shows one invalid integer-random condition in kiddai's original route; this was not newly replayed. No direct fire→AIHP.hit edge in the filtered catalog is not proof a player cannot affect team bots. Rell owns independent action readiness/ammo/rel animation and ≈2.8s wait/restore. Effect, health, score, attribution and reaction must be evaluated separately; no original owner or event-order contract has been fully reconstructed.

### Health, retirement, scoring and round epoch

AIHP metadata: hp integer +0x0C; over +0x10; tou +0x11; was +0x12; ss +0x14; id +0x18, ids +0x1C; td +0x20; tags +0x24; fdis +0x30, pnst +0x34, did +0x38. Do not equate GRais.id, target references, roster/score IDs or object address with a unique lifetime.

`AIHP.Update` is a separate callback. hp/over gate calls zes score handling, death animation/over flag, tus presentation and starts AIHP.s1 (not GRais.s1). hit→Animator hit and pnst.tt. AIHP.s1 retains local ID-related values, waits ~3s and destroys old object; if `TD.jm` false it calls `grup/blup`, else decrements remaining-team state. `TD.Start→chus→grss/blss` and `AIHP.s1→grup/blup→grss/blss` converge on the same binders. The filtered graph contains two direct lists.add(id) callsites inside chus, not equivalent direct calls in individual replacers; do not infer persistent per-bot statistics from that name or from same roster ID. Exact roster identity reuse and stats persistence are not demonstrated.

TD owns match state independently: `jm +0xA4`, score/counter fields fen/fent/ovs/fens, blsse/grsse, start +0xB8, jiess +0xB9, and UI references in C are different from actor health. `TD.Update→jiesd/jies`; jiesd starts bujiss iterator (three wait sites and later chus), jies starts bujis (wait, score/PlayerPrefs and LoadScene paths), and TD.jie also uses score persistence/scene load. Exact winning-condition truth table, ordering/cancellation at round transition, and reset semantics are not established. Retirement, roster replacement and a round epoch are separate observations.

## 3. Free-for-all system (grAI, not GRais or GRai)

**Evidence: confirmed-static F/FC/R/D/E, C/W plus prior original ARM replay.** Entry sa8→GR/grhp; GR registry references grAI and helpers, not team prefabs. `grAI.Start` caches agent, Animator, jiaodu, hitbox and initializes hp100 and single equipped clone. Ordinary Update owns movement intent, path sampling checks, target enumeration and original action dispatcher. Its death path starts `oves`, not team AIHP.s1.

```mermaid
flowchart TD
 GR["GR manager / grAI.Start"] --> U["grAI.Update"]
 U --> H["Own hp / over; oves"]
 H --> RES["Disable, wait, relocate same object, re-enable/reset"]
 U --> A["add / raw candidate evaluation"]
 A --> V["act, sde and other flags"]
 V --> U
 U --> N["run, speed6.5/0; path checks, arrival-gated NewDestination"]
 U --> L["LookAt after raw / kd"]
 L --> K["kii1 / rell action coroutines"]
 K --> D["kidd / grsethp.shp"]
 F["fire.kus / tus"] --> D
 D --> M["hp + distinct enemy attacker state"]
 M --> H
```

| grAI fields (C/F) | Observed responsibility / boundary |
|---|---|
| agent +0x0C, ss +0x10, run +0x14, dao +0x15, nextfire +0x18 | Update owns run and speed6.5/0; dao/nextfire are wander-wait timing in original mapped flow, not item cadence. |
| act +0x24, sde +0x40, zhu +0x54, enemys +0x64 | add enumerates candidate list and uses raw; act/sde and zhu/act are cleared in differing reviewed paths. Complete target ownership and external list updates unresolved. |
| se +0x25, amme +0x2C, ammee +0x3C, dehp +0x48, item +0x30, clone +0x34, shou +0x38 | kd string action dispatch, readiness/ammo/action gate; kii1 and rell own waits/flags. Signed ammo sentinel logic should not be reduced to a name or equality assumption. Exact original order of the two dispatch sites and immediate coroutine writes needs runtime confirmation. |
| over +0x26, hp integer +0x44, root +0x70, boxCollider +0x74 | Own-death admission; oves disables agent, waits ~3s, resets targeting, relocates same object to root spawn, waits ~0.1s, resets hp/over/collider/re-enables. GRais actor replacement is different. |
| tou +0x27, was +0x55, enemy +0x60 | Damage receiver grsethp.shp writes response flags and attacker object; not the same as acquired sde. |
| speednextfire +0x58; jiaodu +0x5C | Historical 0.35 in mapped run path is a timed instantiated effect, not the proven weapon interval. jiaodu metadata reference, not evidence every global indirection is that instance. |

Path/presentation and aiming: Update calls get_pathPending, get_remainingDistance and get_stoppingDistance. hasPath/velocity recovery checks appear only after the arrival branch, so non-arrived stationary or unknown distance may bypass those checks (prior scoped host evidence). `NewDestination` makes one random NavMesh sample (radius100/mask1 in archived branch), ignores destination submission's returned bool. No proof a sampled location has a connected path. Native physical LookAt occurs after raw succeeds, target x/z combined with bot current y; direction animation also uses setAnim and jiaodu. Archived original control flow corrects the older hypothesis that there was no body turn. Catalog direct Vector3.get_forward is **not Transform.get_forward**. An older manuscript labeled a global PC-relative indirection followed by +0x5C/+0x18 as this.jiaodu; that object's identity remains unresolved, so do not use that label as a verified instance field access.

Perception: catalog three named raw callsites in add and two in Update; unlike team cached fdis, reviewed Update revalidates as part of its own flow. `raw` combines raycast, hit-GameObject equality and a front-hemisphere gate (approximately 90 degrees). Which child/root identity is accepted, all caller policies, complete target-loss field clearing, visibility freshness and search memory are not demonstrated.

Roster join (C/W/F): 24 exact GR registry identities, 25 recovered NavMesh/component records. Of those 24: 15 initial speed3.5 / acceleration8 / angular120 controller7435; 9 speed5 / acceleration100 / angular500 (6 controller8147, 3 controller7435). Extra level43 attachment outside the roster. Original grAI defaults se=false/id=0/item=0/type="0" all25; nan=true6/false19. Similar asset appearance does not make these settings shared with TD. AutoRepath/stopping0 and disabled root motion are original prefab settings; reviewed runtime speed overrides differ.

Combat/lifecycle: Start chooses original one firearm clone among category arrays, no live switch proven. `Update/raw→kd` schedules kii1 or rell; kii1 trigger/audio, ammo/flags and original kidd action then waits iteme interval; rell readiness/action and ≈2.8s restore. `grAI.kidd→grsethp.shp`; catalog also names incoming fire.kus/tus. grAI.shp existing alternate health/trigger method has zero named callers under this filter, not proven unused. grhp absent catalog; FFA bot→player pathway and complete damage attribution not mapped. `oves` retains object identity across its original health/position/collider reinitialization; `enemy` attacker and `sde` decision target are distinct. Neither same pointer nor roster ID proves same logical lifetime.

## 4. Melee and other independent controllers

**Evidence: C/W/R/T/E/EA, exact direct calls or generated declarations as noted, not live mode proof.**

sa4 enables dz/tdhps. `dz.Start→chus/chusa`, selects own melee roster. Separate dai.Start equips from dz.knif1/knif2/knif3/knif4 (6/5/3/2) with string array anis (`k3,k2,k4,k6`); dai metadata equipment arrays fuse +0x38 and sha +0x50; Transform shou +0x48; Animator ss +0x14; AIHPs hp reference +0x30; action ki +0x35/run +0x36/fus +0x34; own ite3p +0x44. AIHPs.hp is float +0x0C, unlike team AIHP.hp integer. Dai.Update has frame divisibility-eight gate, own health/branch writes, tms/zhuan and zuse→killzhu/killai paths; both attack coroutines goszhu/gosai have separate original action ownership, fuset has wait/reposition/reactivation sequence, audioss/dus string edges and triggers not a fully mapped state table. All 27 dai defaults wetype=0, ttag=BLd, fus=false,item=0; no proven preset tactics from these fields.

Static EA/E3 and [PR19–20 review](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/vault/PR19_PR20_INTEGRATION_REVIEW_2026-10-20.md) evidence corrected previously missing mount-pair linkage: selected team hand GO11495 / Transform43495 and selected dai Transform29490 / GO23750 exact hierarchy pair; controller7434 vs7439 (40 vs38 nodes, 36 shared). Matching paths and null Avatar references do not by themselves prove compatible runtime playback, event/action ownership, or equipment restoration. ite3p audio helpers are not action APIs. No demonstrated GRais live melee-switch contract; E3 selected-character diagnostic suppresses ordinary GR shooting and is not an unchanged control.

| Other family | Recovered / enabled; ordinary methods + iterator types | Reviewable call/ownership clues, not complete predicates |
|---|---|---|
| sbot | 26/23; 17 +5 | Update→jump, Animator, dir, CanSeePlayer1/2, goji/goji1, xuns; own s1 can write speed/destination (unlike GRais.s1). |
| sfai | 16/13; 13 +4 | Update→diyu, xuns, dir, CanSeePlayer1/2, animator/agent and own fus/blou/Reloadd/Reload; async move/state writes. |
| sfais | 5/5; 18 +4 | Start→DoCheck string iterator; MoveNext calls upd and WaitForSeconds (period unknown); upd→zus/next/jumps/fusd/diyus; zus→zuse/zuss/ais; ais/zuss own movement/action; zhuan→mos.zhuansheng. |
| TAI | 9/9; 5 +2 | Update agent/Animator; skill/run separate iterators, references TZ. |
| AI_taitan | 3/3; 13 +7 | Update→css1 and TZ.sheng; Animator/agent, zhuis/chuis/css2/run1 strings, multiple async owners. |
| TZboom | 1/1; 5 +2 | Update, movement, hit/run and own ove iterator. |
| killt | 3/3; 8 +2 | Update→dir, kii/kiii independent, references SH. |
| zuai | 3/3; 4 +1 | Update→ZJ.se, movement/animation, akil iterator. |

Support chickenAI 30/30, fesd 2/1, guis 1/1; no presumption they are hostile combat agents. Metadata-only/zero recovered attachment types: AIBehaviour, GRai, bot1, cte, fai, gensui, geren, knidot, lvbot, tbot, tsui, ctee, PathAgent. AIBehaviour.Update has a direct tail branch to FindTarget, not a no-op return; GRai.Update has its own Animator/nav/CanSeePlayer1/Invoke and iterator edges. These are not the grAI Update owner.

### Cross-catalog movement opportunity boundaries (C, filtered named direct edges)

Read-only join: 45 NavMeshAgent.SetDestination call/tail sites in 39 methods; 73 agent speed setter sites in 39 methods. Agent pathPending/velocity/stoppingDistance only named among grAI/chickenAI here; hasPath also dai; remainingDistance only AIBehaviour/chickenAI/grAI. isStopped named only in AIBehaviour (four sites, two methods). Only PathAgent names static CalculatePath plus NavMeshPath.get_status in this catalog (demo, zero recovered attachment). No named direct agent pathStatus/ResetPath/CompleteOffMeshLink edge found. **These are bounded filtered-index results, not proof of absence elsewhere or a supported runtime API/ABI.** It is not established that GRais uses the actual FFA path-read, pending or recovery owner, or that any other family uses the same timers/animation and navigation arbitration.

## 5. Corrections that prevent repeated wrong-controller research

| Old/ambiguous claim | Current boundary and source |
|---|---|
| All bots use grAI, or AIBehaviour.Update is empty. | R/C mode/roster joins separate GRais, grAI, GRai, dai and others. AIBehaviour.Update tail-calls FindTarget, attachment unverified. E1/E2 target historical grAI, not team owner. |
| Team and FFA can reuse old navigation/state fields; same name identifies roster. | W/C exact prefab identities disjoint even with 14 shared names. Team field layout, lifecycle and original path ownership differ. |
| fdis target pointer or se/pl proves current sight; tdhps+0x39 is over. | P/PA prove limited cached flags; metadata correction wudi, semantic unknown. Empty scan/miss and conditional rebind can retain data. No live sensor result yet. |
| FFA raw is only angle; grAI can't physically rotate. | F/FC original flow confirms ray + exact hit identity + hemisphere; actual LookAt after accepted target. C Vector3.get_forward not Transform.get_forward. Unresolved global indirection not an established this.jiaodu access. |
| Historical .35 is shot rate. | F original range context establishes running-effect timer, not iteme shot interval. |
| Bot ID/pointer, score or cue establishes decisions or actor continuity. | T/F/D distinct actor and match lifecycles. The unchanged synthetic model receipts are separate evidence; user control report does not demonstrate internal state/ordering. |
| Shared hand paths/clip nodes or audio helpers prove a working melee integration. | EA/E3 link scoped pair, no native visual/action compatibility proof. Separate health/equipment/attack owners and unknown cancellation. |
| 47 scene records or 712 items from other study describe this local base. | Separate bundle/APK; W/C/R decoded scene/roster and iteme records are pinned to older base. |

## 6. What a fresh investigator can verify next

This wave establishes a source-qualified **owner map**, not complete gameplay understanding. Remaining evidence priorities below use observation and ordinary match comparison, not additional game modifications, instrumentation bypasses, or native code changes.

| Needed evidence | Smallest meaningful scoped observation / why |
|---|---|
| Exact signed control and selected mode | Owner's signed receipt if available, displayed map/mode, launch/match result, version, and ordinary completed round/re-entry. If missing, retain the existing user report; do not infer Shanxi/internal scene or verified runtime controller. |
| Team owner and complete decision predicates | Distinguish respawn versus elimination and actual controller/lifetime. Map GRais.Updates type/flag truth table, goji1 admission states and all independent writers before treating source control flow as complete. |
| Perception → decision → visible result | Compare ordinary valid target, missing/occluded target, changed candidate set and replacement. Observe freshness separately from pointer/animation; record unknown if unavailable. |
| Route → movement → animation | Actual open/blocked/near-route movement, intervening path request/result when observable, independent agent/body animation and no invented traversal claims. |
| Action/reload → consequence | Ordered cue/target/health observations; distinct actor and action lifetime, distinguish ammo/action flags from fdis flags and score/display. No isolated cue/score treated as a verified path. |
| Death/respawn/round | Team replacement vs FFA same-object reactivation vs elimination; death-start/last motion/retirement/new actor; pending wait/reload effects and round epoch separate. Mode, actor lifetime and roster identity must not be collapsed. |
| Other manager-to-prefab joins | Verify source-level selected mode owner and whether actors actually instantiate; no unsupported controller assumptions from class names or disabled prefab metadata. |
| Performance | Actual frame pacing and decision/callback counts if observable; compare baseline on same scene/device and avoid claiming synthetic model rates as phone observations. |

Existing technical plan remains intentionally empty on main. No new game code, assets, binaries, APK, procedural weapon change, or native edits; no real-game action taken by this six-lane read-only research wave. Existing static sources and historical corrections remain auditable through the pinned references.
