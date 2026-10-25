# Version 3 technical plan

Owner: Codex. Branch: version3/implementation3. Updated: 2026-10-19.

**E1/E1D and E2 are host-verified grAI laboratory candidates. The user reports E2 did not work in Shanxi two-team respawn mode. The original team-mode chain instead uses TD/GRais, which these hooks do not cover. No gameplay acceptance is established. The wider adaptive architecture remains proposed.** No host result is presented as confirmed runtime gameplay.

## Controller-scope revision (2026-10-19)

Read [mode/controller routing](knowledge-system/findings/OFFLINE_AI_CONTROLLER_ROUTING.md), [team behavior](knowledge-system/findings/TEAM_BOT_BEHAVIOR.md), and [audit index](knowledge-system/vault/OFFLINE_AI_AUDIT_2026-10-19.md). The user identified Shanxi, two teams/team scores, respawn on death after reporting E2 unsuccessful. Static mode selection (`stt.sa=1`, TD enabled/jm=false), all 37 decoded scene TD registries and their twenty GRais/AIHP/fdis/cess/pnst prefabs strongly explain the mismatch. This is not an independently verified installed-build or live-controller trace, and the exact internal Shanxi scene remains unidentified.

Preserve E1/E1D/E2 as grAI experiments; their successful host tests do not establish applicability to team play. Stop treating grAI behavior as universal offline AI. TD grf/blf are runtime spawn-point arrays; grs/bls are character registries. GRais uses InvokeRepeating plus a modulo-five frame gate, separate perception/aim/health owners and destroy/recreate respawn. Original kiddai has an unreachable Range(0,1)==1 damage gate under Unity integer semantics, verified by bounded original-byte replay with mocked returns. Separate dz/dai third-person melee exists, but rifle-bot gun/knife restoration remains unmapped.

Next implementation scope is a build-pinned, visible activation diagnostic on the actual team owner followed by one bounded movement action through its original gates. Map the shared owners, scheduling, LOS target identity and replacement lifecycle first. Do not reuse grAI field offsets or its retained-instance assumptions. Original-byte activation/damage/frame replays passed; no gameplay change, damage fix or new APK is introduced by this research revision. Runtime identity, usable movement, melee compatibility and mobile costs remain acceptance work.

## Goal and current evidence

Improve decisions in the original offline game while preserving its movement, navigation, aiming, weapons, animation, damage and death. The first meaningful milestone remains one live bot executing a new context-dependent action through those original systems, with reproducible before/after evidence and no major regression.

The original APK has now been downloaded from the user's Drive. APK/native/metadata SHA-256 identities match the recorded build. The APK size is 1,062,994,494 bytes; the earlier manifest count was wrong. The package is com.gz.cfm, target SDK 29; bundle header identifies Unity 2020.3.12f1c1 and metadata version 27.

Read [original-APK control ownership](knowledge-system/findings/GRAI_ORIGINAL_APK_CONTROL_FLOW.md), [E1 decision](knowledge-system/decisions/GRAI_RECOVERY_E1.md), and [completed host results plus phone protocol](knowledge-system/experiments/GRAI_RECOVERY_E1_RESULTS.md). They supersede earlier gaps and hypotheses where the new native coverage resolves them.

Established static findings:
- Update already checks path state and physically turns using LookAt after accepting a target.
- Its hasPath/velocity recovery checks are gated behind remainingDistance <= stoppingDistance. Before arrival, even a stationary agent can bypass them.
- All 25 examined grAI prefab agents serialize stoppingDistance=0, autoRepath=true and no Animator root motion. GR manager records reference these prefabs; live use in the selected phone mode still needs observation.
- kii1 owns shot/cooldown, rell owns reload, and oves owns death/respawn. Their string dispatch and native state writes are mapped.
- raw performs raycast/hit-object equality and a facing test; it is not angle-only.
- The old 0.35 constant belongs to the running-effect branch. It is not the weapon firing interval.

## E1: first bounded experiment

The matched native branch replay supplies evidence for a concrete laboratory change; a proposal alone is not the basis for the patch. E1 extends the existing per-bot wander scheduler to a non-arrived bot with exactly zero velocity. It is deliberately limited to roaming outside the original action gates. It does not implement full path recovery, cover, memory, tactical choice, personalities or teamwork.

Predicate: existing pathPending=false, remainingDistance>stoppingDistance, act=false, se=false, ammee=true and not traversing an off-mesh link. Exactly zero velocity arms a two-second deadline; continued zero velocity beyond it calls the original NewDestination and sets a new deadline. Movement clears the watch. Arrival follows the original code. The existing dao/nextfire fields retain their role as the per-bot wander scheduler; no side table, managed allocation or new persistent field is added.

Two seconds is a provisional experiment parameter. The destination routine still samples once and does not prove path completeness. E1 bounds retry frequency, not the total number of attempts over a match. Pending timeouts, slow drift and deliberate combat positioning are outside this experiment.

## Native integration contract

Original native SHA-256: ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e.
E1 native SHA-256: 446fca226cae97c1edd3303209bfcdbacbbb0bab6b8df21cc02b4c874d371bdc.

Only three ranges change: a four-byte branch at RVA/file offset 0xCC9528, a 240-byte ARM payload in verified zero padding at 0xF60040, and eight ELF-header bytes for executable LOAD sizes at 0x64/0x68. The executable range ends at 0xF60130 before the following LOAD. Source, expected/replacement bytes and hashes are in implementation/native/.

The payload uses existing wrappers and the observed soft-float ARM calling convention. It preserves general/VFP registers and stack alignment, replays the displaced load and resumes the original Update at 0xCC952C. Branches are relative within the same ELF; no runtime ASLR base is hard-coded. No unwind entry is added for the padding payload; exception/unwind and actual Unity runtime behavior remain unverified phone risks.

Apply/rollback refuse unknown hashes, wrong bytes, repeated application, overlapping/out-of-bounds edits and existing outputs. Original evidence is never modified. Exact rollback restores the original native hash in a separate output.

## Completed host gate

Eleven tests passed, including original-versus-candidate ARM control flow, action/path/link controls, timer spacing/reset, source reassembly, register/stack preservation with clobbered mocked callees, exact changed ranges, ELF coverage, refusal and rollback. The eight original branch scenarios remain reproducible through the read-only diagnostic. These are real ARM-byte tests with mocked Unity calls, not a game simulation.

A complete APK was rebuilt and signed/verified with a local verification-only key. Full ZIP integrity and independent signed-APK native, metadata and bundle-payload hashes passed. That key is not committed or in the phone package; use the user's existing persistent phone key for iteration.

The original bundle has demonstrated stale ZIP CRC metadata and some blocks that standard Unity LZ4 decoding rejects. The builder repairs only the exact known ZIP CRC metadata, preserving the original uncompressed bundle bytes. It does not claim to repair Unity data or infer facts from failed decode ranges.

## Historical grAI phone acceptance gate — not passed

Use the [small Termux workflow](implementation/termux/README.md) to reuse cf_original.apk locally, apply the guarded native change, sign the entire new APK and verify it. Do not install a loose .so, silently uninstall an existing app, or overwrite the original. If signature compatibility blocks installation, stop and preserve app data.

Record the original baseline before testing the candidate: same mode/map, weapon, difficulty, bot count, comparable spawn/obstruction and observation duration. Focus first on one bot trying to roam while stationary short of its goal, outside active attack/reload/link traversal. Compare repeated runs and controls; a retry request without useful movement is not success.

Acceptance requires observable recovery through original movement plus normal unobstructed movement, another independent bot, combat, reload, target loss and death/respawn, without a major performance regression. Record device/Android, APK/native hashes, scenario, observed results, failures and rollback. Ordinary video/notes are user-observation; internal timing/state claims require actual telemetry. ADB/Frida/root/emulator setup is not presumed or required.

Reject or revise E1 on crash, wrong-mode effects, no improvement, deliberate-stop interference, repeated invalid destinations, flooding, stale transition behavior or unacceptable performance. Architecture remains proposed until the matched device experiment passes. No phone acceptance has been recorded.

## After a successful bounded experiment

First prove complete reachable-path selection and reliable progress/transition handling. Then introduce expiring last-known target position and contextual pursue/search/reposition through one original command owner, using only legitimately perceived information. Map-specific cover, retreat/reload positioning, varied tendencies and teamwork follow after those relationships and mobile cost are measured.

Do not transplant historical Python prototypes or CrossFire PC formats as an assumed architecture. main remains the clean shared documentation backup; Version 3 owns this technical plan, candidate source and experiment records. No APKs, native/vendor payloads, keys, passwords or private device logs are pushed to Git.

## E1D: visible activation diagnostic (2026-10-18)

User requests an obvious activation clue. Add an optional diagnostic variant, leaving E1 available unchanged. E1D increments a saturating counter only after the injected recovery branch calls original NewDestination. A HUD helper entered from grAI.add shows the original GR score plus green E1 ON / RETRY count, refreshing at most twice per game second. It uses GR.i and its existing rls Text; null/Unity-destroyed objects are skipped. If this mode lacks GR/rls, no display is promised. A number increasing proves a retry request, never successful navigation. The user observes subsequent movement separately.

Own 16 zero-initialized bytes by extending the last writable LOAD p_memsz past its original BSS end 0x107f900; no original game field or managed pointer is stored. Position-independent accesses use PC-relative deltas. Source/spec pin both hooks, padding, RX sizes, and RW memsz. Preserve original add prologue and registers/VFP/stack, original score value and gameplay fields. Display enables rich text/overflow on the GR score label for this diagnostic build. Reset counts on process restart. Test exact guards/rollback, E1 parity, saturation, retry-only counting, HUD throttling/null/destroyed cases, strings and ABI. Android display/layout remains unverified. No OnGUI call from Update, teleport, forced failure or damage/camera effect is used.

## E2: visible shoot/reposition test (2026-10-18)

User explicitly requests a more visible movement experiment: shoot then hide, plus melee travel/stabs. Asset/native review finds grAI.Start selects and instantiates exactly one firearm from gose.nanwen1/2/3 and one of three M4A1/M136/M700 override controllers. All 37 decoded gose records use the firearm-only registry. Player qanimayor is separate; no grAI melee slot, switch operation, or third-person stab contract is mapped. Do not attach the player weapon routine to a bot or present rifle animation as stabbing. Melee travel remains a separate integration task, not an implemented E2 claim.

Implement E2 separately from E1/E1D, preserving originals. Native seams: the original kd call after successful raw/LookAt (0xCC97D4) and Update epilogue (0xCC97F4). The visible-target hook records only the currently accepted target position and calls original kd while in shooting phase. The post hook detects original ammo decreases, asks for reposition after two shots, waits for shot/reload gates, and then tries at most four positions about 6 m backward/lateral from the last visibly accepted enemy. SamplePosition radius1.5/mask1, same-floor rejection, CalculatePath plus PathComplete, and SetDestination result gate admission. Prefer a candidate with a shortened chest-height physics ray occluded from the last-seen enemy; fall back to a complete retreat route if cover is unavailable. This is a cover-seeking shoot/reposition test, not proof of solid cover or a complete tactical system. No hidden target positions are read after LOS loss; remembered position expires after 3 scaled seconds.

During a bounded 2.5-second reposition, suppress new original kd calls, set the original run flag/speed/Animator movement, and use original directional animation. Clear phases on health/death/reload/off-mesh/pending transition conditions as appropriate; never teleport or alter damage/ammo. Throttle destination searches to one per bot per4 scaled seconds. Use a fixed 64-entry table after the original writable LOAD BSS, keyed only by Unity instance ID, not retained managed pointers. Reclaim entries untouched for 10 seconds; a saturated active table falls back to original behavior. All state is owned and zero-initialized through explicit p_memsz extension. ARM stubs save registers/VFP, call freestanding position-independent policy, replay displaced instructions and restore original control flow. Exact code layout must be selected after compilation; prefer existing RX padding if it fits, otherwise record a separate appended RX segment and all ELF changes before building.

Host gate: exact hash/range/rollback/ELF geometry; original kd firing gates; original/relocated ARM execution; two-shot/cooldown/cover/complete-path/failure controls, independent bots/table capacity, no concealed target reads, lifecycle exclusions and ABI preservation. Then complete APK rebuild/signature/asset integrity with host-only key. Phone gameplay and cover effectiveness remain pending. Existing original APK is ~/storage/shared/cfmobileoffline/cf.apk; no new game download is required.

E2 final layout: the compiled ARM policy/stubs fit in existing RX padding (3,315 bytes ending 0xF60D33), so no added segment is needed. Six ranges include the kd call, Update epilogue, Start reset hook, payload and RX/RW header sizes. Final native SHA-256 is 464f4293ad1f36b6377f18142e097c3d71fadd2f6a158d4014c8d0ea7953006c. All 34 host tests and complete APK signing/asset checks passed. The user subsequently reported an unsuccessful test in two-team respawn mode (2026-10-19); static analysis maps that mode to TD/GRais outside E2's hooks. E2 has no accepted gameplay result; no melee travel or guaranteed hiding is claimed. Read knowledge-system/experiments/GRAI_SHOOT_REPOSITION_E2_RESULTS.md.


## E3: visible TD/GRais knife, chase and hop diagnostic (2026-10-21)

User authorizes an obvious correct-controller test: equip melee and jump while chasing. Revise the bounded experiment to the verified GR-team 樱-GR character only (TD.grs index4); preserve BL as the original comparison. Initial and respawn character picks retain the original RNG call and choose index4 only after capture succeeds in mode1/7. This is a deliberate laboratory roster change, not a universal adaptive policy.

Before original moskket.Start destroys unused managers, capture the original dz.knif2[0] knife and the AnimatorController from dz.grs[7] 樱-GR, validate original object names and array bounds, and retain managed objects only using IL2CPP GC handles. Reset all handles/state on a new mode start. At original GRais.Start completion, only an exact 樱-GR character equips the cloned knife at its existing shou GameObject with the original dai local position/euler/negative scale. Preserve its gun clone and original Animator controller for restoration; use the authentic melee controller. No dai methods or dai field offsets are applied to a GRais object.

For active demo instances, bypass only GRais.Updates while AIHP still owns health, death, score and destroy/recreate respawn. Tick from cess.Update before its original frame gate for smooth hops. Use only current fdis se/pl+sde visibility, original NavMeshAgent.SetDestination at a bounded 0.35-second cadence and original lus for no-target roaming. Suppress firearm action while knife is equipped; no melee attacks/damage are added. Restore rifle/controller/agent offset on death, match end, scene transition and rejection; original code resumes for other instances and every failed prerequisite.

Visible hops are a bounded 0.8 m parabolic NavMeshAgent.baseOffset cycle over0.65 seconds, separated by at least1.6 seconds, admitted only while chasing with actual movement, valid navmesh, no pending path/off-mesh link and live health. They are a diagnostic height-offset motion, not a ballistic jump/obstacle traversal system or a claim of working jump animations. Original libunity.so contains the baseOffset/isOnNavMesh/Animator controller getter internal-call registrations. Resolve those exact calls once; missing resolution disables the experiment. Add a separate cloned original TD text label for E3 activation/equip/chase/hop counters, throttled to twice per second; do not replace original score fields/labels.

Native integration: exact original hash and ARM softfp wrappers. Preserve caller registers/VFP/stack and replay displaced prologues/epilogues. The larger experiment may use an appended RX LOAD with a relocated, mapped program-header table and explicit owned BSS extension after original end0x107F900; pin all file/RVA sizes, segment coverage, source/compiler hashes and rollback. No vendor asset edits, new dynamic dependencies or managed pointers retained in untracked native storage. New unwind coverage is not claimed; Android loader/runtime remains an acceptance risk.

Before phone delivery, require reproducible source compilation; original/patched guard and exact rollback tests; ELF load/program-header geometry; ARM-byte ABI/relocation and mocked Unity tests for capture, isolation, loss of LOS, chase cadence, hop landing/link/pending/health gates, handle cleanup and fallback; then complete APK rebuild/signature and independent metadata/bundle integrity checks. Host mocks are not Android/NavMesh/gameplay proof. Reuse ~/storage/shared/cfmobileoffline/cf.apk and the existing persistent phone key, publish only small text tooling and a pinned Termux command. No in-game success is claimed until the user tests the complete signed APK.


E3 host result (2026-10-21): 17 tests and deterministic ARM rebuild passed; complete APK signing, full ZIP CRCs and independent native/metadata/bundle hashes passed. Final native SHA-256 3b3538676db3edf3eae6e3e625f1abe04b5c1716c942691b7d0ad4e49e84b92e. See knowledge-system/experiments/TEAM_MELEE_CHASE_E3_RESULTS.md. Phone acceptance remains pending.


## Research correction: perception freshness and asynchronous owners (2026-10-21)

The original fdis.cha replay now passes 32 bounded host cases, showing empty arrays preserve se/pl+sde and skip player checks. E3 uses cached flags, not independent fresh LOS; its existing binary/hash stays unchanged while phone controller/equipment acceptance is pending. Do not accept the earlier no-hidden-position wording as proven. Future policy must expire/clear empty/failed perception samples and store accepted position/time separately. Original s1 resumes by clearing cess aim and ove without checking the current decision state; a transition must account for pending coroutine writes. See knowledge-system/findings/TEAM_PERCEPTION_AND_ASYNC_OWNERS.md. This is research and a design constraint, not another gameplay patch.

## E4 host gates — sensor freshness and TD/GRais/fdis owner candidates (2026-10-24)

E4 is **not** an installed game change. An allocation-free standalone native C sensor policy exists in `implementation/native/team_sensor_freshness_e4.{h,c}`, with a proposed per-spawn epoch, completed-scan sequence, copied accepted position and bounded last-known memory. It is ARM32-cross-compiled/host-tested, **not linked into IL2CPP**. Original `fdis.cha` has three hash-pinned return paths at 0x9FDA34 (no acceptance), 0x9FDA70 (bot accepted) and 0x9FDA84 (player accepted). A read-only original-ELF Unicorn replay confirms their classification under mocked Unity calls: GitHub Actions runs 40062733423 and 40066745733 passed 32 original-ARM scenarios at two load biases and 16 seam/recorder tests. No real Unity raycast or Android scene execution is inferred.

A new read-only `audit_team_fdis_owner_e4.py` validates the recovered GRais.fdis +0x4C, AIHP.fdis +0x30 and cached sensor fields, 37 TD scene records and twenty unique enabled GRais/fdis/AIHP/cess/pnst prefab co-locations, plus the original fdis.Updates→cha tail edge. Run 40066745733 passed all fifteen owner-audit tests and the exact-evidence audit. **Serialized co-location and recovered field types do not prove actual managed pointer equality or callback ownership.** Source and falsifiers: `knowledge-system/experiments/TEAM_FDIS_E4_OWNER_GATE.md`.

**Next implementation gate:** execute original `GRais.Start` component-cache logic against the exact original ELF with mocked Unity component resolution to establish the fdis field write and null behavior. Map fdis callback identity and AIHP destroy/recreate generation before creating a native per-bot table. Capture a target position only on the actual accepted path, never by reading a hidden live target after LOS expires. Only then design a separately hash-guarded E4 ARM stub, ABI/rollback tests, and full signed APK acceptance. Do not alter E3's pinned payload or claim gameplay success.

## E4 GRais.Start component-cache replay gate (2026-10-24)

The E4 sensor-freshness C policy remains host-only and is **not** an injected IL2CPP patch. The TD/GRais/fdis serialized owner audit and the exact-ELF static `GRais.Start` store probe are documented in `knowledge-system/experiments/TEAM_FDIS_E4_OWNER_GATE.md` and `TEAM_GRAIS_START_E4_PROBE.md`.

A new read-only replay `replay_grais_start_cache_e4.py` verifies the full original native hash and original BL/STR instruction pairs for `GRais.AIHP +0x50`, `GRais.cess +0x48` and `GRais.fdis +0x4C` (call sites `0xD184C8/0xD184E0/0xD184F8`, stores `0xD184CC/0xD184E4/0xD184FC`, shared target `0x6A3B5C`). It tests three mock returns at two load biases per pair, checking exact writes and AAPCS callee-saved state. **This does not execute the full Start function, establish r4's runtime provenance or identify the Unity component lookup.** See `knowledge-system/experiments/TEAM_GRAIS_START_E4_CACHE_REPLAY.md` for actual test status and falsifiers.

Next gate: prove original `r4` object provenance and resolve the shared call's metadata/argument semantics, then replay the larger original initialization path and map sensor/death/replacement epochs. Only then consider a reversible E4 native hook and signed APK. E3 remains Android-unaccepted.


## E4 GRais.Start entry provenance gate — 2026-10-24

The [exact-original ARM32 r4 provenance audit and entry replay](knowledge-system/experiments/TEAM_GRAIS_R4_E4_PROVENANCE.md) narrows the component-cache ownership gap. Original `GRais.Start` at `0xD17F88` contains `MOV r4,r0` at `0xD17F98`, before the first direct `BL` at `0xD17FB4`. A conservative linear original-ELF scan found no possible r4 writer before the `fdis +0x4C` store at `0xD184FC`. Original-byte Unicorn execution of the first five instructions with six fixture combinations confirmed the entry `r0` to `r4` transfer. Original component-cache call sites prepare `r0=r4`, `r1` from distinct literal/GOT loads, then call common `0x6A3B5C` and store returned `r0` into `AIHP/cess/fdis` fields. This is **not a full CFG, resolved component type, live GRais.this pointer, actual Unity lookup, phone result, or E4 injection**. The common target remains unnamed in the selected function catalog. Next: exact-original relocation-aware replay of all three argument-setup/call/store blocks and metadata type identity, then per-spawn epoch/callback ownership before designing any reversible E4 hook. The E3 payload and original APK remain unchanged.

## E4 original GRais.Start argument/GOT replay (2026-10-24)

The original 18 ARM32 instructions at `0xD184B8..0xD18500` now execute under Unicorn using the **hash-matched original ELF**, genuine PT_LOAD mappings and R_ARM_RELATIVE relocations, with synthetic type-pointer cells and mocked calls at `0x6A3B5C`. Three PC-relative literal RVAs `0xD185E4/E8/EC` resolve to **three distinct GOT slot RVAs `0xFFEE70/74/78`**. Original `r0=r4` receiver, three distinct synthetic `r1` type pointers, call returns and `GRais.AIHP/cess/fdis` field writes were validated across six host cases and two load biases. GitHub Actions run 40082561168 passed (14 new synthetic refusal tests and 6 original ARM replay cases). See `knowledge-system/experiments/TEAM_GRAIS_CACHE_ARGS_E4_REPLAY.md`.

**Boundary:** these are emulator fixtures; actual IL2CPP type identities and `0x6A3B5C` semantics are not proven, nor is runtime `GRais.this`, replacement lifecycle, E4 injection or Android gameplay. Do not treat the mock's nonnull returns as proof of live component availability. Next resolve the three GOT-backed type cells and the callee contract before choosing a reversible E4 hook.

## E4 GOT relocation and shared callee audit (2026-10-24)

The 18-instruction original GRais.Start replay verified three distinct GOT slot RVAs (0xFFEE70, 0xFFEE74, 0xFFEE78) under mocked type-pointer fixtures. A new **read-only exact-build ELF32 ARM relocation inspector** follows the original SHT_REL/SHT_RELA entries for those slots, records loader-relative native target-cell candidates and an exact hash of the common callee 0x6A3B5C prefix. It refuses unknown original native hashes and malformed/duplicate watched relocations. Fourteen synthetic ELF refusal/positive tests passed locally; original-ELF CI remains separately gated. See `knowledge-system/experiments/TEAM_GRAIS_GOT_RELOC_E4_AUDIT.md`.

Neither an R_ARM_RELATIVE relocation nor a native pointer-cell address proves the managed type identity, a Unity GetComponent method, actual runtime instance ownership, sensor freshness, or Android gameplay. **Do not inject E4 yet.** Next: resolve native type-cell initialization/metadata registration and common callee control flow; then establish per-spawn epoch and fdis callback ownership. Preserve E3 unchanged and require a complete signed APK and phone observation for acceptance.

### E4 exact MethodRef relocation result — 2026-10-24

Original-native GitHub Actions [run 40086435881](https://github.com/despairarc000/cfmobileoffline/actions/runs/40086435881) passed. Each original GOT slot `0xFFEE70/74/78` has `R_ARM_RELATIVE` (symbol 0), pointing respectively to file-backed cells `0xFD42E4/0xFD43A4/0xFD43C0`. Their original words are `0xC0007699/0xC00076FB/0xC0007709`, which decode under metadata v27 as **unresolved MethodRef** indices `0x3B4C/0x3B7D/0x3B84` (usage tag 6, low bit 1), **not TypeInfo**. Earlier synthetic `TYPE_FIXTURES` names do not establish the actual r1 argument kind. A plausible generic MethodInfo/typed GetComponent pattern remains a hypothesis until these MethodRef indices and callee `0x6A3B5C` are resolved. Strict original-token CI checks were added. Do not inject E4 until method identity, spawn lifetime and callbacks are mapped; E3 remains Android-unaccepted.


## E4 MethodRef/MethodSpec evidence gate (2026-10-24)

The three `GRais.Start` component-cache arguments have original unresolved v27 `MethodRef` tokens with source indices `0x3B4C`, `0x3B7D`, `0x3B84`, confirmed by exact-original ELF relocation/word CI. Public IL2CPP lookup code indicates `MethodRef` indices address `Il2CppMetadataRegistration.methodSpecs` (`Il2CppMethodSpec` records), **not** the separate `genericMethodTable`. The game's actual metadata registration pointer, MethodSpec rows, managed method definitions and generic instantiation types remain **unverified**.

A new exact-native-hash read-only structural scanner and synthetic tests live in `knowledge-system/evidence/diagnostics/audit_grais_methodspec_e4.py` and `implementation/tests/test_grais_methodspec_e4.py`. Initial original-ELF CI found six **ambiguous, suspicious** structural candidates; do not use those RVAs for injection. A conservative count filter was added to reduce address-like false positives. Read `knowledge-system/experiments/TEAM_GRAIS_METHODSPEC_E4_CANDIDATES.md` for provenance and limits.

**No E4 native hook until** the original metadata registration callsite is mapped, the MethodSpec indices are resolved against authentic metadata and generic instantiations, and TD/GRais/fdis sensor instance lifetime across death/respawn is verified. E3 host packaging does not substitute for a phone acceptance test.


## E4 optional metadataUsages registration-layout gate — 2026-10-24

The read-only eight-pair metadata-registration heuristic previously required positive `metadataUsagesCount`. Published IL2CPP layouts permit an empty final metadata-usages table with a NULL pointer. The scanner now models that case without weakening exact-original native SHA, MethodSpec bounds or non-NULL pointer checks. This corrects a diagnostic false-negative condition only; it does **not** establish registration identity, `GetComponent<T>`, runtime pointer ownership, or gameplay. Inspect fresh original-ELF CI, then independently anchor the real registration through the native initialization call chain. E3 phone acceptance remains pending.


**Run 11 original-ELF verification:** GitHub Actions run 40094759527 passed exact-original SHA and 21/21 MethodSpec synthetic tests. The corrected scanner reports one coherent *candidate* metadata registration RVA `0xF92FD4`, `methodSpecs` at `0xE97478`, with watched MethodRefs all mapping to method definition index 20570 and distinct method instantiations 1066/1100/1107. This is static structural evidence, not a proven registration callsite, managed method name or runtime component identity. Next independently trace the initialization call chain and parse hash-matched metadata; do not inject E4 from this heuristic alone.

## E4 original metadata-registration pointer-reference gate — 2026-10-24

The exact-original native MethodSpec structural candidate at `0xF92FD4` is still **not callsite-confirmed**. A new read-only ELF32 ARM relocation-reference diagnostic `audit_grais_registration_refs_e4.py` checks whether genuine `R_ARM_RELATIVE` pointer relocations target that candidate, separately reports raw coincidental word matches, and refuses an unexpected original SHA, candidate layout, or MethodSpec row values. Thirteen synthetic refusal/positive tests and original-ELF GitHub Actions verification are integrated in the existing E4 workflow. See `knowledge-system/experiments/TEAM_GRAIS_REGISTRATION_REFS_E4.md`; inspect the actual CI result before claiming a positive pointer xref. A relocation xref alone cannot prove `il2cpp_codegen_register` callsite, method identity or component types. No E4 hook, E3 payload edit, APK or phone acceptance. Next: follow original ARM code loading any pointer to the registration argument at the actual initialization call; then resolve MethodSpecs against hash-matched metadata and map respawn ownership.


**Run 12 original-ELF result:** [CI 40098319051](https://github.com/despairarc000/cfmobileoffline/actions/runs/40098319051) **SUCCESS**: 13/13 new tests and exact-native audit. The ELF contains a single `R_ARM_RELATIVE` (symbol 0) slot at `0xFFE588` with original addend `0xF92FD4`; the same address is the only aligned raw-word match. This independently corroborates that the structural registration candidate is referenced by native relocation data, but does **not** prove the runtime registration call uses it. Next trace the original ARM initialization loads/callsite from this slot; do not patch E4 yet.


## E4 original registration-slot A32 load-xref gate (2026-10-24)

The exact-original native relocation `0xFFE588 -> 0xF92FD4` is confirmed-static from prior CI. A new read-only, SHA-pinned executable A32 adjacent literal/indexed-load scanner and 14 synthetic tests narrow possible consumers; **its original-ELF scan remains pending**. It does not establish a reachable registration initialization call or `il2cpp_codegen_register` argument provenance. See `knowledge-system/experiments/TEAM_GRAIS_REGISTRATION_LOADS_E4.md`. E4 remains unpatched, E3 unchanged and on-phone acceptance pending.


**E4 Run 13 CI result:** [40102748392](https://github.com/despairarc000/cfmobileoffline/actions/runs/40102748392) SUCCESS: new synthetic 14/14, exact-original native SHA/relocation gates PASS, **zero** adjacent simple A32 slot-load candidates. This excludes only that narrow addressing syntax, not registration use. Next inspect nonadjacent, Thumb and other GOT/PC-relative forms with instruction-boundary and CFG checks before any hook.


## E4 registration-slot PIC ARM32 xref gate (2026-10-24)

The previous exact-native scan found zero **adjacent A32 literal/indexed** xrefs of the confirmed relocation slot `0xFFE588` (CI 40102748392). A second strictly read-only scanner now checks the distinct contiguous A32 PIC sequence `LDR literal -> ADD PC -> LDR [base]`, including signed displacements and conservative refusal tests. The exact-native hash/relocation gates remain mandatory. A syntactic candidate is not a reachable IL2CPP registration callsite. CI original-ELF results are pending; E4 is not injected, E3 and complete APK packaging are unchanged, and Android acceptance is still absent. See `knowledge-system/experiments/TEAM_GRAIS_REGISTRATION_LOADS_E4.md`.


**Verified exact-original follow-up (2026-10-24):** [GitHub Actions run 40107179881](https://github.com/despairarc000/cfmobileoffline/actions/runs/40107179881), job 120911182993, completed **SUCCESS** on the branch. All **28/28** registration-load synthetic tests passed (14 prior + 14 new). The original-native SHA and registration relocation/addend gates passed. Both A32 scans returned **zero** syntactic candidates: adjacent indexed 0 and contiguous PIC LDR/ADD/base-LDR 0, both `reported=[]`, `truncated=false`. This excludes only these two exact instruction patterns, not noncontiguous A32, Thumb, GOT-base variants or registration use. No native game hook, signed APK or phone test. **Next bounded task:** inspect a wider noncontiguous ARM/Thumb initialization sequence with real instruction-boundary and CFG checks before attributing `0xFFE588` to any registration callee.

## E4 ELF32 dynamic initialization root gate — 2026-10-25

The two narrow A32 registration-slot load patterns returned zero candidates in exact-original CI 40107179881. Rather than infer that `0xFFE588` is unused or scan arbitrary words as reachable code, a new read-only `audit_grais_init_roots_e4.py` inventories loader-declared `DT_INIT` and `DT_INIT_ARRAY` roots, ARM/Thumb low-bit mode hints and relocation provenance under the exact original native SHA. Fifteen synthetic/refusal tests passed locally; original-ELF CI root addresses are pending. See `knowledge-system/experiments/TEAM_GRAIS_INIT_ROOTS_E4.md`. **Next:** inspect actual original root addresses, then disassemble a bounded, mode-aware CFG from a justified root toward the registration-slot read and call. A dynamic root alone does not prove an IL2CPP registration call, managed method identity, or E4 runtime hook. E3 remains host-only/packaged without phone acceptance.

**Run 15 exact-original verification:** [GitHub Actions 40111785536](https://github.com/despairarc000/cfmobileoffline/actions/runs/40111785536) **SUCCESS**, 15/15 new synthetic tests and native SHA guard PASS. ELF `DT_INIT` absent; `DT_INIT_ARRAY` has nine relocated, file-backed executable roots at `0x109064,0x109480,0x109520,0x109B94,0x109CD8,0x109DE8,0x109E88` (ARM) and `0x109FD8,0x10A010` (Thumb). All nine pointer slots `0xF95ED0..0xF95EF0` have `R_ARM_RELATIVE` relocations. This confirms initializer entry pointers, **not** registration callsite reachability. See `knowledge-system/experiments/TEAM_GRAIS_INIT_ROOTS_E4.md`. Next: bounded mode-aware ARM/Thumb CFG and register provenance from these roots to the registration pointer slot `0xFFE588`; do not inject E4 or claim gameplay acceptance.

## E4 bounded mode-aware initializer prefixes — 2026-10-25

The prior exact-original DT_INIT_ARRAY inventory confirms seven A32 and two Thumb roots. A new exact-native-SHA-gated, read-only Capstone disassembler records up to 64 contiguous instructions/256 bytes per root, direct and indirect call sites, and branch boundaries, with separate synthetic A32/T32/refusal tests and CI. See `knowledge-system/experiments/TEAM_GRAIS_INIT_PREFIXES_E4.md`. This is **not a CFG or registration argument proof**: no branch successor/callee traversal, managed identity, E4 injection, APK modification or phone acceptance. Inspect exact-original CI before claiming decoded targets. Next follow one justified direct initializer call edge, verify reachable slot `0xFFE588` load and register flow into the registration callee. E3 remains host-only/packaged without device acceptance.

## E4 explicit target-memory invalidation gate (2026-10-25)

The initial host-only native API `cf_team_sensor_invalidate(state, epoch, expected_sequence, target_id)` cleared copied target memory on a **positively established owner event**, not on cached `fdis` flags or an empty/failed scan. **This initial completed-scan token contract is superseded below.** It refused stale callbacks using bot generation, current scan sequence and target identity; it preserves scan replay protection. Strict C11 host regression, ASan/UBSan and freestanding ARM32 object compilation passed locally on exact source blobs. See `knowledge-system/experiments/TEAM_SENSOR_FRESHNESS_E4_HOST.md`. This is not a Unity death callback, IL2CPP hook, E4 APK patch or Android acceptance. No evidence yet maps a reliable target identity/callback across Shanxi respawns; do not connect the API until the original owner and ABI are proven. E3 is unchanged and host-only/packaged without phone acceptance.

## E4 accepted-sample invalidation token correction (2026-10-25)

**Host-policy correction, not a game hook:** After an accepted target sample, a subsequent empty/missed `fdis` scan advances `last_sequence` while preserving last-known memory. The initial invalidation API required the latest completed-scan sequence, so an owner event carrying the original acceptance token would be rejected after the miss. The native C policy now stores `accepted_sequence` independently and requires `expected_accepted_sequence` with matching epoch and target ID; newer acceptance of even the same target refuses an old event. Invalidating memory does not roll back completed-scan replay ordering. The C struct/API changed before integration; there is no IL2CPP layout dependency yet. Exact-source local C11 host tests **3/3 PASS**, ARM32 freestanding compile and ASan/UBSan harness PASS; GitHub Actions/original ELF/phone tests not claimed. See `knowledge-system/experiments/TEAM_SENSOR_FRESHNESS_E4_HOST.md`. Next establish authoritative TD/GRais death/despawn callback, stable per-spawn target ID and capture timing in the exact original ARM/metadata before any E4 injection. Original build hashes, E3 and APK packaging unchanged.

## E4 TD/AIHP respawn owner static gate (2026-10-25)

The read-only `audit_team_respawn_owner_e4.py` now guards six exact recovered-catalog direct edges across `AIHP.Update`, `AIHP.<s1>d__19.MoveNext`, and `TD.grup/blup -> grss/blss`, plus relevant generated ID, owner, `jm`, and GRais helper fields. Nine synthetic host refusal tests passed locally; a separate check of the connected original catalog found all six edges. See `knowledge-system/experiments/TEAM_RESPAWN_OWNER_E4_CATALOG_GATE.md`. This establishes a **static candidate death/replacement route only**. No original ARM execution or Unity Destroy ordering is proven by this gate, and the original target's stable identity/epoch and an authoritative cross-target invalidation callback remain unknown.

Before integrating the native C `cf_team_sensor_invalidate` policy into IL2CPP, replay the exact original `AIHP.Update 0x77DF24` and `AIHP.s1.MoveNext 0x59E3B8` paths through the `TD.jm=false` GR/BL replacement calls with hash-pinned ARM instructions and mocked Unity boundaries; identify ID capture, destroy/recreate order, and old/new `fdis` owner lifetimes. Do not infer callback execution from catalog edges. No E4 patch/APK/phone acceptance; E3 remains host-tested and packaged without phone acceptance.

## E4 original AIHP/TD ARM32 direct-callsite gate (2026-10-25)

Added a build-hash-pinned read-only A32 BL/BLX immediate callsite decoder for six recovered AIHP/TD death/replacement edges. It cross-checks the original ELF32 executable PT_LOAD bytes with the recovered native/metadata catalog and refuses mismatched decoded targets or unexpected instruction forms. Ten synthetic instruction/refusal tests and Python compilation passed locally on exact pushed source blobs; **no original ELF callsite decode or CI success is claimed**. See `knowledge-system/experiments/TEAM_RESPAWN_CALLSITES_E4_ARM_GATE.md`. The decoder cannot establish branch reachability, `TD.jm=false`, original ID argument provenance, Destroy/recreate order or a stable cross-spawn target identity. Run the original-byte audit before a bounded Unicorn death/respawn path replay. E4 remains unintegrated; E3 remains host-tested and APK-packaged without phone acceptance.
