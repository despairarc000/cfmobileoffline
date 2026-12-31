# Original in-game state ownership and verification contracts

**Analysis-only continuation of the [AI deep audit](ORIGINAL_AI_DEEP_AUDIT_2026-12-31.md), not an implementation phase.** The aim is to make the reported bot, presentation and life-cycle problems distinguishable by evidence before considering any change. Main remains documentation only. No new Android gameplay, APK, original media, instrumentation, native modification or live AI result was produced in this wave.

Reported issues stay open: **poor AI; visual inaccuracy (meaning still ambiguous); missing bullet trails; death bug; spawn bug; movement/multitouch.** Player input remains a separate queued area. Earlier perception evidence is retained; the unfinished independent perception pass is not retried or counted as a finding.

## New results (not another replay of the old findings)

| Area | New result | Evidence scope |
|---|---|---|
| [Team decision and movement state ownership](TEAM_STATE_OWNERSHIP_2026-12-31.md) | Static crosswalk of 83 direct field sites (52 reads, 31 writes) across seven original methods, 26 declared fields. Projection of 22 previously published callback rows gives five final snapshots but seven ordered traces; 15 of the 48 pairs with matching final states had different traces. Thus a run/stop-looking final snapshot cannot establish what the controller did. | Original instruction review and derived archived host comparison. No new native/live replay. [Source](https://github.com/despairarc000/cfmobileoffline/commit/d3c2d0a5d99d65f5b24933b6756aa8f7b294775d). |
| [Team life and scheduler ownership](TEAM_LIFETIME_SCHEDULER_OWNERSHIP_2026-12-31.md) | Separate GRais and AIHP `s1` iterators perform unrelated jobs. GRais and fdis register separate `Updates` schedules. The 51-method metadata census finds eight named coroutine sites and two repeating-invoke sites; ten generated layouts retain their owning behavior, without a declared distinct generation or round field. | Static catalog and documented engine semantics; eight assertions and six rejected mutated controls, not gameplay. Missing cancellation aliases are not proof of no cancellation. [Source](https://github.com/despairarc000/cfmobileoffline/commit/debf96c240b79c9b6766b30bdfe2ec56301c2ed4). |
| [Cross-mode ownership and comparison criteria](CROSS_MODE_STATE_OWNERSHIP_ORACLES_2026-12-31.md) | TDM and Elimination have 20 identical ordered typed activation requests after excluding site identity. The ten GameObject-only fields cannot separate any of the six pairs among the four ordinary modes. 54 of 71 sampled character roots have labels shared with another family, while all 71 roots are distinct. | Recomputed selector and prefab metadata; 11 typed/identity checks, one wrongly sourced input refused. A setter request is not actual engine state, and a static root is not a live actor. [Source](https://github.com/despairarc000/cfmobileoffline/commit/b087b80b29e950f9955791d0e4ea4f3de34d83a4). |
| [Model-to-effect binding](ORIGINAL_BOT_VISUAL_BINDING_COVERAGE_2026-12-31.md) | 32 model roots and 35 same-file `iteme` records are not an owner-to-component join. The 87 manager-side qualified object records (268 annotations) match none of those 32 root keys. One checked team character's static hand attachment is already resolved. | Archived metadata comparison, not a rendering test or proof of a missing renderer. Current selected visual model → effect object → component chain and actual pose remain unknown. [Source](https://github.com/despairarc000/cfmobileoffline/commit/f8731bdd7c610a102918daf7bc83779ff4aa8616). |

All counts have different units and are not to be summed as a test total. The earlier [deep audit](ORIGINAL_AI_DEEP_AUDIT_2026-12-31.md) still owns the original host observations, including conditional overlapping wait histories, motor setter ordering, retained-object callbacks and visual event requests. Archive lineage is the exact owner build `96bbd6f3…e5209`, not results from another 9.99 package.

## Dependency map: what each observation actually supports

```text
Known build, selected mode/rule and current manager
   └─ Scene/round and independently bound actor/component/life identity
       ├─ Perception sample identity/freshness → decision callback admission
       │    └─ New request or retained state → ordered wait/route/motor events
       │         └─ Actual displacement/path state; independently actual clip/pose
       ├─ Health/event identity → retirement or retained-life reset request
       │    └─ Correct manager disposition → confirmed teardown/next life/readiness
       └─ Selected visual root → typed effect reference → renderer/helper binding
            └─ Start/end or repeat request, actual visual and framing
```

An earlier step being supported does not prove the later steps. The common correlation context is **build + mode/rule + manager + scene/round + actor instance/life + component owner + request identity**. Use qualified names: `GRais.Updates` is not `fdis.Updates`; `GRais.s1` is not `AIHP.s1`. Keep chronology (actual event order/time source, admission/skip, request, observed completion or confirmed cancellation) separate from a last-value snapshot. Never infer unseen values, authority or a successful cancellation from a quiet interval.

## Verification cases before any implementation decision

| Open issue / decisive comparison | What makes it conclusive; what it cannot prove |
|---|---|
| Poor AI / visibly clunky motion: same ordinary team actor, near-waypoint transition versus a later retained wait; compare admitted callback, skipped callback and re-enable. | A qualified event record already available locally can distinguish new wait/command writes from retained values. A real game observation can show displacement or a clip change; separately identifying original decision/route and presentation owners is necessary for a cause. A destination or speed request alone is not actual movement/path completion. |
| Death and spawn: identified TDM individual death/return versus nonterminal Elimination round reset versus terminal result. | Mode/rule and manager identity, old/new round and life, accepted stage, retirement request versus completion and independent bind/readiness or no individual replacement. Video alone can establish disappearance/return, visible score/round and continuation, not engine lifetime. For separately verified FFA/melee controllers, retained instance must not be mistaken for a single uninterrupted life. Existing deaths/spawns modifications remain held. |
| Visual inaccuracy: identify the visible mismatch first (body/held model, movement versus animation, misplaced effect, etc.). | Same identified actor/selected model and camera framing, independently visible pose and actual component attachment if available. A static hand attachment or Animator setter is not proof of a correct rendered pose. |
| Missing bullet trail: compare the first visible event after a quiet interval against repeats in the same view. | Record flash, line through view, surface mark and origin separately. One known visual model's qualified root → typed effect reference → renderer/lifetime owner metadata would discriminate local vs separately linked visual. A visible or absent streak does not identify a hidden component; a frame may miss it. Existing map readability and menu table receipts cannot supply this binding. |
| Movement/multitouch | Remains queued player/avatar input investigation. No result for this issue in this wave. [Input context](PLAYER_AVATAR_MECHANICS_2026-12-31.md). |

These are future observation criteria, not instructions to modify, run or upload the app. Use existing identified recordings/metadata first, when available; no new device test or raw asset transfer requested. Unobserved is not false, and unknown mode/rule/actor remains insufficient evidence. The owner-reported stationary diagnostic concerned one voluntary movement change only; it cannot establish any of these open causes. Do not repeat prior host replays to simulate missing device evidence.

## Research routing

- Companion evidence: [team field and event receipt](../evidence/manifests/TEAM_STATE_OWNERSHIP_2026-12-31.json) / [projection reproduction](../evidence/diagnostics/TEAM_STATE_OWNERSHIP_PROJECTION_2026-12-31.md); [team scheduler receipt](../evidence/manifests/TEAM_LIFETIME_SCHEDULER_OWNERSHIP_2026-12-31.json) / [census reproduction](../evidence/diagnostics/TEAM_LIFETIME_SCHEDULER_CENSUS_2026-12-31.md); [cross-mode receipt](../evidence/manifests/CROSS_MODE_STATE_OWNERSHIP_ORACLES_2026-12-31.json); [visual qualified-join receipt](../evidence/manifests/ORIGINAL_BOT_VISUAL_BINDING_COVERAGE_2026-12-31.json).
- The small cross-mode checker and tests remain solely on their [pinned research commit](https://github.com/despairarc000/cfmobileoffline/commit/ac385dab1231214a8147c2c7095f274b7083631f); main carries the authored findings and provenance only.
- Continue at the first missing discriminating relationship or observation, not by rerunning completed audits. Keep the root technical plan empty; no architecture/implementation was selected here.
