# Why team bots can stop patrolling

**CrossFire Mobile Offline 9.99 · 31 December 2026 · Original gameplay only**

**The strongest lead is a state that can hold a bot after sight is lost.** In six controlled sequences, a bot reached a waypoint with a target, then received twelve fresh scans that found nobody. All six stayed in state 1. Each bot kept calling the action routine, and none submitted a new patrol destination. A comparison bot that lost sight while still traveling kept requesting its route and stopped requesting shots. The difference was where the encounter happened.

A second problem can hide the first. The ordinary team bot shot against another bot can animate, play sound and spend ammunition while the damage condition is impossible. Increasing the number of decisions alone could make the same ineffective action more frequent.

These findings concern **TD → GRais** team respawn and elimination. The [original architecture map](ORIGINAL_BOT_ARCHITECTURE_2026-12-31.md) covers the independent free-for-all, melee and special controllers. See the [test conditions, method references and scene inventory](TEAM_BOT_EVIDENCE_2026-12-31.md) for reproduction and limits.

## What changed since the first review

| Question | Best current evidence | Limit |
|---|---|---|
| Can a repackaged control play? | The owner reports entering and playing a match on the signed control. | The signed file, exact mode, whole round and re-entry were not independently verified. |
| Which side considers the player? | Both team assignment methods write the sensor settings. Changing the side preference reverses the player check. | The live preference and mode were not read. |
| Can an actor stop selecting new routes? | Original ARM branches entered a persistent state in the target-loss sequences. | Frequency in real games is unknown. |
| Does refusing a path immediately recover? | The next 12 controlled decisions repeated the same destination for either return value. | No Unity path solver ran. |
| Can a visual shot fail to hurt another bot? | Both shot routines were followed through the first wait. The team bot damage check cannot pass with a legal random result. | Other damage sources exist. |
| How can a player hurt a bot? | A control-flow walk recovered two player-fire paths through a child hitbox component. | Which path ran on the phone is open. |
| Do 47 rosters mean 47 playable maps? | Only 19 of 47 Softonic team records have both sides’ patrol and spawn tags in the scene file. | Menu routing, dynamic objects and actual navigation remain open. |

## 1. Managers, teams and identity

For the mapped mode prefixes, selector `stt.sa` values 1 and 7 activate TD and player health. TD reads `stt.jm` to distinguish replacement from elimination. Free-for-all uses a separate `grAI` controller. The saved preference named `type`, the mode selector and the individual `GRais.type` decision state are three different values.

The initial spawn path runs through `TD.chus`. The replacement paths use `TD.grup` or `TD.blup`. Both feed the corresponding team assignment method. The following fields were checked by resolving the component types and replaying both assignments. They override prefab defaults.

| Spawn method | Health identity | Sensor tag and GRais.stag | Road tag | Checks the player when |
|---|---|---|---|---|
| TD.grss | GR | BL | GRF | Saved type equals zero |
| TD.blss | BL | GR | BLF | Saved type is nonzero |

TD chooses PBL for zero and PGR for nonzero. The opposite team has the player check enabled. This matters because the same decision code uses different exit conditions on the two sides. Comparing the same encounter after swapping sides is more informative than changing difficulty first.

The health component keeps the spawn slot in `AIHP.id`. The controller keeps a separate roster index in `GRais.id`. One identifies where a replacement goes, the other indexes statistics. The next character model is drawn again. Neither number uniquely identifies an actor over a whole match.

## 2. What the bot knows

The sensor `fdis` requests a scan about every 0.2 seconds. The controller requests a decision every 0.1 seconds, with an additional frame filter. Either can read information from an earlier callback.

- The sensor obtains the opposing tag array. In each iteration it tests that candidate and accepts the first one with a matching hit object and at least 1 HP.
- If that bot fails, an eligible player is tested **inside the same iteration**. A visible player can therefore beat a later visible bot. The player check accepts HP equal to zero when the separate `wudi` byte is clear. The byte’s exact meaning in every mode is unresolved.
- A successful bot sample writes the pair `se/pl = 1/0`. Player success writes `0/1`. A nonempty scan with no accepted candidate writes `0/0` and retains the previous target reference. No normal success writes `1/1`.
- An empty array executes no candidate or player check and retains both flags and the reference. In a paired test, the earlier player sample could still generate a player shot after an empty scan. A one-candidate miss from the same starting point stopped that request in state 0. The test forced a permitted random result and read the direct HP write. It does not establish a hit through cover in play.

**The player reference matters even in bot duels.** The sight method checks the sensor’s player object before computing a ray for any candidate. The firing method checks its own player reference before either shot request. GRais captures the player during startup. The sensor can reacquire its own reference later. A controlled startup without the player followed by successful sensor recovery produced aim and no shot request. The two references did not stay synchronized in that sequence.

On a first rebind, the sensor can skip the player-health lookup for that scan. A visible, eligible player after a failed candidate reached a missing-reference guard in the replay when health was absent. The test stopped there. A crash, exception or actual frequency cannot be inferred.

### Why a visible model might still fail the sight check

The ray starts at the sensor helper and points at the candidate transform’s position. The method compares the hit collider’s GameObject directly with the candidate. A child of the intended character is a different object. The examined method contains no separate facing-angle or finite-distance cut-off. It still depends on the ray, object identity and the other eligibility checks.

All 20 inspected Softonic team characters have a solid root box and two trigger children tied to the same health owner. The ray uses the default trigger setting. The bundle enables trigger queries. In the static, box-only [geometry comparison](TEAM_BOT_EVIDENCE_2026-12-31.md#geometry-comparison), the child box came first in 1,666 of 1,920 constructed rays. The original sight check rejected a supplied child hit and accepted a root hit. **This is a high-priority hypothesis about missed detection.** Animation, actual physics, visibility and collider order need a device observation. The fraction is not a gameplay miss rate.

## 3. The decision that can prevent a return to patrol

`GRais.Updates` admits only frames divisible by five. At steady 30, 60 or 90 FPS, an ideal 100 ms schedule admits about two decisions per second. This is neither a fixed cap nor a guarantee. At a perfectly phase-locked 50 FPS the same arithmetic can admit all or none. The [earlier timing models](TEAM_BOT_MODEL_RECEIPTS_2026-12-31.md) address stalls and phase. The tests here measure decisions after admission.

An admitted decision first checks the round cleanup flag, then health. With HP below one it disables the movement agent and calls `qin` to clear route flags and aim. Otherwise it calls `jump`, enables the agent, applies speed, then branches on the controller state.

```mermaid
flowchart TD
  A["Admitted live decision"] --> B{"Controller state"}
  B -->|0| C["Run waypoint logic"]
  C --> D{"Contact and turn state"}
  D -->|Contact, no turn| E["Aim and request action"]
  D -->|Contact during turn| F["Enter state 1"]
  D -->|No contact| G["Keep route or wait"]
  B -->|1| H{"Exit condition met?"}
  H -->|Yes| I["Set state 0 and return"]
  H -->|No| J["Clear aim and route flags"]
  J --> E
```

A first near-waypoint arrival with a sight flag can also write state 1 inside waypoint logic before the action check. This includes the same decision in which the actor requests a shot. The chart shows the subsequent decisions. An injected state 2 took neither state-specific branch in the observed method.

### The actual exit condition

The table applies to an actor **already in state 1**. The letters B and P are the stored bot and player flags. An exit sets state 0 and returns immediately. Patrol can run on the next admitted decision. A stay calls `qin` then `fds`, which re-enables aim with the cached target, checks whether a shot can start and writes speed 3. No waypoint selection runs on that branch.

| B / P | Meaning | Player check off | Player check on |
|---|---|---|---|
| 0 / 0 | Fresh miss | Stay | Stay |
| 1 / 0 | Bot accepted | Exit | Stay |
| 0 / 1 | Player accepted | Stay | Stay |
| 1 / 1 | Injected comparison only | Exit | Exit |

With the player check on, the exit needs both flags. The normal sensor writes one or neither. With the player check off, **finding a bot** releases state 1 while **losing a bot** leaves it in place. This is a specific failure mechanism under the mapped writers. Another writer, actor replacement or a match transition can change what happens on a device.

### What the sequence tests showed

| Sequence | Result |
|---|---|
| Contact at arrival, then 12 nonempty misses | All six runs stayed in state 1. No new destination was requested. Each requested the bot action on every miss. A 30-round setup ended at 17 after the entry action and twelve more attempts. |
| Same loss while still traveling | Four runs kept submitting the waypoint. No new shot request followed the miss. The old aim target could remain active. |
| Target appears while turning at a waypoint | With the previous turn still active, state 1 could start without an immediate shot. Completing the wait before the contact allowed a new route. |
| A bot becomes visible again | Both runs with player checks off returned to state 0. The four with player checks on stayed in state 1. |
| Delayed waypoint wait completes during state 1 | It cleared aim and the chosen-route flag, leaving state 1 unchanged. The next decision could re-enable aim. |

**Aiming and choosing a shot can disagree.** After a player sighting followed by a nonempty miss, the retained target can still be the player while the new shot request uses the bot branch. After an empty scan the original player flag can survive instead. This difference can look like tracking, hesitation or firing without a result. It does not demonstrate intentional memory or prediction.

## 4. Movement and animation

The waypoint method `lus` chooses a random entry from the team’s road array when a new point is needed. It also draws a wait from 0.5 to 20 seconds. This selection does not rank cover, target position or reachability in the inspected method.

- **Farther than 1.8 world units**, the actor asks for the existing destination again. Twelve accepted and twelve rejected requests at a fixed distance produced the same sequence of destination choices. A rejection alone did not trigger a new point. An actual path may still resolve elsewhere.
- **At or within 1.8**, the method writes zero to its speed field, turns off run animation and can begin a wait. With neither target flag set, it can try a random look point. A later turn with the turn flag set used entry zero even when the previous look was entry two.
- **The wait can outlive the decision that scheduled it.** The waypoint coroutine clears aim and the selected-point flag when resumed. Its inspected continuation does not recheck the original target or health. It is separate from the identically named health-removal coroutine.

The applied agent speed and the stored value often disagree. The call named `jump` runs **before** the agent speed setter. With the agent enabled, it writes 4 on an off-mesh link, 6 on ordinary ground with `TD.airun` set, or 0 on ground with that flag clear. If the agent was disabled at entry, that preliminary write is skipped. The decision then enables the agent and sends the resulting value to the setter. Waypoint and aim logic write 0, 6 or 3 afterward.

In the two-decision tests, a wait value of 0 or aim value of 3 was replaced with 6 on an enabled ground agent, or 4 on a link, before the next setter call. Actual motion still depends on paths, acceleration and avoidance. The code can therefore show a stop or aim animation without sending that same speed to the agent.

The separate aim updater `cess.Update` calls its rotation routine only on frames divisible by ten with aim enabled and a valid target object. That allows 3, 6 or 9 opportunities per second at steady 30, 60 or 90 FPS. The target reference can still point to a moving object after a failed scan. No independent last-seen position was established for this chain.

## 5. Action, ammunition and health

The action routine `goji1` uses its own busy flag, readiness flag, ammo and startup player reference. These are different from the sensor flags. A clear busy flag, enabled readiness and valid player reference allow a shot request. If the player check and player sight flag are both set, it chooses `kii1`. Otherwise it chooses `kii2`. The method reads positions but no fresh sight test or range rejection was found between those reads and dispatch.

Both shot routines set the busy flag, subtract a round, play the shot trigger and sound, call the indicated health path, activate an effect and wait for the item interval. Resuming clears the busy flag. Separate actions and look updates can therefore run at different rates.

| Route | Verified behavior under supplied returns |
|---|---|
| Player, kii1 → kidd | Draws an integer from 0 or 1. A 0 skipped damage. A 1 directly subtracted the integer damage divided by three, set attribution fields and called the response method. |
| Bot, kii2 → kiddai | Requires 1 from an integer draw whose only legal return is 0. The check fails before the health write. The sound, ammo and wait still happen. |
| Player fire against a team character | Both fire.kus and fire.tus have a conditional route through aiges.hit and then aiges.hps. These routes are independent of the failed bot shot. |

This explains why the blocked path by itself cannot establish that bots are invulnerable. Other actors and effects use other paths. A scoreboard change alone cannot tell which shot did it.

### Team firearm groups in the Softonic data

The two animation families each have three entries. Startup picks a family index, then picks a model within the associated group. The 32 referenced models in the inspected bundle reduce to three distinct timing, capacity and damage combinations. The archived registry agrees on ordered identities. The following field values were read from the separate Softonic data.

| Group | Models | Wait in seconds | Capacity | Stored damage | Direct player HP subtraction on a successful branch |
|---|---:|---:|---:|---:|---:|
| 0 | 20 | 0.090 | 30 | 45 | 15 |
| 1 | 4 | 0.075 | 120 | 45 | 15 |
| 2 | 8 | 3.000 | 8 | 1,500 | 500 |

The last column measures the immediate write with a forced legal result. It is not damage per second, hit probability or a confirmed final phone HP value. The action gate can dominate both short waits. These bot records are separate from the 712 player inventory rows. A replacement can draw a fresh group even when the roster index persists.

### The zero-ammo edge

The reload test checks for a **negative** count while readiness is enabled. Zero itself does not block a shot. At zero, a ready bot in the controlled dispatch fired once more and reached minus one. With the shot running to its first wait before the caller continued, the same call then requested a reload. The reload wait was 2.8 seconds, after which capacity and readiness were restored.

Six uninterrupted magazine sequences covered both shot routes and all three groups. They admitted 31, 121 or 9 shot starts at capacities 30, 120 or 8 under those conditions. Counts include ineffective shots. This does not predict a real magazine duration. The three-second shot wait can outlast the reload. In separate continuation-order tests, both resume orders restored the expected final state. Intervening decisions, Unity cancellation and actor replacement still matter.

### A player hitting a bot

A branch-aware walk recovered calls missed by a linear disassembly that stopped at embedded data. Both player-fire methods check a hitbox’s cached health, then call the reaction path before the health-write path. The hitbox startup copies owner health. Its reaction checks current owner HP. Its health-write method subtracts the supplied amount when `tou` is clear and six times that amount when the flag is set. The box child has the clear flag and the sphere child has the set flag in these presets.

The two player-fire sites pass the attribution value 999. The death routine treats that value specially in one statistics array. The exact behavior of all projectiles, weapon types, score UI and overlapping hits remains open. A reaction, HP debit, lethal result and its eventual score are four separate observations.

## 6. Death, retirement and the next round

| Owner | Condition and direct consequence |
|---|---|
| AIHP.Update | On even frames, HP at or below zero with over clear enters the score routine, sets over, sets the death animation, invokes presentation and requests removal work. Repeating the same check did not award a second point. |
| AIHP.zes | Reads the sensor’s opposing tag. GR increments TD.fen and BL increments TD.fent. A deliberately mismatched tag followed the sensor rather than the actor’s health identity. |
| GRais.Updates | On its next admitted dead decision, disables the agent and clears aim and route flags. Death presentation can precede this callback. |
| AIHP.s1 entry | Saves the roster index, increments lists.sa at did unless did is 999, increments lists.sb at the saved roster index and waits about three scaled seconds. |
| AIHP.s1 resume | Reads the equipment-related ites field, requests destruction, then uses the team identity on AIHP and the current TD.jm mode. Replacement passes the spawn slot, ites and saved roster index to the appropriate team method. Elimination decrements the matching survivor count. |

The 48 retirement cases kept slot, roster index, attribution and actor identity separate. Changing the roster field during the wait did not change the saved index. Changing `ites` changed the later forwarded value. The replacement method drew a character from the matching side and reused the spawn slot. No persistent personality or same equipment selection follows from those identifiers.

**Round boundaries.** TD checks the end conditions even on a frame that skips periodic HUD work. In elimination, an active round with either survivor count exhausted enters the end routine once while the end flag is clear. In the timed branch, clock expiry with the lock clear, `fen` reaching 150, or `fent` reaching 150 with the lock clear can request the end handler. The two score checks use different lock conditions. The handler sets a lock on entry. The tests substituted an inert handler, so they measure request sites only.

The inspected elimination transition waits 4 seconds, sets the cleanup flag for a nominal 0.5 seconds, clears it, waits another 0.5 seconds and calls the spawn routine. A live actor sampling the flag requested destruction and still entered its ordinary decision path in that call. A skipped decision could miss the window. This is a reason to check actors across round boundaries. It does not show that a bot survived a real reset. The separate start routine holds the movement flag clear for about three scaled seconds. Real frame timing, destruction, and callbacks can vary.

## 7. What to check first on the playable control

Keep the signed control and saved data intact. Use the same team mode, map and display settings when comparing encounters. Record the visible side, respawn rule, actor appearance and round. When an internal field is unavailable, leave it unknown.

| Priority | Matched observation | What distinguishes the explanations |
|---|---|---|
| 1 · Patrol recovery | Follow one bot from a clear route to a pause or turn. Let the opponent disappear. Compare a loss during travel, then swap sides if available. | A pause concentrated at arrival, especially on the player-checking side, supports state persistence. Regular route recovery on both sides weakens it. A steady camera alone cannot prove the internal state. |
| 2 · Bot duel | Isolate two bots with no player fire or other damage. Count visual attempts, independently attributable health changes if visible, and scores. | Repeated cues without attributable HP loss fit the blocked route. A verified bot kill calls for identifying the additional path. Do not infer a hit from a cue. |
| 3 · Sight | Compare the same pair in open space, at a low barrier and from different angles. Keep other candidates out of the comparison. | Angle-dependent detection in the open makes collider identity worth investigating. A video alone cannot identify which collider the engine returned. |
| 4 · Timing | Compare movement, aim changes, and shot starts through a pause, reload and target change. Record frame rate when available. | Continuing to face a target after shots stop separates stale aim from repeated action requests. |
| 5 · Death and re-entry | Follow the first death pose, last movement, score, removal and replacement. Finish a round and start another. Compare elimination separately. | Distinguish delayed stop from the planned retirement wait. Look for duplicate credit, premature replacement or an old actor appearing in the next round. |

**Research priority.** Establish patrol recovery and the independent damage path before changing difficulty, reaction speed or weapon values. Then test sight identity, motion and aim ownership. The current evidence does not establish a general cover planner, squad tactics, pursuit memory or a working adaptive policy in this team path. No gameplay change was made.
