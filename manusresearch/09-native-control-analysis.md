# Native control-window analysis

## Scope

This report analyzes the exact raw `source-evidence/raw/libil2cpp.so` with ARM32 disassembly generated into `09-grai-control-disassembly.txt`. No bytes were modified. The disassembler was forced to ARM mode because the reviewed method starts and existing call audit decode as ARM instructions; this is a research decode, not a patch specification.

## High-confidence findings

### `grAI.Start` (`0xCC8B40..0xCC90F0`)

- The method resolves and stores component references at `grAI+0x74`, `+0x5C`, `+0x0C`, and `+0x10`, consistent with the declared `BoxCollider`, `jiaodu`, `NavMeshAgent`, and `Animator` fields. This is direct field-write evidence, although exact generic/component type identity still depends on the metadata and call targets.
- It initializes `grAI.hp` at `+0x44` to `100`.
- It branches on `grAI.nan` at `+0x68` and performs different component/list-related initialization paths. The precise semantic meaning of `nan` is unresolved.
- It initializes `grAI+0x2C` from a component-derived value and `grAI+0x48` from a floating-point component value converted to integer. These are likely item/ammo and damage-related setup, but the semantic label is only medium confidence because the source is native effect, not original C#.
- No reviewed instruction in `Start` writes `agent.isStopped`, submits a destination, or establishes an explicit `NewDestination` call. This strengthens the conclusion that initial destination selection is deferred to later logic or another lifecycle path.

### `grAI.Update` (`0xCC90F0..0xCC9848`)

- It immediately gates on `hp` (`+0x44`). The `hp < 1` path enters a separate state/animation branch, while the live-health path continues into movement and action logic. This makes health a direct control gate, but the complete death/respawn semantics remain unresolved.
- In the live-health path it obtains position/distance-like values and writes a float to `grAI+0x4C` (`jus1`) through an engine/helper call. This appears to be a per-frame derived movement or distance value; the exact helper semantics are not proven by the current call map.
- It reads the `NavMeshAgent` at `+0x0C`, and when `run` (`+0x14`) is true calls the agent speed setter with the literal `6.5` (`0xCC925C..0xCC926C`). When the run branch is false, the later branch at `0xCC9470..0xCC94A8` calls the same speed setter with zero. This is direct evidence for speed-based deliberate stopping; it is not an `isStopped` write.
- It calls `add()` at `0xCC94B0` before the main path-state checks. Thus candidate perception/selection is part of the per-frame owner path, not an independent proven controller.
- It reads `pathPending` at `0xCC94CC`, `remainingDistance` at `0xCC94F0`, `stoppingDistance` at `0xCC9514`, and `velocity` at `0xCC9580`. The code compares remaining distance with stopping distance and computes a velocity magnitude before deciding whether to reseat movement state or call `NewDestination`.
- The no-progress reselection path is concrete: after a non-pending, not-arrived condition, it uses a timer-like field at `+0x15` (`dao`) and a time threshold before calling `NewDestination` at `0xCC9664`. This confirms timed reselection in `Update`; it does not establish route status, displacement history, complete-path validation, or a measured gameplay defect.
- The `0.35` float at literal address `0xCC961C` is added to a time value and stored in `nextfire` (`+0x18`) in the timer path. The surrounding code also reads `nextfiremin`/`nextfiremax` (`+0x1C/+0x20`). The exact gameplay meaning of this timer is not safe to rename from the literal alone; the historical fire-timing note is therefore a parameter experiment, not proof of a firing policy.
- The action path starts after `act` (`+0x24`) is true. It checks `zhu` (`+0x54`), calls `raw` for a selected object, and on accepted/rejected branches writes `zhu`, `act`, and `sde` (`+0x40`). This confirms direct action-state and selected-object ownership in `Update`; it does not prove that `sde` is the same object as `enemy` (`+0x60`).

### `grAI.add` (`0xCC9848..0xCC9CEC`)

- The method is called from `Update` and walks a list obtained through the object graph associated with `enemys` (`+0x64`), with filtering and component/type checks before writing `act` and `sde`.
- The exact object identity and type/team filters are visible in the disassembly but require a complete helper/call-name map to translate safely. The direct field writes are high confidence; labels such as “enemy acquisition” remain medium confidence.
- The selection path can clear `act` and `sde` together (`0xCC97DC..0xCC97F0`) when no acceptable candidate survives. This is important for target loss: the static controller has an explicit clear path, but no last-seen position or search-memory write is visible in this window.

## Iterator state writers

### `kii1.MoveNext` (`0xCEAACC..0xCEACF4`)

- The iterator owner is loaded from iterator `+0x10` and its state from `+0x08`.
- It writes owner `+0x2C` and toggles owner `+0x25`, consistent with an action/ammo coroutine under the existing metadata hypothesis. It also calls `kidd` and animation/helper functions.
- This is direct state-transition evidence, but the role “fire” remains medium confidence until string targets and caller timing are resolved.

### `oves.MoveNext` (`0xCEAD70..0xCEB2E8`)

- It reads and writes owner fields including `+0x55`, `+0x27`, `+0x60`, `+0x26`, `+0x44`, `+0x54`, and `+0x24`.
- It calls `jiaodu.ove` at `0xCEAFF4`, invokes a component operation on the object referenced through `agent` at `0xCEB254`, and performs a visible health/state reset write at `0xCEB098`.
- This establishes a broad action/lifecycle coroutine, not a pure movement coroutine. The exact death, hit, animation, and enable/disable sequence still requires string and runtime correlation.

### `rell.MoveNext` (`0xCEB364..0xCEB578`)

- It writes owner `+0x3C`, `+0x25`, and `+0x2C` in a sequence consistent with an ammo/reload state transition.
- The native effects support the reload hypothesis, but generated names and partial body effects are not enough to prove the complete reload contract or its interaction with `Update`.

## State-writer table

| Field | Direct evidence in this pass | Confidence of field effect | Semantic confidence |
|---|---|---:|---:|
| `agent +0x0C` | `Start` stores component; `Update` invokes agent methods | High | High for agent reference |
| `Animator ss +0x10` | `Start` stores component; action paths use animation helpers | High | High for component, medium for parameters |
| `hp +0x44` | `Start=100`; `Update` gates on it; iterator writes health in a lifecycle path | High | High for health gate |
| `run +0x14` | `Update` selects speed 6.5 versus 0 | High | High for movement-intent/speed relationship |
| `dao +0x15` | timer/reselection gate around `NewDestination` | High | Medium for exact timer meaning |
| `nextfire +0x18` | time plus float stored in timer path | High | Medium/low for fire meaning |
| `act +0x24` | `Update` branches and clears it; `add`/action paths write it | High | Medium for action intent |
| `se +0x25` | read by action/coroutine gates in other reviewed windows | High | Medium/low |
| `over +0x26` | lifecycle/action path writes/reads | High | Low/medium |
| `tou +0x27` | coroutine/damage-related writes | High | Low/medium |
| `amme +0x2C` | `Start` initializes; `kii1`/`rell` write | High | Medium for ammo |
| `ammee +0x3C` | reload/action coroutine writes and `kd` gate | High | Medium/low |
| `sde +0x40` | accepted candidate path writes and clear path resets | High | Medium as selected object |
| `enemy +0x60` | damage path writes attacker/object reference | High | Low/medium as attacker/response reference |
| `zhu +0x54` | action branch uses and clears it | High | Low/medium |
| `was +0x55` | hit/lifecycle path writes | High | Medium as hit/response flag |

## What this changes in the research plan

1. The missing native windows are no longer missing from the local raw-evidence analysis. `Start`, `Update`, `add`, and the three iterator bodies are now statically covered by a reproducible disassembly artifact.
2. The evidence supports a stronger static claim that `grAI.Update` is the sole demonstrated per-frame owner for movement-intent speed, target enumeration, path-state checks, timed destination reselection, and action dispatch.
3. The evidence does **not** justify a patch yet. It still lacks live component attachment, serialized NavMeshAgent/Animator settings, complete helper semantics, exact coroutine string targets, native ABI/insertion proof, and a matched phone baseline.
4. A movement-recovery patch must not trigger while `hp < 1`, `act`/action gates, reload/ammo transitions, or lifecycle coroutine transitions are active. The current body provides the static field gates needed to design those exclusions, but runtime confirmation is still required.

## Confidence and limitations

- **HIGH:** instruction-level field reads/writes, agent getter/setter call sites, `Update -> add`, `Update -> NewDestination`, `Update -> raw`, and direct timer/reselection structure.
- **MEDIUM:** semantic naming of `dao`, `nextfire`, `act`, `zhu`, `sde`, `enemy`, and coroutine roles, because the original C# source and full helper/string mapping are unavailable.
- **LOW/unknown:** live scene attachment, prefab settings, physical rotation/root motion, precise coroutine suspension order, death/respawn reset, and in-game symptom/recovery success.
