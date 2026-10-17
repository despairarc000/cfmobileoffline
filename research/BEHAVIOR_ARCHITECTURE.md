# Architecture: five independent human-like FPS bot personalities

**Design target, not yet native gameplay implementation.** The existing Python bot/squad code is a prototype. See evidence and current-status boundaries in [BOT_RESEARCH_2026-10-18.md](BOT_RESEARCH_2026-10-18.md).

## 1 — Vertical decomposition

Do **not** port a single giant decision loop directly into `grAI.Update`. Divide concerns and use explicit time budgets:

| Layer | Inputs | Output | Ownership |
|---|---|---|---|
| Identity | stable per-spawn ID, seed, difficulty | continuous immutable personality vector | new policy state associated with a grAI instance |
| Perception | actual live position, team, physical LOS, audible event | contact with confidence and expiry | read-only native observation adapter |
| Working memory | timestamped sightings/sounds, damage/kill feedback | last known enemy location + uncertainty | per-bot state only |
| Tactical decision | profile + tactical feasibility + mood + game mode | hold/push/flank/peek/reposition/search/reload/retreat | per-bot utility scorer |
| Position selection | actual reachable NavMesh points + cover/shot tests | one best valid destination | capped, time-sliced spatial query |
| Navigation guard | observed native NavMeshAgent path state | request one new destination or no-op | existing controller's movement command owner |
| Aim and weapon | actual body yaw + muzzle yaw + projectile rules | feasible view/attack command | existing weapon/animation owner |
| Squad intent | only ally-confirmed positions/requests/objective | role distribution + anti-crowding hints | shared small intent board, NO shared omniscient enemy list |
| Debugging | events/rates by bot, not memory dump | trace and gameplay metrics | opt-in local logger |

**Architecture rule:** the same bot may behave differently across an entire match without abruptly switching every frame. A planned tactic and a physical action are not synonymous: a planned flank can wait while a current path is pending or a reload is active.

## 2 — Three sources of variation

**Permanent-ish personality vector (biased, not a role):** aggression A, patience P, caution C, adaptability X, teamwork T, precision R, curiosity Q; normalized [0,1], randomized independently per bot once. Existing `experimental/dynamic_squad.py` supports this. The current labels Ace, Stone, Flash, Specter and Relay are human-facing prototypes, not engine identities.

**Transient state:** confidence, suppression/pressure, recent damage/kills, ammo, teammate proximity and game objective urgency. Update state from events and decay toward baseline over time; avoid permanent aggression jumps after a kill. Psychological labels are abstractions over battle events, not human emotional claims.

**Situation:** enemies *actually perceived* (LOS and FOV), last confirmed position/time, local exposure/cover, accessible paths, player angle, objective conditions, current weapon effective range, health ratio, team support.

**A sweaty high-skill bot** is not a permanent rusher or an aimbot. It weighs information quickly, selects good timing and positions, adjusts to weapon range, stops pushing unfavorable sight lines, uses teammate moves, holds an angle before peeking, and occasionally loses/guesses wrong.

For five bots, independently seed each per-instance policy; don't reset their personality at every respawn unless desired. Test deterministic seed behavior but randomize match seeds for varied experiences.

## 3 — Action selection: validity gates + utility + commitment

Never allow scoring to override safety:
- dead/friendly/occluded enemy is not a valid fire target;
- no ammo means fire is invalid and reload may be valid;
- failed/partial route cannot be a movement candidate;
- disabled/broken agent cannot receive SetDestination;
- `pathPending` is a pending result, not proof of route failure;
- no objective mode means objective urgency/defuse behavior does not exist.

Proposed bounded utility for each **valid** tactic `a`:

```text
U(a) = Σ_i weight(a,i) * response_curve(input_i)
     + personality_bias(a)
     + current_plan_commitment(a)
     + bounded_seeded_variation(a)
     - path_cost / route_cost_scale
     - local_danger_penalty(a)
     - ally_duplication_penalty(a)
```

Select a new tactic only if current tactic becomes invalid, a critical override applies, it has been held longer than a context-reasonable interval, or `U(new) > U(old) + hysteresis`. Add boredom *after sustained safe inaction*, not while explicitly guarding a high-value objective. Existing prototype has simple weighted scoring/cooldown; contextual curve calibration is untested.

**Example, not a permanent role table:**

| Events | Patient, defender-leaning bot | Aggressive bot | Adaptive "sweaty" bot |
|---|---|---|---|
| No contact | holds chokepoint then relocates | scouts alternate lane | searches informative positions |
| Enemy visible behind hard cover | preaims an opening | repositions to close gap | flanks and coordinates attack |
| Injured under fire | retreats sooner | may trade/retreat depending on advantage | uses safe fallback then re-peeks |
| Objective time almost expired | pushes despite patience | commits quickly | forces route with best success chance |
| Teammate already pushing same lane | anchors crossfire | may follow support | uses complementary off-angle |
| Lost vision | checks plausible last spot | pursues nearer route | searches with bounded location uncertainty |

Aim to measure distribution and switching, not enforce exactly one camper, one rusher and one flanker every match.

## 4 — Perception: no omniscience

1. Build an **observed enemy contact** only if alive/enemy + within range + FOV + physics raycast of eye/torso to target. Multiple visibility rays or a small hitbox sample can reduce false negatives; use physics-layer collision masks and skip own colliders/triggers consistently.
2. Read `grAI.enemys` only as the possible roster. A roster is **not proof of sight**. If native code already has a valid occlusion method, reuse it rather than duplicate physics queries.
3. On sound (gunfire/footsteps), create a *low-confidence region* after confirming game audio event access, not an exact hidden enemy coordinate. Sound events do not need implementation for V1.
4. On losing LOS, remember the last *seen* coordinate with TTL and growing uncertainty; never update remembered coordinate from a hidden target's live Transform.
5. Keep a distinct "physical sight" flag and "target animation state" so an upper-body animation cannot falsely authorize hits.

## 5 — Tactical position selection

For each tactic:
- **Generate cheaply:** a few distances/angles around bot position, last seen enemy position and existing valid chokepoints. A flank means an approach from a different angle, not simply a waypoint tagged `flank` by random chance.
- **Project to NavMesh locally:** use `NavMesh.SamplePosition` with a *small agent-scaled radius* around each candidate. Sampling alone is not reachability or physics LOS.
- **Cheap filter:** bounds, minimum separation, agent area mask, known blacklists, objective validity, current occupied positions.
- **Expensive filter (only top K):** `NavMeshAgent.CalculatePath`, require `PathComplete` (a positive CalculatePath result may still be `PathPartial`); physics LOS/cover tests from candidate, if needed. Unity warns synchronous CalculatePath can affect frame time.
- **Score:** path length + detour, line of fire, directional cover from known enemy, relative range to the weapon, team angle separation, objective urgency, exposure during approach.
- **Reserve:** team position intent with TTL and priority; avoid five agents selecting the same exact cover corner when alternatives exist.

A position can offer a shot but not cover, or offer cover but no useful shot. For peek behavior, score an *anchor* protected point and an adjacent short *peek* position separately; alternate deliberately instead of repeatedly rerouting the entire NavMeshAgent.

**Important distinction:** `NavMesh.Raycast` tests walkable routes on the mesh, not visibility of a gunshot through world geometry. For actual occlusion use `Physics.Raycast` with correct colliders/layers. Unity documents the distinction: https://docs.unity3d.com/ru/current/ScriptReference/AI.NavMesh.Raycast.html and https://docs.unity3d.com/kr/2019.4/ScriptReference/Physics.Raycast.html.

For a starting implementation use *small, measured* candidate counts (e.g., generate up to 8, calculate full paths for at most 2–3 promising survivors per bot request). These are tentative budget knobs, not benchmarked game defaults.

## 6 — Aim + combat dance

Do not improve "aim" by lowering fire delay alone. Observe and separately control:
- **Visual direction:** Animator blend via `grAI.checkTargetDirForMe`/`setAnim`.
- **Body direction:** Unity Transform yaw and NavMeshAgent's own `updateRotation`/turn settings.
- **Weapon/muzzle direction:** origin of projectile or hit-registration ray.
- **Attack permission:** existing weapon fire, cooldown, LOS, ammo, reload/coroutine gating.

Possible design after ownership confirmed:
- turn toward an observed target using bounded yaw rate and acceleration rather than instantaneous teleport-to-target orientation;
- aim within a weapon/difficulty-specific tolerance; controlled, context-dependent imperfection and reaction latency;
- short controlled strafe/step while preserving line-of-fire; intentional hold/peek rhythm instead of continuous spinning or permanent standing still;
- adjust engagement distance by weapon, not one common 24-unit setting;
- fire through the original weapon system only. Never inject direct damage/health edits as a substitute for shooting.

If an Animator uses root motion or NavMeshAgent `updateRotation` is active, competing Transform writes can create snapping/jitter. Unity documents that agent synchronization can be disabled when another controller owns the Transform. **Don't flip these flags blindly in an unknown IL2CPP build.**

## 7 — Squad intent without collective wallhacks

Shared intents should include bot ID, destination, planned tactic, confidence, timestamp/expiry and mission role; optionally a **contact message** only after an actual sighting/radio event, with lag/imprecision. Model objective urgency separately from enemy position.

Examples:
- One bot pushes; another holds the rear angle; third tests left flank; fourth anchors known safe cover; fifth may push *same* lane if necessary. No hard 'one per role' quota.
- A rusher can follow a teammate to overwhelm the same defender if that is tactically beneficial.
- Limit moving target "hive mind" by message TTL + uncertainty.
- Make combat goal arbitration independent of the squad member evaluation order, or rotate ownership/priority as in the current prototype.

## 8 — Performance and Android constraints

There are independent frequencies:
- NavMesh/physics engine movement occurs at its normal frame cadence.
- Tactical reevaluation is slow (tentative 0.5–2 Hz) with staggered bot updates.
- Perception is medium (tentative 4–10 Hz), using capped raycasts and event changes.
- Smooth physical turn/animations can be interpolated by existing game frame logic.

Avoid per-frame global searches, each-bot-all-candidate synchronous path queries and repeated unbounded SamplePosition calls. Cache only when map/target/path state hasn't invalidated results. Measure `max/average time per AI update`, number of raycasts/path calculations per frame and device FPS with 2/5/8 bots; adjust only after data.

## 9 — Known shortcomings in our current prototypes

`PlayerLikeBot` and `DynamicBot` are useful specifications but have limitations:
- Candidate `reachable`, cover, `has_shot`, `path_cost`, target `line_of_sight` and team filtering are **trusted external inputs**. No real in-game provider exists.
- Existing `SquadBrain` separates *proposed* destinations but has no durable reservation/expiry service or map-wide strategic positions.
- The controller emits one new goal, but its `AgentTelemetry.set_destination_accepted` is not tagged with a request ID, making stale or out-of-order callback attribution possible if the host batches native calls. Add request/epoch IDs before writing native.
- Existing aim is 2D yaw-only in Python; actual weapons may have pitch/height, spread, recoil, animation, muzzle offset and shooting ray reconciliation.
- Simple FOV visibility has no event-driven hearing, scanning state, smoke/flash integration, or signal uncertainty; these should be added only if those mechanics exist and are proven active.
- Current profiles do not encode full weapon-specific behavior, round economy, objective roles or difficulty calibration.
- Bot `grAI.id` semantics are not known to be a unique instance ID; associate profile state with a verified runtime object identity and respawn epoch.

**Research recommendation:** stop optimizing Python numerical weights until real observations are available. The limiting factor is identifying native data/control access, not writing another utility formula.
