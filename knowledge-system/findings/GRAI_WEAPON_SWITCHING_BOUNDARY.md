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

