# Team bot evidence and reproduction notes

**31 December 2026 · [Read the behavior analysis](TEAM_BOT_BEHAVIOR_2026-12-31.md) · [Open the controller map](ORIGINAL_BOT_ARCHITECTURE_2026-12-31.md)**

## Evidence boundary

| Evidence | What was checked | What remains outside it |
|---|---|---|
| confirmed-static | Matched ARM32 library and IL2CPP metadata, method control flow and component references. Softonic scene, character and equipment data inspected separately. | A static call does not establish a particular match reached it. |
| Host replay of original instructions | Two runs with identical result summaries. Each ran 8,833 fixture cases across 30 selected methods. Engine boundaries used synthetic input. | No live Android, actual random draws, physics solver, rendering, pathfinding, exception handling or Unity scheduler. These cases do not estimate prevalence. |
| Inferred from a geometric model | 1,920 synthetic rays through authored boxes in their saved pose. | No gameplay hit-rate estimate. The geometry tests are outside the 8,833 cases. |
| user-observation | Owner reported a match on a separately signed unchanged control. | Signed-output digest, precise scene, complete round, restart, actor identity, reload outcomes and frame times unverified. |

### Source identity

- Build studied locally, [Softonic 9.99](https://crossfire-mobile-offline.en.softonic.com/android), com.gz.cfm, version code 13, Unity 2020.3.12f1c1, ARMv7. Earlier [download and package receipt](../../.ai-cache/diary/0001.md). This pass rehashed the retained native, metadata and Unity data files.
- The original retained by the owner has a [separate package receipt](LOCAL_PACKAGING_CONTROL_2026-12-31.md) and [archived manifest](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/evidence/manifests/MANIFEST.json).
- Prior review [e659b2c](https://github.com/despairarc000/cfmobileoffline/commit/e659b2cddced86a7397bd331dc9b579fa7ffc6df) and [earlier host models](TEAM_BOT_MODEL_RECEIPTS_2026-12-31.md) provide the starting questions. Their synthetic cases are excluded here.

| SHA-256 input | Digest |
|---|---|
| Native code in both records | `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e` |
| Metadata in both records | `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36` |
| Softonic APK | `4e4022a14c218d09f3542abb7b3a165e775c8ecd542f7ac7581ea2f3fb4edeeb` |
| Softonic Unity data | `c1f60c58d768c4d147a03893c0714259221c13047b3aa6378600855edf6ef03c` |
| Owner’s original APK | `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209` |
| Archived Unity data | `3b6c075214542e7f7b2cd80beaf6f044bccd13d97f749ea30265bbec2a079530` |

I matched the [archived mode wiring](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/vault/OFFLINE_AI_MODE_WIRING.json) and [weapon registry](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/evidence/manifests/GRAI_E2_WEAPON_REGISTRY.json) by file and serialized object ID. All 37 archived team and equipment registry locations matched, as did both ordered ten-character arrays, their game component IDs and enable flags, 20 archived GRais defaults and 32 ordered model references. These comparisons do not validate values absent from the archive. Treat exact collider geometry, weapon values and extra scenes as Softonic-specific.

## How to reproduce the logic checks

Use the matching native and metadata hashes. Resolve each type, field offset and method via the matching IL2CPP tables. For generic component reads, join MethodSpec indices through their type arguments. Validate string references through the string-literal table. A shared generic component getter alone does not tell you the returned class.

The local analysis used Capstone 5.0.9, Unicorn 2.1.4 and UnityPy 1.26.2. Only selected ARM32 methods executed. The harness supplied object fields, roster arrays, positions, frame number, preferences, ray result, agent state, random return and distance. It recorded calls and writes. Stand-ins handled engine methods, component lookups, allocation, animation, sound, scene changes, match-end handlers and other out-of-scope calls. Reference checks used supplied identities. They do not emulate Unity destroyed-object semantics.

For the matrix tests, a coroutine request was recorded at dispatch. For the combined cases, the harness invoked the matching original iterator to its first wait, then returned to the caller with shared actor fields updated. Tests resumed selected iterators explicitly. No physical time passed. Invalid-reference and array-index cases stopped at the relevant guard. No errors were triggered on a device.

### Method anchors

These are read-only symbol references on the matching build. The two methods called s1 have different owners.

| Subject | Entry points and checks |
|---|---|
| Team and replacement | TD.grss 0x4FAFE0, blss 0x4FB298, grup 0x4FB550, blup 0x4FB774. GameObject.GetComponent method specs 15413, 15431 and 15486 resolve to AIHP, GRais and fdis respectively. |
| Route and action decision | GRais.Start 0xD17F88, Updates 0xD187B0, jump 0xD185FC, lus 0xD18A84, fds 0xD18F38, qin 0xD18F94. Updates samples type after the speed setter. Follow the branch after qin through the tail call to fds. |
| Sensor and aim | fdis.Updates 0x9FD778, cha 0x9FD8D0, CanSeePlayer1 0x9FDA94. cess.ce 0xA49348 and Update 0xA49354. The rotation routine itself is outside the replay. |
| Action gate | GRais.goji1 0xD18FD0, kidd 0xD192A4, kiddai 0xD19448. Metadata literals 5504, 5505 and 5937 identify kii1, kii2 and rell. |
| Shot and wait continuations | kii1 0xCF7AA8, kii2 0xCF7D4C, rell 0xCF7FF0, GRais.s1 0xCF8274. Item data was attached through the iteme component in controlled tests. |
| Health | aiges.hps 0x8093F8, aiges.hit 0x8094A4, AIHP.Update 0x77DF24, zes 0x77E004, AIHP.s1 0x59E3B8. AIHP.hit and the player response were call boundaries. |
| Round | TD.Update 0x4FA21C on a non-HUD frame, runse 0xD00200 and bujiss 0xCFFB08. TD.chus, jies and jiesd were call boundaries in these tests. |

The following player-fire paths were checked statically, outside the 30 replayed bodies. Linear decoding stopped before embedded data in both large methods. Traversing conditional jumps and following successors from each method entry recovered calls to aiges.hit then aiges.hps in fire.kus at 0xA025E0 and 0xA0262C, and fire.tus at 0xA03CEC and 0xA03D38. Treating null and bounds error paths as terminal retained all four. The generic component references at the guard and both calls in each routine resolve to aiges. This corrects the earlier incomplete call index. Conditional reachability does not establish real input, hit attribution or damage frequency.

### Controlled checks by input

Each matrix row counts input combinations or multi-step sequences. A case may contain many function calls and assertions. Counts overlap in the behavior they examine. The second run reproduced the same summary and is excluded from the total.

| Cases | Variation | Observation |
|---:|---|---|
| 8 | GR and BL assignment × preference −1, 0, 1, 2 | Opposing tag, route, roster, spawn and player eligibility match the assignment table. |
| 64 | Two animation families × 32 indexed model choices | Each selection reached its expected group and model with synthetic arrays. |
| 6,912 | 2 player policies × 3 old flag pairs × 4 ordered populations × 3 first ray answers × 2 second bot answers × 2 player answers × 2 HP states per bot × 3 player HP states × 2 wudi states | Exact scan order, saved object and flag pair verified. See the stimulus values below. |
| 8 + 12 + 18 | Player cache combinations, first rebind cases and paired root, child or miss answers | Independent references, conditional missing-reference guard and identity-sensitive results. |
| 192 | State 0, 1, 2 × all eight sd/se/pl inputs × turn × wait × near/far | Route, reset, action and next state checked separately. Includes deliberately unreachable flag combinations. |
| 384 + 4 | Three previous speed values × enabled × off-mesh × airun × near × sight × player policy × destination return, plus consecutive speed cases | Measured the setter argument as well as the field afterward. |
| 2 + 3 + 1 | Two 12-step fixed-distance route responses, three distance boundaries and one empty road array | Repetition, branching at 1.8, repeated look at entry zero, guarded index read. |
| 320 | Busy × ready × five signed ammo values × player reference × sd × se × pl | Captured the ordered shot/reload requests without running their bodies. |
| 400 + 180 | First 100 frames × aim flag × target reference. First 10 frames × 3 health values × cleanup × 3 states | Aim on every tenth eligible frame, decisions on every fifth frame when called. |
| 9 + 12 + 8 + 6 | Shot group and legal return, ammo boundaries, two reload orders at two health levels for both routes, six complete simulated magazines | Cue, HP write, wait, negative ammo and restoration checked independently. |
| 18 + 72 + 6 | Hitbox flag, amount and HP. Frame, HP, over and team. Deliberate tag mismatches. | Separate reaction, HP write, death, tag-based score and suppression of a second award. |
| 48 | Two teams × two modes × three attribution values × two roster indices × two side preferences | Retirement, index preservation, later ites read, replacement or survivor decrement. |
| 64 + 54 + 2 + 4 | Elimination and timed end conditions, start/transition waits and cleanup sampling | Counted handler requests and direct flag writes. Handler side effects and actual object removal were outside the tests. |
| 6 + 4 + 4 + 8 | Arrival and loss, travel and loss, empty versus nonempty, contact during a turn | Reached the state from ordinary sensor pairs and checked the release condition. |
| **8,833** | **Total per run** | **All declared expectations held on two runs.** |

Sensor population inputs were empty, A, A then B, or B then A. A could miss, return the root or return another object. B and the player could miss or return their roots. Bot HP was 0 or 1. Player HP was −1, 0 or 1. The three previous pairs were neither, bot and player. The count is coverage of an artificial grid, without probability weighting.

For the main comparison, bind GR and BL with both preferences. Use the two player-enabled assignments with either an initial player or bot sighting, and the other two with an initial bot sighting. Start with a 30-round group and a valid player reference. Prime both caches with misses. Request movement at distance 7, then make the target visible at 1.4. Resume the first short shot wait. For twelve admitted decisions, supply two nonmatching candidates, distance 8 and a completed short shot wait between decisions. Resume the route wait after miss three. Then supply a visible bot. Repeat with loss while traveling for a separate comparison. This deliberately supplies callbacks and visibility answers. It is not elapsed time, a playable map, or an estimate of how often bots stall.

For end-condition checks, use a non-HUD frame. Elimination varied both survivor counts from −1 through 2, started and already-ending flags. Timed play varied both scores from 149 through 151, timer sign and end lock. Round handler requests were tested separately from continuation waits. A requested destruction call can return before destruction finishes.

## Geometry comparison

The saved sensor origin is about 1.228 game units above the root for all 20 checked characters. The candidate point supplied to the ray is the target transform position. For 17 of the 20 presets, the root box is about 0.26 units tall. The two trigger children reference the same root AIHP. The default ray overload delegates with global trigger handling. The inspected bundle’s PhysicsManager has trigger queries enabled.

For each of the 20 targets, hold its saved local pose and scale. For each radius, place a synthetic observer at height 1.228 and 24 horizontal bearings in 15-degree steps. Cast a ray toward the target origin. Compose the authored parent transforms. Invert the transform for each box, calculate axis intervals, and compare positive entry distances. The control includes the root only. The other comparison includes the root and the linked child box.

| Radius | Root first with both boxes | Child first | Root intersected in root-only control |
|---:|---:|---:|---:|
| 2 | 6 | 474 | 452 |
| 5 | 73 | 407 | 452 |
| 10 | 81 | 399 | 452 |
| 20 | 94 | 386 | 452 |
| **All** | **254** | **1,666** | **1,808** |

The model omits the sphere, animation, weapon geometry, terrain, self-colliders, other actors, layer changes and runtime physics. A full ray can continue beyond the origin. The results show that the exact-object rule has a plausible consequence even without a wall. They do not establish actual hit ordering or justify turning off triggers globally. The most discriminating observation is the first returned object and its relationship to the intended character in an unobstructed encounter.

## Scene inventory

A team roster is a list of possible characters. It does not establish that the scene activates the team mode. The following inventory scans saved GameObject tags in the 47 level files containing TD. Tags were resolved through TagManager and the records checked against the object hierarchy. IDs are internal level indices. No Shanxi menu alias is assumed.

| Level | GR patrol | BL patrol | GR spawn | BL spawn |
|---|---:|---:|---:|---:|
| 9 | 3 | 3 | 10 | 10 |
| 13 | 12 | 14 | 10 | 10 |
| 14 | 15 | 13 | 10 | 10 |
| 15 | 9 | 11 | 10 | 10 |
| 16 | 9 | 11 | 10 | 10 |
| 17 | 10 | 10 | 10 | 10 |
| 18 | 10 | 10 | 10 | 10 |
| 20 | 3 | 3 | 10 | 10 |
| 23 | 28 | 27 | 10 | 10 |
| 24 | 14 | 14 | 10 | 10 |
| 26 | 14 | 14 | 10 | 10 |
| 28 | 0 | 0 | 10 | 10 |
| 30 | 12 | 19 | 12 | 10 |
| 33 | 12 | 14 | 10 | 10 |
| 34 | 10 | 10 | 10 | 10 |
| 36 | 6 | 6 | 10 | 10 |
| 38 | 11 | 6 | 10 | 10 |
| 39 | 17 | 13 | 10 | 10 |
| 41 | 4 | 5 | 10 | 10 |
| 42 | 9 | 11 | 10 | 10 |
| 43 | 0 | 0 | 0 | 15 |
| 46 | 0 | 0 | 0 | 21 |
| 47 | 0 | 0 | 0 | 20 |
| 48 | 0 | 0 | 0 | 18 |
| 49 | 0 | 0 | 0 | 19 |

The 19 scenes with both route sets contain 208 GR and 214 BL markers. All of those route markers are active through their authored parent chains. No spawn-to-own-route pair in those scenes starts within the 1.8 threshold in the saved transforms. This is geometric distance only. Level 28 has both spawn groups and no saved patrol markers. Five others have only BL spawn tags. Twenty-two have none of these four tags. Levels 0, 1, 2 and 45 lack the shared TD record.

A synthetic empty route array reached the index guard during new-point selection. None of this proves that an affected level is selectable in team mode, that no objects are created at runtime, or that the phone has a map defect. The navigable surface, path success, object activation at startup and menu identifiers remain unverified.

## Engine semantics used in the checks

Unity 2020.3 documents [integer random bounds](https://docs.unity3d.com/2020.3/Documentation/ScriptReference/Random.Range.html), [raycast behavior](https://docs.unity3d.com/2020.3/Documentation/ScriptReference/Physics.Raycast.html), [global trigger handling](https://docs.unity3d.com/2020.3/Documentation/ScriptReference/Physics-queriesHitTriggers.html), [coroutine startup](https://docs.unity3d.com/2020.3/Documentation/ScriptReference/MonoBehaviour.StartCoroutine.html), [scaled waits](https://docs.unity3d.com/2020.3/Documentation/ScriptReference/WaitForSeconds.html) and [deferred destruction](https://docs.unity3d.com/2020.3/Documentation/ScriptReference/Object.Destroy.html). These explain the assumptions supplied at engine boundaries. The reported observations come from the files and controlled cases.

This record supplies the fixture definitions and expected outcomes. It contains no executable harness, proprietary payloads, modified app, keystore or live trace.
