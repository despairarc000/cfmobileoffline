> **Research-only status:** The synthetic policy files and tests below refer to older separate feature branches; they are **not tracked in `version3/implementation3`**. This report preserves findings/proposed architecture only. The current user instruction prohibits loose bot-AI implementations on both `main` and Version 3.

# Dynamic individual bots — experimental V2

**Status:** Deterministic Python behavior prototype on branch feat/player-like-bot-policy-v1. **Not integrated into CrossFire Mobile Offline's Unity/IL2CPP runtime. No APK was modified.**

## No permanently assigned camper/rusher classes

Each generated bot has seven independent traits (all 0–1): aggression, patience, caution, adaptability, teamwork, precision, curiosity. These are personality **tendencies, not exclusive classes**. A camper-like bot may push an urgent objective. A reckless bot may retreat when injured. A highly competitive "sweaty" bot can still take cover and flank rather than constantly rush.

The create_squad(5, seed) generator starts from five intentionally distinct trait mixtures (Ace, Stone, Flash, Specter, Relay), varies the traits independently using a reproducible seed, and gives every bot its own decision state and RNG.

Incoming combat observations and host-provided Situation influence the tactical decision: danger, objectives, known enemy visibility, team advantage, recent damage, and recent eliminations. Confidence and pressure change after those events. Tactics are selected by a utility score plus small seeded randomness, then retained for an interval rather than changing every frame. A boredom penalty encourages defensive bots to move eventually instead of endlessly camping.

## Available tactics

| Tactic | Typical trigger | Movement preference |
|---|---|---|
| HOLD | patient, holding useful angle | good nearby cover with shooting angle |
| PUSH | aggressive, numerical edge or urgent objective | reachable path toward enemy or objective |
| FLANK | adaptability and complementary team movement | reachable, tagged flank path |
| REPOSITION | poor angle, curiosity, tactical reset | better reachable angle |
| SEARCH | temporarily lost a confirmed opponent | last-known enemy location |
| RETREAT | critically hurt and taking fire | safe reachable cover |
| RELOAD | out of ammo, reload possible | seek cover and request reload |

A critical reload/retreat need overrides personality, and LOS/aim/fire gating remains controlled by the original PlayerLikeBot policy. No cheating by reading concealed enemy locations.

## Coordinating five without cloning them

SquadBrain.tick_all(observations, situation) accepts one independent observation per bot and rotates bot evaluation priority from one update to the next. As each individual makes a decision, the coordinator shares only **allied intended** tactic and destination. The next bot scores already chosen tactics and positions less favorably. It never exposes unobserved enemies.

Synthetic example (seed 88, confirmed enemy ahead and urgent objective):

| Bot | Tactic | Proposed location |
|---|---|---|
| Flash | PUSH | forward lane |
| Ace | PUSH | forward lane (map provided only one direct lane) |
| Relay | FLANK | right-side path |
| Stone | HOLD | left cover |
| Specter | REPOSITION | right-side angle |

The policy cannot conjure missing tactical locations: when a map offers one direct lane, two bots may still propose that same point. Add real NavMesh tactical points plus reservations to spread them spatially.

## Files, usage, and verification

- experimental/dynamic_squad.py: Traits, Situation, Tactic, DynamicBot, create_squad and SquadBrain.
- tests/test_dynamic_squad.py: personality variety, objective adaptation, combat safety, team separation, mood and boredom.
- experimental/player_like_bot.py: host-agnostic lower-level target and fire policy.
- research/PLAYER_LIKE_BOT_PLAN.md: existing IL2CPP integration contract.

Run from repository root: python -m unittest discover -s tests -v

**Local result on October 17, 2026: 28 unit tests passed, comprising 11 original and 17 new tests.** This does not establish Android gameplay quality or even that the game executes this Python code.

## Research basis

- GDC 2022, Thinking Like Players: How Halo Infinite's Multiplayer Bots Make Decisions: https://www.gdcvault.com/play/1027689
- Game AI Pro 3, Choosing Effective Utility-Based Considerations: https://www.oreilly.com/library/view/game-ai-pro/9781351647748/xhtml/25_Chapter13.xhtml
- Game AI Pro, Tactical Position Selection: https://www.oreilly.com/library/view/game-ai-pro/9781466565975/chapter-88.html
- GDC 2012, Believable Tactics for Squad AI: https://www.gdcvault.com/play/1015665/Believable-Tactics-for-Squad
- Research, Applying Behavior characteristics to decision-making process to create believable game AI: https://www.sciencedirect.com/science/article/pii/S187705091931141X

The cited work motivates architecture, not a claim that this APK contains Halo or CrossFire PC source code.

## To integrate into the real game

1. Confirm grAI is the live controller in the offline match. Trace physical aim/weapon origin, target visibility, state transitions and movement writers; identify any competing coroutine.
2. Provide real Unity NavMesh.SamplePosition, CalculatePath and complete-path checks, a physics LOS test, target team/death filtering, cover assessment and side-lane candidates.
3. Port the decisions behind a single control gate so original grAI and replacement code do not issue competing fire/move/reload actions.
4. Use separate bot seeds and map-derived positions. Test with five bots over repeated matches: time spent holding/pushing/flanking, reaction/hit rate, team spacing, stuck time, frame performance, and adaptation after damage, kills and objectives.

The repository currently contains type/assembly extracts and notes but no accessible original APK or native game library. **No native integration has been attempted**. Keep proprietary binaries and keystores out of GitHub.
