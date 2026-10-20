# Bot weapon registry and melee switching boundary

Date: 2026-10-18. Exact original APK SHA-256 96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209. This is static research, not a phone result.

| Claim | Confidence / evidence | Provenance and reasoning | Boundary / next falsifier |
|---|---|---|---|
| grAI equips one clone during Start and has no mapped melee switch routine. | High for inspected body, confirmed-static | grAI.Start 0xCC8B40..0xCC90F0: select gose controller array, choose nanwen1/2/3, instantiate clone +0x34, parent to shou +0x38, initialize ammo/damage from iteme. Generated grAI layout lists one clone/item, not a knife slot. | This is not proof no third-person knife support exists elsewhere. Find a real bot switching writer, model attachment and matching third-person stab clips before integrating. |
| All 37 decoded gose registries have three firearm animation choices. | High, confirmed-static serialized ranges | [Curated registry](../evidence/manifests/GRAI_E2_WEAPON_REGISTRY.json): male nanM4A1/nanM136/nanM700; female m4a1/m136/m700; TD male m4a1/m136/m700; TD female TDM4/TDM136/TDM700. Native branches item==0/1/2 choose nanwen1/2/3. | Serialized references are not active mode/instance proof. Check actual phone mode/controller. |
| The inspected bot weapon categories contain 32 named firearm models, without a mapped melee entry. | High within decoded registry, confirmed-static | nanwen1 includes AK/QBZ/AN94 rifles; nanwen2 Gatling variants; nanwen3 M82/sniper variants. Exact GameObject identities/file references are retained in the curated registry. | Other registries/serialized ranges may contain knives; this does not say the APK lacks knife assets. |
| qanimayor exposes qv/yins and arrays of models/controllers, but no connection from grAI is established. | High for generated declarations; low for safe reuse | qanimayor.qv 0x964884, yins 0x9647F4, Update 0x964700; two decoded component records. grAI.Start neither stores nor invokes qanimayor in the reviewed body. | Do not call a different object's switching routine with a grAI pointer. Trace owning component, controller/avatar, third-person attachments and action events. |

The user requests melee travel with random double stabs. E2 does not implement it. It preserves the bot's original firearm and damage path; a rifle animation is not presented as stabbing. The remaining work is to map an actual compatible third-person knife model/animation/action path, restore the firearm before engaging, and validate travel/stab/damage/lifecycle ownership independently.

The original serialized bundle contains undecodable ranges. Only successfully decoded original ranges were used; no zero-filled/synthetic asset or game payload was committed or packaged.

## Wider-family correction (2026-10-19)

The grAI-specific limits above remain valid. The [wider audit](OFFLINE_AI_CONTROLLER_ROUTING.md) now identifies distinct third-person knife bots under dz/dai with AIHPs, four knife model arrays and attack iterators; see [team/melee ownership](TEAM_BOT_BEHAVIOR.md). This does not establish a safe firearm-to-knife switch for GRais, which is the team family relevant to the user's reported test. ite3p.m0/m1/m2 only play audio. Do not equate separate knife support with an implemented travel/stab feature or with a compatible player qanimayor API.


## Team roaming knife-switch dependency audit (Helper, 2026-10-20)

**Question:** Why is there no gun -> knife while roaming without a visible enemy -> gun upon threat feature in the user's TD/team-respawn mode?

**Confirmed-static, exact original build:** The current E1/E1D/E2 payloads hook **grAI**, while TD instantiates **GRais**. Moreover, GRais and the separate dz/dai melee class have incompatible managed instance layouts. The offsets below are generated IL2CPP metadata fields listed in [OFFLINE_AI_FUNCTION_CATALOG.json](../vault/OFFLINE_AI_FUNCTION_CATALOG.json), not interchangeable C++/C# objects:

| Ownership | TD firearm GRais | Melee dai |
|---|---|---|
| Animator | ss at +0x18 | ss at +0x14 |
| Hand attachment | shou GameObject at +0x60 | shou Transform at +0x48 |
| Health | AIHP at +0x50 | AIHPs at +0x30 |
| Weapon | clone GameObject at +0x5C; gose at +0x7C | knife equipment arrays fuse +0x38 / sha +0x50; dz at +0x24 |
| Combat | goji1, kii1/kii2, rell, kidd/kiddai | killzhu/killai, goszhu/gosai, fuset |

Calling dai methods on a GRais pointer or borrowing dai offsets is unsafe; e.g. the +0x14 field would be interpreted as an Animator despite GRais storing a GameObject there. Likewise, dai knife attacks expect a different health/equipment/lifecycle chain. This is **not** evidence that a properly adapted, separately implemented switch is impossible.

**Alternative helper boundary:** qanimayor has exactly two recovered serialized components and **zero enabled** components in the intact decoded assets used by the catalog. Its qv at 0x964884 directly calls yins at 0x9647F4; Update at 0x964700 calls yins and Animator controller/trigger APIs. The GRais.Start direct-edge list does not include yins. This does not rule out runtime enabling, indirect calls, or attachments in undecoded UnityFS ranges; it specifically refutes assuming an already-active, GRais-compatible qanimayor switch.

**Narrow next milestone, before melee damage or double stabs:** Verify the installed original build and active TD/GRais controller on the phone; identify a third-person knife model, matching avatar/AnimatorOverrideController and compatible GRais hand Transform; demonstrate a reversible **visual-only** rifle/knife/rifle equip state on one GRais bot in roaming. The switching policy should use fdis's *verified current target* state to distinguish target absence from a target merely outside view, and must not replace the original fire/reload/AIHP respawn owners. Restore rifle before any original shoot/reload action, cancel transient state on death/replacement, and then study actual melee attack/damage only as a separate follow-up. Whether such a compatible avatar/controller pair exists is **unverified**.

**Evidence/validation:** 13 read-only consistency assertions passed against the checked-in 2026-10-19 method/field catalog and current GRais/dai/qanimayor records; this is catalog validation only, not re-disassembly, host game execution or Android gameplay proof. Source original native SHA-256 ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e. No APK, original evidence, binary, hook or Android install changed.

