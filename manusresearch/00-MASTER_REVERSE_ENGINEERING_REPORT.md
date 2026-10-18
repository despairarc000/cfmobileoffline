# STOP — use the modular knowledge system

This is the historical master synthesis. **Stop reading this file as the primary research workspace.** Use the organized modules instead:

- `knowledge-system/findings/GRAI_CONTROL_FLOW_AND_OWNERSHIP.md` — decoded `Start`, `Update`, `add`, coroutines, LookAt and E1 seam.
- `knowledge-system/findings/REVERSE_ENGINEERING_FINDINGS.md` — claim-level static findings and corrections.
- `knowledge-system/findings/COMBAT_DAMAGE_DEATH.md` — shot, reload, damage, death and respawn evidence.
- `knowledge-system/findings/ANIMATION_AND_ASSET_EVIDENCE.md` — animation, prefab wiring and UnityFS integrity limits.
- `knowledge-system/findings/OPEN_QUESTIONS.md` — remaining falsifiable runtime questions.
- `knowledge-system/decisions/PLAYER_LIKE_POLICY_ARCHITECTURE.md` — proposed future architecture.
- `knowledge-system/decisions/GRAI_RECOVERY_E1.md` and `knowledge-system/experiments/GRAI_RECOVERY_E1_RESULTS.md` — host-verified E1 and pending phone acceptance.
- `knowledge-system/KNOWLEDGE_SCHEMA.md` — confidence/provenance rules.

Do not append new research here. Update the relevant module, route, graph and provenance manifest. The exact pre-migration master is preserved at `knowledge-system/vault/legacy/MANUSRESEARCH_MASTER_REVERSE_ENGINEERING_REPORT_SOURCE.md`; see `knowledge-system/evidence/manifests/MANUSRESEARCH_IMPORT.json`.

---

# Master Reverse-Engineering Report: Adaptive Offline Bots

**Repository:** `/tmp/cfmobileoffline-version3`  
**Branch:** `version3/implementation3`  
**Build label:** `CrossFire_Mobile_Offline_9.99_` (`knowledge-system/evidence/manifests/MANIFEST.json:1-4`)  
**Scope:** Static synthesis of the six specialist reports and routed repository evidence. No APK was modified, built, signed, installed, or runtime-tested during this review.

## 1. Executive conclusion and user goal

The user goal is to improve the existing offline CrossFire Mobile bots so they move through reachable areas, perceive and pursue visible threats, recover from failed movement, make context-dependent choices, and eventually vary tactics or coordinate—while preserving the original Unity movement, aiming, weapons, animation, health, damage, and death systems (`IDEA_PLAN.md:3-19`). The first meaningful milestone is explicitly **one new context-dependent decision by one live bot in the actual game**, with reproducible before/after evidence and no major regression (`IDEA_PLAN.md:21-28,37-41`; `README_VERSION3.md:21-24`).

**Master finding — CONFIDENCE: HIGH.** The repository supports a research architecture and a bounded movement experiment; it does **not** support a claim that adaptive AI is integrated or that runtime behavior has improved. This follows from: (1) instruction-level evidence for portions of a `grAI` controller, (2) explicit static-only caveats in all specialist reports, (3) absent phone/emulator traces and APK build/install results, and (4) the branch requirement not to treat static findings, Python simulations, or parameter-only edits as gameplay proof (`AGENTS.md:35-45`; `TECHNICAL_PLAN.md:1-12,94-100`; `manusresearch/05-architecture-and-experiments.md:29-39`).

The safest next move is therefore conditional: **first prove the live controller and a repeatable movement defect; then augment one verified original movement decision point with bounded, per-bot recovery through the existing NavMeshAgent path.** Do not begin with personalities, squad behavior, firing changes, a physical-rotation patch, or a second every-frame controller.

### Evidence-status vocabulary

Every conclusion below is labeled using the repository's evidence discipline:

- **Confirmed-static:** directly supported by recovered ARM/native instructions, generated address/field metadata, or hash-pinned artifacts. It does not prove live scene behavior.
- **Confirmed-runtime:** observed on the actual game/device with recorded telemetry or repeatable observation. **No adaptive-bot behavior is confirmed-runtime in the reviewed material.**
- **User-observation:** an observation reported by the user or phone video/notes. None of the supplied records includes a new device trace; hypotheses about “stuck” or “stationary” behavior must not be promoted beyond this label without a baseline.
- **Inferred:** a behavior interpretation derived from static effects, names, or partial call topology; useful for hypotheses, not proof.
- **Proposed:** a future design or experiment, not an existing feature.

## 2. Source identity and evidence boundary

**Finding — CONFIDENCE: HIGH, confirmed-static.** The four Version 3 raw artifacts are hash-pinned and present locally: native `source-evidence/raw/libil2cpp.so` (`ed5b5105…5408e`, 16,776,768 bytes), metadata (`cfc2b0de…d6c36`), generated dump (`8c51f2d0…a172`), and method map (`003a9328…dccf`) (`knowledge-system/evidence/manifests/MANIFEST.json:15-49`). The local ELF has an executable load segment with `p_offset == p_vaddr == 0` for this exact blob, so the audited executable RVAs conditionally equal file offsets in this unmodified library (`manusresearch/06-native-apk-evidence.md:47-53`).

**Finding — CONFIDENCE: HIGH, confirmed-static.** `dump.cs`, `script.json`, and curated declarations are generated recovery metadata, not original C# source; recovered names such as `grAI`, `enemy`, `amme`, `rell`, and `oves` must not be treated as semantic proof (`AGENTS.md:35-39`; `knowledge-system/NATIVE_IL2CPP_PROJECT_CONTRACT.md:1-13`; `manusresearch/06-native-apk-evidence.md:41-45`).

**Finding — CONFIDENCE: HIGH, confirmed-static.** The original APK is a manifest-only/local-only claim (`96bbd6f3…de5209`, approximately 1.06 GB); it is absent from this checkout. Therefore native/artifact identity is not yet an APK-pairing proof (`MANIFEST.json:7-21`; `manusresearch/06-native-apk-evidence.md:24-39`).

**Finding — CONFIDENCE: HIGH, confirmed-static.** The static call audit's 165 ARM `BL` decodings have zero printed-target mismatches, which validates text cross-reference consistency; it does not validate the whole ELF, live instantiation, runtime control flow, or gameplay (`knowledge-system/vault/GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:19-23`; `manusresearch/06-native-apk-evidence.md:16-18`).

## 3. Current proven control flow and ownership

### 3.1 `grAI` is the strongest static owner candidate

**Finding — CONFIDENCE: HIGH, confirmed-static; MEDIUM for live attachment.** Generated metadata defines `grAI : MonoBehaviour` with `NavMeshAgent agent` at `+0x0C`, `Animator ss` at `+0x10`, movement/action/health/target fields, `Start` at `0xCC8B40`, `Update` at `0xCC90F0`, `add` at `0xCC9848`, `NewDestination` at `0xCC9CEC`, `raw` at `0xCCA030`, `kd` at `0xCCA5C4`, coroutine factories at `0xCCA6F4/0xCCA76C/0xCCA7E4`, and `shp` at `0xCCAF44` (`knowledge-system/evidence/extracts/grAI_definition.txt:46-128`). Direct static decoding shows `Update` reads/writes movement state, calls `add`, reads NavMeshAgent state, changes speed, calls `NewDestination`, and enters target/action branches (`manusresearch/01-movement-navigation.md:22-28,51-74`; `manusresearch/04-animation-runtime-ownership.md:17-27`).

**Derivation:** A per-frame method that reads path/velocity state, writes agent speed and `run`, invokes destination selection, and evaluates visibility/action branches is the strongest demonstrated controller-level owner. This does **not** prove that every visible bot in an offline match has this component.

**Finding — CONFIDENCE: MEDIUM, inferred.** `grAI` likely controls ordinary offline bots, but the binary also contains a separate `AIBehaviour` declaration with its own target and movement methods plus other controller-like classes (`knowledge-system/evidence/extracts/AIBehaviour_definition.txt:1-59`; `knowledge-system/evidence/extracts/bot_classes.txt:1587-1645,389-426,550-571`). Without prefab/scene inventory or a runtime component census, alternate or co-owning controllers remain possible.

### 3.2 Field and method ownership currently supported

| State/command | Static evidence and current owner interpretation | Confidence/status |
|---|---|---|
| `agent` reference | `grAI.Start` stores a component into `+0x0C`; `Update` calls NavMeshAgent getters/setters through it (`grAI_definition.txt:46-50`; `manusresearch/01-movement-navigation.md:30-34`). | **High, confirmed-static** field/use; scene wiring unverified. |
| Destination submission | `NewDestination` calls `NavMesh.SamplePosition`, then `NavMeshAgent.SetDestination` once; `Update` calls `NewDestination` (`0xCC9CEC..0xCCA030`, `0xCC9664`) (`manusresearch/01-movement-navigation.md:36-49,51-62`). | **High, confirmed-static** command path. |
| Speed/effective stop | `Update` calls `set_speed` with `6.5` when `run` is true and `0` otherwise (`0xCC925C..0xCC926C`, `0xCC9470..0xCC947C`). | **High, confirmed-static** for reviewed `Update`; not equivalent to `isStopped`. |
| `agent.isStopped` | Metadata exposes setter `0xCC59CC`, but no reviewed `grAI` range calls it. | **High, confirmed-static unknown owner**; other classes remain unreviewed. |
| `run`/`dao` | `Update` writes `run` based on distance and uses `dao` as a timer/reselection gate. | **High, confirmed-static** writes/use; semantic names only **medium**. |
| `act`/`se`/`over` | `add`, `Update`, `kd`, and iterator bodies read/write these offsets, but their exact meanings are unresolved. | **High** offsets/writes; **medium/low** semantic labels. |
| `sde` vs `enemy` | Candidate acceptance writes `sde` at `+0x40`; damage path writes attacker object into `enemy` at `+0x60`. | **High, confirmed-static** distinctness; target/attacker role interpretation **medium**. |
| `hp`/`was`/`tou` | `Start` initializes hp to 100; damage receivers subtract health and write feedback/attacker-related fields. | **High** writes; lifecycle semantics **low/medium**. |
| Coroutine owner | Factories store owning `grAI` at iterator `+0x10`; `kd` reaches two string-coroutine starts under `se`, `ammee`, and signed `amme` gates. | **High** structure; **medium/low** role/concurrency. |

### 3.3 Static control-flow summary

1. `Start` obtains component references and initializes at least `hp=100`; no explicit destination or `isStopped` setter is shown in the reviewed body (`0xCC8B40..0xCC90F0`; `manusresearch/01-movement-navigation.md:30-34`). **Confidence: high, confirmed-static.**
2. `Update` first applies the previously/currently selected `run` state to agent speed, calls `add`, then checks pending/path/distance/velocity and later enters action/target logic (`0xCC90F0..0xCC9848`; `manusresearch/01-movement-navigation.md:51-74`). **Confidence: high, confirmed-static.**
3. `add` iterates `enemys` and calls `raw` on candidates at `0xCC9974`, `0xCC9A74`, and `0xCC9C08`; accepted paths write action state and `sde` (`manusresearch/02-perception-targeting.md:43-57`). **Confidence: high, confirmed-static; medium for semantic target selection.**
4. `raw` is a line-of-sight plus facing gate (see §5), not a complete target policy. **Confidence: high, confirmed-static.**
5. `kd` starts string-named action coroutines, but string values and exact roles are unresolved (`0xCCA5C4..0xCCA680`; `manusresearch/03-combat-damage-death.md:35-43`). **Confidence: high for gates; medium/low for attack/reload labels.**

## 4. Movement and navigation

### 4.1 Proven destination generation

**Finding — CONFIDENCE: HIGH, confirmed-static.** `NewDestination` (`0xCC9CEC..0xCCA030`) does the following:

1. Reads the bot transform and position (`0xCC9D28`, `0xCC9D48`).
2. Reads `Random.insideUnitSphere` and multiplies by `30.0` (`0xCC9D60`, `0xCC9D64`).
3. Calls `NavMesh.SamplePosition` with max distance `100.0` and area mask `1` (`0xCC9DA4`, `0xCC9D70..0xCC9D84`).
4. Exits if sampling fails; otherwise reads the sampled position and calls `NavMeshAgent.SetDestination` (`0xCC9DC4`, `0xCC9DF0`).
5. Ignores the Boolean returned by `SetDestination`; there is no local retry, `CalculatePath`, or path-status check.

Sources: `knowledge-system/evidence/extracts/grAI_key_methods_arm.txt:1-217`; `knowledge-system/vault/GRAI_STATIC_CALL_AUDIT.json:23-88`; `manusresearch/01-movement-navigation.md:36-49`.

**Derivation:** These are instruction-level call and literal observations, not a method-name interpretation. `SamplePosition` establishes a nearby NavMesh projection, not a complete connected route. The literal area mask must not be silently broadened.

### 4.2 Existing reselection is weak recovery, not proven stuck recovery

**Finding — CONFIDENCE: HIGH, confirmed-static for the branch; MEDIUM for the interpretation “recovery.”** `Update` reads `pathPending`, `remainingDistance`, `stoppingDistance`, `hasPath`, `velocity`, and `pathEndPosition`. When a path is not pending and the bot is not arrived, it sets `run` according to distance; when no path or effectively zero velocity persists, `dao` gates a time deadline before another `NewDestination` call at `0xCC9664` (`manusresearch/01-movement-navigation.md:51-62`).

**Derivation:** The branch demonstrably reselects after a timer, so it is bounded roaming/reselection. It lacks displacement windows, progress baselines, route-status validation, local candidate retries, and deliberate-stop discrimination. Therefore it cannot be called robust stuck recovery, and no visible stuck symptom is proven.

**Finding — CONFIDENCE: HIGH, confirmed-static unknown; LOW as a runtime defect claim.** A zero velocity or absent path can represent blockage, attack/reload/death, disabled agent, off-mesh traversal, path calculation, or intentional stopping. No live trace records which occurs in the target scenario (`knowledge-system/vault/DYNAMIC_MOVEMENT_TRACE.md:1-90`; `manusresearch/01-movement-navigation.md:94-98`).

### 4.3 Navigation risks and safe recovery boundary

**Finding — CONFIDENCE: MEDIUM, inferred/proposed.** Single random sampling with a 30-unit offset and 100-unit projection can choose an unintended floor or disconnected NavMesh surface; `SamplePosition` does not validate route connectivity. This is a risk derived from the call semantics and Unity API reference, not evidence that the map is defective (`knowledge-system/vault/GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:44-54,137-145`).

**Finding — CONFIDENCE: HIGH, proposed architecture.** If Gate A/B below establish a live movement failure, recovery should stay at one original movement decision point, retain `grAI.Update` as sole command owner, use independent per-bot progress/destination/retry state, distinguish rejection/pending/partial/no-displacement/intentional stop, use a small bounded candidate budget, preserve area constraints, verify complete paths if ABI/allocation are proven, and submit via existing `SetDestination`. Never teleport or write unknown padding (`TECHNICAL_PLAN.md:63-79`; `manusresearch/05-architecture-and-experiments.md:75-117`).

## 5. Perception and targeting

### 5.1 `raw(GameObject)` is a raycast/object-identity/front-hemisphere gate

**Finding — CONFIDENCE: HIGH, confirmed-static.** `raw` (`0xCCA030..0xCCA5C4`) obtains the target and bot positions, constructs a ray from bot position toward the requested object's position (`0xCCA0C0..0xCCA1C0`), calls `Physics.Raycast(Ray, out RaycastHit)` at `0xCCA338`, obtains the hit collider and its `GameObject`, and requires equality with the requested object (`0xCCA350..0xCCA3EC`). Only after these checks does it compute a forward-facing angle and reject angles greater than approximately 90 degrees (`0xCCA424..0xCCA5AC`).

Sources: `knowledge-system/vault/GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:25-42`; `knowledge-system/evidence/extracts/grAI_key_methods_arm.txt:225-577`; `manusresearch/02-perception-targeting.md:21-31,59-97`.

**Derivation:** The call sites and helper targets are directly decoded. This corrects older angle-only descriptions; the current evidence is raycast plus hit-object identity plus hemisphere.

**Finding — CONFIDENCE: MEDIUM, inferred hazard.** If `enemys` stores a root object while the first hit collider is a child hitbox GameObject, exact equality can reject an intended target. The hazard is plausible from the comparison, not proven because prefab/collider hierarchy and stored references are absent (`manusresearch/02-perception-targeting.md:72-85`).

**Finding — CONFIDENCE: MEDIUM, inferred/unknown.** The two-argument raycast does not explicitly show range, layer mask, or trigger policy; the ray origin is the bot Transform position and target point is the candidate Transform position, not visibly a muzzle/eye/head point. Engine wrapper and serialized scene settings are required before changing LOS (`manusresearch/02-perception-targeting.md:59-70`).

### 5.2 Candidate selection and memory

**Finding — CONFIDENCE: HIGH, confirmed-static for enumeration; MEDIUM for semantic selection.** `add` loops over `grAI+0x64` (`enemys`), excludes an index/ID condition, checks object existence, calls `raw`, performs component/type filters, and on an accepted branch writes `act` and `sde` (`+0x40`) (`0xCC9848..0xCC9CEC`; `manusresearch/02-perception-targeting.md:43-57`).

**Finding — CONFIDENCE: HIGH, confirmed-static.** `sde` and `enemy` are distinct fields. The reviewed candidate path directly writes `sde`, while `grsethp.shp` stores its object argument into `enemy` at `0xCCAEDC..0xCCAEF0`; `enemy` may therefore be attacker/response attribution rather than acquisition target (`manusresearch/02-perception-targeting.md:21-31,112-124`; `manusresearch/03-combat-damage-death.md:69-77`).

**Finding — CONFIDENCE: MEDIUM for “no last-seen/search memory”; LOW for the whole-controller conclusion.** No analyzed path establishes a cached target position, visibility timestamp, hysteresis, predictive pursuit, or last-known search waypoint. Random `NewDestination` is not evidence of search. Other classes/callers and unreviewed fields could still contribute (`manusresearch/02-perception-targeting.md:27-31`; `TECHNICAL_PLAN.md:26-32`).

**Proposed constraint — CONFIDENCE: HIGH.** Any later adaptive search must consume only verified visible observations and expiring last-seen data produced by the original/authorized sensing path; it must not read concealed current enemy coordinates. First resolve target identity, team/death filtering, collider roots, and lifetime.

## 6. Combat, damage, death

### 6.1 Action and ammo/reload state

**Finding — CONFIDENCE: HIGH, confirmed-static for state writes; MEDIUM for labels.** `grAI` exposes action-like offsets `act/se/over/tou` (`+0x24..+0x27`), `amme` (`+0x2C`), `ammee` (`+0x3C`), health `hp` (`+0x44`), `was` (`+0x55`), and targets (`+0x40/+0x60`) (`grAI_definition.txt:46-80`). `kd` at `0xCCA5C4` gates two `StartCoroutine(string)` sites using `se`, `ammee`, and signed `amme`; `amme <= -1`, not only `amme == -1`, can reach the second gate (`manusresearch/03-combat-damage-death.md:35-43`; `GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:73-87`).

**Finding — CONFIDENCE: HIGH for native effects; MEDIUM/LOW for semantic roles.** `kii1.MoveNext` (`0xCEAACC`) decrements owner `+0x2C`, toggles `+0x25`, calls `kidd`, animation helpers, and waits. `rell.MoveNext` (`0xCEB364`) writes `+0x3C`, `+0x25`, and `+0x2C` in a pattern consistent with reload. `oves.MoveNext` (`0xCEAD70`) writes/checks `+0x55`, `+0x27`, `+0x3C`, `+0x60`, component/Animator fields, and at one branch enables/disables the object reached from `agent`. The names “shot,” “reload,” or “death” remain metadata/inference until string targets, callers, and transitions are resolved (`manusresearch/03-combat-damage-death.md:45-55`; `manusresearch/01-movement-navigation.md:76-86`).

**Implication — CONFIDENCE: HIGH, proposed constraint.** An adaptive policy must not directly write `amme`, `ammee`, `se`, `act`, or `over` until a complete state-writer/transition table and runtime lifecycle are established. Reuse original action dispatch rather than layering a competing fire/reload coroutine.

### 6.2 Firing and damage routes

**Finding — CONFIDENCE: HIGH, confirmed-static; MEDIUM for centrality.** `fire.kus` at `0xA00C10` has a native path reaching `grsethp.shp` at `0xCCADEC`; `fire.tus` is a separate substantial entry point. This proves at least one original effect route can reach bot damage; it does not prove every weapon/effect uses `kus` or that `fire` is the sole damage owner (`manusresearch/03-combat-damage-death.md:57-67`; `dump.cs:188583-188693`).

**Finding — CONFIDENCE: HIGH, confirmed-static for arithmetic/field writes; MEDIUM for retaliation semantics.** `grsethp.shp` writes `was`, copies `tou`, scales incoming damage by `grsethp.speed`, subtracts from linked `grAI.hp`, stores the object argument into `grAI.enemy`, and sends a string-named Animator trigger (`0xCCADEC`, especially `0xCCAE5C..0xCCAFAC`). `grAI.shp` at `0xCCAF44` also writes `was`, triggers animation, and subtracts health (`manusresearch/03-combat-damage-death.md:69-77`; `GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:102-118`).

**Proposed constraint — CONFIDENCE: HIGH.** Do not implement adaptive firing by directly subtracting health or calling `grsethp.shp` as a substitute for shooting. That would bypass original muzzle/effect ownership, ammo, hit filtering, animation/audio, and kill attribution (`manusresearch/03-combat-damage-death.md:57-67`).

### 6.3 Death and respawn

**Finding — CONFIDENCE: HIGH, confirmed-static unknown status.** The reviewed bot damage paths subtract health and trigger feedback but do not establish a complete `hp <= 0` death branch, kill credit, agent/collider disablement, destruction, respawn, or stale-action reset. `oves` includes an `agent.enabled` operation, but its lifecycle meaning is unresolved (`manusresearch/03-combat-damage-death.md:97-103`; `manusresearch/04-animation-runtime-ownership.md:41-42`).

**Finding — CONFIDENCE: HIGH, confirmed-static for player component only; not transferable to bot lifecycle.** `hp.Update` at `0xCCC388` updates UI, sets Animator threshold bools, checks `hps <= 0`, uses one-shot `se`, and starts effect/coroutine death work (`manusresearch/03-combat-damage-death.md:79-87`). This proves a separate player-health death path, not bot death behavior.

**Proposed constraint — CONFIDENCE: HIGH.** Every future policy state must reset on death, destruction, respawn, and map change; this cannot be assumed from existing `grAI` fields. Lethal-hit tests are mandatory before adding action memory or per-bot personality state.

## 7. Animation and runtime ownership

### 7.1 Animation direction is not proven physical rotation

**Finding — CONFIDENCE: HIGH for checked methods, LOW for whole-runtime ownership; confirmed-static.** `checkTargetDirForMe` computes relative direction from forward/right/cross/normalized vectors and calls `setAnim`; `setAnim` tail-calls `Animator.SetFloat`. Neither reviewed body visibly sets Transform rotation (`knowledge-system/vault/GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:89-100`; `grAI_key_methods_arm.txt:78-217,638-674`).

**Finding — CONFIDENCE: LOW, unresolved runtime owner.** Physical turning may still come from NavMeshAgent automatic rotation, Animator root motion, `jiaodu`, a weapon/child component, or another controller. No prefab/Animator serialization, `updateRotation`, `applyRootMotion`, clip, muzzle, or component inventory is present (`manusresearch/04-animation-runtime-ownership.md:17-27,47-48`). Do not claim a missing-turn bug from `setAnim` alone.

### 7.2 Coroutine and component contention

**Finding — CONFIDENCE: HIGH for iterator ownership; MEDIUM/LOW for roles and overlap.** Factories store `grAI` at iterator `+0x10`, with iterator state at `+0x08`; `kd` can reach two string-coroutine starts under distinct gates. `StartCoroutine(string)` completion/cancellation order and string literals are not resolved (`grAI_definition.txt:7-43`; `GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:73-87`).

**Finding — CONFIDENCE: MEDIUM, inferred risk.** Action coroutines may contend with movement or animation state, but two syntactic start sites do not prove concurrent conflict. Resolve strings, all writers, yields, and reset paths before inserting a policy coroutine.

### 7.3 Runtime attachment remains unproven

**Finding — CONFIDENCE: HIGH for unknown status.** No reviewed evidence proves which prefab or scene attaches `grAI`, `AIBehaviour`, `TAI`, `TZboom`, `sfai`, or another controller to the live offline match. No runtime/device evidence is supplied. Static method ownership must therefore be described as candidate ownership, not confirmed-runtime ownership.

## 8. Native/APK constraints

**Finding — CONFIDENCE: HIGH, confirmed-static.** The native library is ARM32/ELF32 little-endian, EABI5 soft-float, with VFPv3/NEON instructions and Thumb-2 capability. Audited method starts are consistent with ARM words, but every future site must prove ARM versus Thumb mode and interworking; VFP instructions do not establish a hard-float callable ABI (`manusresearch/06-native-apk-evidence.md:91-110`).

**Finding — CONFIDENCE: HIGH, confirmed-static.** Generated managed signatures do not establish hidden `MethodInfo*` parameters, register/stack conventions, VFP argument placement, object/GC lifetime, callee-saved registers, unwind effects, or safe native allocation. An RVA is not safely callable as a C function solely because `dump.cs` prints a method signature (`knowledge-system/NATIVE_IL2CPP_PROJECT_CONTRACT.md:1-13`; `TECHNICAL_PLAN.md:77-79`).

**Finding — CONFIDENCE: HIGH, confirmed-static.** The documented APK workflow requires copying the exact original, verifying APK/native hashes and byte guards, replacing only the intended `lib/armeabi-v7a/libil2cpp.so` ZIP entry, preserving all assets, signing the complete APK, checking compatibility, and manually installing/testing the complete signed artifact (`knowledge-system/vault/TERMUX_APK_UPDATE_WORKFLOW.md:15-31`; `manusresearch/06-native-apk-evidence.md:14-22`). None of APK, signing key, rebuilt artifact, install result, or phone baseline is present.

**Finding — CONFIDENCE: HIGH, confirmed-static.** Historical sites exist in the raw blob: fire timing literal/word at `0xCC961C` (`0.35` representation) and `NewDestination` radius instruction at `0xCC9D64` (`30.0`). The historical `0.35 -> 0.15` and `30 -> 12` experiments are parameter changes, not adaptive AI; exact replacement bytes, approved patch manifest, APK pairing, and runtime causality are absent (`knowledge-system/vault/BOT_PATCH_NOTES.md:1-44`; `manusresearch/06-native-apk-evidence.md:78-89`).

**Implementation gate — CONFIDENCE: HIGH, proposed constraint.** No native patch is authorized by this report. A future patch specification must contain exact supported APK/native hashes, original/replacement bytes, instruction mode, displaced instructions, branch/ABI/VFP/stack proof, storage lifetime, scope guard, rollback, and matched device tests. Raw evidence remains immutable.

## 9. Proposed adaptive architecture (not implemented)

### 9.1 Architectural principle

**Proposal — CONFIDENCE: HIGH as a design recommendation, not a finding.** Use an **augment-not-compete** boundary:

```text
original observation/state writers
            |
            v
verified original movement decision point
            |
       +----+----+
       |         |
 original valid  bounded recovery candidate
 destination     only after verified failure
       |         |
       +----+----+
            v
existing NavMeshAgent.SetDestination
```

Keep the original controller as sole movement/action owner. Do not add a parallel every-frame controller, hidden-enemy knowledge, teleportation, a second damage model, or unverified writes to existing action fields (`TECHNICAL_PLAN.md:63-79`; `manusresearch/05-architecture-and-experiments.md:75-104`).

### 9.2 First milestone: bounded movement recovery

**Proposal — CONFIDENCE: MEDIUM-HIGH pending Gates A-C.** Only after a measured defect:

- Maintain per-bot identity/generation, destination epoch, last position/time while movement is intended, candidate/backoff history, recovery-active flag, and reset reason.
- Count no-progress only while movement is intended; exclude attack, reload, death, deliberate stop, pending transitions, off-mesh links, disabled agent, and target/action transitions.
- Classify separately: `SetDestination` rejected; pending too long; invalid/partial route; route accepted but low displacement; deliberate stop.
- Generate a small, fixed-budget set of local candidates around a measured valid position/intended area. Preserve area mask `1`, reject excessive vertical displacement and duplicate/failed points, and do not teleport.
- If the ABI and allocation/lifetime are proved, use `NavMesh.CalculatePath` (`0xCC5310`) plus `NavMeshPath.get_status` (`0xCC5E08`) and require complete status. Otherwise do not guess a native call.
- Submit through original `SetDestination` (`0xCC55D4`), check its return in the experiment, wait for `pathPending`, and measure displacement before retry/backoff.
- Reset policy state on death/destruction/respawn/map change; preserve independent behavior for unaffected bots.

These are proposed controls, not present functionality (`TECHNICAL_PLAN.md:67-79`; `manusresearch/05-architecture-and-experiments.md:106-123`).

### 9.3 Later policy layers, gated by evidence

**Proposal — CONFIDENCE: LOW.** After recovery and ownership pass:

1. Verify target root/collider identity and visible observation lifetime.
2. Add expiring last-seen search through the same command owner; never use hidden current positions.
3. Add contextual pursue/reposition choices, then cover/retreat/reload-aware positioning only after damage/action states are mapped.
4. Add varied tendencies, weapon constraints, and teammate coordination with measured mobile cost.

The personality/squad plans are behavioral specifications, not integrated code (`manusresearch/05-architecture-and-experiments.md:41-58`; `knowledge-system/vault/PLAYER_LIKE_BOT_PLAN.md:39-67`; `DYNAMIC_BOT_PERSONALITIES.md:1-54`).

## 10. Evidence confidence ledger

| Topic | Current confidence | Why |
|---|---|---|
| Raw artifact identity and immutable handling | **High** | Hash/size manifest and local raw blobs; branch rules preserve raw evidence (`MANIFEST.json:15-49`; `AGENTS.md:28-39`). |
| `grAI` field/method addresses | **High static / medium live** | Generated metadata plus raw prologue/call evidence; no prefab/runtime census (`grAI_definition.txt:46-128`). |
| `Update` as movement owner | **High static / low runtime** | Direct decoded reads/writes/calls; no device trace (`01-movement-navigation.md:22-28`). |
| One-sample wander and unchecked destination | **High static** | Literal/call sequence at `0xCC9CEC..0xCCA030`; return not consumed. |
| Robust stuck defect | **Low** | Existing timed reselection is present; no matched blocked-path baseline. |
| LOS + exact hit object + 90° gate | **High static** | Raw helper calls/branches at `0xCCA030..0xCCA5C4`. |
| Acquisition target equals `enemy` | **Low** | `sde` is direct acquisition write; `enemy` is damage-path write. |
| Fire/reload semantic names | **Medium/low** | Native writes fit labels, but strings/callers/serialized state are unresolved. |
| Complete bot death/respawn | **Low** | Health subtraction and one agent-enabled write are insufficient. |
| Physical rotation/root motion | **Low** | Checked methods write Animator float only; other owners uninspected. |
| Adaptive AI integration/runtime success | **None / not established** | No implementation, APK, phone baseline, or runtime result. |
| Proposed recovery architecture | **Medium-high as proposal** | Fits ownership/risk constraints; requires Gates A-C and a measured defect. |

## 11. Contradictions, corrections, and unknowns

### 11.1 Reconciled contradictions

1. **“Movement coverage missing” vs decoded `Update`.** The older native audit says its curated excerpt omits `Start`, `Update`, `add`, and iterator bodies (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:120-135`). The current checkout also contains the raw ELF, which specialist review decoded at those ranges. Both statements remain true: the excerpt lacked coverage; the raw local blob supplied additional static evidence. This does not create runtime proof.
2. **“No recovery” vs timed reselection.** `NewDestination` has no local retry/path-status validation, while `Update` does perform timer-gated reselection after no path/zero velocity. The correct synthesis is **weak controller-level reselection, not robust recovery**, and not a proven visible defect (`01-movement-navigation.md:36-62`).
3. **“Angle-only perception” vs raycast gate.** Earlier angle-only descriptions are corrected by the raw `raw` body: raycast, collider GameObject identity, then roughly 90° front-hemisphere test (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:25-42`).
4. **“No physical turning” vs no turn setter in checked methods.** The checked `grAI` direction methods do not set Transform rotation, but NavMesh automatic rotation, root motion, `jiaodu`, or other components remain possible. The strong claim is method-local; whole-runtime absence is unsupported (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:89-100`).
5. **Metadata labels vs semantic roles.** `kii1`, `rell`, `oves`, `enemy`, `amme`, and `se` are useful navigation labels only. Native effects support hypotheses, not original source intent (`AGENTS.md:35-39`; `knowledge-system/NATIVE_IL2CPP_PROJECT_CONTRACT.md:1-13`).
6. **Historical constants vs adaptive behavior.** The 0.35→0.15 fire-timing and 30→12 wander-radius records are isolated parameter experiments; neither establishes dynamic policy, APK success, or gameplay improvement (`BOT_PATCH_NOTES.md:1-44`; `NATIVE_POLICY_SLICE.md:1-42`).

### 11.2 Blocking unknowns

**Confidence: HIGH that these are unresolved; confidence LOW for any conclusion that assumes them.**

- Which controller is attached to live offline bots (`grAI`, `AIBehaviour`, another class, or a combination).
- Full state-writer/reader map for destination, speed, `isStopped`, `run`, `dao`, `act`, `over`, `se`, `amme`, `ammee`, `sde`, `enemy`, `was`, `hp`, Animator, collider, and agent enabled state.
- Exact coroutine strings, first-yield effects, cancellation/completion order, and action overlap.
- Prefab/scene wiring: NavMeshAgent speed/stopping distance/updateRotation/updatePosition/area/avoidance/enabled, Animator controller/applyRootMotion, root/muzzle/collider hierarchy, tags, and layers.
- Whether `raw`'s exact hit GameObject check rejects real child-collider hits in the target prefab.
- Runtime visibility, target order, aim/facing, fire authorization, projectile route, and target memory.
- Bot lethal lifecycle: death clip, disable/destroy, kill credit, respawn, and stale policy reset.
- Safe ARM/Thumb site, IL2CPP ABI, allocation/lifetime, and rollback for any future native insertion.
- Exact APK/native pairing, complete APK rebuild/sign/install, and device performance baseline.

## 12. Prioritized falsifiable research plan

### P0 — Preserve evidence and establish identity

**Confidence: High, proposed gate.** Work only on copies. Obtain the authorized exact APK; verify its SHA-256 against `MANIFEST.json:7-12`, extract `armeabi-v7a/libil2cpp.so` and metadata, and require the four raw hashes/byte anchors to match. Refuse any mismatch. Record branch/commit, APK/native hashes, device/Android version, and map/scenario. No raw evidence changes.

**Falsifier:** any hash, byte, ABI, package, or pairing mismatch blocks all patch/runtime conclusions.

### P1 — Complete static ownership map (Gate A)

**Confidence: High, proposed gate.** Produce bounded disassembly and a writer/reader transition table for `Start 0xCC8B40..0xCC90F0`, `Update 0xCC90F0..0xCC9848`, `add 0xCC9848..0xCC9CEC`, `kii1.MoveNext 0xCEAACC..0xCEACF4`, `oves.MoveNext 0xCEAD70..0xCEB2E8`, `rell.MoveNext 0xCEB364..0xCEB578`, `jiaodu 0xCD16F8..0xCD1B58`, and `grsethp` windows (`TECHNICAL_PLAN.md:34-46`). Resolve string literals and all movement/action/lifecycle writes.

**Pass:** instructions explain when a bot intends to move, deliberately stops, attacks/reloads, loses target, takes damage, dies, and resets.  
**Falsifier:** if another controller owns movement or original `Update` already handles the measured failure, reject the proposed recovery seam.

### P2 — Prove live attachment and baseline behavior (Gate B)

**Confidence: High, proposed gate.** On the original complete APK, fixed map/spawns/bot count/weapon/difficulty, record no-enemy roaming; repeated blocked geometry; visible target ahead/side/behind; occlusion and target loss; empty-ammo/reload; target death; bot death; and root-versus-child collider scenarios where relevant (`TECHNICAL_PLAN.md:48-61`). Label ordinary video/notes as **user-observation**, not internal telemetry.

**Pass:** a repeatable failure and matching no-block/control condition attributable to the same build; a visible bot is shown to be the controller under study.  
**Falsifier:** no repeatable stall, or stall occurs only during attack/reload/death/off-mesh/intentional stop; do not patch movement.

### P3 — Use read-only trace only if authorized; measure the failure

**Confidence: High, proposed.** Record per bot: candidate identity, destination call and Boolean, `pathPending`, `hasPath`, route status if available, `remainingDistance`, `pathEndPosition`, velocity/displacement, speed, enabled/isStopped, `run`, `dao`, `act`, `se`, `over`, `amme`, `ammee`, `was`, target references, and lifecycle events. Compare blocked geometry with attack/reload/death controls.

**Pass:** repeated no-progress while movement is intended, after pending/route status is resolved, with an unaffected second bot.  
**Falsifier:** zero velocity is explained by deliberate stop or an alternative controller; classify as non-defect.

### P4 — Validate perception and action boundaries

**Confidence: High, proposed.** Trace candidate root, hit collider, hit GameObject, stored `enemys`/`sde`/`enemy`, `raw` return, body/muzzle forward, Animator direction values, target death/loss, fire/reload starts, and health/damage receiver. Test child-collider identity, 0/45/90+ degree targets, lateral motion, and occlusion.

**Pass:** target identity, visibility lifetime, and original action entry are explainable without hidden enemy knowledge.  
**Falsifier:** root/child mismatch or alternate target owner explains behavior; do not widen LOS or add last-seen memory yet.

### P5 — Write a reviewable recovery experiment (Gate C)

**Confidence: High, proposed.** Only if P1-P3 pass, specify one original decision-point change with exact original/replacement bytes or approved mechanism, ARM/Thumb mode, displaced instructions, ABI/register/VFP/stack proof, per-bot storage/lifetime, candidate budget, thresholds derived from baseline, rollback, and build guards (`TECHNICAL_PLAN.md:63-79`). Keep historical constant arms separate from recovery.

**Falsifier:** absent exact bytes/ABI/lifetime/rollback, or any need to write unknown fields/padding, blocks implementation.

### P6 — Matched original/candidate/rollback/no-block phone experiment (Gate D/E)

**Confidence: High, proposed.** Build a copied APK replacing only the verified native entry; preserve assets, sign the complete APK, verify archive/install compatibility, and manually test original, candidate, rollback, and no-block controls. Record valid alternative selection, resume time, failed attempts, unaffected-bot behavior, combat/reload, lethal death/respawn reset, crashes, frame/performance observations, hashes, and test counts (`TECHNICAL_PLAN.md:81-100`).

**Pass criterion:** repeated blocked-path runs show the live bot choosing a valid alternative through the existing NavMesh system and resuming useful movement, with no major regression and no stale state after death/respawn.  
**Falsifier:** no improvement over original, improvement only in no-block control, route invalidity, affected second bot, action/death regression, or unexplained performance cost.

### P7 — Add later adaptive layers one at a time

**Confidence: Low, proposed.** Only after movement recovery succeeds: expiring last-seen search; contextual pursuit/reposition; cover/retreat/reload-aware choices; then tendencies and squad coordination. Each layer requires a new baseline, visibility/ownership proof, performance budget, and rollback. Do not combine personality, squad, aiming, fire cadence, and movement recovery in one change.

## 13. Final status

**Confirmed-static:** substantial `grAI` movement, visibility, action, damage, and animation-adjacent control paths exist at the cited offsets.  
**Confirmed-runtime:** none for adaptive behavior, APK installability, or gameplay improvement in the reviewed evidence.  
**User-observation:** no new phone observation is included; any future video/notes must be labeled separately from telemetry.  
**Inferred:** `grAI` is likely the ordinary bot owner; `rell`/`kii1` likely relate to reload/action; `enemy` may be attacker attribution; `jiaodu` may participate in turning; these remain hypotheses.  
**Proposed:** a gated, sole-owner, per-bot bounded movement-recovery experiment, followed only by measured perception/search/tactical layers.

The report therefore makes **no claim of adaptive AI integration or runtime success**. The next scientifically meaningful result is not a patch; it is a matched, falsifiable baseline that proves the live owner and a defect worth changing.
