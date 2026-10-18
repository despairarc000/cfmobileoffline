# Round 2-07 — Prefab and NavMesh evidence audit

**Subject:** Prefab and NavMesh evidence audit only  
**Repository:** `/tmp/cfmobileoffline-version3`  
**Branch recorded by the repository:** `version3/implementation3`  
**Audit date:** 2026-10-18  
**Report status:** static/forensic repository audit; no runtime or Android acceptance claim

## 1. Scope and evidence discipline

This audit covers every repository claim located for the requested subjects:

- 25 `grAI` prefab agents;
- `NavMeshAgent.m_StoppingDistance = 0`;
- `NavMeshAgent.m_AutoRepath = true`;
- Animator root motion being disabled;
- GR manager references to the character prefabs; and
- the failed UnityFS/asset-extraction attempt.

The audit also checks whether any of those claims can support E1 or a later recovery experiment. It does **not** audit unrelated combat, perception, or native-control claims except where they define the E1 evidence boundary.

I read repository instructions and curated reports/receipts only. I did **not** access or modify `source-evidence/raw/`, implementation files, APKs, or Unity payload bytes. I did not patch, build, install, or run an APK. Host tests and generated/curated asset records are treated as host/static/forensic evidence, not runtime evidence. Generated names and path IDs are treated as metadata, not original source or proof of a live object.

### Confidence labels used here

- **HIGH:** directly supported by an in-checkout record, hash, or explicit repository rule for the narrow statement made. This does not imply runtime truth.
- **MEDIUM:** a coherent static/forensic result recorded in the repository, but dependent on a curated extraction, incomplete provenance, generated labels, or unresolved runtime reachability.
- **LOW/UNKNOWN:** unsupported, contradicted, or blocked by missing extraction provenance, missing wiring records, or missing runtime observation.
- **Non-runtime:** a scope label, not a confidence grade. A HIGH non-runtime result is still not Android/gameplay evidence.

## 2. Executive verdict

1. **The repository contains a concrete curated receipt with 25 serialized records**, and parsing that receipt gives 25 entries. The records carry `m_StoppingDistance: 0.0`, `m_AutoRepath: true`, and `apply_root_motion: false` for every listed entry. This is **MEDIUM confidence as receipt-level static/forensic evidence**, not HIGH confidence that 25 live prefab agents exist or that the selected phone mode uses them. The receipt itself is the best provenance currently available for the three property claims, but it does not include a reproducible extractor, object-type proof, or a live-instance trace.
2. **The GR-manager-reference claim is LOW/UNKNOWN.** `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:26` calls it HIGH and says 37 decoded GR-manager records reference the character GameObjects, but no manager-reference table, object/path IDs, source ranges, or independent receipt section for those 37 edges is present in the checked-in curated evidence. The receipt contains serialized agent records but no GR-manager records.
3. **The failed UnityFS extraction is HIGH confidence as a failure finding, non-runtime.** The bundle has a recorded-vs-actual ZIP CRC mismatch and many independently failing LZ4 blocks. The precise failure count is contradictory (2,238 in `manusresearch/07-unity-assets-wiring.md` versus 2,186 in the E1 receipt), so the count is not canonical until the scan method is pinned. The shared conclusion is that a complete asset graph was not established.
4. **No asset-wiring claim can upgrade E1 to Android acceptance.** E1’s host evidence supports only exact native transformation and mocked ARM control-flow behavior. Asset records can motivate runtime diagnostics and controls, but cannot establish that E1 reaches a live `grAI`, preserves runtime configuration, or restores movement.
5. **No later recovery patch should be justified from the corrupted bundle.** A later recovery experiment may use independently verified serialized settings as a parameter/control baseline, but it still needs live component ownership, route/path telemetry, runtime property checks, and a matched device comparison.

## 3. Evidence register and provenance

| Evidence path and lines | What it says | Evidence class | Audit use |
|---|---|---|---|
| `knowledge-system/experiments/GRAI_RECOVERY_E1_EVIDENCE.json:6-18` | APK identity, native/metadata hashes, Unity header, package identity | Hash/build receipt; static | Establishes which source build the receipt claims to describe; does not prove asset extraction correctness by itself |
| `knowledge-system/experiments/GRAI_RECOVERY_E1_EVIDENCE.json:42-54` | Bundle path/size/hash, stale CRC values, 17,388 blocks, 2,186 failed blocks, and scope limited to successfully decoded ranges | Forensic receipt; non-runtime | Establishes a damaged-bundle boundary and a scan-count discrepancy with report 07 |
| `knowledge-system/experiments/GRAI_RECOVERY_E1_EVIDENCE.json:149-875` | Array named `serialized_grAI_prefabs`; 25 records; each has file, path IDs, agent settings, `apply_root_motion`, and controller path ID | Curated serialized-asset receipt; non-runtime | Primary provenance for the 25/property claims, subject to the limitations below |
| `knowledge-system/experiments/GRAI_RECOVERY_E1_EVIDENCE.json:149-177`, `:180-206`, `:847-873` | Representative first, middle, and last records; settings fields are explicit | Curated static data | Shows field-level evidence and that records are not merely a prose assertion |
| `knowledge-system/experiments/GRAI_RECOVERY_E1_EVIDENCE.json:876-1001` | Per-record `nextfiremin/max` bounds for the same path IDs | Curated static data | Corroborates that the receipt contains repeated per-object records, but is unrelated to live agent ownership |
| `knowledge-system/findings/GRAI_ORIGINAL_APK_CONTROL_FLOW.md:26-27` | Calls GR-manager references HIGH; calls all 25 values HIGH, serialized; says live mode still needs observation | Narrative synthesis plus claimed asset decode | Important claim source, but its manager evidence is not independently materialized in the receipt |
| `knowledge-system/findings/GRAI_ORIGINAL_APK_CONTROL_FLOW.md:49-53` | Bundle CRC mismatch; says 2,186 failures; says only successfully decoded ranges were inspected and cited prefabs/controller decoded | Forensic narrative | Supports partial-decode provenance but conflicts with report 07’s later/no-promotion boundary and count |
| `TECHNICAL_PLAN.md:15-21` | Promotes “all 25 examined” settings and GR references as established static findings | Plan claim | Current high-level claim that must be downgraded/requalified by this audit |
| `TECHNICAL_PLAN.md:42-58` | Host gate, bundle CRC repair only, no payload repair, phone acceptance pending | Plan boundary | Confirms asset records do not prove E1 gameplay |
| `manusresearch/07-unity-assets-wiring.md:5-13` | Complete Unity asset graph could not be loaded; 2,238 LZ4 failures; failure intersects `level32` | Direct asset-integrity report | Strongest explicit extraction-failure record |
| `manusresearch/07-unity-assets-wiring.md:15-29` | Failure confidence HIGH; which live scene/prefab uses damaged range LOW/unknown; no prefab/scene/Animator/NavMeshAgent wiring promoted | Forensic conclusion | Controls what may be inferred from the corrupted bundle |
| `manusresearch/08-unity-assets-forensic-index.md:5-18` | Synthetic filler attempt stopped at an earlier failure; synthetic copy not evidence; wiring unresolved | Forensic negative result | Explicitly rules out synthetic-data wiring claims |
| `manusresearch/01-movement-navigation.md:94-98`, `:107-126` | Prefab agent configuration, root motion, and runtime symptom are unknown; lists configuration and runtime tests | Static review and test plan | Correctly states the earlier asset/runtime gap and supplies falsifiable tests |
| `manusresearch/04-animation-runtime-ownership.md:74-82`, `:133-145` | No serialized settings/asset graph in that report’s reviewed evidence; root motion, agent settings, hierarchy, and live wiring unknown | Static review | Contradicts the unqualified HIGH plan wording unless the later receipt is explicitly reconciled |
| `manusresearch/round2-01-e1-contract.md:109-129` and `manusresearch/round2-04-host-tests.md:10-16`, `:48-64` | Host/ARM replay is mocked and non-runtime; no Android acceptance | Host audit | Defines what E1 can and cannot claim |
| `knowledge-system/evidence/AGENTS.md:1-3`; `knowledge-system/evidence/README.md:1-14` | Preserve provenance, do not equate metadata with source, and treat evidence inputs as non-functional | Scoped instructions | Governs interpretation of all generated names and forensic records |

### Receipt-level count check

The JSON array beginning at `GRAI_RECOVERY_E1_EVIDENCE.json:149` contains **25** objects. In those 25 objects, the checked-in record distribution is:

- **24** records with `file: "sharedassets3.assets"`;
- **1** record with `file: "level43"` (`:847-873`); and
- controller path IDs 7435 (19 records) and 8147 (6 records).

Therefore “25 prefab agents” is not literally demonstrated as “25 objects all from one prefab asset.” It is a curated array label plus object/path IDs. The `level43` entry especially needs object-type and hierarchy confirmation before the word **prefab** is treated as more than report metadata.

## 4. Claim-by-claim audit

### 4.1 “There are 25 examined `grAI` prefab agents” — **MEDIUM receipt-level; LOW for live/global meaning**

**Repository claims.** `TECHNICAL_PLAN.md:18` says “All 25 examined grAI prefab agents.” `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:26-27` repeats the count and calls the records serialized-asset evidence. The JSON receipt’s `serialized_grAI_prefabs` array is the concrete in-checkout backing record (`:149-875`).

**How the conclusion was derived.** Counting the JSON array yields 25 records. Each record links a `grAI_path_id`, `game_object_path_id`, `agent_path_id`, and `animator_path_id`, which is stronger than a prose-only assertion. However, the receipt does not show the extractor, Unity object class/type, prefab-vs-scene classification, hierarchy, or a list of all source/manager references. One record is from `level43`, not `sharedassets3.assets`.

**What is supported.** The repository has a **curated static record of 25 asset-object records** selected as `grAI` entries. That supports using “25 listed records” as a reproducible receipt fact.

**What is not supported.** It does not prove 25 live agents, 25 instances in the selected offline mode, that all are prefab assets, or that every visible bot uses `grAI`. `grAI`, path IDs, and the JSON key itself remain generated/curated metadata. The animation report still records no scene/prefab inventory (`04-animation-runtime-ownership.md:133-145`), and the movement report explicitly leaves live attachment unknown (`01-movement-navigation.md:107-117`).

### 4.2 “Every listed agent has `stoppingDistance=0`” — **MEDIUM serialized-static; LOW for runtime value or defect**

**Repository evidence.** Representative records show `m_StoppingDistance: 0.0` at `GRAI_RECOVERY_E1_EVIDENCE.json:156-173`, `:185-206`, `:301-322`, and `:852-873`. The full array was checked and all 25 values are `0.0`. The narrative claim appears at `TECHNICAL_PLAN.md:18` and `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:27`.

**How the conclusion was derived.** The field is explicitly present in every curated record, rather than inferred from native getter behavior. This is a serialized-property observation, not an inference from a zero runtime distance.

**Limits.** The value may be changed by `Start`, another component, a scene manager, or another runtime path. Native evidence only shows that `Update` reads stopping distance; it does not establish the serialized value in the live instance or that zero causes a stall. `01-movement-navigation.md:94-98` and `:113-116` correctly keep actual values and runtime causes open. The corrupted-bundle report explicitly refuses to promote prefab wiring (`07-unity-assets-wiring.md:22-29`), so this field must remain a conditional forensic receipt result, not an E1 acceptance fact.

### 4.3 “Every listed agent has `autoRepath=true`” — **MEDIUM serialized-static; LOW for runtime behavior**

**Repository evidence.** The same records explicitly contain `m_AutoRepath: true`, for example `GRAI_RECOVERY_E1_EVIDENCE.json:156-173`, `:214-235`, `:330-351`, `:823-844`, and `:852-873`; all 25 checked-in records carry `true`. The property is promoted in `TECHNICAL_PLAN.md:18` and `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:27`.

**How the conclusion was derived.** This is a direct serialized field value in the curated receipt. It is not derived from a native method name or from the presence of `NavMeshAgent`.

**Limits.** `autoRepath=true` is not a proof that the engine replans successfully, that the agent is enabled/on-mesh, or that a route is complete. It also does not prove that a later script does not change it. No runtime trace records property values or path transitions. The movement report’s next tests require recording path state and actual displacement (`01-movement-navigation.md:121-126`); those tests remain pending.

### 4.4 “Animator root motion is disabled” — **MEDIUM serialized-static; LOW for translation ownership**

**Repository evidence.** Every JSON record contains `apply_root_motion: false`; representative entries are at `GRAI_RECOVERY_E1_EVIDENCE.json:173-177`, `:202-206`, `:318-322`, `:695-699`, and `:869-873`. The claim is stated at `TECHNICAL_PLAN.md:18` and `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:27`.

**How the conclusion was derived.** The receipt records a boolean field named `apply_root_motion`; the value is false for all 25 listed records. This supports the narrow statement “the receipt reports serialized `applyRootMotion=false` for these records.”

**Limits.** It does not establish clip root transforms, Animator Controller transitions, runtime changes, `NavMeshAgent.updatePosition/updateRotation`, or another component’s transform writes. The animation review explicitly says those settings and the controller/clip graph are unknown (`04-animation-runtime-ownership.md:74-82`). Thus “no Animator root motion” must not be expanded to “NavMeshAgent owns all translation/rotation.”

### 4.5 “GR managers reference these character prefabs” / “37 decoded manager records reference them” — **LOW/UNKNOWN**

**Repository evidence.** The sole precise claim located is `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:26`, which says 25 `grAI` components were found in `sharedassets3.assets`, points to `globalgamemanagers.assets` MonoScript 231, and says 37 GR-manager records reference the character GameObjects. `TECHNICAL_PLAN.md:18` repeats the claim without adding identifiers.

**Provenance gap.** `GRAI_RECOVERY_E1_EVIDENCE.json:149-875` contains the 25 serialized-object records, but no manager-reference array, 37-record list, manager object IDs, pointer/file IDs, or path/range citations. Its top-level identity fields (`:6-18`, `:42-54`) are not a relation graph. The current asset-wiring report says which live scene/prefab uses the damaged range is LOW/unknown and promotes no wiring claim (`07-unity-assets-wiring.md:17-24`).

**Conclusion.** The 37-edge statement is a repository narrative claim with insufficient independently inspectable support in the checked-in evidence. It may have come from a partial successful decode, but that provenance is not recoverable from the cited receipt. It cannot establish that GR managers instantiate these objects in the selected offline mode, that every manager points to the same 25 records, or that no alternate controller is attached.

### 4.6 “The UnityFS extraction failed” — **HIGH for failure; MEDIUM for exact count; non-runtime**

**Repository evidence.** `manusresearch/07-unity-assets-wiring.md:5-13` records a stored UnityFS bundle, stale ZIP CRC, Unity 2020.3.12f1c1, 17,388 blocks, 216 directory nodes, and 2,238 direct LZ4 failures. It identifies failure ranges and says the large range intersects `level32`. Its confidence section (`:15-20`) labels the integrity result HIGH and the live scene/prefab mapping LOW/unknown. `:24-29` explicitly says no prefab/scene/Animator/NavMeshAgent wiring claim is promoted. `manusresearch/08-unity-assets-forensic-index.md:5-18` independently says a synthetic filler attempt was stopped at an earlier failure and the filler is not evidence.

The E1 receipt independently records the same bundle hash and CRC mismatch (`GRAI_RECOVERY_E1_EVIDENCE.json:42-50`) but reports 2,186 failed blocks (`:51-54`). The E1 package receipts also say the bundle payload was unchanged and only CRC metadata was repaired (`:1273-1300`); that is packaging metadata, not Unity-data recovery.

**Conclusion.** Multiple unreadable/failing blocks and inability to establish a complete graph are HIGH-confidence forensic findings. The exact number is unresolved because 2,238 and 2,186 are both recorded for what appears to be the same bundle hash. The scan tool/version, block-selection rule, and whether the scans used identical payload boundaries are not pinned in the report. Do not choose one number as authoritative without reproducing the scan from an independent authorized copy.

**Important non-inference rule.** A failing block’s offset or intersection with `level32` identifies only a damaged data range. It does not identify a GameObject, prefab, manager edge, or live scene. The synthetic `/tmp/data_filled.unity3d` copy is explicitly disqualified (`08-unity-assets-forensic-index.md:9-18`).

## 5. Contradictions and status corrections

1. **Plan HIGH versus asset-wiring no-promotion.** `TECHNICAL_PLAN.md:18` and `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:26-27` promote the 25/property/wiring findings as established static facts. `07-unity-assets-wiring.md:22-24` explicitly says no prefab/scene/Animator/NavMeshAgent wiring claim is promoted from the bundle attempt. The only defensible reconciliation is to split the claim: the JSON receipt is a partial, curated serialized-record result (MEDIUM), while complete wiring and live use remain unknown (LOW).
2. **Earlier unknowns versus later receipt.** `01-movement-navigation.md:94-98,107-117` and `04-animation-runtime-ownership.md:74-82,133-145` say no serialized prefab/Animator settings were recovered and list all requested settings as unknown. The later JSON receipt contains field-level records. This is a documentation/provenance contradiction, not proof that either side is false. The later claim needs a clear extractor/provenance note and explicit “partial decoded ranges only” qualification before it supersedes the older unknown status.
3. **2,238 versus 2,186 failed LZ4 blocks.** `07-unity-assets-wiring.md:11` records 2,238; `GRAI_RECOVERY_E1_EVIDENCE.json:51-54` and `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:53` record 2,186. The bundle hash is the same in the relevant records, but no pinned scan method explains the difference. Keep the common conclusion (many failures; no complete graph) and mark the exact count unresolved.
4. **“25 prefab agents” versus asset-file distribution.** The receipt has 24 `sharedassets3.assets` entries and one `level43` entry. The report uses `prefab` as a category, but no object-type/hierarchy evidence is supplied. That wording should be corrected to “25 curated serialized `grAI` records” until object types are independently confirmed.
5. **GR manager count without a relation artifact.** The 37-edge count appears in `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:26` but not in the receipt. It is not independently auditable from the current checkout and must be LOW/UNKNOWN.
6. **Root-motion wording.** `TECHNICAL_PLAN.md:18` says “no Animator root motion,” while `04-animation-runtime-ownership.md:76-82` correctly warns that root-motion settings/clip behavior were unknown. The precise reconciled wording is “the curated receipt reports `apply_root_motion=false` for 25 listed records; runtime/clip translation ownership is unknown.”
7. **Corruption versus partial successful records.** `GRAI_ORIGINAL_APK_CONTROL_FLOW.md:53` says successful ranges were inspected and cited prefabs decoded, whereas `07-unity-assets-wiring.md:5,20,24` rejects a complete graph and any wiring promotion. These are not necessarily mutually exclusive, but the repository does not identify which exact blocks/serialized object ranges back the 25 records. Until it does, the records are partial forensic metadata, not a complete wiring proof.

## 6. E1 and later-recovery impact

### E1

**What can support E1:** E1’s narrow native/host contract is supported without any prefab claim. `round2-01-e1-contract.md:9-17,48-82` and `round2-04-host-tests.md:10-16,48-64` correctly limit the evidence to exact native bytes, ARM replay, and mocked Unity calls. The asset records are not required to establish that the candidate inserts a bounded retry at its existing native control-flow point.

**What the asset records cannot support:** They cannot prove that the selected offline mode instantiates `grAI`, that the hook reaches any visible bot, that `stoppingDistance` remains zero after initialization, that auto-repath is active, that root motion is disabled at runtime, or that a retry produces displacement. They cannot convert `phone_tested:false` (`GRAI_RECOVERY_E1_EVIDENCE.json:1273-1300`) into acceptance.

**E1 disposition:** Keep E1 as a host-verified laboratory candidate only. The 25/property receipt may define a **static test hypothesis and baseline to check on-device**, but no E1 acceptance gate should cite it as runtime proof. The unsubstantiated GR-manager reference is not needed for E1 and should not be used as the hook-selection rationale.

### Later recovery

The serialized values could be useful as initial controls for a later recovery study: compare zero versus nonzero stopping distance behavior, observe whether auto-repath changes path recovery, and isolate Animator/root-motion contributions. That is diagnostic value only. A later recovery change requires one verified command owner, route/path state, `SetDestination` result, actual displacement, action/death exclusions, and lifecycle reset. The movement report’s tests (`01-movement-navigation.md:121-126`) are appropriate; they must be run against an authorized intact build/runtime, not against synthetic or corrupted bundle data.

The GR-manager relation would be useful for selecting the correct scene objects, but it is currently not strong enough to identify the live owner. It cannot support a patch, prefab edit, or claim that all 25 records are active in one mode.

## 7. Explicit unknowns

- Whether the 25 receipt records are all prefab assets, a mix of prefab/scene objects, or instances/variants.
- Whether the `level43` record is a prefab, scene instance, or another serialized object class.
- Which exact UnityFS blocks and serialized object ranges produced each JSON record, and whether those ranges were independently decoded from the same bundle scan as report 07.
- Why the bundle scan reports 2,238 failures in one report and 2,186 in another.
- Whether a complete object/type/hierarchy graph was ever materialized; the repository’s current asset-wiring report says it was not.
- The exact 37 GR-manager records, their IDs/file IDs, pointer direction, and whether they reference the listed records or merely a script/class.
- Whether GR managers instantiate these objects in the selected offline phone mode.
- Whether visible bots use `grAI`, an alternate controller, or multiple controllers.
- Runtime values after `Start` or manager initialization for `stoppingDistance`, `autoRepath`, `applyRootMotion`, `updatePosition`, `updateRotation`, enabled state, and agent/on-mesh state.
- Whether Animator clips carry root translation despite `apply_root_motion=false`, and whether another component writes transform position/rotation.
- Whether zero stopping distance contributes to any real stall; static zero does not establish a causal defect.
- Whether auto-repath is actually exercised for the observed path type and whether it produces a complete reachable route.
- Whether E1’s native hook is reached by the selected mode and whether a retry changes displacement, path status, or only emits a request.
- Whether the receipt’s `grAI` labels and path IDs represent source-level identity; they remain generated/curated metadata.

## 8. Falsifiable next tests, in priority order

1. **Reproduce the asset scan from an independent authorized intact copy (P0).** Pin APK/bundle SHA-256, ZIP entry offsets, UnityFS parser version, LZ4 library/version, block-table interpretation, and output object ranges. Reconcile 2,238 versus 2,186. Falsifier: a clean scan yields different failure ranges/counts or cannot reproduce the 25-record receipt.
2. **Materialize the 25-record provenance (P0).** For every record, emit object type, serialized file, file ID/path ID, source block/range, GameObject hierarchy, component type, and prefab-versus-scene classification. Falsifier: any record is not a `grAI`-bearing prefab/agent, or required bytes came from an unverified/synthetic range.
3. **Reconstruct the GR-manager relation table (P0/P1).** Produce all 37 edges with manager object/type, source file, file/path IDs, pointer direction, and target record. Falsifier: fewer/different edges, references to scripts rather than prefab objects, or no relation to the selected mode.
4. **Capture a matched runtime component inventory (P0).** In an authorized exact-build baseline, enumerate visible/spawned bots and record `grAI`, NavMeshAgent, Animator, manager, prefab source, enabled/on-mesh state, and hierarchy. Falsifier: the selected mode uses another controller or changes the serialized properties at initialization.
5. **Capture NavMesh/Animator runtime settings and movement (P0/P1).** For an intended roaming bot and controls, log `stoppingDistance`, `autoRepath`, `updatePosition`, `updateRotation`, `applyRootMotion`, speed, pathPending, hasPath, path status, remaining distance, velocity, SetDestination result, displacement, and Animator/root transforms. Falsifier: zero velocity occurs only in action/death/pending states, or a runtime override differs from the receipt.
6. **E1 matched original/candidate test (P1, only after ownership baseline).** Same mode/map/spawn/bot count and a stationary non-arrived bot; compare original and candidate retry calls, path completion, displacement, combat/reload/death, second-bot behavior, and performance. Falsifier: no live `grAI` hook activity, original already recovers, retries do not improve movement, or any wrong-mode/regression effect.
7. **Root-motion isolation test (P1).** With authorized controlled instrumentation, hold NavMeshAgent movement constant, compare `applyRootMotion`/clip/root transforms and world position/rotation. Falsifier: root motion or another component drives translation despite the serialized false flag.

## Bottom line

The repository supports a **curated receipt fact** that 25 listed serialized `grAI` records report `stoppingDistance=0`, `autoRepath=true`, and `applyRootMotion=false`. It does **not** yet support the stronger claims that there are 25 live prefab agents, that GR managers wire them in the selected mode, or that those values govern runtime movement. The UnityFS extraction failure is real and high-confidence, but its exact block count is inconsistent and its damaged ranges must not be used to infer prefab or manager wiring. E1 remains a host-only native experiment; later recovery remains gated on intact asset provenance, live controller/component inventory, and falsifiable runtime movement tests.
