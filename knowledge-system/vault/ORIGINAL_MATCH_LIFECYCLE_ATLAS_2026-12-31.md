# Original match, mode, round, objective and actor lifecycle atlas — 2026-12-31

## Evidence and navigation

**Analysis only.** Scope is the original fictional offline game, not an AI implementation or patch release. The owner has redirected development toward understanding all in-game mechanics. This lane covers match configuration/entry, rules, timer, score/result, spawn, death, respawn, actor registries and mode-specific obligations. Use adjacent atlases for game world/map, player/controller, equipment, presentation and bot decision mechanics.

Original owner input O: APK SHA-256 `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`; native `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`; metadata `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`; bundle `3b6c075214542e7f7b2cd80beaf6f044bccd13d97f749ea30265bbec2a079530`. ARM32 Unity IL2CPP, not original C# source. All RVAs below refer to this exact archive, [b2a9ec0][O]. Never transfer scene counts or menu labels from the separate Softonic build.

Evidence categories:

- **CS**: directly reviewed static original instructions with exact archive ranges and declarations. All new instruction findings in this lane are CS observations, not tests of a game engine. Direct-call/field traces were inspected without executing gameplay. **C**: historical bounded function catalog or ordered wiring; **D**: generated declaration; **I**: inferred/candidate; **U**: unknown; **H**: prior controlled original-instruction host replay with mocked Unity boundaries; **O**: owner-reported observation. Labels may differ within a single row.
- Owner reported that the unchanged signed control enters a match, and subsequently reported the conspicuous stationary smoke behavior worked. Neither establishes complete map/mode/actor identity, an ordered death/respawn trace, full round/re-entry, or behavior of the held gameplay candidates.
- Read [original bot architecture](ORIGINAL_BOT_ARCHITECTURE_2026-12-31.md) for the controller inventory and [original map architecture](ORIGINAL_MAP_ARCHITECTURE_2026-12-31.md) for the scene graph and marker provenance. [Canonical death research](TEAM_BOT_DEATH_SYSTEM_2026-12-31.md) and archived [team control flow][T], [perception/lifecycle][P], [FFA control flow][F], [mode wiring][W] preserve earlier work. Do not count their tests again as new findings.
- This document adds a **rules and lifecycle owner map**, including the previously underdescribed original clocks, result destinations, objective listeners, score-store path and round separation. The companion [read-only range receipt](../evidence/manifests/ORIGINAL_MATCH_ATLAS_STATIC_RECEIPT_2026-12-31.json) gives exact archive path and range digests. It contains no vendor bytes. This wave did not transform an APK/native file or execute a device experiment.

## 1. System → subsystem → sub-subsystem map

| System | Subsystem | Sub-subsystems and original owners | Evidence and dependency |
|---|---|---|---|
| Session and match selection | Menu configuration | newMainUI.player 0x961914, TDs.pus 0x4fbba0, `bls`/`grs` count, `type` team preference; TDs.zy/side count fields | C, generated fields; not the numeric mode selector. See map atlas. |
| Session and match selection | Scene handoff | MapItem.click 0x4e6c78, `scname`, `loges`; logse.Start 0xcda764 and LoadScene.MoveNext 0xcf0a80 | C; load-scene path is not verified menu label or complete available scene list. |
| Session and match selection | Mode authority | stt.Awake 0x5882f0, static stts, jm+0xC, sa+0x10; moskket.Start 0x95e318 | C/CS: nine reviewed activation prefixes; stt owns scene selection; serialized enabled state != actual selected mode. |
| Match manager | Rule/config ownership | TD.Awake/Start/Update, GR.Awake/Start/setRls, dz.Start/Update, mos.Start/Update, ttl, TZ, ZJ | CS+C; separate controller and rule machinery, never assume a shared game-state type. |
| Match manager | Clocks | TestTimeBegin totalTime+0x20 and sp+0x24; fenst.m_Timer+0x20 / time+0x1C; tztims CountDownTime/GameTime/timer; ZJ daojishi | CS/D: distinct clock owners, not wall time; exact Unity scheduler behavior U. |
| Match manager | Score and presentation | TD.fen/fent/fens/ovs, TD.lists, GR.rlss, dz.grss/blss/fens, TZ.fens/ovest, ZJ.zhp/tags | CS for listed reads/writes; score ownership not equivalent to unique actor attribution or actual result. |
| Match manager | Win/lose and result | TD.jies/jiesd/jie, bujis/bujiss; GR.setRls/bujis; dz.Update; fenst.Update; TZ.sheng/chu; ZJ.Update/shengs; mos.resd | CS/C: distinct admission and presentation; some request scene change, some show UI only; no proof of exactly-once complete runtime result. |
| Actor lifecycle | Creation and binding | TD.chus→grss/blss; GR.Start uses rl registry; dz.chus/chusa; ZJ.zai/se; TZ numbered coroutines and object arrays; mos.ren / ctte setup and zhuansheng | CS/C; exact serialized file+path ID required, engine Instantiate outcome U. |
| Actor lifecycle | Health/death | AIHP hp/over, player tdhps, FFA grAI/grsethp vs grhp, melee AIHPs, special mode tzhp and ZJ.zhp; mos mode owns separate state | CS/C/D by mode; original guarded data flow, no blanket health layout. |
| Actor lifecycle | Retirement/rebirth | TD AIHP.s1 request destruction then replacement or survivor decrement; GR grAI.oves retains same object; dz dai.fuset repositions/reactivates; ZJ spawn and cleanup; TZ tzhp.fuse player path | CS/C/H; membership, pointer reuse, actual object-destroy completion and delayed callbacks need separate proof. |
| Ownership | Identity/tracking | TD roster vs spawn arrays; AIHP.id vs GRais.id; lists/slisse row metadata; GR.root vs GR.rl; exact GameObject/component identity, generation and scene epoch | CS/C/H; native raw pointer/index equality cannot prove logical life. Do not assume a proposed lifetime witness is authoritative. |

### Mode routing table (native selector, not guessed menu labels)

| sa | Activation prefix enables | Match family/actor and result path | Open gaps |
|---:|---|---|---|
| 0 | sdf / mos / ctte | Infection-like references (I); mos owns transform/rebirth `zhuansheng`, scores, timing and UI; sfais directly calls zhuansheng. | Full role IDs, rules, transition ordering, bot prefab joins and exact menu labels. |
| 1 | td / tdhps | Team timed/score target respawn; TD + GRais/AIHP when jm=false. | Live timer threshold, coroutine cancellation, actor and result chronology. |
| 2 | ttl / ttl_ce / tlss | Checkpoint/progress candidate, ttl manages respawn-like transforms and progress index, fenst elapsed clock and finish presentation. | Exact tag/component type resolution, complete stage topology, real end/score path and optional network-related fenst iterators not reviewed. |
| 4 | dz / tdhps | Melee team modes, dai/AIHPs, distinct threshold and respawn iterator. | Score writers, exact player death side identity, full match completion. |
| 5 | TZ / tzhp | Numbered rounds, wave/boss-related candidates, own clock and player lifecycle. | Full stage schedule, selected spawn actors, exact win predicate and result UI input. |
| 6 | ZJ | Pursuit/escape messages and distinct start/actor spawn/health/failure/victory owners. | Trigger object identities and complete door/objective/winner sequencing. |
| 7 | td / tdhps | Team elimination **when TD.jm** true; retire actors, count survivors, round reset vs final result. | Pairing of live scene jm/sa and outcome under simultaneous final deaths. |
| 8 | grd / grhp | FFA family GR/grAI/grsethp; dedicated GR.rlss result counter and retained-object actor rebirth. | Full score attribution and player lifecycle validation. |
| 9 | tdhps | Dedicated player health activation is reviewed; no established primary match/actor owner. | Actual gameplay objectives, actors, timing, result path. |
| 3 | no reviewed prefix | Unknown | Not evidence that unsupported. |

37 common owner decoded scene files contain scene TD/GR/dz managers; separate additional records exist for some classes (C). Registry counts TD ten GR + ten BL, GR.rl 24 with extra nonregistry grAI component, dz fourteen GR + thirteen BL are **saved prefab identities, not live quantities**. In the original bundle, catalog 85 decoded nodes / 45 failed; unread owner scenes 32–41 are unclassified. Consult [W] and file-scoped identities; avoid numeric ID-only joins. Mode labels supplied by players are not proof of original manager.

## 2. Team rules (sa1/7; TD.jm independently selects path)

### Configuration and initial start

- TD.Awake at 0x4f938c reads both team-count preferences (0x4f940c/428) and sets both to 3 if either reads zero (0x4f9434–458), registers a static owner and writes **600.0** into TestTimeBegin.totalTime at 0x4f9644–64c. This is initial field initialization, **not** a ten-minute gameplay measurement. Limits for selectable team counts still need verification from menu handlers.
- TD.Start 0x4f9694 loads a scene mode-object component's byte +0xC into TD.jm+0xA4 (0x4f9798–7b4; mapped stt.jm relationship) and airun+0xBA true. Resolves player/spawn references, discovers separate tags `gr_l`/`bl_l` at 0x4f9814/82c, calls chus 0x4f9840, then reads team preference and sets team-specific player/spawn and UI state. Do not replace this mode/side selection with a common bot appearance.
- TestTimeBegin (dump.cs 185066–185095) has totalTime+0x20, saa+0x18, sp+0x24. Update 0x7f85d0 resets totalTime to **240.0** and clears saa if requested (0x7f85e8–5f8), otherwise starts CountDown while totalTime >=0 and sp==0 (0x7f8600–40). At 0xd07e98–ea4 CountDown yields one scaled second, then subtracts one (0xd07ecc–ee0), updates text and clears sp (0xd08008–0c). The separate times iterator 0xd080b8 also yields 1.0 then clears sp; actual callers of times and all saa writers remain U. Frame/lifecycle suspension may alter observed timing. Not a wall clock.
- TD.Update 0x4fa21c has two separable regions: frameCount divisible by five gates roster maximum/statistics scan, comparative lead cue state and score/headcount text (0x4fa270–724). Mode end checks follow every callback, not just the frame-five region. Score-of-interest TD.fens+0x58 is used in display/persistence; TD.lists+0x5C and lists.sa+0x1C/max+0x38 participate in the scan. Do not conflate TD.fen/fent faction score with TD.fens summary score.

### Timed mode and terminal presentation

Direct static predicates for ordinary finite timer, valid initialized objects, and jm=false at 0x4fa728–7d0:

| Request | Guard |
|---|---|
| Timed expiration call jies (0x4fa79c) | TestTimeBegin.totalTime <= 0 and TD.kes+0x9C == 0 |
| First side counter call jies (tail 0x4fa7b4) | TD.fen+0x4C >= 150; **no kes gate here** |
| Second side counter call jies (also tail path) | TD.fent+0x50 >=150 and kes==0 |

TD.jies 0x4fab14 sets kes=1 at 0x4fab70, then score comparison (0x4fabb0–bd0) and type preference determine a result sprite/audio branch. **Equality follows the `fent >= fen` branch, not a distinct tie branch**, but identity of actual presented sprites/audio and official winner labels remain U. It unconditionally requests the bujis coroutine at 0x4fad70 if it reaches that path. The timed expiration call can return to Update's subsequent first-side threshold check. Thus duplicate result requests can be structurally admitted at the same/next callback; no on-device duplicate or payout incident has been established.

bujis.MoveNext (0xcff8c0) activates TD.wins, waits **5 scaled seconds** at 0xcff998, then persists current TD.fens as `zongfen` (0xcff9d0), and branches to `msui` (<10000) or `msui2` (>=10000) at 0xcffa54. It reads score after the wait instead of capturing a final immutable snapshot at admission. TD.jie 0x4faec8 is a separate immediate transition path: writes `fens * 100` (0x4faf3c), same threshold-based scene choice. Catalog has no verified direct caller of jie; do not assume ordinary timed play uses it. Actual result scene asset meaning, display/payout/reward and re-entry remain U.

### Elimination mode

jm=true causes TD.Update at 0x4fa734–770 to require start+0xB8, `blsse <= 0 OR grsse <= 0` and !jiess+0xB9 before setting jiess=1 and requesting jiesd. TD.jiesd 0x4fa7f4 sets kes=1 and start=false at 0x4fa86c/874. It branches result sprite/audio by blsse>0 and type preference; no separately mapped draw branch, no claim that an observed tie awards a particular side. At 0x4fa9b0 it compares zon+0xB4 with zonsize+0xB0: equality directly persists TD.fens to zongfen and loads msui/msui2; otherwise decrements zon and starts bujiss.

**Intermediate round** bujiss.MoveNext 0xcffb08 activates wins, waits **4.0s** (0xcffbd8), sets qings+0xBB=1 and waits **0.5s** (0xcffc04/24), clears qings and waits **0.5s** (0xcffc48/68), then disables a player component, hides wins, calls TD.chus(false,0) and performs an additional original relocation-related callback (0xcffca4–d5c). This local new-roster route is not a scene result. Chus may dispatch runse; runse.MoveNext 0xd00200 requests component disable, sets airun=0, waits **3s** and later sets airun=1/enables that component (0xd002fc–320, d00348–3a8). Actual old component cleanup and new roster activation must be separately observed.

## 3. Team roster, health and actor birth

### Original spawn, binding, retirement and score

- TD.grf/blf+0x24/+0x28 = discovered spawn-point arrays; TD.grs/bls+0x34/+0x38 = character registries. chus 0x4f9b68 chooses original item/roster and marker, instantiates a character and calls side binder grss 0x4fafe0 or blss 0x4fb298. It also calls lists.add at 0x4f9c64 and 0x4f9f0c. lists.add 0xcd930c constructs a UI row using its prefab under bui, sets row identity and references its lists owner, chooses display data from `deng`, stores row in slisse[id] at 0xcd9520. This explains why list membership is not an object lifetime. Individual replacements grup/blup 0x4fb550/774 call binders but do not directly call lists.add; do not assert full stat continuity without actual row/actor join.
- AIHP.Update 0x77df24 first calls zes 0x77df94, then original death latch/presentation/retirement path. AIHP.zes 0x77e004 checks separate fdis.tag+0x18 and increments TD.fen+0x4C or TD.fent+0x50 at 0x77e0e8–ec, not a generic “owner player scored” rule. Actor AIHP.id+0x18 (spawn slot) vs GRais.id+0x88 (roster identity) and saved retirement value distinct; health AIHP.hp+0xC integer / over+0x10.
- AIHP.s1.MoveNext 0x59e3b8 waits three scaled seconds, requests Destroy for old actor, then uses TD.jm to call replacement 0x59e6c8 / 0x59e764 or decrement survivors. Original Destroy request != confirmed removal. Death-start, retirement-request, terminal admission, result request, life activation and statistics attribution require separate receipt.
- Previous narrow original-call review found **binder ABI is not one common manager argument**: chus GR caller at 0x4f9e74 passes stack item in r0, BL at 0x4fa134 passes saved roster in r0, while individual replacement calls at 0x4fb754 and 0x4fb978 pass newly instantiated object in both r0/r1. Binder inspects r1 as clone; the old provisional witness had assumed manager in r0. Independent QA (agent-reported host) found 24/24 shaped actual caller fixtures missed births and long-address-reuse/mode-transition counterexamples. Keep `LIVE_READY=0` and do not use provisional witness [3a33f16][WIT] for trusted production lifetime identity.
- Static lead not yet a proved game defect: initial chus marker loop wraps its marker index after ten, while AIHP's stored slot can be monotonic. Replacement uses stored slot against marker array without the initial normalization. Material only with a larger accepted roster count or mismatched map array bound; menu limits are U. Initial spawn parents clone under group; individual replacement body reviewed in earlier host lane has no corresponding set_parent request. Actual grouping and cleanup impact U. Neither justifies an untested gameplay correction.
- Prior spawn guard candidate [f3e94fe][SPAWN] was published **before** this analysis redirect and is immutable here. Earlier H: 624 modeled original/candidate pair executions of parent death iterator through resumed Destroy and real replacement body to mocked engine creation/binding; 64 end-state requests suppressed, 560 other stock outcomes unchanged (32 ordinary running-match replacements, 48 elimination cases, 208 unrecognized side). Actual Android, real engine and owner gameplay were not tested; host harness remained uncommitted when user redirected. No new replay of this guard in atlas work. Candidate is not a deployed game fix.

### Player lifecycle is separate

Team player health tdhps.hp+0x10, TD+0x30, `复活中` +0x28 and wudi+0x39 are not AIHP fields. tdhps.shang 0x5887b0 has string dispatch sdd; separate player movement/animation/respawn functions exist in manager and other classes, including TD.fua iterator 0xcffe08. This lane did not establish complete authoritative player death admission or all actor-state writers. Do not infer semantics of wudi from its name or transplant AIHP over latch to tdhps.

## 4. FFA: GR, grAI, grsethp and grhp (sa8)

- GR.Awake 0xd158bc initializes static owner and derives max+0x28 from team preferences; GR.root+0x10 comes from bl_l discovery. GR.Start 0xd15bc0 uses max, random roster index and root marker, requests instantiation and per-actor id/type/root-list assignment (0xd15e58–eac). `rl` prefabs, `root` marker array, `roots/lists/list` are separate fields. FFA uses retained-object respawn, not TD.grup/blup; prior FFA original control flow [F] maps grAI.oves death, 3s wait, reposition, 0.1s wait then reactivation/HP reset.
- New control-flow distinction: grAI.oves initial stage **only calls GR.setRls** when its `was` flag +0x55 is set and current mode+0x10 is 8 (0xceae4c–ecc). Not every death increments GR.rlss; complete contributors to was remain U. Separate grAI.enemy attacker, acquired sde and grsethp.shp damage receiver fields.
- GR.setRls 0xd15a40 increments rlss+0x24 and updates UI before result gate. Counter >=60 and !GR.over+0x3C sets latch then requests audio, sprite and bujis (0xd15ac0–b34). GR.bujis.MoveNext 0xcf6164 sets wins true, yields **6s**, persists constant `zongfen=60000` at 0xcf6260 and requests `msui2` 0xcf629c. This is distinct from TD's five-second, mutable-score result. Result award/consumption not verified. Unlike TD's first-counter path, FFA result admission checks its own over latch before starting.
- grhp.player owner at dump 198330–198357 (not in filtered AI catalog) hp+0xC, hps+0x10, zhus+0x14, fire+0x18, wui+0x1C. CS grhp.Update 0xccb2e8 publishes hp text, checks hp<=0 and another object's +0x68 byte, sets that latch, zeros hp and calls fuse(3) at 0xccb3c4; grhp.fuse 0xceb5f4 performs timed UI/component/relocation sequence and later writes player HP and clears same dependency latch. Exact secondary class identity and correct player lifecycle under match end remain unresolved; no assertion that same owner controls grAI's oves.

## 5. Melee: dz / dai / AIHPs (sa4)

Original dz.Start 0x9f9eb0 discovers side markers, chooses player team, calls chus 0x9fa050 and chusa 0x9fa248. Registry 14+13 distinct melee prefab identities; independent melee actor health AIHPs.hp+0x0C float and dai.fuset.MoveNext 0xce6cb4 (separate waits and reposition). No TD replacement assumption.

**New CS match result:** dz.Update takes frameCount and samples every tenth frame (0x9fa80c–830); displays dz.grss+0x5C / blss+0x60, then reaches result if either >=150 (0x9fa8c8–d8). Persists dz.fens+0x48 times 100 to zongfen (0x9fa8dc–f8), chooses msui/msui2 using 10000 threshold and requests scene load directly (0x9fa974). No equivalent local end-latch read in this reviewed Update tail. Actual engine scene transition and resulting reentry not observed, and score-writer accounting remains incomplete.

## 6. Other modes: additional source-grounded ownership

### Selector0 — mos/sdf/ctte

C/D, not complete instruction review. mos fields include role/population/score/round candidates (`zon`+0x10, `don`+0x14, `rl`+0x28, `rlmax`+0x2C, `ren`+0x50, `timer`+0x60, `zonfe`+0x88, `ti`+0x12C/`tis`+0x130, `dunhp`+0x144), role prefab arrays near +0xF0–FC. mos.Start 0xcde61c sets up scene/UI references and starts startuis; Update 0xcde918 dispatches multiple original coroutines (`bujis`, `bbgsd`, `resd`, nanos) and references combat-role/score text; mos.zhuansheng 0xce06d0 (rebirth-related literal) has direct sfais caller. mos.resd.MoveNext 0xcf1f00 references zongfen, result scenes msui/msui2, wait and scene-load. ctte.Start 0x9ed9bc, Update 0x9efacc, fuhuo 0x9f113c are declaration-level additional lifecycle owners (dump 187850–187964), sdf has references to mos and ctte (192972–193007). Do not equate those names to a tested infection ruleset. Full role trigger, survivor counters, exact timer, score arithmetic and win condition U.

### Selector2 — ttl / ttl_ce / tlss / fenst

- ttl.Update 0x58e65c may call ttl.chong through input predicate; ttl.chong 0x58e688 and ove 0x58e8ac use player and jindu[guan] transforms, component disable/enable and original position/rotation operations (CS). `guan`+0x14 is a stage/progress index, not actor ID.
- ttl_ce class (dump 194204–194226) contains ttl+0xC and fenst+0x10. OnCollisionEnter 0x58eb58 tests a tag-string result then tail-calls ttl.ove (0x58ebf8). OnTriggerEnter 0x58ec0c has three tag-comparison branches: one calls ove (0x58ed20); a second retrieves a trigger component, sets fenst.zh=1 when the component's +0x10 byte is set (0x58ed94); otherwise compares component integer payload+0xC > ttl.guan to advance index (0x58edf4–ee3c) and invokes ttl.yls audio (0x58ee58). Third comparison returns without same follow-up action in this slice. Exact literal tags/generic component identity and actual scene attachments require source→serialized join. No guessed final-trigger semantics beyond those writes.
- fenst.Update 0x9fe6c8, dump 188504–188555, is a separate *elapsed* clock: if !zh reads a per-frame float time getter 0x4314c0 and adds to m_Timer, converts to integer time (0x9fe794–c8). On first zh & !kes sets summary text, kes=1 and activates tlui (0x9fe700–790). This is not the team countdown. fenst contains declared WWW-based iterators; not inspected or invoked, and no network or ranking authority established. tlss declares collider/UI refs and hus/max methods (dump 200643–200663).

### Selector5 — TZ / tzhp / tztims

- TZ.Start 0x4fbeb0 stores static manager, initializes score text & round label; TZ.Update 0x4fc300 has direct string-coroutine dispatch for ts1..ts29 and separate jia/bosd, stage counters `zog`+0xC, `dog`+0x10, `gsize`+0x14, se+0x18, `fens`+0x1C and private ting+0x34, prefab arrays/positions and UI references. Some branches zero or alter gsize and se before dispatch. Twenty-nine iterator names are not proof of 29 playable maps or all waves.
- TZ.gsg 0x4fbfb0 computes input minus one, compares with 30 (signed upper-bound only in this body), conditionally stores dog+0x10 (0x4fc004) and emits a notice literal “change successful next stage” or invalid value. Whether its UI caller enforces lower bound and actual user-visible stage control U.
- TZ.sheng 0x4fc070 activates shui+0x8C and writes summary text using fens+0x1C and ovest+0x90 (“score” and “death count” literal references), no direct scene transition in this body. AI_taitan.Update has mapped call 0x77e8a4. TZ.chu 0x4fc1d8 separately writes `log=1` and requests async `newmain` scene (0x4fc234/274). Distinguish summary and menu exit.
- tzhp.Update 0x591104 owns player HP+0xC and independent fus+0x10 latch: HP<1 clears VIP flag, sets fus and dispatches original iterator. tzhp.fuse.MoveNext 0xb6f49c contains several scaled waits, relocation calls and health/state restoration through 0xb6f8d8; do not count its presentation or activation as proof of complete gameplay. tztims separate timer component (dump 200892–200922, Update 0x5914f8) and TZ.tim+0x80 link are mapped; all stage-specific clock rules and actual wave actor populations remain U.

### Selector6 — ZJ and related trigger/actor records

- ZJ.Start 0x808184 verifies current sa==6 at 0x808228/2b0, finds initial object and calls chus 0x808250; if jins+0x28==0, writes 1 and starts daojishi (0x808268–27c). Chus 0x80836c uses player+0xC, trans+0x10 and original component disable/move/rotation/enable flow. Countdown iterator 0xd09f80 references ordered escape-time 10..1 messages and hunt-start text; it subsequently calls zai 0xd0a478. Native timing sites are C here, not measured duration.
- ZJ.zai 0x808798 selects random entries from separate spawn & prefab groups and instantiates under manager; ZJ.se 0x808a48 selects fus1+0x1C marker and sheng+0x30 prefab via two independent Random.Range(0,length) calls 0x808aa8/acc, gets marker transform and instantiates 0x808c44 then parents to manager at 0x808cac. Catalog zuai.Update directly calls ZJ.se at 0x59e19c. Full actor count/eligibility and valid runtime spawns unknown.
- ZJ.Update 0x808564 displays zhp+0x18 and tags+0x2C; zhp<1 **or over+0x40** goes to result UI writes and “mission failed” literal at 0x8086bc; ZJ.shengs 0x809054 writes “victory” result text plus animation flags and activates tui. It does not prove that a success prevents following Update's failure branch. Both presentation paths use shared UI; verify actual mutually exclusive outcome and caller conditions. ZJ.qing 0x808ccc iterates original objects/components, writes jins-related state to a helper; no verified cleanup completion. zjchuan.OnTriggerEnter 0x59c98c calls qing at 0x59cce4 after relocation/component changes. Other trigger owners pens / pensd (dump 199359–199483) reference ZJ; exact target role and complete objective interactions remain U. No new test of chase/combat behavior.

## 7. Key corrections and next research questions (analysis, no edits)

1. **There is no universal “match over” latch or timer.** TD.kes, jiess, start, qings; GR.over; dz frame-gated result; fenst.zh/kes; ZJ.over and distinct TZ state govern different systems. A terminal UI may leave outstanding actor work. Treat result request, acceptance, cleanup, next birth and finished scene as separate events.
2. **Spawn and death paths are not interchangeable among modes.** TD creates/replaces, GR retains and repositions, dai owns different health and reposition iterator, special-mode managers own role/actor arrays. Initial roster counters, per-actor statistics, transform hierarchy, component state and logical lifetime are all separate.
3. **Duplicate/late result risk in team mode is static, not demonstrated runtime failure.** Recheck original result-admission chronology, real callback delivery, actual side-specific presented outcome and exactly-once scene/persistence when appropriate. Do not add a second scoring system, transform the source or suppress stock callbacks in this atlas.
4. Highest-leverage unknowns for a future research wave: source-correlated selected mode/map and actual round result for each reachable manager; true mode menu labels and supported population bounds; owner-exact spawn marker bounds and actor membership; complete original TD/GR/dz score source/recipient identity, winner sprite binding and post-result UI scene ownership; selector0 role lifecycle; selector2 trigger schema and timing boundary; selector5 wave/actor registry joins; selector6 success/failure trigger chronology; selectors3/9 actual availability. For each, distinguish failed, unattempted, static code reachable and actual engine observed. Clock and scene epoch should never be derived merely from a timer name or pointer.
5. Signed owner control/stationary diagnostic reports remain separate O evidence. No new device run, change to protected main, gameplay patch publication, arm hook implementation, raw asset transfer or test claim resulted from this wave.

[O]: https://github.com/despairarc000/cfmobileoffline/tree/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f
[W]: https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/vault/OFFLINE_AI_MODE_WIRING.json
[C]: https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/vault/OFFLINE_AI_FUNCTION_CATALOG.json
[T]: https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/findings/TEAM_BOT_BEHAVIOR.md
[P]: https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/findings/TEAM_PERCEPTION_AND_ASYNC_OWNERS.md
[F]: https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/findings/GRAI_ORIGINAL_APK_CONTROL_FLOW.md
[SPAWN]: https://github.com/despairarc000/cfmobileoffline/commit/f3e94fe119c63a3f72dfd44dc4bb66cc9f342f49
[WIT]: https://github.com/despairarc000/cfmobileoffline/commit/3a33f16164400db003c73e55906c79c881f83dee
