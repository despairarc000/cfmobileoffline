# Who owns a team bot’s decision, movement and visible state?

**Finding:** for an ordinary TD/GRais team bot, “it ended up running” is not enough to determine what it decided. In the archived motor replay, the same seven final values can mean the controller set the ordinary running values, re-enabled an agent without updating its jump parameter, or did not issue any commands this callback. Likewise, the same stopped-looking snapshot can mean “a waypoint wait just started” or “an older wait is still latched.” This is a measurement result, **not** a new gameplay regression or an Android observation. No modifications, package, or original game assets are delivered.

## Evidence and what is new

- **New, static:** original ARM32 direct-field reader/writer crosswalk. Seven method bodies, 1,005 reachable instruction candidates, 83 unique immediate actor-relative access sites (52 reads; 31 writes) mapped to 26 of the 34 declared controller fields. Two halfword stores each cover two adjacent flag fields. Exact sites, widths and method hashes in the [receipt](../evidence/manifests/TEAM_STATE_OWNERSHIP_2026-12-31.json). Those counts do not measure gameplay or imply that the remaining eight fields are unused. Use a field’s full component name.
- **New, derived:** projected the archived ordered motor records to final snapshots and tested whether the causes can be reconstructed. Replayed no additional game methods. The paired-examples proof and reproducible [analysis](../evidence/diagnostics/TEAM_STATE_OWNERSHIP_PROJECTION_2026-12-31.md) quantify exactly which distinctions are lost and what the archived records can actually separate.
- **Prior evidence, not counted again:** the [ordinary team report](TEAM_BOT_BEHAVIOR_2026-12-31.md), [ordered original motor replay](TEAM_NAVIGATION_MOTOR_ORDER_2026-12-31.md) and [independent-waypoint/callback replay](TEAM_DECISION_CALLBACK_2026-12-31.md) already established intermediate speed overwrites, near/far and hold behavior, older wait completion, and conditional cancellation/overlap. [Mode/lifecycle](ORIGINAL_MATCH_LIFECYCLE_ATLAS_2026-12-31.md), [bot death](TEAM_BOT_DEATH_SYSTEM_2026-12-31.md) and [visual-event](ORIGINAL_BOT_VISUAL_EVENT_AUDIT_2026-12-31.md) coverage belongs to separate owners. No new perception, damage, missing-trail, spawn, or multitouch finding is claimed here.

## Boundary map: a single visible character, multiple owners

| Moment | Actual state owner or writer | Correct interpretation |
|---|---|---|
| Scene/round binds roster | TD.chus or TD.grup/blup delegates to grss/blss; TD assigns opposing tag/road tag and the sensor side/role before GRais.Start initializes components. AIHP.id (spawn slot) and GRais.id (stat roster) differ. | Same slot, model or bare object reference is not uninterrupted actor identity. TDM vs elimination is independently chosen by TD.jm; do not generalize to retained FFA/melee controllers. |
| Sample and decision | fdis holds sensor flags and a cached reference; GRais.Start schedules Updates, and Updates can be skipped by the frame-divisible-by-five filter. AIHP.hp, TD.qings and manager end flags have different meanings. | A prior sample is not a fresh observation. A missing callback or unchanged flag does not prove the actor decided to hold. GRais.se (action) is not fdis.se (sensor); GRais.HP is not the independently owned AIHP.hp; GRais.kes (turn) is not TD.kes (timed-end). |
| Decide and select route | Updates reads GRais.type; original Updates and lus both write type. GRais.lus selects mus when ove is not set; sets ove; draws sui and next route; clears both ingss and kes, then may start a wait or begin a turn. | type, route-selected, wait-issued, turning and the pending iterator are distinct. No single integer or boolean describes the whole action. |
| Commit movement | GRais.jump reads enabled/link and manager airun, writes isjump and stored speed if its conditions pass. Updates enables the agent and reads stored speed **before** lus or fds can overwrite it. | GRais.speed is not Unity’s latest speed request; neither is measured velocity. A new destination request is not path completion or arrival. Scope excludes original engine internals. |
| Set presentation | jump and lus can both issue Animator parameter writes; Unity owns the actual state/clip. A running value may be retained, set true after an earlier false, or coexist with a link jump request. cess.ce requests aim; a separate presentation update applies it. | A setter write, a remembered bool, a playback state and visible character displacement are four different observations. No claim about which clip renders on the phone. |
| Start a waypoint wait | Near branch of lus starts s1 if ingss was clear. Generated s1 holds its own state, yielded object and captured actor, **not** an explicit route token. | ingss is a local latch. It does not count outstanding waits and is not evidence of genuine navigation completion, canceled work or a motion lock. |
| Ordinary reset versus delayed completion | lus new selection and qin both write the adjacent wait/turn flags using single 16-bit stores (+40 and +41). qin also clears ove and requests aim off. s1.MoveNext on completion requests aim off and writes only ove=0; s1.Dispose has no corresponding cleanup in the audited original. | When ove is 0, waiting and turning need not be 0. Do not “correct” this as impossible data. The last actor field writer and the iterator responsible for creating it are different ownership questions. |
| Death/round change | AIHP and TD own death latch, retirement, replacement and end/cleanup, independently of the controller’s decision and any outstanding engine continuations. | A later completion must not be attributed to the next actor just because the roster slot is reused; no new observation of Unity’s cancellation/destruction ordering. |

### Exact field inventory of the seven original methods (static)

All offsets are hex within **GRais**, not global addresses. “—” means *no direct actor-base access seen in these seven methods*, not “no reader/writer in this game.” Gradual in-place reads through another base, fields changed by callees, serialization/initialization, generated schedulers and effect/manager writers are outside this direct matrix. `s1` abbreviates `GRais.<s1>.MoveNext` acting on the captured GRais, not its own state fields. The [receipt](../evidence/manifests/TEAM_STATE_OWNERSHIP_2026-12-31.json) lists every site for checking, not just the method names.

| Actor field (offset) | Direct reader method(s) in scope | Direct writer method(s) in scope |
|---|---|---|
| `gam` (+C) | `jump`, `Updates`, `lus` | `Start` |
| `isjump` (+10) | `lus` | `jump` |
| `player` (+14) | — | `Start` |
| `ss` (+18) | `jump`, `lus` | `Start` |
| `Roadpoint` (+1C) | `lus` | `Start` |
| `DI` (+20) | — | `Start` |
| `stag` (+24) | `Start` | — |
| `HP` (+28) | — | — |
| `type` (+2C) | `Updates` | `Updates`, `lus` |
| `ove` (+30) | `lus` | `lus`, `qin`, `s1` |
| `speed` (+34) | `Updates` | `jump`, `lus`, `fds` |
| `sui` (+38) | `s1` | `lus` |
| `mus` (+3C) | `lus` | `lus` |
| `ingss` (+40) | `lus` | `lus`, `qin` |
| `kes` (+41) | `Updates`, `lus` | `lus`, `qin` |
| `zhu` (+44) | — | — |
| `cess` (+48) | `qin`, `s1` | `Start` |
| `fdis` (+4C) | `Updates`, `lus` | `Start` |
| `AIHP` (+50) | `Updates` | `Start` |
| `fus` (+54) | — | — |
| `ites` (+58) | — | — |
| `clone` (+5C) | `Start` | — |
| `shou` (+60) | `Start` | — |
| `amme` (+64) | — | `Start` |
| `dehp` (+68) | — | `Start` |
| `ammee` (+6C) | — | `Start` |
| `se` (+6D) | — | — |
| `ssee` (+70) | — | — |
| `lutag` (+74) | `Start` | — |
| `juss` (+78) | `lus` | `lus` |
| `gose` (+7C) | `Start` | `Start` |
| `nan` (+80) | `Start` | — |
| `item` (+84) | — | — |
| `id` (+88) | — | — |

Representative boundary sites: GRais.type read Updates D188FC; written by Updates D18A50 or lus D18EE8. GRais.speed read by Updates D188DC; jump has three original store sites, lus two, fds one. Route-selected writes: lus D18AF0, qin D18FA4, s1 CF8348. Packed wait/turn writes: lus D18AFC and qin D18FAC; the method-specific byte writes are lus D18EAC (wait) and conditional D18E0C (turn). Only lus directly selects mus within these ranges. For high-level meanings, see prior linked original branch/iterator replays; do not infer semantics just from obfuscated names.

## What seven final values hide

For **22 published detailed callback rows** (not 22 new trials; the original 92-callback report had additional cases not itemized here), compare last agent speed request, stored speed, jump and run bools, waiting, turn, and goal. They collapse to **five** snapshots; there are **seven** distinct ordered event traces. Among 231 unordered pairs, 48 share a snapshot; **15 of those share it despite different within-callback traces.** The pairs are combinatorial, not independent trials or estimates of real-game frequency.

- Near: a newly issued wait with look index 2 and a subsequent near callback with look index 0 and no new wait both end at `[6, 0, false, false, 1, 1, 1]` in the published fixture. Twelve cross-pairs of this kind. This does **not** show that real actors turn to those indexes or that a wait reached a live Unity scheduler.
- Normal far / first re-enable / skipped: all three end at `[6, 6, false, true, 0, 0, 1]`. The first sends a jump=false and speed6; the re-enable sends speed6 but no jump write; the skipped row emits no events. Three pairwise collisions. A picture, or even the seven exposed values from this fixture, would conflate them.
- Enumerated every subset of seven available event-presence channels. Within this fixed sample, a new-wait-request bit, a jump-**setter** bit and one of {speed, enabled, destination, run setter} distinguishes all different full traces that otherwise have the *same* seven-field snapshot. No one- or two-bit subset of these seven does. With the fixture frame modulo five also supplied, the new-wait and jump-setter bits suffice for this sample. This is not the minimum instrumentation for the physical game, nor a replacement for recording event parameters, issuers, order or actual animation. Other histories can collide; even equal event traces do not imply equal Unity state.

## Legal transitions and acceptance for the next observation

| Check | What stock evidence permits; what cannot be concluded |
|---|---|
| Frame admission | In the bounded original Updates, a skipped decision emits no new commands. Last sampled command values are allowed to persist. Do not reinterpret them as a new request. An admitted callback can still be dead, cleanup-pending or using an earlier sensor sample. |
| Route action | Entering ordinary route selection can clear both adjacent wait/turn bits in one store. A later wait completion can clear route-selected without clearing either bit, while a different iterator remains pending. Do not report impossibility, “wait completed” or a single current token solely from those flags. |
| Animation and motion | Hold can produce zero speed request followed by run=true; near can request speed6 then store 0 and stop displaying run intent. A skipped callback may preserve the same seven values as one that emitted several writes. Rendering and locomotion must not be inferred from either pattern. |
| Lifetime | Record a correlation key for scene/round, actor birth and iterator issuance, plus controller admission and ordered writes. Never deduce successful cancellation, physical death motion, callback delivery, or actual replacement from a missing sample or pointer equality. |
| Scope guards | Existing owner-confirmed zero-speed output is evidence only for that diagnostic. Real path/velocity, actual clip/pose, frequency, matching stock map and prevention of stale completion across a genuine lifetime remain unverified. No physical-device evidence in this lane. |

**Next decisive observation, not a patch:** use one identified ordinary-speed TDM actor from the same original lineage. Follow a normal approach → near wait and a control with no fresh wait; compare admitted versus skipped/re-enabled callbacks, preserving whether a speed, animator or wait request was **issued now**. Record wait issue/resume correlation and the original actor life, not merely flag values. Independently observe real path/velocity and clip/pose. If a value or capability is absent, keep it “unobserved”; do not supply a guessed value. This checks why that specific bot looks wrong without mistaking destination/animation/stale work for a single AI defect.
