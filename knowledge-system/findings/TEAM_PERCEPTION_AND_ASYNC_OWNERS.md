# Team perception freshness, roaming and asynchronous owners

Date: 2026-10-21. Branch: `version3/implementation3`; parent `46efe10796a644492d0c58c5e51b1bdd44233154`. Scope: original TD/GRais/fdis ownership, extending [team behavior](TEAM_BOT_BEHAVIOR.md). **Research only; E3 tooling and native payload are unchanged. No Android result.**

Original native SHA-256: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`; original APK `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`. Metadata `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`. Generated declarations are recovered evidence, not original C# source. New [annotated original ARM excerpts](../evidence/extracts/TEAM_PERCEPTION_LIFECYCLE_ARM.txt) include bytes, RVAs and per-range SHA-256. [Read-only replay](../evidence/diagnostics/replay_team_perception_lifecycle.py) executes unmodified original instructions with mocked visibility/metadata/component boundaries; [32 results](../experiments/TEAM_PERCEPTION_LIFECYCLE_REPLAY.json) passed. Host replay is not confirmed-runtime gameplay.

## Perception: flags are cached state, not a fresh visibility contract

| Claim | Evidence / confidence / provenance | Reasoning and boundary | Smallest falsifier or next test |
|---|---|---|---|
| An empty enemy array retains old se/pl flags and sde, and never tests the player. | High; confirmed-static plus original ARM host execution. fdis.cha0x9FD8D0; entry loop test0x9FDA14..34. Six cases across two load biases cover old bot/player/clear flags. | Zero length exits before the failed-iteration clear at0x9FDA10. Player visibility branch is inside the enemy loop. Full fdis.Updates0x9FD778 refreshes the array then tail-calls cha without resetting flags first. Whether the actual match produces an empty array is unobserved. | Record a live nonempty→empty tag scan and se/pl/sde, or identify an external flag-reset writer. |
| A nonempty all-miss scan clears both flags but keeps the old sde pointer. | High; confirmed-static plus host execution.0x9FDA0C..34. | strh zero clears bytes1C/1D only. Consumers must gate sde by valid flags and freshness; a non-null/live target alone is insufficient. | Trace sde and flags after occlusion in the matched build. |
| Player selection can preempt a later visible bot; it is not a global bot-priority or nearest-target search. | High; confirmed-static plus host execution.0x9FD9B4..0x9FDA08. | For each bot, first try that bot, then player if sd. A visible player can win after the first bot misses, before later bot candidates are examined. Player can be tested repeatedly after each failed bot. Physics and tag enumeration order remain mocked/unmeasured. | Present two bots and a player with controlled occlusion; log the actual query/selection order. |
| Visible bot acceptance requires AIHP.hp>=1, while player acceptance permits tdhps.hp==0 if its over byte is clear. | High; confirmed-static plus host execution.0x9FD9A8..B0;0x9FD9E4..0x9FDA08. | Bot compares against1; player rejects only hp<0 then tests byte39. This is a field gate, not proof a zero-health player persists or remains hittable in gameplay. | Observe zero-health transition and timing of tdhps.over. |

The original visibility function0x9FDA94 uses a ray from fdis.zhu position toward the target; checks exact hit-collider GameObject equality. The replay mocks that function and does not establish ray geometry, layer/trigger behavior or actual occlusion. The ordinary0.2s sensor schedule also means even nonempty flags describe a previous sample, not continuous sight. No explicit freshness timestamp is present in these audited fields.

**Correction to E3 interpretation:** E3 gates live target-position reads with the original se/pl flags; it does not independently verify a new ray or sensor age. Its host tests proved no target reads after mocked flags clear, not that original flags always clear after real LOS loss. Empty-array stale flags can keep a surviving old target eligible; CHASE/HOP counters cannot prove present visibility. The existing E3 candidate remains identifiable at its original native hash. The phone test is a controller/equipment/movement diagnostic, not acceptance of information fairness or hidden-target handling.

A later policy must define freshness explicitly: clear/expire failed and empty scan results; associate accepted target/position with a sample time or sequence; distinguish loss of sight from last-known position; avoid reading a target's new hidden position as remembered knowledge. Any additional ray must use a mapped compatible owner and bounded cadence. This is a proposed gate, not implemented here.

## Roaming and pending routines have separate write ownership

| Claim | Evidence / confidence / provenance | Reasoning and boundary | Smallest falsifier or next test |
|---|---|---|---|
| The far-waypoint path ignores SetDestination's bool result and retains the chosen mus/ove. | High; confirmed-static. GRais.lus0xD18AE0..0xD18D24. | The routine selects mus only when ove=false. After call0xD18CF4, r0 is not tested before loading fdis. Arrival uses geometric Vector3.Distance<=~1.8m. No path rejection/progress timeout in this audited body. This is not a claim that Unity cannot repath elsewhere. | Force a rejected/unreachable destination and measure mus/ove, path status and progress across repeated calls. |
| Arrival's look target falls back to Roadpoint[0] on calls where kes is already true. | High; confirmed-static, not replayed.0xD18D64..0xD18E68. | Local r5 starts0. When kes=true the branch skips random selection, then indexes Roadpoint using r5. The earlier random look target is not persisted in this block. The visual consequence depends on layout and pending wait duration. | Trace chosen turn target across two arrival ticks, or replay that complete branch with mapped object APIs. |
| The pending s1 waypoint wait can later clear aiming and ove without checking current health/mode/type. | High; confirmed-static plus two original ARM resume tests. Iterator MoveNext0xCF8274; resume0xCF830C..48. | Initial state yields WaitForSeconds(bot.sui). State1 calls original cess.ce(false,null), then writes bot.ove=false. The resume path has null checks but no decision-generation, mode, health or type guard. It does not by itself prove a callback overlaps combat or survives Unity destruction/disable. | Start the wait, acquire an enemy before it completes, and trace cess/ove at callback resume. |
| jus is a temporary object/effect routine, not a navigation jump or turn function. | High; confirmed-static; resume tested twice.0xCF77EC. | State0 chooses a prefab from gose.audios(+C), instantiates it at the bot pose, schedules Destroy(obj,.5s), waits .35s; state1 clears juss(+78). It does not command NavMesh jumping, body rotation or a jump Animator parameter. Metadata name audios suggests presentation/audio, but actual audible output is not proven here. | Inspect instantiated prefab components and observe its lifetime/audio in the game. |

The original qin0xD18F94 clears ove/ingss/kes and cess aim immediately; it does not cancel s1. Pending coroutine ownership must therefore be considered separately from immediate field resets. A future gun→knife→gun transition also needs explicit attack/reload coroutine policy; replacing only GRais.Updates does not establish cancellation. E3 equips during Start before its own decision bypass, but still calls original lus during no-target roaming, so s1/jus can exist. Their effects are not proof E3 fails; the original callbacks must be accounted for in later policy design.

## Replay scope and reproducibility

32 passing cases: 14 perception scenarios plus s1/jus state1 completion at each load bias0 and0x40000000. Scenarios cover empty arrays/old flags, nonempty misses, first/later/dead bot, player interleaving, zero/negative health, over flag, disabled player gate and repeated player checks. Caller-scratch registers/VFP are deliberately clobbered at mocked API returns. Original ELF LOAD segments are mapped and R_ARM_RELATIVE relocations applied before original GOT accesses. Metadata init and GetComponent are fixture boundaries; Unity physics, asynchronous scheduling, native loader and Android lifetimes are not simulated. No original/native/APK file is modified.

Host dependencies: Python3, unicorn and pyelftools. Run:

```sh
python knowledge-system/evidence/diagnostics/replay_team_perception_lifecycle.py \
  /path/to/original/libil2cpp.so --output /path/to/new-results.json
```

Input hash mismatches are refused; an existing output is refused. Original native is read only. No root/Frida/ADB is needed for these host checks, and they are not a substitute for the signed APK phone test.

Next investigation priorities: replay the complete roaming arrival/rejected-route branches; map stop/cancellation and reload/shot completion writers; map actual knife animation events to attack range/damage ownership; confirm Shanxi's live controller/build and sensor state on the phone. No claim that every AI function or runtime behavior is understood.
