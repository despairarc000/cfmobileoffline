# Round 2-08 — Coroutine and lifecycle audit

**Subject:** Coroutine and lifecycle audit only: current `grAI` iterator evidence, original-APK control-flow record, curated bot extracts, damage/death records, E1 predicate, and tests.

**Repository/branch:** `/tmp/cfmobileoffline-version3`, `version3/implementation3`

**Audit posture:** static/forensic reconciliation plus separately labeled host evidence. No Android runtime result is promoted. I did not access or modify `source-evidence/raw/`; no implementation file was changed, and no APK was patched, built, installed, or executed for this audit. Generated names are metadata labels, not recovered C# semantics. Host ARM tests use mocked Unity calls and do not establish Unity gameplay.

## 1. Executive determination

### Bottom line

**HIGH confidence, confirmed-static:** the reviewed control flow is distributed across one per-frame `grAI.Update` owner, a `kd` coroutine dispatcher, and three compiler-generated iterator state machines. The current original-APK record maps the resolved dispatch strings and native effects as follows:

- `kii1` (`0xCEAACC` MoveNext) is the **shot/action cooldown candidate**, with direct writes consistent with ammo consumption, the `se` action gate, `ki` animation/audio/effect work, a `kidd()` call, and an item fire-interval wait.
- `rell` (`0xCEB364` MoveNext) is the **reload candidate**, with `ammee`/`se` transitions, `rel` animation/audio work, an approximately 2.8-second wait, ammo restoration, and reopening of the reload-ready gate.
- `oves` (`0xCEAD70` MoveNext) is the **death/respawn lifecycle candidate**, not wandering: it disables agent/collider-related state, calls `jiaodu.ove`, waits, clears action/target-related state, relocates to a root spawn, waits briefly, re-enables/reset components, restores `hp=100`, and clears the death state.

The first two role labels are strong static interpretations because resolved string targets and their combined field/effect behavior agree. The `oves` role is also strong static evidence in the later matched-APK analysis, but **live reachability, coroutine cancellation/completion ordering, prefab wiring, and post-respawn state are not runtime-proven**.

**HIGH confidence, confirmed-static:** E1 is a movement-only native insertion at the original non-arrival path. Its local predicate checks `act=false`, `se=false`, `ammee=true`, no off-mesh link, and exactly zero velocity; `pathPending=false` and `remainingDistance>stoppingDistance` are inherited from the original branch and are not re-tested in the payload. E1 does not write combat, damage, health, death, coroutine, Animator-action, or component-enable fields.

**MEDIUM confidence, inferred risk:** E1 should not enter active attack/reload states once their gates are set, but it does not independently check `hp`, `over`, `agent.enabled`, collider enabled state, `zhu`, or coroutine identity. The first frame of a transition can therefore be a stale-state boundary: a destination retry could be issued before a later `kd`/iterator write sets its gate, or an aged reused timer could cause an immediate retry after respawn. These are risks, not observed regressions.

**LOW/UNKNOWN:** no evidence here proves that an action coroutine is stopped when a bot dies, is disabled, is destroyed, respawns, or changes map; no evidence proves every target pointer and Animator parameter is reset; no phone result proves normal combat/reload/death/respawn behavior with E1.

## 2. Evidence register and how conclusions were derived

| Evidence path | Identifiers | Evidence class and use |
|---|---|---|
| `knowledge-system/findings/GRAI_ORIGINAL_APK_CONTROL_FLOW.md` | `:1-12`, `:15-27`, `:29-47`, `:49-57` | Current matched original-APK static synthesis. Resolves `kii1`/`rell`/`oves`, dispatch strings, iterator effects, health reset, component enablement, E1 ownership, and static boundaries. |
| `knowledge-system/evidence/extracts/grAI_definition.txt` | `:7-43`, `:46-128` | Generated iterator declarations, `grAI` field offsets, method RVAs. Metadata/navigation evidence, not original source. |
| `knowledge-system/evidence/extracts/bot_classes.txt` | `:580-662`, `:735-757` | Generated `grAI`/`grsethp` fields and method declarations. Confirms available offsets and method identities only. |
| `knowledge-system/evidence/extracts/grAI_key_methods_arm.txt` | `:583-637` and `:765-1239` as cited by `manusresearch/03-combat-damage-death.md:11-17` | Curated ARM evidence for `kd`, `kidd`, `grAI.shp`, and `grsethp.shp`; direct state writes and damage attribution. |
| `manusresearch/09-native-control-analysis.md` | `:17-32`, `:34-72`, `:74-85` | Current instruction-level ownership summary for `Start`, `Update`, `add`, and the iterator field-writer table. |
| `knowledge-system/vault/GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md` | `:75-89`, `:104-120`, `:122-155` | Earlier curated-excerpt limitations and dispatch/coroutine caveats. Later matched-APK coverage supersedes its “missing body” status, but its runtime limitations remain valid. |
| `manusresearch/round2-06-control-ownership.md` | `:129-162`, `:197-245`, `:247-260` | Reconciled dispatch/lifecycle ownership, contradictions, explicit unknowns, and priority tests. |
| `manusresearch/03-combat-damage-death.md` | `:25-55`, `:69-103`, `:105-152` | Damage writers, prior death uncertainty, animation coupling, contradictions, and death/respawn tests. |
| `knowledge-system/vault/DAMAGE_DEATH_REVIEW.md` | `:3-11`, `:43-59`, `:78-95` | Separate player-health (`hp`) evidence and warning not to transfer player death behavior to bots. |
| `knowledge-system/experiments/GRAI_RECOVERY_E1_RESULTS.md` | `:5-22`, `:24-35` | Host results and explicit absence of Android install/runtime/respawn evidence. |
| `knowledge-system/experiments/GRAI_RECOVERY_E1_EVIDENCE.json` | `:93-147`, `:1247-1300` | Resolved coroutine strings/sites, serialized component facts, mocked retries, 11 host tests, and `phone_tested:false`. |
| `implementation/native/grai_recovery_e1.s` | `:1-67` | Exact local E1 predicate and timer behavior. |
| `implementation/native/grai_recovery_e1.json` | `:1-24` | Exact experimental status, hook/payload/watchdog metadata. |
| `implementation/tests/test_grai_recovery.py` | `:15-30`, `:32-79`, `:81-130` | What the host suite actually tests; no coroutine/death/runtime emulation. |
| `implementation/tests/README.md` | `:1-11` | Host scope and mocked-Unity boundary. |

### Derivation rule

A conclusion is **HIGH** only when the cited instruction effects, field offsets, resolved string/site, or explicit repository status directly support it. A **MEDIUM** conclusion combines multiple static effects but still depends on generated names, helper semantics, or unverified ordering. **LOW/UNKNOWN** means the repository lacks runtime/component/scene/cancellation evidence. “Host” means ARM replay/tooling execution against mocked values, not a game observation.

## 3. Current `grAI` state and coroutine map

### 3.1 Relevant fields

**HIGH for layout/effect; MEDIUM or LOW for semantic names.** The generated `grAI` declaration lists `agent +0x0C`, `Animator ss +0x10`, `run +0x14`, `dao +0x15`, `nextfire +0x18`, `act +0x24`, `se +0x25`, `over +0x26`, `tou +0x27`, `amme +0x2C`, `ammee +0x3C`, selected object `sde +0x40`, `hp +0x44`, `zhu +0x54`, `was +0x55`, `jiaodu +0x5C`, attacker/reference `enemy +0x60`, candidate list `enemys +0x64`, root list `root +0x70`, and collider `boxCollider +0x74` (`grAI_definition.txt:46-80`; equivalent generated class lines `bot_classes.txt:580-614`).

The labels are useful navigation only. For this audit, the reliable facts are offsets, direct reads/writes, call placement, and the resolved string/native relationships. In particular, do not assume from names alone that `se` means “alive,” `ammee` means “reload-ready,” `enemy` means current acquired target, or `nextfire` means weapon cadence.

### 3.2 Dispatch owner: `Update` -> `kd` -> iterators

**HIGH static topology; MEDIUM live attachment.** The current ownership synthesis places the per-frame decision path in `grAI.Update`; it reaches action logic after movement/path handling. `kd` is the dispatcher: it checks `se`, `ammee`, and signed `amme` conditions before two string-based `StartCoroutine` sites (`round2-06-control-ownership.md:131-140`; `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:31-43`). The original evidence receipt resolves the sites to `kii1` and `rell` at `kd` offsets `0xCCA5E8`, `0xCCA5F4`, `0xCCA624`, and `0xCCA654`, and resolves `oves` at Update offsets `0xCC9144` and `0xCC945C` (`GRAI_RECOVERY_E1_EVIDENCE.json:93-147`).

Each iterator instance stores its owning `grAI` at iterator `+0x10`; iterator state is at `+0x08` and current value at `+0x0C` (`grAI_definition.txt:8-42`; `GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:75-87`). This is important: iterator `+0x10` is the owner reference, not `grAI.ss` at `grAI+0x10`.

**Concurrency boundary:** two syntactic `StartCoroutine` sites do not prove overlap or cancellation order. The reviewed records do not establish whether a second start returns an existing coroutine, starts another instance, or is prevented solely by field gates. No complete `StopCoroutine`/`StopAllCoroutines` lifecycle map is present (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:85-89`; `manusresearch/04-animation-runtime-ownership.md:98-108`).

### 3.3 `kii1`: attack/shot/cooldown transition

**HIGH static role mapping; LOW runtime cadence/hit-rate.** The current original-APK record identifies `kii1` as the shot/cooldown coroutine from direct effects (`GRAI_ORIGINAL_APK_CONTROL_FLOW.md:21-23`). Its MoveNext is `0xCEAACC..0xCEACF4`, declared as the `<kii1>d__40` iterator (`grAI_definition.txt:7-43`). The combined static sequence is:

1. sets `se=true`;
2. decrements `amme`;
3. triggers Animator parameter/string `ki` and weapon audio/effect work;
4. calls `kidd()`;
5. activates/destroys the relevant effect path;
6. yields on `iteme` fire-interval data;
7. sets `se=false` on completion.

The direct field-write summary is independently recorded in `manusresearch/09-native-control-analysis.md:36-40` and the stronger resolved role/effect interpretation in `manusresearch/round2-06-control-ownership.md:142-146`. This proves a temporal action state machine and ammo-like write, not complete projectile hit rate, muzzle alignment, all weapon coverage, or successful damage on every shot.

### 3.4 `rell`: reload transition

**HIGH static role mapping; LOW runtime timing and coverage.** The current record identifies `rell` as reload (`GRAI_ORIGINAL_APK_CONTROL_FLOW.md:23`). Its MoveNext is `0xCEB364..0xCEB578`, declared as `<rell>d__41` (`grAI_definition.txt:103-112`). The static sequence is:

1. clears `ammee` and sets `se=true`;
2. sets Animator reload state/string `rel` and plays reload audio;
3. waits approximately 2.8 seconds;
4. clears reload animation state;
5. restores `amme` from the item/weapon path;
6. clears `se` and sets `ammee=true`.

This combined string, wait, Animator, ammo, and gate evidence is enough for a high-confidence **static role** mapping, while the exact dispatch condition, live item data, and completion timing remain unverified (`round2-06-control-ownership.md:148-152`; `manusresearch/09-native-control-analysis.md:48-51`).

### 3.5 `oves`: death/respawn transition

**HIGH static lifecycle mapping in the later original-APK record; LOW runtime scene/reset behavior.** The current record maps `oves` to death/respawn because Update reaches it from the `hp<1`/`over` gate and its MoveNext performs lifecycle effects (`GRAI_ORIGINAL_APK_CONTROL_FLOW.md:24,38`). Its MoveNext is `0xCEAD70..0xCEB2E8`; the declaration is `<oves>d__39` (`grAI_definition.txt:7-43` and `:96-105`; `manusresearch/09-native-control-analysis.md:42-46`). The static sequence is reported as:

1. disables the NavMeshAgent/collider-related component state;
2. calls `jiaodu.ove` for the death response;
3. waits approximately 3 seconds;
4. clears target/action/lifecycle fields, including fields at offsets corresponding to `was`, `tou`, `enemy`, `over`, `zhu`, and `act` (the labels are metadata; the direct offset writes are the reliable fact);
5. relocates to a selected `root` spawn;
6. waits approximately 0.1 seconds;
7. re-enables the agent/component state;
8. writes `hp=100`, clears `over`, and restores collider/state.

The later synthesis explicitly calls this “death/respawn, not a wander action” (`GRAI_ORIGINAL_APK_CONTROL_FLOW.md:24`) and the ownership reconciliation repeats disable, wait, target clearing, spawn relocation, re-enable, health reset, and collider restoration (`round2-06-control-ownership.md:154-158`). The iterator writer table independently records writes to `+0x55`, `+0x27`, `+0x60`, `+0x26`, `+0x44`, `+0x54`, and `+0x24` (`manusresearch/09-native-control-analysis.md:42-46,53-72`).

**Important qualification:** the older damage/death report predates the later coverage and says bot death/respawn was not proven (`manusresearch/03-combat-damage-death.md:97-103`). That is a provenance-era limitation, not a reason to retain the old “`oves` may be any effect routine” interpretation. The current best static conclusion is the later one; runtime reachability, spawn validity, and cancellation/reset order remain open.

## 4. Damage, health reset, and component enablement

### 4.1 Damage writes are separate from death dispatch

**HIGH direct damage effects; LOW complete lifecycle.** `grsethp.shp` and `grAI.shp` subtract bot health and trigger Animator effects. The damage path writes attacker/object information to `enemy +0x60`, writes `was`/`tou`-related response fields, and subtracts a scaled/integer damage amount from `grAI.hp` (`manusresearch/03-combat-damage-death.md:69-77`; `GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:104-120`). The direct `grAI.shp` path has no visible death branch in its reviewed excerpt. Thus health reaching zero and death coroutine dispatch are separate stages: damage writers mutate `hp`; Update's health gate is the static route that starts `oves` (`GRAI_ORIGINAL_APK_CONTROL_FLOW.md:24`; `manusresearch/09-native-control-analysis.md:17-26`).

Do not transfer the player `hp` component's one-shot death behavior to bots. The player path has float health/UI and an `se` death gate (`knowledge-system/vault/DAMAGE_DEATH_REVIEW.md:7-11,47-59,78-85`; `manusresearch/03-combat-damage-death.md:79-87`), but that is a separate component and does not prove bot lifecycle semantics.

### 4.2 HP reset

**HIGH static for the write; LOW for observed post-respawn usability.** `grAI.Start` initializes `hp` to 100 (`manusresearch/09-native-control-analysis.md:9-15`). `oves` also writes the lifecycle reset `hp=100` after the respawn delay (`GRAI_ORIGINAL_APK_CONTROL_FLOW.md:24,38`; `round2-06-control-ownership.md:154-158`). A static write does not prove that a bot becomes attackable/movable afterward: `se`, `ammee`, `amme`, `act`, `zhu`, `was`, Animator state, path, collider, and any external manager state may still be stale if coroutine interruption or another owner intervenes.

### 4.3 Component enablement

**HIGH for the reported native state transition; MEDIUM for exact component identity/scene effect.** The current synthesis reports agent disable/re-enable and collider restoration in `oves` (`GRAI_ORIGINAL_APK_CONTROL_FLOW.md:24`; `round2-06-control-ownership.md:154-158`). The animation/lifecycle review describes a `Behaviour.set_enabled` operation on the agent-referenced object in the reviewed path (`manusresearch/04-animation-runtime-ownership.md:102-108`). The offset/call effect is direct static evidence, while the exact helper/component identity, object hierarchy, and whether Unity accepts all operations in the live mode require runtime observation.

E1 does not write component enablement and does not check `agent.enabled` or collider enabled. Its “no interference” argument is therefore indirect: the original `hp<1`/`over` gate is expected to prevent the movement fall-through during death, while `oves` itself does not call E1 destination recovery. This is a static control-flow expectation, not a proof against all transition frames.

## 5. E1 predicate and interference audit

### 5.1 Exact composite predicate

**HIGH static semantics; MEDIUM live reachability.** The E1 source enters from the original `grAI.Update` non-arrival branch. The complete composite predicate is:

1. original upstream branch has `pathPending=false`;
2. original upstream branch has `remainingDistance>stoppingDistance`;
3. local payload sees `act=false`;
4. local payload sees `se=false`;
5. local payload sees `ammee=true`;
6. `NavMeshAgent.isOnOffMeshLink=false`;
7. velocity squared magnitude is exactly zero.

The local checks are visible in `implementation/native/grai_recovery_e1.s:9-35`; the 2-second timer/retry/reset behavior is at `:36-67`. The upstream pending/non-arrival conditions are documented in `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:17-19,23-24` and clarified in `manusresearch/round2-01-e1-contract.md:54-70,142-149`. The E1 JSON marks the candidate experimental/not phone-tested and sets `watchdog_seconds=2.0` (`implementation/native/grai_recovery_e1.json:1-24`).

E1 reuses `dao +0x15` and `nextfire +0x18` as per-instance watchdog storage; it adds no managed field, allocation, or global table (`implementation/native/README.md:5-7`; `GRAI_RECOVERY_E1.md:26-30`). Any statement that E1 checks the entire predicate “inside the payload” is inaccurate: pending and non-arrival are inherited from hook placement.

### 5.2 Attack (`kii1`) interaction

**Intended exclusion: HIGH static; no-runtime-regression claim: LOW/UNKNOWN.** Once `kii1` sets `se=true`, E1 resets/does not arm because `se` is checked before the off-mesh/velocity test (`grai_recovery_e1.s:9-17`). `act=true` is also excluded. Therefore an active shot/action coroutine should not receive a new E1 retry under the documented field state (`implementation/tests/test_grai_recovery.py:65-70`).

**Transition-window risk: MEDIUM.** E1 is placed in the per-frame movement path, while `kd` and its iterator write action fields as the action path proceeds. If a frame reaches the hook while `se=false` and `act=false`, but `kd` starts `kii1` later in the same frame, E1 may arm or issue `NewDestination` before `kii1` writes `se=true`. This would not directly alter ammo, animation, damage, or the coroutine, but it could submit a competing destination at a state transition. The repository has no runtime call-order trace proving or falsifying this same-frame case.

### 5.3 Reload (`rell`) interaction

**Intended exclusion: HIGH static; transition behavior MEDIUM/LOW.** During the steady reload interval, `rell` sets `ammee=false` and `se=true`, so E1 resets and does not call `NewDestination`. The host suite explicitly tests `ammee=false` and `se=true` exclusions (`implementation/tests/test_grai_recovery.py:65-70`; `GRAI_RECOVERY_E1_RESULTS.md:11-13`). E1 does not write `amme`, `ammee`, `se`, Animator reload state, or reload timing.

The boundary risk is entering/leaving reload: if the hook sees stale `ammee=true` before `rell`'s first write, or sees `ammee=true` immediately after reload completion while other action fields/Animator state are not yet settled, E1 can arm/retry based on zero velocity. Exact coroutine suspension/order and any overlapping action start are unverified (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:85-89`; `round2-06-control-ownership.md:148-152`).

### 5.4 Death (`oves`) interaction

**No direct E1 death write: HIGH static. No complete non-interference proof: MEDIUM/LOW.** The documented death gate starts `oves` when `hp<1`/`over` state is reached, and the current interpretation places death processing on its separate lifecycle path (`GRAI_ORIGINAL_APK_CONTROL_FLOW.md:24,38`). E1 does not start `oves`, stop it, change `hp`, change `over`, move the transform, enable/disable the agent, or alter collider state. This strongly supports “E1 does not directly replace death/respawn.”

However, E1 does **not** independently read `hp`, `over`, `agent.enabled`, or collider state. If a death transition has not yet reached the original early gate, or if `over`/component state changes asynchronously relative to the hook, the local E1 guards are insufficient to prove exclusion. More importantly, the decision record explicitly flags that the reused deadline can survive pending/death transitions and cause an immediate first retry after a return to roaming (`GRAI_RECOVERY_E1.md:30`; `round2-01-e1-contract.md:162-175`). Therefore the highest-risk lifecycle interaction is not E1 moving a dead bot; it is stale scheduler state after respawn.

### 5.5 Off-mesh interaction

**Exclusion: HIGH host/static predicate; runtime wrapper behavior LOW until observed.** E1 calls the original `isOnOffMeshLink` getter and resets the watch when nonzero (`grai_recovery_e1.s:18-21`). The host test includes `off_link=True` and expects zero recovery calls (`implementation/tests/test_grai_recovery.py:65-70`). This protects the intended case where the agent is traversing a link.

The test does not cover transition edges (link entered/exited between frames), disabled-agent getter behavior, or whether all movement states that should be treated as link traversal report `isOnOffMeshLink=true`. E1 also does not inspect `autoTraverseOffMeshLink` or manually stop/cancel traversal. Serialized examined prefabs report auto-traversal enabled, but that is static asset evidence, not a live transition trace (`GRAI_RECOVERY_E1_EVIDENCE.json:149-177`).

### 5.6 What E1 can and cannot interfere with

| State/effect | E1 direct write/call | Static guard | Remaining risk |
|---|---|---|---|
| Attack/shot | No write to ammo/Animator/damage; calls only original `NewDestination` on expiry | `act=false`, `se=false`, inherited non-arrival/non-pending | Same-frame dispatch ordering; destination contention before `kii1` sets `se`; no runtime trace. |
| Reload | No write to reload fields; no new coroutine | `ammee=true`, `se=false` | Entry/exit transition and coroutine overlap; exact completion/cancellation unknown. |
| Death/respawn | No `hp`, `over`, enable, collider, spawn, or `oves` call | Expected upstream `hp<1`/`over` death branch bypasses movement hook | No direct `hp`/`over` guard; stale `dao`/`nextfire` can retry immediately after respawn; coroutine/Animator/path reset unproven. |
| Off-mesh | No link mutation | Direct `isOnOffMeshLink=false` requirement | Getter/transition semantics and disabled-agent behavior are untested on device. |
| Movement | Calls original `NewDestination` only after >2 seconds of exact zero velocity | Inherited non-arrival/non-pending plus local gates | `SetDestination` result/path completion not checked; request may not produce movement. |

## 6. Stale-state and lifecycle risks

1. **Watchdog timer survives lifecycle transitions — MEDIUM/HIGH documented risk.** E1 reuses `dao` and `nextfire` instead of adding a lifecycle-owned reset field. The decision record explicitly warns that pending/death transitions may leave an aged deadline (`GRAI_RECOVERY_E1.md:26-30`). On the first post-respawn non-combat stationary frame, E1 could call `NewDestination` immediately rather than arm a fresh two-second watch. This is bounded, but it may be wrong-mode behavior or interact with newly restored path/spawn state.

2. **Coroutine cancellation/completion is unknown — LOW/UNKNOWN.** `kii1`, `rell`, and `oves` are separate iterator objects with owner references. Field gates reduce ordinary overlap, but there is no complete static map proving that disabling/destroying the `MonoBehaviour`, respawning, or starting another action disposes the old iterator. A suspended `kii1` or `rell` completing after respawn could write `se`, `amme`, or `ammee` into a new lifecycle epoch unless Unity/controller behavior prevents it.

3. **Action and lifecycle fields may outlive a bot epoch — LOW/UNKNOWN.** `oves` statically clears several offsets and resets `hp`, `over`, and component state, but the complete reset set and ordering are not proven for every field or manager. In particular, `se`, `ammee`, `amme`, Animator parameters, `run`, `dao`, `nextfire`, `sde`, `enemy`, `enemys`, and `root` need an observed before/death/respawn comparison.

4. **Target/reference identity can be stale — MEDIUM.** `sde` is written in target acquisition; `enemy` is written on damage attribution and must not be merged with `sde` (`round2-06-control-ownership.md:164-191`). `oves` clears target/action-related fields in the reviewed path, but no runtime evidence proves all references are null/valid after respawn or map reset.

5. **Component enablement can desynchronize movement — MEDIUM.** E1 may inherit a path state while `agent.enabled` or collider state is temporarily disabled. The static death coroutine intends to disable then restore them, but E1 does not read enablement and host mocks do not model Unity component lifecycle.

6. **Animator state can be stale or externally consumed — MEDIUM/LOW.** The iterators and damage paths write `ki`, `rel`, hit/death-related parameters, and the lifecycle calls `jiaodu.ove`; no complete Animator Controller transition/reset is available. A coroutine field gate can be clear while an Animator state or root/collider state is still in transition.

7. **Alternate owner/live attachment remains unresolved — LOW.** Static prefab/manager references support `grAI` reachability, but no live instance trace proves the selected mode uses it exclusively. Another component could write agent speed, Animator, Transform, or action fields after E1/Update (`round2-06-control-ownership.md:215-240`).

## 7. Contradictions and reconciliations

1. **Earlier “`oves` unknown” versus current death/respawn mapping.** `manusresearch/03-combat-damage-death.md:97-103` records an earlier partial-evidence conclusion that bot death/respawn was not proven. Later matched-APK coverage and resolved control flow map `oves` to death/respawn (`GRAI_ORIGINAL_APK_CONTROL_FLOW.md:24`; `round2-06-control-ownership.md:154-158`). The reconciliation is: static role is now high confidence; runtime reachability/reset order remains unproven.

2. **Earlier “iterator behavior not decoded” versus later body effects.** `GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:75-89,122-137` accurately describes the earlier curated excerpt as missing bodies. The later report and evidence receipt add native body effects and string resolution. The old text remains valid only as provenance and for unresolved runtime semantics, not as the current coverage status.

3. **`hp` death evidence can be mistaken for bot evidence.** The player `hp` component has its own float/UI one-shot path (`DAMAGE_DEATH_REVIEW.md:7-11,47-59`). Bot `grAI.hp` and `oves` are a separate path. Cross-applying player `se` semantics or player coroutine behavior to bot lifecycle is unsupported.

4. **E1 predicate wording is partly implicit.** Plans list pending/non-arrival alongside local E1 terms, but the payload checks only local terms (`round2-01-e1-contract.md:142-149`). This is a documentation/portability weakness, not a contradiction for the pinned hook: the original branch supplies the upstream conditions.

5. **“Preserves combat/death” is design scope, not runtime result.** Host tests prove branch/bytes/register behavior only. The evidence receipt and results explicitly say `phone_tested:false` and `install_action:"none"` (`GRAI_RECOVERY_E1_EVIDENCE.json:1268-1300`; `GRAI_RECOVERY_E1_RESULTS.md:20-22`).

## 8. Explicit unknowns

- Does the selected offline mode instantiate this `grAI`, invoke its `Start`/`Update`, and use the examined prefabs, or does another controller own visible bots?
- Does `kd` start one coroutine at a time, allow overlap, or rely on field gates plus Unity string-coroutine behavior to serialize starts?
- What are the exact synchronous effects before the first yield and the completion/cancellation order for `kii1`, `rell`, and `oves`?
- Does disabling/destroying a `MonoBehaviour` stop its iterators, and can an old iterator write after respawn?
- Does every bot death reach the `hp<1`/`over` gate and start `oves`; can a manager destroy/recreate the object through another route?
- Are `agent.enabled`, collider enabled, Animator state, `se`, `ammee`, `amme`, `act`, `zhu`, `was`, `enemy`, `sde`, `run`, `dao`, and `nextfire` all reset before the first post-respawn Update?
- Is the `hp=100` write in `oves` the only bot health reset, and is it applied before or after component re-enablement/spawn relocation?
- Does `root` contain valid spawn transforms in every selected mode/map, and can relocation leave a pending/invalid path?
- Can E1 execute on a transition frame before `kii1`/`rell` sets `se`/`ammee`, or while `oves` has disabled a component but before the upstream death branch is visible?
- Does stale `dao`/`nextfire` state cause immediate post-respawn retry, duplicate destination requests, or no observable issue?
- Does `isOnOffMeshLink` reliably identify all traversal states in the target Unity build, including disabled-agent and enter/exit frames?
- Does each E1 `NewDestination` call yield a successful, complete, reachable route and actual displacement, or only another request?
- Do body, weapon/muzzle, Animator, agent speed, and projectile direction remain coherent during attack/reload/death transitions?
- Does any other component write the same agent, Transform, Animator, or lifecycle fields after `grAI.Update`?

## 9. Falsifiable next tests

These tests should use the exact matched build and record original/candidate identity. They are written as pass/fail hypotheses, not as assumptions of success.

1. **Coroutine start/completion order (P0, static/runtime).** For one bot, correlate `kd` call sites with iterator starts, first field write, first yield, completion, and any stop/dispose event. **Falsifier:** a second `kii1`/`rell`/`oves` instance can overlap or write after the expected gate without a corresponding guard. This would invalidate the simple serialized-dispatch model.

2. **Single-shot transition test (P0).** On the original build, record one accepted shot: visible fire/audio/effect, ammo before/after, `se`, Animator `ki`, `kidd` effect, wait duration, and `se` completion. **Pass for static role:** all effects occur in one temporal interval with one ammo decrement and gate clear. **Falsifier:** `kii1` string/field mapping does not correlate with the shot, or the gate remains set after completion.

3. **Reload transition test (P0).** Empty a magazine or create the exact original empty-ammo condition; record `kd`, `ammee`, `se`, `rel`, audio, approximately 2.8 seconds, restored ammo, and action resumption. **Falsifier:** reload occurs without the mapped field transitions, `rell` overlaps shot execution, or completion does not reopen the expected state.

4. **Lethal bot lifecycle test (P0).** Apply controlled damage while roaming, attacking, and reloading. Record `grAI.hp`, `over`, `was`, `tou`, `enemy`, `sde`, agent enabled, collider enabled, Animator state, object identity, kill credit, spawn position, and `oves` start/completion. **Falsifier:** hp reaches zero but `oves` does not start, or a separate manager owns death/respawn in the selected mode.

5. **Respawn reset matrix (P0).** Immediately before lethal damage, arrange each of: idle roaming, `kii1` active, `rell` active, target acquired, no target, off-mesh traversal. After respawn, compare all listed lifecycle/action fields and first three Updates. **Falsifier:** any suspended old coroutine, stale target, stale Animator gate, stale ammo/reload state, or disabled component carries across the new bot epoch.

6. **Timer-staleness E1 test (P0).** Candidate only: arm E1, enter pending/death/respawn or target-loss transition before the two-second deadline, then return to non-combat stationary roaming. Record first post-transition `NewDestination` time. **Expected:** either a documented fresh two-second arm or a reproducible immediate retry; **falsifier of the current safety expectation:** stale deadline causes an unintended immediate/duplicate request, wrong-state request, or flooding.

7. **Attack-entry race test (P1).** Arrange a stationary non-arrived bot whose action becomes eligible on the same frame as an E1 deadline. Compare whether `NewDestination` occurs before `kii1` sets `se`. **Falsifier:** E1 submits a destination during an active shot transition despite the intended action exclusion, or changes visible firing/action behavior.

8. **Reload-entry/exit race test (P1).** Repeat the same deadline alignment at reload start and completion. **Falsifier:** E1 calls `NewDestination` while `rell` is active, suppresses reload, changes ammo, or causes a second action start.

9. **Death-hook ordering test (P1).** Align an E1 deadline with a lethal hit and observe whether the retry occurs before `hp<1`/`oves`, during component disable, or after respawn. **Falsifier:** any destination call while the bot is dead/disabled or any altered death/respawn timing. This directly tests E1’s lack of an independent `hp`/`over`/`agent.enabled` guard.

10. **Off-mesh transition matrix (P1).** Exercise link entry, mid-link, link exit, disabled agent, and auto-traverse completion with zero velocity and non-arrival. **Expected:** no E1 request while `isOnOffMeshLink` is true; **falsifier:** a request during traversal or a wrapper/engine state where the getter is false despite active traversal.

11. **Predicate negative-control matrix (P1).** Separately hold pending, arrival, nonzero velocity, slow drift, `act=true`, `se=true`, `ammee=false`, and off-mesh states for longer than four seconds. **Expected:** zero E1 retries and unchanged original action/death behavior. The existing host tests already model these controls (`test_grai_recovery.py:65-79`) but cannot falsify device wrapper/ordering divergence.

12. **Route/result test (P1).** For every candidate retry, record `SetDestination` return/result, path pending/status, `hasPath`, remaining distance, velocity, and displacement. **Falsifier of the stronger recovery claim:** requests occur but do not produce a valid path or measurable movement; retain only the narrower “bounded destination reselection” claim.

13. **Component/Animator ownership test (P1).** During shot, reload, death, and respawn, trace every writer to agent enabled/speed, collider enabled, Animator `ki`/`rel`/death/hit parameters, and Transform/weapon rotation. **Falsifier:** another controller writes after `Update`/iterators, invalidating sole-owner assumptions and requiring a co-owner audit before interpreting E1 effects.

14. **Original-vs-candidate regression gate (P1).** Use identical map/mode/spawn/weapon/difficulty/bot count and compare normal movement, independent second bot, active combat, reload, target loss, lethal hit, respawn, crash/load, and frame time. **Reject candidate** on any death/respawn leak, action overlap, off-mesh request, crash, persistent stall, retry flooding, or material performance regression. These are non-regression controls, not E1 recovery targets.

15. **Rollback identity test (operational).** Preserve a known-good complete original APK and signing-compatible path; if any lifecycle criterion fails, restore without overwriting original evidence. Verify the restored native/APK hashes. This validates rollback, not gameplay.

## 10. Final audit judgment

The strongest defensible model is a **serialized-but-not-runtime-verified state machine**: `Update` decides, `kd` dispatches, `kii1` and `rell` execute temporal combat actions, damage writers mutate health/attacker state, and `oves` executes the death/respawn lifecycle. The static record supports agent/collider disablement and subsequent re-enable plus `hp=100`, but it does not prove cancellation, prefab wiring, or clean epoch reset.

E1 is correctly narrow in direct code scope and host-tested predicate behavior. It should not directly interfere with attack, reload, death, or off-mesh states when their documented gates are already established. The audit cannot promote that intended non-interference to an Android/runtime invariant because E1 inherits two upstream conditions, omits direct `hp`/`over`/enable checks, and reuses timer fields across lifecycle transitions. The priority acceptance blocker is therefore a matched original/candidate lifecycle trace covering coroutine ordering, lethal death, respawn reset, and stale E1 timer behavior—not another host byte replay.
