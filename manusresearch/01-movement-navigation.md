# Movement and NavMesh control review

## Scope

This review covers movement, `NavMeshAgent` use, destination generation/submission, deliberate stopping, roaming, stuck recovery, coroutine ownership, and movement-related state transitions in the `grAI` controller for branch `version3/implementation3`. It is a **static reverse-engineering review only**: no APK was modified, no implementation was patched, no device/emulator runtime was available, and no runtime success is claimed.

The review used the requested project records plus the immutable raw artifacts under `source-evidence/raw/`. In addition to the curated ARM excerpt, I decoded the relevant ARM32 ranges directly from `source-evidence/raw/libil2cpp.so` using the build-pinned addresses in the repository. That decoding is still static evidence, not runtime evidence. Generated `dump.cs`/`script.json` names are treated as metadata and are not treated as recovered C# source.

## Source/build identity and evidence discipline

- Branch: `version3/implementation3`; reviewed repository tip recorded by the audit: `aa6da2e119216ef7dc820d46614fd1919c036ab5` (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:5`). The checkout currently reports its grafted tip as `c1c4f9c`.
- Build label: `CrossFire_Mobile_Offline_9.99_` (`knowledge-system/evidence/manifests/MANIFEST.json`).
- Local raw native SHA-256: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`, matching the manifest's native claim. The report does not infer APK/runtime identity beyond these repository records.
- `grAI` declaration: `knowledge-system/evidence/extracts/grAI_definition.txt:46-128`; the same generated declaration is at `source-evidence/raw/dump.cs:198205-198287`.
- Curated NewDestination and helper disassembly: `knowledge-system/evidence/extracts/grAI_key_methods_arm.txt`, especially the `0xCC9CEC..0xCCA030` section.
- Native call cross-reference: `knowledge-system/vault/GRAI_STATIC_CALL_AUDIT.json:1-20` and movement-related entries around call sites `0xCC9DA4`, `0xCC9DC4`, and `0xCC9DF0`.
- Native API metadata: `source-evidence/raw/dump.cs:157093-157154` (`NavMeshAgent`); `source-evidence/raw/dump.cs:157240-157264` (`NavMesh`); `source-evidence/raw/dump.cs:147527-147549` (`MonoBehaviour` coroutine APIs).
- Dynamic trace record: `knowledge-system/vault/DYNAMIC_MOVEMENT_TRACE.md:1-90`. It explicitly records that no live trace ran (`:5-9`) and that the diagnostic JS is read-only (`:39-50`).

## Findings

### 1. `grAI.Update` is the demonstrated per-frame movement owner, not `NewDestination` alone — **CONFIDENCE: HIGH**

**Evidence.** The generated declaration identifies `Start` at `0xCC8B40`, `Update` at `0xCC90F0`, `NewDestination` at `0xCC9CEC`, `add` at `0xCC9848`, and the three iterator factories at `0xCCA6F4`, `0xCCA76C`, and `0xCCA7E4` (`grAI_definition.txt:82-124`; `dump.cs:198241-198286`). Direct decoding of the raw native library shows the `Update` prologue at `0xCC90F0` and calls `add` at `0xCC94AC`, reads the agent at `grAI+0x0C`, and invokes the NavMeshAgent getters at `0xCC58A4`, `0xCC57B4`, `0xCC568C`, `0xCC5854`, and `0xCC56DC`.

**Reasoning.** A method that runs the per-frame branch, reads movement state, sets agent speed, calls `NewDestination`, and then handles attack/target branches is the controller-level movement owner in the static code. `NewDestination` is a destination producer/submission helper, not the entire movement policy. This materially narrows the safe integration point: a second every-frame controller would compete with an already demonstrated owner.

**Important limit.** The exact source-level intent of fields such as `act`, `se`, `over`, `was`, and `dao` is not established by their names. Their use below is described by offset and instruction behavior, not by assumed English meanings.

### 2. The `NavMeshAgent` reference is at `grAI+0x0C`; `Start` obtains component references but does not explicitly set a destination or `isStopped` — **CONFIDENCE: HIGH**

**Evidence.** `grAI` declares a private `NavMeshAgent agent` at offset `0x0C`, `Animator ss` at `0x10`, and state fields including `run` at `0x14`, `dao` at `0x15`, `act` at `0x24`, `se` at `0x25`, `over` at `0x26`, `ammee` at `0x3C`, `sde` at `0x40`, `hp` at `0x44`, `was` at `0x55`, `jiaodu` at `0x5C`, and `enemy` at `0x60` (`grAI_definition.txt:46-80`). Raw `Start` at `0xCC8B40` stores component lookup results into `+0x74`, `+0x5C`, `+0x0C`, and `+0x10`, then initializes `hp` to `100` at `0xCC8C2C-0xCC8C30`. The generated `NavMeshAgent` metadata exposes `SetDestination` and the properties used below (`dump.cs:157093-157154`).

**Reasoning.** The field type plus later calls through `grAI+0x0C` to the known agent RVAs establish the agent slot and its use. `Start` does not call `SetDestination` (`0xCC55D4`) or `set_isStopped` (`0xCC59CC`) in the decoded range. It also does not explicitly initialize `run` or `dao`; any initial false value would be a runtime/object-initialization fact, not an explicit `Start` assignment.

### 3. The current roam destination is one random sample, projected to NavMesh, followed by one unchecked `SetDestination` — **CONFIDENCE: HIGH**

**Evidence.** `NewDestination` is at `0xCC9CEC..0xCCA030` (`grAI_key_methods_arm.txt:1-217`; `GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:44-54`). Its decoded sequence is:

1. Read the bot transform and position (`0xCC9D28`, `0xCC9D48`).
2. Read `Random.insideUnitSphere` (`0xCC9D60`) and multiply by the literal `30.0` at `0xCC9D64`.
3. Call `NavMesh.SamplePosition` at `0xCC54F4` (`0xCC9DA4`) with max distance `100.0` and area mask `1` (`0xCC9D70..0xCC9D84`).
4. Branch away if sampling returns false (`0xCC9DA8..0xCC9DB0`).
5. Read the sampled `NavMeshHit.position` (`0xCC9DC4`).
6. Load `agent` from `grAI+0x0C` (`0xCC9DBC`) and call `NavMeshAgent.SetDestination` at `0xCC55D4` (`0xCC9DF0`). The returned Boolean is not consumed before return (`0xCC9DF4..0xCCA02C`).

The call audit independently records the same sites and metadata (`GRAI_STATIC_CALL_AUDIT.json:23-88`).

**Reasoning.** This is concrete instruction-level behavior, not a conclusion from the method name. There is no local retry loop in this body, no `CalculatePath`, no path-status check, and no test of `SetDestination`'s return. A successful `SamplePosition` only establishes a nearby sampled NavMesh point; it does not establish a complete connected route. A `100.0` projection radius can also project to an unintended surface, although that is a risk rather than evidence of a map defect. The area mask is literal `1`, not “all areas.”

### 4. `Update` contains bounded destination re-selection when the agent is not making progress; it is a weak recovery/roaming loop, not robust stuck recovery — **CONFIDENCE: HIGH**

**Evidence.** In raw `Update`:

- At `0xCC94C4`, it calls `get_pathPending` (`0xCC58A4`) and branches to the later action section if pending (`0xCC94D4`).
- Otherwise it calls `get_remainingDistance` (`0xCC57B4`) at `0xCC94F0` and `get_stoppingDistance` (`0xCC568C`) at `0xCC9510`.
- If remaining distance exceeds stopping distance, it writes `run=1` at `0xCC9528..0xCC9530`, reads `pathEndPosition` (`0xCC58F4`), and passes it to `checkTargetDirForMe` (`0xCC955C`).
- Otherwise it writes `run=0` at `0xCC9564..0xCC9568`.
- In the no-arrival branch it checks `hasPath` (`0xCC5854`) at `0xCC9580`; when a path exists it reads `velocity` (`0xCC56DC`) at `0xCC95A8`, calculates a magnitude-related value at `0xCC95C4`, and avoids re-selection if that value is nonzero (`0xCC95D4`).
- When no path or zero velocity is observed, it uses `dao` as a timer gate (`0xCC95D8..0xCC95E0`), samples a random delay from `nextfiremin`/`nextfiremax`, adds `Time.time`, stores the deadline in `nextfire`, and, when the deadline expires, clears `dao` and calls `NewDestination` at `0xCC9664`.

**Reasoning.** This is more than a name-only “wander” inference: the decoded branches explicitly use pending/path/distance/velocity and schedule another destination. It can recover from some no-progress cases by asking for a new random candidate after a delay. However, it does not count displacement over a window, compare current position against a progress baseline, distinguish an unreachable route from an intentionally stopped/attacking/reloading state, or try multiple local candidates. The agent's path status is not queried, and the Boolean from `SetDestination` is ignored. Therefore it should be described as **conditional re-selection/roaming**, not as proven robust stuck recovery.

### 5. Deliberate stopping is implemented by agent speed, not the `isStopped` property, in the decoded `Update` path — **CONFIDENCE: HIGH**

**Evidence.** The `NavMeshAgent` metadata exposes `isStopped { set; }` at `dump.cs:157100-157104` and setter RVA `0xCC59CC` at `:157136-157138`. In raw `Update`, when `run` is true it calls `set_speed` at `0xCC5A74` with the float bit pattern `0x40D00000` (`6.5`) at `0xCC925C..0xCC926C`. When `run` is false it calls the same setter with `r1=0` at `0xCC9470..0xCC947C`. The static call audit contains no call record targeting `0xCC59CC`, and the decoded `Start`, `Update`, `add`, `kii1.MoveNext`, `oves.MoveNext`, and `rell.MoveNext` ranges contain no call to that setter.

**Reasoning.** The observed mechanism is speed `6.5` while the run condition is true and speed `0` while false. That is an effective stop command but not equivalent to `agent.isStopped=true`: path state may remain, and later speed writes can resume motion. The available setter is therefore not evidence of ownership merely because it exists in metadata.

### 6. Movement state transitions are coupled to path state and action state; path-pending frames intentionally defer the run decision — **CONFIDENCE: HIGH**

**Evidence.** `Update` sets speed from the prior/current `run` value before calling `add` and before reading `pathPending` (`0xCC9254..0xCC92A0`, `0xCC94AC..0xCC94D4`). A pending path branches around the distance/velocity decision. The later action section begins at `0xCC9668` and reads `act` (`+0x24`) and `was` (`+0x55`), with target/visibility work through `raw` (`0xCCA030`). `add` itself iterates other bots/targets and calls `raw` at `0xCC9974`, `0xCC9A74`, and `0xCC9C08`; it does not call a NavMeshAgent movement setter in its decoded body.

**Reasoning.** A pending path is not classified as arrived or stalled in the current frame; `run` can retain its prior value until a later frame resolves path state. Once a path is resolved, remaining distance and velocity determine `run`, while `act`/`was` gate combat/target behavior. This means any recovery addition must exclude pending, combat, reload, death, and other deliberate-stop states rather than treating every zero-velocity observation as a movement failure.

### 7. The three coroutine bodies have identifiable state writes, but their string ownership/semantic names remain unresolved; none submits a movement destination — **CONFIDENCE: HIGH for instruction effects; MEDIUM for role labels**

**Factory/owner evidence.** The factories allocate iterator objects and store `grAI` at iterator `+0x10`; iterator state is at `+0x08` and current value at `+0x0C` (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:73-87`; `grAI_definition.txt:7-43`). Raw factory offsets are `oves 0xCCA6F4 -> MoveNext 0xCEAD70`, `rell 0xCCA76C -> 0xCEB364`, and `kii1 0xCCA7E4 -> 0xCEAACC`.

**Decoded effects.**

- `kii1.MoveNext` (`0xCEAACC..0xCEACF4`) decrements `grAI+0x2C` (`amme`) at `0xCEAB44..0xCEAB54`, toggles `se` (`+0x25`), invokes `kidd` (`0xCCA85C`), calls animator trigger logic, and yields `WaitForSeconds` (`0x439994`). No `SetDestination`, `set_speed`, or `isStopped` call appears.
- `rell.MoveNext` (`0xCEB364..0xCEB578`) writes `ammee` (`+0x3C`), `se` (`+0x25`), and `amme` (`+0x2C`), toggles an animator Boolean, and yields a wait. It does not submit a destination or set `isStopped`. Its likely “reload” role is suggested by field/call pattern but should not be treated as proven from the name alone.
- `oves.MoveNext` (`0xCEAD70..0xCEB2E8`) has multiple states. It writes iterator state, checks `was` (`+0x55`), toggles collider enabled (`Collider.set_enabled` at `0xCB3F5C`), invokes `jiaodu.ove` (`0xCD1754`), writes `over`/`hp`/`BoxCollider`-related fields in one branch, and in another calls `Behaviour.set_enabled` on the object at `grAI+0x0C` (the agent) at `0x56A6C0`. The observed agent operation is an `enabled` write, not `isStopped`, and the exact string that starts this iterator is not recovered.

**Reasoning.** Coroutine ownership matters because Unity `StartCoroutine(string)` is available on `MonoBehaviour` (`dump.cs:147527-147549`) and `Update`/`kd` start string-named routines. The decoded MoveNext bodies establish concrete state and component writes, but the names `kii1`, `oves`, and `rell` are metadata labels. Do not claim concurrent attack/reload/death behavior until the string literals and all start/stop gates are joined.

### 8. `kd` can start two string-named coroutines under different gates; this is a concurrency/state-ownership risk, not proof of conflicting movement — **CONFIDENCE: HIGH for gates; MEDIUM for behavior**

**Evidence.** Raw `kd` at `0xCCA5C4..0xCCA680` checks `se` and `ammee`, calls `StartCoroutine(string)` at `0xCCA630`, then checks signed `amme` and can reach another `StartCoroutine(string)` at `0xCCA664` when `amme <= -1` and `ammee` remains true (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:73-87`; curated ARM excerpt around the `0xCCA5C4..0xCCA680` section). The audit correctly warns that two syntactic sites do not prove concurrent conflicting actions.

**Reasoning.** The field gates and call sites are instruction evidence. The missing string resolution and suspension behavior prevent assigning the exact coroutine roles or proving whether one start synchronously changes a flag that prevents the other. A recovery patch must preserve this owner rather than introduce another coroutine that writes movement state without these gates.

### 9. No current evidence establishes physical turning, root motion, prefab agent configuration, or a runtime stuck symptom — **CONFIDENCE: HIGH for unknown status**

**Evidence.** `checkTargetDirForMe` computes coarse directional animation values and calls `setAnim`; `setAnim` tail-calls `Animator.SetFloat` and does not itself write transform rotation (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:89-100`; curated ARM `0xCC9E00..0xCCA030` and `0xCCA680..`). `TECHNICAL_PLAN.md:26-31` explicitly lists unknown agent/Animator/root-motion configuration and actual controller ownership. `DYNAMIC_MOVEMENT_TRACE.md:5-9` records no device/emulator trace. No serialized prefab or Animator asset is in the reviewed evidence set.

**Reasoning.** `pathEndPosition` being fed to a direction-animation helper proves a facing-related input, not physical turning. Similarly, a static `velocity==0` branch proves a re-selection decision, not that a visible bot was actually stuck. The original scene's agent speed, stopping distance, auto-rotation, obstacle avoidance, enabled state, collider hierarchy, and map connectivity remain unmeasured.

## Contradictions and evidence-status corrections

1. **Curated-audit “missing native coverage” versus local raw artifact.** `GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:120-135` says the curated excerpt does not contain `Start`, `Update`, `add`, or the iterator bodies and calls those ranges priorities for future coverage. That statement is accurate about the *excerpt*, but the checkout also contains the manifest-listed raw `source-evidence/raw/libil2cpp.so`. Direct static decoding of that immutable file supplied the offsets used above. This does not turn the findings into runtime evidence, and the generated metadata still remains metadata.
2. **Plan-level ownership unknown versus decoded partial ownership.** `TECHNICAL_PLAN.md:26-31` correctly records that ownership was not established by the earlier evidence baseline. The raw-body review now establishes `Update` as a movement-state reader/writer and `NewDestination` as the destination submitter, but it still does not establish scene/prefab use or whether another controller also commands the same agent.
3. **“No recovery loop in NewDestination” versus “reselection in Update.”** The audit's statement that `NewDestination` has no local retry loop (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:44-54`) is not contradicted by `Update`'s later timer-gated call to `NewDestination` (`0xCC9664`). The former is helper-local; the latter is controller-level re-selection. Reports that treat the entire controller as having no recovery would be overbroad.
4. **Historical policy slice is not current behavior.** `NATIVE_POLICY_SLICE.md:1-16,32-42` describes an earlier two-constant experiment (`30.0 -> 12.0` destination radius and fire timing). It is explicitly not on this branch and has no runtime validation. It must not be used as evidence that current roaming uses radius `12.0`; current raw code uses `30.0` at `0xCC9D64`.

## Explicit unknowns

- Whether `grAI` is attached to every bot that visibly moves, or whether alternative controllers also own some agents.
- The exact string literals passed to `StartCoroutine(string)` from `Update` (`0xCC9468`) and `kd` (`0xCCA630`, `0xCCA664`), and the complete start/stop/concurrency order.
- Whether the agent `enabled` write observed in `oves` is a respawn/lifecycle re-enable, a movement gate, or an unrelated branch; no corresponding `isStopped` write was found.
- Whether `SetDestination` returns false for the problematic candidates in real scenes, whether the path becomes partial/invalid, and whether the agent remains on-mesh.
- Actual prefab values for `speed`, `stoppingDistance`, `areaMask`, agent radius/height, obstacle avoidance, `updateRotation`, root motion, and initial `enabled` state.
- Whether the 100-unit `SamplePosition` projection ever selects another floor or disconnected surface in the target maps.
- Whether zero velocity reflects geometry blockage, a deliberate stop, attack/reload/death, off-mesh traversal, disabled agent, or a frame during asynchronous path calculation.
- Whether an `Animator` or another component changes transform rotation or movement independently of NavMeshAgent automatic rotation.
- No runtime result, phone observation, profiler data, or device trace is present in this checkout.

## Falsifiable next tests

1. **Destination acceptance/path-state trace.** On the exact manifest build, instrument a read-only test run (only with an authorized compatible target) to record, per bot and per `NewDestination`: sampled candidate, `SetDestination` return, `pathPending`, `hasPath`, `remainingDistance`, `pathEndPosition`, velocity, and enabled/isStopped state. Expected falsifier: if rejected destinations or pending-invalid paths are followed by existing re-selection, the proposed “missing retry” defect is weakened.
2. **Blocked-path versus deliberate-stop control.** Reproduce a matched blocked geometry case and a control case with the same bot intentionally attacking/reloading/dead. Compare `run`, speed, `act`, `se`, `over`, `amme`, `ammee`, `was`, path getters, and displacement over several seconds. Expected falsifier: if zero movement occurs only while action/death flags are active, it is not a pure navigation stall.
3. **Route completeness test.** For repeated sampled candidates, independently call/observe `NavMesh.CalculatePath` and path status where the real build permits it, while preserving area mask `1`. Expected falsifier: if all accepted samples are complete and connected, route rejection is not the root cause; if samples are partial/invalid despite `SamplePosition` success, the one-sample design is implicated.
4. **Ownership/concurrency trace.** Resolve the three coroutine strings and record each `StartCoroutine`/completion plus writes to `run`, `dao`, `act`, `over`, `se`, `amme`, `ammee`, agent `enabled`, speed, and `isStopped`. Expected falsifier: if another coroutine or controller writes movement state after `Update`, `Update` is not the sole command owner.
5. **Facing/configuration inspection.** Inspect the actual prefab/scene and Animator for NavMeshAgent `updateRotation`, root-motion settings, stopping distance, speed, enabled state, collider hierarchy, and target child colliders. Expected falsifier: if automatic rotation/root motion is enabled and correctly configured, a missing physical-turn patch is unsupported.
6. **Recovery experiment specification only after baseline.** If tests 1–3 show an accepted destination with persistent low displacement while movement is intended, compare original versus a bounded candidate-selection change that still calls the original `SetDestination`, checks its Boolean, waits for pending resolution, rejects partial routes, and stores per-bot retry state. Require no-block control, second unaffected bot, death/respawn reset, and rollback/hash checks. Do not patch based on this static report alone.

## Bottom line

**Current static conclusion:** `grAI.Update` owns a real, partially stateful NavMesh control loop. It toggles agent speed between `6.5` and `0`, checks pending/path/distance/velocity, and periodically requests a new random destination when no path or motion is observed. `NewDestination` samples one nearby NavMesh point within a 100-unit projection radius and submits it once without checking `SetDestination`'s Boolean or route completeness. This is sufficient to identify a plausible, testable weakness in destination validation and stuck recovery, but it is not proof of a runtime bug. The safe next step is ownership and runtime-baseline testing, not a parallel movement controller or an unverified native patch.
