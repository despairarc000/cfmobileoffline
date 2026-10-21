# Team bot behavior: GRais, TD, fdis, cess and AIHP

Date: 2026-10-19. Original native SHA-256 `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`; metadata SHA-256 `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`. Build/provenance and mode boundary: [controller routing](OFFLINE_AI_CONTROLLER_ROUTING.md). Evidence is confirmed-static unless explicitly labeled host replay or inference. No Android behavior is confirmed.

## Ownership chain

```mermaid
flowchart TD
  Mode["moskket.Start / stt.sa"] --> TDManager["TD: team spawn, scores, match state"]
  TDManager --> Bot["GRais: movement and combat decisions"]
  Sensor["fdis: tag scan and ray visibility"] --> Bot
  Bot --> Aim["cess: body/waist aiming"]
  Bot --> Nav["Original NavMeshAgent"]
  Bot --> Shots["kii1 / kii2 iterators: animation, ammo, audio, damage"]
  Shots --> PlayerHP["tdhps: player damage"]
  Shots --> BotHP["AIHP: team bot health"]
  BotHP --> Death["AIHP s1: wait, destroy, respawn decision"]
  Death --> TDManager
```

`pnst` is another attached helper. Its `tt 0x963934` body contains randomized ray/impact work; presence alone does not prove it drives movement. `GRais.jump` changes jump animation based on enabled/off-mesh state; it is not proof of a separately integrated manual off-mesh traversal policy.

## Function map and behavior claims

All high-confidence rows below use native calls, field writes and/or decoded original components, not names alone. The catalog retains more methods and direct edges than this table.

| Area / claim | Main methods / RVAs | Confidence / evidence and reasoning | Boundary / next falsifier |
|---|---|---|---|
| TD binds team, enemy tag, route tag and identity on spawned characters. | TD.Start `0x4F9694`, chus `0x4F9B68`, grss `0x4FAFE0`, blss `0x4FB298`, grup `0x4FB550`, blup `0x4FB774` | High / confirmed-static. Shared twenty-character registry and matching GRais/AIHP/fdis offsets. Spawn points come from gr_l/bl_l; characters from grs/bls. | Observe one live spawn and confirm assigned team, tags, prefab ID and controller. |
| GRais initialization equips a single firearm clone, caches helpers and schedules Updates. | Start `0xD17F88` | High / confirmed-static. `gose` controller/weapon selection, clone `+0x5C`, hand `+0x60`, ammo `+0x64`, damage `+0x68`; caches AIHP/cess/fdis/agent. Calls InvokeRepeating for `Updates` with delay 0 and repeat 0.1 seconds. | Actual weapon/animation state and scheduler cadence require phone observation. No knife slot or live switch is established. |
| Decisions are gated twice: InvokeRepeating plus frameCount modulo five. | Updates `0xD187B0`; gate `0xD187F4..0xD18824` | High / confirmed-static plus host ARM replay. Only frames divisible by 5 reach the rest of this method. Alive check uses AIHP.hp; dead branch disables agent and clears aiming. | This is not simply a fixed 10 Hz decision loop. Timer/frame phase can reduce execution; aliasing/stall is a hypothesis until measured on the phone. |
| Roaming chooses tagged road points and uses original SetDestination. | lus `0xD18A84` | High / confirmed-static. One-time `ove +0x30` selection, random Roadpoint index, stored target `mus +0x3C`; random `sui` 0.5..20; geometric distance comparison approximately 1.8 m. Far route sets movement speed field to 6 and run animation; arrival sets speed field to 0 and selects wait/turn/next-point behavior. | This is geometric point-distance logic, not grAI's remainingDistance recovery gate. SetDestination result/path completeness is not checked in the inspected lus route. Do not reuse E1 predicates blindly. |
| Combat switches type and aims through helper state; fds sets speed field to 3. | Updates, fds `0xD18F38`, qin `0xD18F94`, CameraRotateToLookAt `0xD19668` | High / confirmed-static. fdis flags `se +0x1C`, `pl +0x1D`, `sd +0x24` gate branches; fds calls cess.ce(true,sde), goji1, then writes speed=3. qin clears wander/wait flags and calls cess.ce(false,null). | Speed is applied near the beginning of a passing Updates call, so later field changes can take effect on a subsequent pass. No verified cover selection or shoot-hide action exists here. |
| Perception scans tagged enemies and uses first accepted visibility, not a proven nearest-target policy. | fdis.Start `0x9FD704`, Updates `0x9FD778`, cha `0x9FD8D0`, CanSeePlayer1 `0x9FDA94` | High / confirmed-static. Schedules 0.2-second callbacks; refreshes tag array then loops. Raycast hit collider's exact GameObject must equal the candidate; matching alive bot sets se=true/pl=false and sde; qualifying player path sets se=false/pl=true and sde. | No explicit angular FOV or nearest-distance sorting is present in this method. Exact root/child hit identity can reject targets. Player checks are inside enemy-array iteration; empty-array behavior needs attention. Test one visible bot, player, occluder and child collider. |
| Aiming is delegated to cess, not wholly inside the decision controller. | cess.ce `0xA49348`, Update `0xA49354`, yaos `0xA4943C` | High / confirmed-static. ce stores enable/target; Update conditionally calls yaos with target transform; class has yao/shen transforms. | Body, waist and muzzle alignment at actual shot time remain unmeasured. A valid target is not proof of a valid muzzle direction. |
| Player and bot shots have distinct iterator/damage routes. | goji1 `0xD18FD0`, kii1 factory `0xD191B4`, kii2 factory `0xD1922C`; MoveNext `0xCF7AA8` / `0xCF7D4C` | High / confirmed-static. Iterator entry decrements ammo, sets shooting flag se `+0x6D`, triggers `ki`, plays iteme audio, calls kidd or kiddai, enables weapon effect and waits using iteme `+0xC`. Resume clears shooting flag. | Shot wait is weapon data, not the 0.1 decision timer. Animation/effects can occur even if damage does not. Confirm actual weapon cadence and health changes independently. |
| Reload owns shooting/availability flags and restores ammo after a wait. | rell factory `0xD19880`; MoveNext `0xCF7FF0` | High / confirmed-static. Clears ammee `+0x6C`, sets se, toggles Animator `rel`, plays reload audio, waits approximately 2.8 seconds, restores ammo from iteme `+0x1C`, clears se and restores ammee. | A future policy must not force fire or movement across this owner without preserving transition order. Check interrupted reload/death. |
| Bot-vs-bot damage body is unreachable under the documented integer RNG contract. | kiddai `0xD19448`; gate `0xD19498..0xD194AC` | High / confirmed-static plus host ARM branch replay under Unity Range semantics. Calls integer Range(0,1), compares result to 1, and branches to return otherwise. Valid result 0 never enters the subsequent target/AIHP damage body. | Scope is this damage route on this exact native build, not every damage source or every mode. Actual RNG implementation/installed build is not executed by the replay. Falsify with a matched live call trace returning 1 for that call, another active damage route, or different installed bytes. |
| The player-damage gate is a reachable random route. | kidd `0xD192A4`; gate `0xD192DC..0xD192F0` | High / confirmed-static plus host control. Uses integer Range(0,2), proceeds only for 1, modifies tdhps health and calls shang. | The branch replay stops at the damage-body entrance. It does not prove damage amounts, player hit frequency, aim correctness or health changes on Android. |
| Team death/respawn replaces the character and has a different elimination branch. | AIHP.Update `0x77DF24`, zes `0x77E004`, tus `0x77E108`, hit `0x77E200`; s1 MoveNext `0x59E3B8` | High / confirmed-static. Death gate checks hp/over, updates score, triggers over/tus, starts s1. Iterator preserves ID, waits 3 seconds, destroys object; `TD.jm=false` calls grup/blup; `jm=true` decrements remaining team counts instead. | New per-instance state must be cleared/reclaimed for replacement objects and scene changes. Existing grAI.oves reuses its object and is not this lifecycle. Test both respawn and elimination separately. |

The [read-only original ARM replay](../evidence/diagnostics/replay_team_bot_gates.py) checks the RNG gate, its player-damage control, all frame residues 0..19, and the mode-activation prefixes for `sa=1/7/8`. [Results](../experiments/TEAM_BOT_GATE_REPLAY.json) passed. Unity calls are mocked. This is host execution of original bytes, not an APK change or confirmed-runtime gameplay.

Integer RNG reference: [Unity 2020.3 Random.Range](https://docs.unity3d.com/2020.3/Documentation/ScriptReference/Random.Range.html), fetched 2026-10-19: integer maximum is exclusive. Generated method mapping independently identifies `0x41F964` as `Range(int minInclusive, int maxExclusive)`.

## Original team prefab movement settings

All twenty decoded team agents have stoppingDistance=0, autoRepath=true, autoBraking=true and automatic off-mesh traversal; their Animators have applyRootMotion=false. Serialized speed is 3.5, while GRais applies its own speed field (serialized 6, then roam/combat/arrival writes). Eighteen have acceleration 8/angularSpeed120; two have acceleration20/angularSpeed500. Avoidance type varies (fourteen type1, six type4). These settings are not new policy behavior and do not prove runtime path quality. Full component identities/settings are in the wiring JSON.

## Melee is a separate owner chain

`dz.Start 0x9F9EB0`, `chus 0x9FA050` and `chusa 0x9FA248` use knife-mode character/spawn registries. `dai.Start 0x9F165C` chooses a knife category through dz.anis and one of four model arrays, attaches equipment at shou and caches ite3p. `wetype` is not established as a universal firearm/melee switch.

`dai.Update 0x9F1F34` gates work on frameCount divisible by eight, handles AIHPs/death and dispatches tms/zhuan. `killzhu 0x9F2618` and `killai 0x9F2974` use target-distance and NavMesh movement checks, then goszhu/gosai attack iterators (`0xCE781C` / `0xCE7258`). These contain Animator triggers, range/wait checks, audio helpers and damage-related calls. `fuset.MoveNext 0xCE6CB4` owns a separate wait/reposition/reactivation sequence. This is real third-person melee infrastructure, but transplanting it to a TD rifle character is not yet supported.

`ite3p.m0/m1/m2` at `0xCCDA7C/0xCCDAA4/0xCCDACC` simply play their respective AudioSources; invoking them is not an attack or animation contract. `qanimayor` remains a separate component. The unresolved integration is compatible weapon model/controller ownership, stab animation events/damage, safe cancellation and firearm restoration on an actual GRais instance.

## Remaining evidence gaps

Live controller/build identity for Shanxi; exact scene alias and scene NavMesh coverage; real callback/frame-phase cadence; original bot-vs-bot damage behavior and any alternative writers; body/muzzle/LOS/collider agreement; attack coroutine cancellation ordering; runtime GC/ABI/state lifetime; map cover affordances; and mobile performance remain unproven. Other catalogued controller families need semantic audits before becoming patch targets. No new tactical controller, melee travel or successful hiding is claimed.


## 2026-10-21 deeper perception and callback audit

[Original-byte investigation and 32 host cases](TEAM_PERCEPTION_AND_ASYNC_OWNERS.md) refine this report: empty enemy arrays preserve old visibility flags and skip player detection; player checks interleave with bot checks; zero player hp can pass its field gate; s1 resumes with unconditional aim/wander resets; jus creates a temporary presentation object rather than commanding navigation. E3 trusts the original flags and therefore does not establish fresh LOS. Complete roaming-route/arrival consequences and live asynchronous overlap remain untested. No phone result or gameplay patch in this research update.
