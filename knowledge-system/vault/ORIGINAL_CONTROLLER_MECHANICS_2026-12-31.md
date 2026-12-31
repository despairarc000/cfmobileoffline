# Original character-controller mechanics — cross-mode evidence appendix (2026-12-31)

## Scope and strongest claims

This is a read-only analysis of the original fictional game's character/AI systems. It extends the [canonical bot owner map](ORIGINAL_BOT_ARCHITECTURE_2026-12-31.md), not its replacement and not a gameplay design or implementation. Existing TDM tests are not rerun. The new work recomputes controller coverage and method/dependency relationships across **all 27 cataloged NavMeshAgent-field types**, prioritizes the non-team families, and identifies missing joins. The [machine-readable controller index](ORIGINAL_CONTROLLER_MECHANICS_INDEX_2026-12-31.json) lists per-class counts and named API callsites, including the unresolved zero-attachment types. It records only derived facts, not original bytes/assets.

**Evidence pins:** current documentation baseline `4b43cd57d747069b232edf7e92ebebfe7799fb71`; exact original archive `b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f`; function catalog **C** [OFFLINE_AI_FUNCTION_CATALOG.json](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/vault/OFFLINE_AI_FUNCTION_CATALOG.json), Git blob `067514266643ce88bd1957ca2c3a7a871f59f6b7`; serialized build/mode wiring **W** [OFFLINE_AI_MODE_WIRING.json](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/vault/OFFLINE_AI_MODE_WIRING.json), blob `44ff816eb108e752af52276a6c40cabf61634287`; original native SHA-256 `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`; metadata SHA-256 `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`; owner APK SHA-256 `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`. The separate Softonic serialized dataset is not substituted here. C/W independently re-read and parsed in this wave; no external game material, raw assets or binaries fetched for this wave.

Evidence labels: **[S-join] confirmed-static** mode prefix and exact serialized roster/attachment join; **[S-decl] confirmed-static** generated metadata declaration/field; **[S-edge] confirmed-static** bounded catalog named direct callsite or token (not ordered control flow); **[H]** archived host original-instruction fixture, scope as published; **[U]** owner observation; **[?]** unverified/inferred candidate. Numbers in hexadecimal are original-build RVAs/offsets and not a patch specification. A field name does not establish its semantics. Method counters and waits do not establish actual call rate, temporal order, complete reachable CFG, or current gameplay. A zero count in C's filtered named edges is not absence from the game.

## 1. System decomposition and ownership map

```text
AI/character-controller system (not a universal AI)
  Mode selection / lifecycle authority
    stt.sa +0x10 -> moskket.Start 0x95e318 activation prefixes
      TD (sa1/sa7) -> GRais, AIHP, fdis, cess, pnst
      GR (sa8)     -> grAI, grsethp, enemys_gr, jiaodu
      dz (sa4)     -> dai, AIHPs
      mos/ctte/sdf (sa0) -> sfais parent link established; sfai/sbot/killt candidates
      TZ/tzhp (sa5) -> TAI, AI_taitan, TZboom candidates
      ZJ (sa6)      -> zuai callback link established
      ttl/ttlce/tlss (sa2), tdhps (sa9) -> actual bot owner unknown
      unreported sa3 -> unknown, not a proof the mode is impossible
  Per-controller logic
    callback scheduling (Unity Update / Invoke / coroutine / string dispatch)
    object refs, flags, targets, particular sensor/selection helpers
    NavMeshAgent requests (claims intent, not connectivity or successful travel)
    Animator parameters and other presentation (not a movement result)
    separate consequence/health component or controller's own health state
    separate pending iterator owners, reinitialization/retirement/manager results
  Supporting agents and components
    ambient candidates chickenAI, fesd, guis; no hostile-role presumption
    presentation/reporting martk, kisui, pnst, jiaodu, Animator
    helpers may not contain a NavMeshAgent field; missing attachments not dead code
```

Mode rows below are exact W reviewed activation-prefix sites. The retained snapshot has 186 rows for 9 observed selector values; it does not establish all later changes, menu labels, or live component selection.

| Mode sa / enabled fields and source RVA | Catalog manager record(s), recovered / enabled | Controller ownership confidence |
|---|---|---|
| 0: sdf 0x95e4e4; mos 0x95e504; ctte 0x95e5c4 | mos 38/0 (37 levels + shared record) | sfais.zhuan→mos direct; sfai/sbot/killt distinct possible families. Exact character-array joins unknown. |
| 1: td 0x95e8bc, tdhps 0x95e930; TD.jm=false per original route review | TD 38/0 (37 complete scene manager records + empty shared component); tdhps 38/0 | [S-join] TD grs/bls→20 GRais roster, including own AIHP and fdis. |
| 2: ttl 0x95ec84, ttlce 0x95ed44, tlss 0x95eec4 | ttl 38/38 | Objective-path evidence; active AI roster unknown. |
| 4: dz 0x95f044, tdhps 0x95f0a4 | dz 37/0 | [S-join] dz grs/bls→27 dai/AIHPs. |
| 5: TZ 0x95f398, tzhp 0x95f5b8 | TZ 37/37 | AI_taitan callback → TZ; typed references in TAI/TZboom; exact roster decoding joins unknown. |
| 6: zj 0x95f9a0 | ZJ 37/37 | zuai.Update→ZJ.se; exact array join unknown. |
| 7: td 0x95fb44, tdhps 0x95fbb8; TD.jm=true per original route review | same TD as sa1 | [S-join] same character family, different match/retirement branch. |
| 8: grd 0x95fecc, grhp 0x95feec | GR 37/0 | [S-join] GR.rl→24 exact grAI character identities; one extra recovered grAI attachment is outside registry. |
| 9: tdhps 0x96036c | see above | Unknown AI owner. |

**Critical dependency distinction:** `PlayerPrefs["type"]` is not `stt.sa`; `stt.jm` (+0xC) and `TD.jm` (+0xA4) are on different objects. Manager serialized enable state is not proof of selected/live mode. C includes 38 moskket records (all enabled), 37 stt records; 38 mos records disabled, yet W enables mos in sa0. Conversely TZ/ZJ/ttl are serialized enabled although W explicitly disables non-selected managers. A single enable/health flag cannot identify a controller family.

All three exact TD/GR/dz roster prefab identity sets are disjoint. 14 names shared by all three families do not change that; two TD prefabs carry disabled sbot components as separately recorded in W. A live GO with familiar appearance, matching tag, numeric id, or memory address is not a proof of current logical identity.

## 2. Coverage and new cross-family movement/state census

From C: 726 application types indexed; 4,076 methods scanned; selected 176 types/1,194 method records; 85 serialized nodes extracted, 45 failed. In the selected 27 types with a NavMeshAgent field, 14 types have recovered component records, totaling **171 attachments, 164 enabled**, 141 ordinary methods and 40 generated iterator types. The other **13** have zero recovered attachments, 130 ordinary methods and 26 iterator types. Ordinary-method count includes constructors and iterator factory methods; iterator declarations are separate from ordinary class methods. Count distinct *named sites*, not observed invocations. All 45 named NavMeshAgent.SetDestination call/tail sites and 73 speed-setter sites are identified in the JSON appendix; **25/45 and 42/73** respectively occur in the 14 families with any recovered attachments; **20/45 and 31/73** lie in the 13 zero-attachment families. No claim that any particular callsite runs in a selected match.

| Family | Attachment / enabled | Ordinary methods / iterator types | Named WaitForSeconds sites | Named SetDestination / speed sites | Entry anchors |
|---|---:|---:|---:|---:|---|
| GRais | 20/20 | 16/5 | 5 | 1/1 | Start 0xd17f88, Updates 0xd187b0 |
| grAI | 25/25 | 14/3 | 4 | 1/2 | Start 0xcc8b40, Update 0xcc90f0 |
| dai | 27/27 | 17/5 | 7 | 4/2 | Start 0x9f165c, Update 0x9f1f34 |
| sbot | 26/23 | 17/5 | 5 | 4/8 | Start 0x964edc, Update 0x965690 |
| sfai | 16/13 | 13/4 | 12 | 3/10 | Start 0x96aa30, Update 0x96ac20 |
| sfais | 5/5 | 18/4 | 13 | 2/3 | Start 0x96ccfc, coroutine-driven upd 0x96d054 |
| AI_taitan | 3/3 | 13/7 | 16 | 3/2 | Start 0x77e31c, Update 0x77e4d4 |
| TAI | 9/9 | 5/2 | 3 | 1/3 | Awake 0x4f8920, Update 0x4f8bac |
| TZboom | 1/1 | 5/2 | 2 | 1/3 | Awake 0x7f6028, Update 0x7f62c8 |
| killt | 3/3 | 8/2 | 4 | 1/5 | Start 0xcd2d8c, Update 0xcd2f04 |
| zuai | 3/3 | 4/1 | 2 | 1/2 | Start 0x59daa8, Update 0x59dc60 |
| chickenAI | 30/30 | 6/0 | 0 | 1/0 | Start 0xa49a5c, Update 0xa49ae4 |
| fesd | 2/1 | 2/0 | 0 | 1/0 | Update 0x9feb60 |
| guis | 1/1 | 3/0 | 0 | 1/1 | Start 0xccb684, Update 0xccb70c |

All rows [S-edge/S-decl], not new native instruction replay. The lower-bound named API count for GRais is not the complete movement analysis (the existing team audit has additional resolved helper-level writes). Never infer a single speed writer from a count of one filtered direct edge.

New cross-family dependency facts [S-edge]:
- Only chickenAI and grAI name the direct pathPending, velocity and stoppingDistance reads; dai also has hasPath; AIBehaviour, chickenAI, grAI have remainingDistance. None of the 27 contains a named direct NavMeshAgent.pathStatus, ResetPath or CompleteOffMeshLink call in C. Missing filtered call is not unavailable engine functionality or a complete behavior defect diagnosis.
- Exactly 3 recorded get_isOnOffMeshLink sites: GRais.jump, sbot.jump (0x96562c), sfais.jumps (0x96dd8c). This is link-state dependency, not a common physical jumping API.
- sbot <s1> and sfai <fus> and TZboom <ove> are additional asynchronous speed owners, unlike a simple one-tick action policy. sj/field names are not a cancellation contract. Sbot's own visibility-named method also requests movement (see section 3). Thus the controller has multiple decision/state-writing owners even before external health, match management and presentation.
- Zero-attachment controller types (not dead): AIBehaviour, GRai, bot1, cte, fai, gensui, geren, knidot, lvbot, tbot, tsui, ctee, PathAgent. Do not collapse `ctee` into mode-activation `ctte`, `GRai` into `grAI` or `GRais`. AIBehaviour has direct FindTarget tail branch per existing canonical correction; demo PathAgent's static path computation is not native GRais's current movement owner.

## 3. Non-team actor leaves, cross-ownership and blind spots

### Mode 0 association: mos with independently observed sbot/sfai/sfais/killt families

**Manager** [S-decl/S-edge]: mos has 38 records, 0 initially enabled. Its fields include GameObject arrays `cttess +0x48`, `ren +0x50`, `jseed +0xA4`, `生化 +0xF8`, `sfai +0x168` singular GameObject; `EnemyTypes enemyTypes +0x30` and `sdf +0x128`. These are declaration-level candidates, not proven exact roster paths. Awake 0xcde4f0, Start 0xcde61c, Update 0xcde918 (1,769 bounded reachable instructions), six iterator owners nanos/startuis/bbgsd/tss/bujis/resd. Start references string startuis; Update names bujis, bbgsd, resd, nanos and calls tehpUP at 0xcdf218. The exact token→native dispatch/order and lifecycle membership aren't completely established.

- **sfais** [S-decl/S-edge]: 5/5 records in sharedassets3; hp=float +0x18, agent +0x20, Animator +0x1C, player +0x24, mos field **GameObject** +0x30, Roadpoint +0x38, ct +0x48, separate run/se/shan flag bytes +0x4C/+0x4D/+0x4E. Start references DoCheck. Its exact generated `<DoCheck>d__35.MoveNext` 0xb698ac calls `upd` at 0xb69910, WaitForSeconds at 0xb69934; no established duration or wake timing. `upd` calls `zus/jumps/fusd` or `next/diyus` in reviewed branches, with `zus→zuse/zuss/ais`. sfais.ais 0x96e7e4 and zuss 0x96e600 request SetDestination at 0x96e930/0x96e70c; jumps reads off-mesh status. `zhuan 0x96ced0→mos.zhuansheng(Transform)` at 0x96cf7c gives stronger native association than filename/tag. Four generated iterators: DoCheck/fuse/Reloadd/seai. The distinction between inherited actor state, conversion/reinitialization, and replacement object ownership is not joined. Exact life/reset conditions and route actor authority remain unknown.
- **sfai** [S-decl/S-edge]: 16/13 records; 13 sharedassets3 +3 level27 (C file counts, not location of the three disabled flags). hp=float +0x1C, agent +0x24, Animator +0x20, player +0x28, mos GameObject +0x30, Roadpoint +0x3C, sde +0x44. Different health/agent layout than sfais; byte flags differ. Update 0x96ac20 (1,199 bounded instructions) calls diyu, xuns, dir, two visibility methods, and kisui.jia three named sites (0x96b104/0x96b2f4/0x96b424). CanSeePlayer1 0x96c2c4 and CanSeePlayer2 0x96c810 name direct Physics.Raycast at 0x96c4a8 and 0x96ca00. Update has two SetDestination sites 0x96bd9c/0x96ba70, xuns one 0x96c6c8; `<fus>d__56.MoveNext 0xb690f0` contains two distinct set_speed sites 0xb691b8/0xb696d0. blou, Reloadd and Reload separate wait owners. No proof names Reload/Reloadd imply the same action semantics or store ownership as grAI.rell; original strings include infection and transformation cues. Sender/receiver membership for the rest is open.
- **sbot** [S-decl/S-edge]: 26/23 records; resource 1, sharedassets3 23, level27 1, level15 1. Agent +0xC; embedded OffMeshLinkData begins +0x10; isjump +0x38, player +0x3C, Animator +0x40, sde +0x44, Roadpoint +0x60; se +0x8D. Its Update 0x965690 (1,240 bounded instructions) names jump, xuns, dir and CanSeePlayer1/2; sensor raycasts at 0x966e5c and 0x967388. **CanSeePlayer2 itself has SetDestination (0x967610) and speed (0x967638) sites. It is not a proven side-effect-free sensor callback.** xuns has two destination sites (0x9678dc/0x967ab0); generated `<s1>d__54.MoveNext 0xcf3674` has speed 0xcf3808 and destination 0xcf387c. Extra raycast 0x968c78 belongs to kidd1's action body, not equivalent to sensor sampling. sbot.Update→kisui.jia at 0x965950; sbot.kidd→shead.shp at 0x968490. This links to a shared consequence component but does not prove sa0 membership. The two disabled sbot attachments on TD prefabs reinforce why owner identity and runtime activation should be separately verified.
- **killt** [S-decl/S-edge]: 3/3 records, sharedassets3 1 +level27 2; agent +0xC, thp=float +0x10, Animator +0x14, sde +0x1C, mos GameObject +0x38, player +0x48. Update calls dir and martk.killss at 0xcd31a0, five speed sites and destination 0xcd34e0. Separate `<kii>d__24.MoveNext 0xced1e8` and `<kiii>d__25.MoveNext 0xced410` each call own action callback kidd/kiddd and wait; kidd→shead.spphp at 0xcd3fe8. Start string SH is not proof of matching sa0 controller manager; callback links say more than strings.

**Shared helpers** [S-decl/S-edge]: shead 82/82 recovered records, not 82 actors. It declares `sfais sfai +0xC`, Animator +0x10, float hps +0x28, self-family sheads +0x2C; has two distinct public methods `spphp(float,int) 0x96f7b0` and `shp(float,int,bool) 0x96859c`. kisui 38/38 declares GUI object +0x10 and `jia(string,string,int)` 0xcd43b8; martk 38/38 has visual/score cues. These are separate helper ownership edges, not proofs of health authority or direct manager binding. `cien`, `tbs`, `EnemyType`/EnemyTypes(s), SH, ctte and sdf lack selected C entries for full analysis; absence of catalog type differs from a selected type with 0 decoded attachments.

### Mode 5 association: TZ manager / TAI, AI_taitan, TZboom

**Manager** [S-decl/S-edge]: TZ 37/37 records; fields `Tsa[] sa1 +0x20`, GameObject arrays `g1 +0x2C`, `oves +0x48`, `run1/+0x4C, run2/+0x50, run3/+0x54`, `sui +0x68`, `tzhp +0x74`, `tztims +0x80`, `bosse +0x88`, `bos +0xA0`. Start 0x4fbeb0 references ROUND UI. Update 0x4fc300 names 31 distinct nonempty iterator tokens (jia, ts1..29, bosd) and 2 named StartCoroutine(string) callsites (0x4fcf58 and 0x4fc8e8); sec is a separate authored iterator. **32 iterator types, 64 named WaitForSeconds sites across their cataloged bodies.** Neither 29 map count nor 29 necessarily playable modes/rounds follows. Exact tsN itinerary, spawn object membership and runtime sequencing remain unresolved. sheng 0x4fc070 references score/defeat-count UI labels; chu 0x4fc1d8 calls PlayerPrefs.SetInt at 0x4fc234 and scene load at 0x4fc274. Manager result/scene transition is not actor replacement.

- **TAI** [S-decl/S-edge]: 9/9 sharedassets3 records; agent +0xC, player +0x10, Animator +0x14, tzhp +0x18, int thp +0x24, separate TZhps +0x28, over byte +0x2C, TZ +0x30. Awake and Update (0x4f8bac) with destination site 0x4f8db4 and speed sites 0x4f8f6c/0x4f8efc/0x4f91e0. skill/run iterators 0xcff474/0xcff1ac, wait owners; skill body names tdhps.shang at 0xcff7a0. No current health setter or lifecycle proof from fields alone.
- **AI_taitan** [S-decl/S-edge]: 3/3 records, 2 sharedassets3 +1 level3; TZhps tbot +0xC, hp=float +0x10, agent +0x14, player +0x18, Animator +0x24, tzhp +0x54, TZ +0x60. Update (0x77e4d4) directly calls css1 at 0x77e7e8 and TZ.sheng at 0x77e8a4. Update/zhui/css1 individually request destination at 0x77ea08/0x77f728/0x77ee00; two speed writers. Seven separate iterator families css2, zhuis, chuis, CCS, ting, run1, run2. chuis.MoveNext at 0x59eafc names tdhps.shang at 0x59ed44, css1 also at 0x77f0b4. Multiple action/wait owners plus manager callback, no universal death/recycle or timer contract.
- **TZboom** [S-decl/S-edge]: 1/1 sharedassets3 record. Metadata prefix through mark +0x3C matches TAI's field spelling/types; separate type/entry RVAs and tail fields (bl +0x40, GameObject references +0x44/+0x48/+0x4C). Awake 0x7f6028, Update 0x7f62c8; destination 0x7f64f8, speed two sites in Update plus separate `<ove>d__18.MoveNext 0xd076dc` speed at 0xd078b4; <run>d__20.MoveNext 0xd07b4c. Cannot assume identical state machine or shared life refs from matching prefix layout.

**New cross-owner warning:** W sa5 explicitly disables tdhps at 0x95f438 and enables tzhp at 0x95f5b8; C still records TAI/AI_taitan named direct calls to tdhps.shang. `tdhps` and `tzhp` are distinct spellings/types, and TZhps is also a separate declared reference. A disabled Unity component's ordinary method can still be called; the static observation does not establish which instance gets the call, actual active consequence, ignored call, or a defect. Before interpreting an animation or death count as authoritative, reconcile the destination object and callback execution order. `tzhp`/TZhps and manager arrays are missing from C's detailed selected class bodies.

### Mode 6 association: ZJ / zuai and independent objective ownership

ZJ has 37/37 recovered records. [S-decl] player +0xC, trans +0x10, kes +0x14, zhp int +0x18, fus1/fus2 GameObject arrays +0x1C/+0x20, size +0x24, jins +0x28, tags +0x2C, sheng array +0x30, over +0x40. Start 0x808184→chus at 0x808250 and string coroutine at 0x80827c; the only cataloged iterator daojishi.MoveNext 0xd09f80 has 11 named WaitForSeconds sites and countdown/start text. Update 0x808564 has failure UI; shengs 0x809054 has victory UI. Mode manager state is independent from actor health.

zuai has 3/3 sharedassets3 records. [S-decl] hp=float +0xC, Animator +0x10, agent +0x14, player +0x18, ZJ ref +0x1C, mark +0x24, shead +0x28, se/run +0x30/+0x31. Start 0x59daa8; Update 0x59dc60 names ZJ.se at 0x59e19c, destination 0x59e0a4, speed setters 0x59ddbc/0x59defc and two speed reads; akil.MoveNext 0xb73048 has two waits. No named direct raycast in its C family; not proof the actor lacks perception. This native manager callback proves association stronger than asset names but not a complete prefab→spawn join, relocation rule or current actor identity. ZJ result/trigger links stay separate from observed retirement/respawn.

### Modes 2/9 and ambient/support behavior

ttl declarations resolve `jindu Transform[] +0x10` and `guan **int** +0x14` (not a Transform array); also player +0xC. Update 0x58e65c→chong via 0x58e684; ttl has 7 ordinary methods and <kii>d__10.MoveNext 0xb6e620 with one named wait. Prior map report's objective/trigger references stand. `ttl_ce` and tlss detailed selected class bodies absent in C (moskket metadata calls field ttlce by name); do not copy a known bot owner into this mode. Selector9's sole enabled tdhps row supplies no bot roster; sa3 no reviewed branch.

**Support / appearance:** chickenAI 30 records across seven levels (level15 7, level21 1, level42 3, level43 5, level46 5, level47 3, level48 6). Its Update 0xa49ae4 calls idle 0xa49bd0, which has named direct pathPending, remainingDistance, stoppingDistance, hasPath and velocity reads at 0xa49c0c/30/54/90/b8; calls NewDestination at 0xa49d74. NewDestination 0xa49d88 calls NavMesh.SamplePosition and SetDestination at 0xa49e40/0xa49e8c. hit(int) 0xa49e9c has separate Animator trigger and hp declaration +0x14. No evidence these are combat-agent APIs or models for human navigation. Fesd, 2/1 level19, declares agent +0xC and array sha +0x10; Update 0x9feb60 has one destination site 0x9fed4c. Guis, 1/1 level21, declares agent +0x10, Animator +0x14, ass array +0x1C; Update 0xccb70c has direction/presentation tokens, destination 0xccb924 and speed 0xccbae0. Roles remain [?]; none is mapped to TD/FFA/melee roster.

## 4. Already-established main families: compact crosswalk only

No repeat of team/FFA/melee work. Consult [team decision contract](TEAM_BOT_BEHAVIOR_2026-12-31.md), [evidence receipts](TEAM_BOT_EVIDENCE_2026-12-31.md), [health/retirement](TEAM_BOT_DEATH_SYSTEM_2026-12-31.md), and canonical map sections 2–4.

| Layer | Team sa1/7 | FFA sa8 | Melee sa4 |
|---|---|---|---|
| Mode manager and ownership | TD.Start→chus→grss/blss, TD.grs/bls; separate runtime spawn arrays grf/blf | GR.Awake/Start→rl roster, root arrays; GR.setRls separate result owner | dz.Start→chus/chusa; grs/bls roster, own arrays and spawn setup |
| Scheduling | GRais.Start→Updates with cadence gate, fdis independent callback | grAI.Update owns acquisition and action dispatcher | dai.Update frame gate, tms/zhuan helpers |
| Perception & targeting | fdis.cha/CanSeePlayer1; sde +0xC, se/pl +0x1C/+0x1D; independent action-state se GRais +0x6D | grAI.add/raw; sde +0x40, act +0x24; enemy +0x60 is separate attacker ref | dai.zuse→zhuan, own target/health selection; not fdis |
| Movement and presentation | GRais.lus/fds/qin, jump + agent; cess, Animator distinct | grAI.NewDestination, arrival-gated path checks + agent; jiaodu/LookAt visualization | dai.killzhu/killai, agent and Animator; hasPath in own family |
| Health and lifecycle | AIHP int hp +0xC, over +0x10, TD +0x20; AIHP.s1 retires object and either replaces or adjusts survivors | grAI int hp +0x44, over +0x26; oves retains object while reinitializing. grsethp separate incoming helper | dai.AIHPs +0x30 (float hp +0xC); fuset own iterator, reset details unresolved |
| Asynchrony | GRais.s1 is route wait, AIHP.s1 different death iterator; TD.bujiss/bujis own result epochs | grAI.oves and rell/kii1 own distinct schedules, manager bujis separately | dai audioss/goszhu/gosai/fuset/dus independent |
| Not proven | complete path/physical jump, absolute target freshness, all state transitions, runtime lifetime identity | full cross-owner targeting, complete reachable path, exact actor lifetime and callback cleanup | attachment compatibility with team variants, complete target/action and reset table |

Further team distinction already found by independent exact original-slice host analysis [H], not rerun: `TD.kes +0x9C` timed match-end latch and `TD.jiess +0xB9` elimination latch are not interchangeable. Native candidate QA [5d0a19a](https://github.com/despairarc000/cfmobileoffline/blob/5d0a19a9c1b9dad053cc4f140f4e66fdf58daaa6/implementation/CANDIDATE_QA.md) also establishes archived unshipped lifetime-witness caller mismatch (ordinary bind not admitted) versus synthetic forced-good fixture. Neither is an Android observation of stock spawn failure. See this separate QA record for precise scope/counterexamples; do not repeat it or treat its candidate as integrated.

## 5. Corrections and evidence-gap ledger

| Existing ambiguous or historical claim | Current evidence and action |
|---|---|
| Historical grAI review implies physical rotation absent, 0.35 a firing re-engagement/cadence constant. | Original full grAI.Update flow includes LookAt; 0.35 tied to run-effect timing. Canonical map §3 corrects these; do not reuse historical [BOT_BEHAVIOR_REVIEW](BOT_BEHAVIOR_REVIEW.md)/[BOT_PATCH_NOTES](BOT_PATCH_NOTES.md) as current truth. |
| Similar controller field spelling is shared ownership. | sfais.hp+0x18 vs sfai.hp+0x1C; dai float AIHPs vs team AIHP integer; TAI/TZboom matching prefix but distinct type RVAs, AI_taitan has TZhps +0xC; zuai own hp; independent fdis/GRais.se. Never generalize type from offset. |
| All sensor-named methods are safe read-only helpers. | sfai two direct raycasts; sbot.CanSeePlayer2 also issues two movement-related calls. FFA raw and team fdis have their own branch semantics. Do not call any as a pure sensor on name alone. |
| Similar wait or action method names are shared behavior/lifecycle. | sfais scheduled DoCheck, sfai frame Update, differing wait owners; TAI/TZboom independent; TZ 32 iterators not 32 guaranteed active states. Counts do not prove exact state transition ordering. |
| An enabled manager or populated character field proves current mode/playable roster. | W mode prefix explicitly changes enable state; only TD/GR/dz have exact manager roster joins. sa0/5/6 direct callback links are partial; sa2/9 unknown; sa3 unreported. |
| Mode5's actor health route is already fully understood. | tdhps disabled by sa5 prefix but named calls still exist in TAI/AI_taitan; need actual object/instance and effect sequence. `tzhp` and `TZhps` lack detailed C entries. Not a proven bug. |
| Numbered TZ routines and ttl.guan show map/scene counts. | Numeric routine tokens do not imply map count. ttl.guan is int +0x14 and jindu is Transform[] +0x10. |
| Current AI prototypes or package candidates are original controllers or tested live behavior. | Earlier [model receipts](TEAM_BOT_MODEL_RECEIPTS_2026-12-31.md) and [dynamic design](TEAM_BOT_DYNAMIC_DESIGN_REVIEW_2026-12-31.md) are host/synthetic or proposed. Phase2 source `ecebf47f21458ce8d4c466fb64708cd4e8674e94`, stationary diagnostic packaging `72b7b400072fb728cbd4b763713f381219538173`, unshipped death `c342c3e10d576f370d0757e0d8d750069b3e9f3e`, spawn `f3e94fe119c63a3f72dfd44dc4bb66cc9f342f49` remain separate branch artifacts, not source of this original inventory. Owner-reported stationary result [U] is not proof for new lifecycle candidates, other modes, or adaptive integration. |
| The catalog can establish complete game AI or absence of missing behavior. | C indexed 726 types but selected 176; no direct pathStatus etc within filter; generated metadata + scene attachment absence not source or runtime proof. Failed ranges level32–41 and others remain unexamined. |

## 6. Coverage limits and smallest nonduplicative evidence needed

**Mapped:** team/FFA/melee original owner topology and key dependency paths (detailed existing research), 8 non-team combat-associated candidate families plus 3 ambient/support families with independent attachment and callback/API census. All 27 NavMesh-field classes enumerated. Exact direct-call relationships within catalog, no claim that all game methods or every AI behavior has been understood.

**Open next evidence, once user requests further analysis** (no new gameplay edits or instrumented APK packaging in this wave):
1. Priority: identify actual owner-linked mode and map on an ordinary match and exact signed local build. Preserve the current owner-reported stationary diagnostic result separately from the unchanged-gameplay control and original stock behavior. The phone observation is not an internal trace.
2. For sa0, reconcile exact mos serialized actor arrays/GO bindings against sfai/sfais/sbot/killt; verify SH/sdf/ctte and child health helpers; mode membership should precede semantic interpretation. Compare named callback and iterator order only when needed; do not repeat all TDM research.
3. For sa5, resolve TZ sa1/g1/oves/run1..3/sui and tzhp/TZhps/tdhps object relations; choose representative original state/round lifecycle records rather than infer 29 independent maps or actions.
4. For sa6, link ZJ typed manager fields to zuai exact object references and trigger-based lifecycle; ensure map objective evidence and actor state remain separate.
5. For sa2/9, inventory missing derived manager/helper methods and resolved scene ownership before claiming a bot behavior map; sa3 remains unreported.
6. For every active family, separately observe selection, schedule, lifecycle admission/identity, movement request/result, actual animation, manager response and pending async work. Need field-writer semantics, exact native callback admission, current instance binding, teardown/reinitialization and test record before asserting reliable gameplay. No stock/host/live evidence promotion.

No original assets, APK, gameplay modifications, native experiments, real-world advice or package changes. The report is a documentation-only dependency index for future investigations.
