# STOP — migrated mixed research document

**Do not continue research from this mixed document as the primary knowledge base. Stop here, read `knowledge-system/README.md`, then use the modular system:**

1. `knowledge-system/findings/REVERSE_ENGINEERING_FINDINGS.md` for static facts and constrained interpretations;
2. `knowledge-system/decisions/PLAYER_LIKE_POLICY_ARCHITECTURE.md` for proposals, explicitly not implemented behavior;
3. `knowledge-system/experiments/EXPERIMENTS_AND_ACCEPTANCE.md` for test gates and result format;
4. `knowledge-system/findings/OPEN_QUESTIONS.md` for the next falsifiable tests;
5. `knowledge-system/KNOWLEDGE_SCHEMA.md` for confidence and provenance rules.

When adding new evidence, update the relevant module and route, do not append another mixed narrative here. This file is retained as a historical synthesis and is not runtime proof. Its exact pre-migration source is preserved at `vault/legacy/BOT_RESEARCH_2026-10-18_SOURCE.md`; provenance is in `evidence/manifests/MIXED_RESEARCH_IMPORT.json`.

---

# Player-like CrossFire Mobile Offline bots — research synthesis

Status: **research and executable Python-policy evidence**, NOT a new native bot patch. Verified against the small text extracts in this repository and primary Unity/Game-AI references as of 2026-10-18. No original APK, extracted binary, assets or decompilation dump is stored in this research branch.

## Executive finding

**Main recommendation: preserve Unity's NavMeshAgent, Animator, aiming, damage and firearm systems, but replace/influence the HIGH-LEVEL choice of target, tactical destination, position, state and timing through one guarded per-bot policy owner.** The bot goal is player-like *decisions under believable information constraints*, not simply faster shots or a single aggressive personality.

Five distinct players should emerge from continuous stable traits + short-lived mood + local perception + game mode + team intent. The same bot can hold a defensible angle, flank when the lane is covered, rush when an objective is urgent, and back off while injured. **Traits are biases, not restrictions.**

But an AI policy is useless if it can't aim or walk reliably. Prioritize live tracing, path completion, body/muzzle alignment and coroutine ownership **before** attempting a full native port.

## What the current sources support

1. **Native controller candidate:** `grAI` is a Unity MonoBehaviour with `NavMeshAgent` at field offset 0x0C, Animator at 0x10, attack-state, health, enemy lists and `jiaodu` at 0x5C. Methods `Start` 0xCC8B40, `Update` 0xCC90F0, `NewDestination` 0xCC9CEC, `checkTargetDirForMe` 0xCC9E00, `raw` 0xCCA030, `kd` 0xCCA5C4. Recovered from `analysis/grAI_definition.txt` and `BOT_BEHAVIOR_REVIEW.md`. **We have not proven at runtime that every offline-match bot uses grAI.**
2. **Current roaming:** `NewDestination` reads current Transform, samples `Random.insideUnitSphere * 30` (basic patch changes 30 -> 12), then uses NavMesh.SamplePosition with max search radius 100 and areaMask 1. If sample succeeds, it calls `NavMeshAgent.SetDestination`. The local routine does not check SetDestination result/path completion or retry; other routines may do so. Source: `analysis/grAI_key_methods_arm.txt`, RVA 0xCC9CEC–0xCC9FFC. This is random roaming, not demonstrated enemy pursuit/flank or cover selection.
3. **Movement gotcha:** Unity documents that SamplePosition merely finds a nearby NavMesh point; it doesn't test obstructions or guarantee a connected path, can project onto another floor, and can become expensive with a large sample radius. Unity suggests localized sampling and multiple small trials. Therefore the *100-unit sampling radius* is an important design risk worth measuring, NOT a proven root cause. Source: https://docs.unity3d.com/kr/2021.1/ScriptReference/AI.NavMesh.SamplePosition.html
4. **Asynchronous path contract:** Unity's SetDestination return means a **request was accepted**, not that a full route exists; pathPending may stay true until a later frame. CalculatePath can return true for a partial path, so check `NavMeshPath.status == PathComplete`, not simply the Boolean. Sources: https://docs.unity.com/en-us/engine/6000.6/script-reference/unityengine/ai/navmeshagent/setdestination and https://docs.unity.cn/ScriptReference/AI.NavMeshAgent.CalculatePath.html
5. **Aim/animation risk:** `checkTargetDirForMe` converts relative direction into coarse `Animator.SetFloat` values, with no direct Transform rotation setter in that function. It does *not* establish that a different component (notably `jiaodu`) fails to turn the actual body or muzzle. Separate body/world yaw, visual upper-body yaw and projectile aim origin before proposing a fix. Source: ARM extract and `BOT_BEHAVIOR_REVIEW.md`.
6. **Vision risk:** `raw(GameObject)` is angular/front-facing logic with an approximately 90-degree comparison. This alone is not a proven Physics.Raycast occlusion test, so never treat it as proof that bots see through walls or, conversely, that the entire game lacks LOS checks. Source: ARM extract and behavior review.
7. **Firing/action risk:** `grAI.Update` has a timing literal 0.35 (basic patch 0.15); `kd` reads side/state 0x25, ammo/action 0x2C and flag 0x3C, then can launch coroutine-related actions. Which coroutine owns the muzzle or switches animation states remains unresolved. A smaller cooldown is not proof of better precision, damage or intelligence.
8. **Spawn integration possibility:** `analysis/bot_classes.txt` contains `BP.AddAI(bool,int)` at 0x780D20 and `BP.grss(GameObject,int,bool,int,int)` at 0x781154. It *may* be a useful place to assign per-bot stable profile state, but whether BP is active in this offline match, and how it constructs `grAI`, has **not been verified**. Do not hook on name alone.
9. **Not the same bot:** the separate `AIBehaviour` class at 0x77xxxx has traditional `FindTarget`, `Shoot`, `MoveandRotateAgent` APIs. The sources do not establish that it is the live match bot. Do not patch it without testing.
10. **Missing crucial extracts:** `grAI.Update` (0xCC90F0) and `Start` bodies are **not** covered by the checked-in `analysis/grAI_key_methods_arm.txt` windows, nor are `jiaodu` or compiler-generated coroutine MoveNext bodies. Existing narrative mentions them from earlier analysis, but fresh live/native verification remains a prerequisite.

These 10 statements are the limit of what we can conclude without directly observing the user's Android runtime or reviewing the missing native functions. The user's local APK has an exact original native hash and an exact old-patched native hash, so **no 1 GB redownload** is needed for the next local extraction/trace.

## What stronger FPS bots have taught us (transfer architecture, not code)

- Halo Infinite multiplayer bot designers describe deciding which actions are *valid* given game context and weighing those actions, rather than assigning a fixed script. Source: GDC 2022 https://www.gdcvault.com/play/1027689
- Halo's designers also identified skilled *movement/strafe/combat rhythm* as central to believability; accurate shots alone do not recreate human combat. Source: GDC 2022 https://www.gdcvault.com/play/1028054/Deconstructing-the-Combat-Dance-Designing
- Official Halo interviews emphasize bots using player-like information instead of unavailable hidden knowledge. Source: https://www.halowaypoint.com/en-us/news/inside-infinite-august-2021
- Counter-Strike: Source BotProfile supports independent Skill, Aggression, ReactionTime, AttackDelay, Teamwork and weapon preferences. It demonstrates distinct personalities, not a perfect match for this Unity game. Community-preserved definition: https://github.com/badw000lf/Counter-Strike-Source-BotProfile.db/blob/main/BotProfile.db
- Game AI Pro's tactical-position-selection design treats **where to move** as critical to shooter character believability; query design separates generating candidates, filtering invalid/expensive candidates, and ranking tactical positions. See: https://www.oreilly.com/library/view/game-ai-pro/9781466565975/chapter-88.html ; cost minimization https://www.oreilly.com/library/view/game-ai-pro/9781466565975/chapter-91.html
- Unreal's EQS documentation independently describes candidate generation, environmental tests and weighted position selection for cover/line-of-fire; this is a reusable concept, NOT a dependency to install in Unity. Source: https://dev.epicgames.com/documentation/en-us/unreal-engine/environment-query-system-in-unreal-engine

## Recommended stack

```text
Game world (read-only, real physics/targets/objectives)  [not built]
   ↓ visibility + hearing events + memory (no x-ray knowledge)
Per-bot working memory, health, weapon, confidence and pressure
   ↓ hard feasibility: alive/team/LOS/ammo/valid goal
Tactical utility (hold / rush / flank / reposition / search / reload / retreat)
   ↓ trait-biased scores + commitment + challenge from objective urgency
Position query (cheap generate -> NavMesh complete-path -> cover / shot tests)
   ↓ single guarded new destination
Existing Unity NavMeshAgent / Animator / weapon routines ONLY
   ↓ actual observed movement, target alignment, hits and state
Per-bot feedback / learning bounds / telemetry -> next decision
   ↘ team intent (limited, delayed, no omniscient world state)
```

Current Python pieces: `experimental/player_like_bot.py` -> `experimental/dynamic_squad.py` -> `experimental/navigation_guard.py` + `experimental/bot_controller.py`. **Their tests do not establish gameplay correctness.** The source adapter still needs genuine Unity observations, candidate construction and one real movement command writer.

## Priority decisions

**P0: validate the observed bot.** Confirm grAI instance count, method calls, ownership and exact binary/ABI. Obtain rate-limited, read-only on-device trace. Determine if original Update/coroutines already have path recovery or aim rotation.

**P1: fix baseline competence.** No physical navigation/facing/LOS/proper reload -> no amount of personality mixing makes a plausible bot. Verify path status, real body/muzzle alignment, visible-only target acquisition, native action timing. Fix individual, isolated defects with full hash and rollback guards.

**P2: implement meaningful movement.** Replace random *destination selection* (not NavMesh itself) with reachable tactical points. Provide defend positions, flank routes, exposure/cover, sufficient tactical diversity, arrival detection, anti-stuck and position reservations.

**P3: implement player-like individuality.** Per-instance persistent trait mix (aggression/patience/caution/adaptability/teamwork/precision/curiosity), match-local confidence/pressure, strategic utility + soft commitment. Introduce state-changing events. No five clones, no five frozen archetypes.

**P4: combat dance, coordination and difficulty.** Responsive but fair peek/strafe/burst handling, weapon-appropriate distance, team intent with TTL, objective play, predictable reaction/perception constraints. Record hit rate, bot diversity and device performance rather than relying on impressions.

## Practical success conditions

A five-bot match should show visibly diverse, situation-appropriate behavior, with fewer unproductive stuck intervals, correct cover and line-of-fire, controlled reaction delays, no instantaneous rotations, no shooting at targets unseen through geometry, no constant repeated path requests, and no major Android frame-time regression. **The exact numerical thresholds must be calibrated on-device with recorded baseline data**; they are not established by the research documents.

See `research/BEHAVIOR_ARCHITECTURE.md`, `research/NATIVE_IMPLEMENTATION_OPTIONS.md`, and `research/EXPERIMENT_AND_ACCEPTANCE.md` for algorithm, feasibility and actual test gates.
