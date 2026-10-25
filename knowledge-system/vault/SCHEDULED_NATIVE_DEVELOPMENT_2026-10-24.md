# Hourly native development — branch handoff (2026-10-24)

Status: **planning/review checkpoint**, not a new gameplay patch or Android acceptance. Source branch: `version3/implementation3`. Working branch: `work/hourly-native-development-2026-10-24`. Draft PR target: `version3/implementation3` only; do not merge automatically, and never merge branch-specific implementation into `main`.

## Why this baseline

The repository contains multiple diverged histories. `feat/roam-radius-recovery-experiment` is more extensive in portable Python/Termux navigation work, but `version3/implementation3` is the more developed **native Unity IL2CPP** integration line. It has exact-build ARM32 patch specifications, host instruction replay, complete APK rebuilding/signing validation, and E1/E1D/E2/E3 records. Both lines' work is valuable; do not collapse their histories or describe portable tests as phone gameplay. Helper PR #19/#20 research already appears integrated in Version 3; re-read their integration review before repeating work.

## Authenticated baseline and bounded evidence

- Original Unity Android package is a locally held complete APK. It is **not** a conventional source-code project, and a standalone .so is not a valid installation deliverable.
- Original APK SHA-256: `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`.
- Original `lib/armeabi-v7a/libil2cpp.so` SHA-256: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`.
- Original metadata SHA-256: `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`.
- Read `AGENTS.md`, `IDEA_PLAN.md`, `TECHNICAL_PLAN.md`, `knowledge-system/README.md`, `knowledge-system/icm/ROUTES.json`, and scoped instructions before edits.
- Do not confuse `grAI`, `GRai`, `GRais`. The reported Shanxi, two-team, respawning match statically points to TD/`GRais`, while older E1/E1D/E2 work targeted `grAI`; live installed-build and controller verification remains missing.
- E3: native TD/`GRais` GR-only knife/chase/visible-offset-hop diagnostic is implemented, host-verified and packaged. **Not installed/gameplay-accepted**. This is not knife damage, robust LOS freshness, full weapon switching or adaptive bot AI.
- A follow-up original ARM replay identified stale `fdis` visibility flags after an empty array and pending waypoint coroutine writers. E3 still depends on those flags; do not represent its target gating as fresh LOS.

## Highest-value next development gates

1. **Verify current reality:** reread latest branch commits/PRs and evidence; check whether any newer host/phone result supersedes this record. Rebase/reconcile deliberately instead of overwriting others' work.
2. **Fix evidence/control contract before expanding gameplay:** map TD/`GRais` sensor freshness, canceled/expired target handling, stale `s1` waits, and authoritative original movement/weapon/coroutine writers; audit smallest possible change against raw original ARM and metadata.
3. **Make bounded regression tests:** original-byte replay and host register/ABI, loader/ELF guard, exact input/output hash, revert/rollback, failure injection and state cleanup. Label fixture/mock boundaries honestly.
4. **Implement the smallest reversible next candidate** only after mapping target/controller, selecting an independently testable behavior, and writing falsifiers and phone acceptance conditions. Prioritize reliable behavior over flashy features.
5. **Device dependency:** ask for a phone result only when required. No claim of installed APK, live LOS, animation, melee damage, or real Android success without matching signed APK and observed results.

## Scheduled iteration protocol

Every run should:
1. Inspect latest `work/hourly-native-development-2026-10-24` and `version3/implementation3`, open PRs, scoped AGENTS, routed evidence and last completed work. Avoid duplicating a previous run or parallel PR.
2. Pick **one small meaningful** unfinished task. If the previous task is awaiting device evidence, do unrelated safe static research or automated host validation; never fabricate acceptance.
3. Make actual repository changes when safe and tools permit: edit an appropriate research/test/implementation file on the working branch, use build/hash guards, and maintain knowledge/vault evidence with confidence labels. Never change immutable `source-evidence/raw/`.
4. Run available checks using suitable tools. If execution or original local APK is unavailable, be explicit and do not mark checks passed. Never download or commit the ~1 GB APK, compiled vendor binary, generated assets, signing keys, tokens or private phone logs.
5. Keep **one draft PR** from this working branch to `version3/implementation3`, updating that PR as work progresses. No automatic merge. Preserve `main` as clean documentation backup.
6. Report the concrete change, source branch/commit, test evidence, blockers, and next bounded task. If no safe/code-backed change is possible, report why rather than inventing an advance.

## Important handoff references

- `knowledge-system/findings/OFFLINE_AI_CONTROLLER_ROUTING.md`
- `knowledge-system/findings/TEAM_PERCEPTION_AND_ASYNC_OWNERS.md`
- `knowledge-system/experiments/TEAM_MELEE_CHASE_E3_RESULTS.md`
- `knowledge-system/vault/PR19_PR20_INTEGRATION_REVIEW_2026-10-20.md`
- `implementation/native/README.md`
- `implementation/termux/README.md`

Verification status of **this** commit: documentation-only; no native bytes, APK, device or host test outcome changed.

## Run 1 checkpoint — 2026-10-24

Added a standalone **native C E4 sensor freshness policy** and C/Python host tests. Host 2/2 unittest wrapper PASS; compiled freestanding ARM32 ELF object; separate ASan/UBSan C harness PASS. See `knowledge-system/experiments/TEAM_SENSOR_FRESHNESS_E4_HOST.md`. **Not yet an IL2CPP hook, native payload, signed APK or Android success.** Existing E3 bytes/spec untouched. Next bounded task: map a trustworthy per-completed-scan acceptance signal and lifecycle reset hook in original `fdis.cha/Updates` and TD/GRais, then create original-ARM host replay for those seams before attempting an E4 payload.

## Run 2 checkpoint — 2026-10-24

**New code:** `knowledge-system/evidence/diagnostics/audit_fdis_e4_seams.py` (read-only, original-byte SHA and ARM branch gate) and `implementation/tests/test_fdis_e4_seams.py` (six tamper/CFG/refusal tests). **New evidence:** `knowledge-system/experiments/TEAM_FDIS_E4_SEAMS.md`, indexed/routed.

Exact original ARM excerpt identifies `fdis.cha` return RVAs `0x9FDA34` (no acceptance, including empty array), `0x9FDA70` (bot acceptance), `0x9FDA84` (player acceptance); `fdis.Updates` tail-calls `cha`. The empty-array path bypasses the per-failed-iteration flag clear at `0x9FDA10`. This supports a future path-based completion signal without trusting cached `se/pl/sde`, but **does not yet supply target position, epoch, timestamp, runtime identity, or a safe ABI hook**.

Host validation: six Python tests passed on a locally reconstructed fixture with exact 316+440 original instruction bytes and matching recorded SHA-256; actual repository excerpt instruction structure/branches separately checked via connector. CI/original full-ELF replay, Android install and gameplay were **not** run this turn. E3 unchanged. Next bounded task: instrument the existing read-only original-ELF Unicorn `replay_team_perception_lifecycle.py` to record the three exit sites and verify one event per `cha` call for empty/miss/bot/player cases at both load biases, then establish GRais/fdis lifecycle and safe position capture before any E4 patch.

## Run 3 checkpoint — 2026-10-24

**New code:** `knowledge-system/evidence/diagnostics/fdis_e4_scan_trace.py` records one explicit `fdis.cha` return event per scan without inferring acceptance from stale `se/pl/sde`. Updated `replay_team_perception_lifecycle.py` to observe original return RVAs, assert one event for each of fourteen fixture scenarios at two load biases, and report exit kind/RVA; no native game bytes changed. Added ten pure/repository-linkage tests and a read-only GitHub Actions workflow pinned to the original native SHA.

**Actually executed locally:** 8/8 pure recorder behavior tests PASS. Two repository-dependent tests, complete original-ELF Unicorn replay, and CI success **not verified** here (no full checkout, original ELF or available Unicorn package). Evidence: `knowledge-system/experiments/TEAM_FDIS_E4_REPLAY_TRACE.md`. Existing E3 remains unmodified and Android-unaccepted. **Next:** inspect GitHub Actions/original ELF replay; fix any actual failures without relaxing byte/hash guards; then map `fdis` owner/spawn epochs and accepted target position before an E4 IL2CPP hook.


## Run 5 checkpoint — 2026-10-24

**New native reverse-engineering code:** `knowledge-system/evidence/diagnostics/probe_grais_start_e4.py` parses exact-build original ARM32 ELF32/PT_LOAD and decodes bounded A32 field-write candidates in `GRais.Start` (RVA `0xD17F88..0xD185FC`). `implementation/tests/test_grais_start_e4.py` has 12 synthetic/refusal cases. Added the probe and tests to the existing E4 CI, and routed/indexed the new report `knowledge-system/experiments/TEAM_GRAIS_START_E4_PROBE.md`. No patch/APK/phone change.

**Actual verification:** local synthetic tests 12/12 PASS; GitHub Actions run [40070452976](https://github.com/despairarc000/cfmobileoffline/actions/runs/40070452976) job 120802554442 **success**, with exact original ELF hash, new probe 12/12, owner audit 15/15, E4 seam/recorder 16/16, and original ARM Unicorn perception/iterator 32/32. The probe found one `GRais.fdis +0x4C` direct A32 store at **`0xD184FC` (`e584004c`)**, preceded by `BL 0x6A3B5C` at `0xD184F8`. Nearby `AIHP +0x50` and `cess +0x48` stores are `0xD184CC` and `0xD184E4`. This is confirmed-static instruction evidence, not runtime pointer equality or verified Unity component identity.

**Next bounded task:** original-byte Unicorn replay of the `GRais.Start` component-cache call/store sequence with mocked return values and AAPCS/VFP preservation, two load biases, null/failure cases, and verified `r4` origin; then investigate spawn epoch and callback ownership before any E4 native injection. E3 phone acceptance and E4 signed APK remain pending.

## Run 6 checkpoint — 2026-10-24

**New original-byte executable ARM32 gate:** `knowledge-system/evidence/diagnostics/replay_grais_start_cache_e4.py` executes three exact original `GRais.Start` BL/STR instruction pairs (`AIHP +0x50`, `cess +0x48`, `fdis +0x4C`) under Unicorn with mocked return at original shared target `0x6A3B5C`. It refuses unknown full-ELF SHA and unexpected instruction/field/BL target changes; verifies exactly one field write, unchanged other object bytes, BL/LR/resume/SP and callee-saved GPR/VFP state at biases 0 and `0x40000000`, for null and two non-null fixture pointers. **This is only two instructions per case**; fixture `r4` is not a proven runtime `GRais.this`.

**New tests/docs:** `implementation/tests/test_grais_start_cache_e4.py` (eight refusal tests), CI workflow gate, `knowledge-system/experiments/TEAM_GRAIS_START_E4_CACHE_REPLAY.md`, ICM route, vault index and technical plan addendum. No patch/APK, original bytes or E3 candidate modified.

**Actually verified:** local 8/8 synthetic tests against a temporary import shim and Python compilation PASS; GitHub Actions [run 40074672277](https://github.com/despairarc000/cfmobileoffline/actions/runs/40074672277), job 120815379987 **success** on exact original ELF: new 8/8 pure tests and **18/18 original-byte Unicorn pair scenarios**, plus previous 12/12 static probe, 15/15 owner, 16/16 seam/recorder and 32/32 perception/iterator tests. Original call target behavior was **mocked**; no full Start/Unity pointer/device verification.

**Next bounded task:** independently establish `r4` provenance from the original `GRais.Start` prologue and intervening writers, resolve original `0x6A3B5C` managed method/argument setup, and replay a larger initialization path with null/failure branches. Then map `fdis` per-spawn epoch/callback ownership. Do not implement a game hook until those gates are satisfied; E3 phone acceptance remains pending.


## Run 7 checkpoint — 2026-10-24

**New original-native tooling:** `audit_grais_r4_provenance_e4.py` (conservative read-only linear A32 r4 writer/argument-context audit), `replay_grais_entry_r4_e4.py` (first five authentic `GRais.Start` instructions in Unicorn), 14+5 synthetic refusal tests, and CI wiring. **Exact original result:** `0xD17F98: MOV r4,r0` precedes first `BL` `0xD17FB4`; zero conservative linear r4 writers through `0xD184FC`. The three cache calls each prepare `r0=r4`, a separately loaded `r1`, call `0x6A3B5C`, and store returned `r0`. The shared target has no selected-catalog symbol; managed identity remains unverified.

**Actual GitHub Actions evidence:** [run 40078355630](https://github.com/despairarc000/cfmobileoffline/actions/runs/40078355630) **success** for the exact original static audit and 14 new synthetic tests; [run 40078476337](https://github.com/despairarc000/cfmobileoffline/actions/runs/40078476337) **success** for five new synthetic entry refusal tests and six original-byte Unicorn prologue cases (two load biases × three entry pointers), plus prior E4 gates. Local container lacked the original native and Unicorn, so local full-ELF execution was not claimed. Read `knowledge-system/experiments/TEAM_GRAIS_R4_E4_PROVENANCE.md`. **Next:** replay the original three complete metadata argument-setup/call/store sequences and resolve the common lookup target; then per-spawn callback/epoch ownership. E4 not injected; no new APK; E3/phone unchanged.

## Run 8 checkpoint — 2026-10-24

**New executable original ARM32 development:** `knowledge-system/evidence/diagnostics/replay_grais_cache_args_e4.py`, `implementation/tests/test_grais_cache_args_e4.py` and E4 workflow integration. Exact original 18 A32 instructions at `0xD184B8..0xD18500` were executed with relocated original PT_LOAD and synthetic type-cell values; three mocked calls at `0x6A3B5C` and writes to `GRais.AIHP/cess/fdis` were verified. Distinct original GOT slot RVAs `0xFFEE70/74/78` resolved from original PC-relative literals. GitHub Actions [run 40082561168](https://github.com/despairarc000/cfmobileoffline/actions/runs/40082561168) **SUCCESS**: 14/14 new synthetic tests and 6/6 original ARM host scenarios, with existing E4/fdis replay gates passing. Details and limitations: `knowledge-system/experiments/TEAM_GRAIS_CACHE_ARGS_E4_REPLAY.md`.

**No real type identity or callee method identity established:** the emulator substitutes distinct type-pointer fixtures, and the shared lookup target is mocked. No E4 native injection, new signed APK or phone acceptance; E3 unchanged. Next investigate original GOT relocation targets and independently resolve managed component types/callee contract, then map death/respawn lifetime.

## Run 9 checkpoint — 2026-10-24

**New code:** `knowledge-system/evidence/diagnostics/audit_grais_got_reloc_e4.py` independently parses exact-build ARM ELF relocation entries at original GRais.Start GOT slots 0xFFEE70/74/78 and records native pointer-cell candidates and the original shared callee 0x6A3B5C prefix. `implementation/tests/test_grais_got_reloc_e4.py` adds 14 synthetic/refusal cases; the E4 workflow runs both tests and the original-ELF audit. **Executed locally:** 14/14 synthetic tests PASS, Python compilation PASS. Original-ELF CI and real target-cell identities require separate confirmation; see `knowledge-system/experiments/TEAM_GRAIS_GOT_RELOC_E4_AUDIT.md`. No E4 injection, new APK, E3 change or Android acceptance. Next: inspect CI's actual relocation types/cell RVAs and independently map metadata registration and callee behavior before lifecycle and hook design.

### Run 9 exact-native follow-up

[CI run 40086435881](https://github.com/despairarc000/cfmobileoffline/actions/runs/40086435881) **SUCCESS** for 14 synthetic tests plus original-ELF relocation audit. Original GOT slots `0xFFEE70/74/78` each have `R_ARM_RELATIVE` (symbol 0), target file-backed cells `0xFD42E4/0xFD43A4/0xFD43C0`. Original words `0xC0007699/0xC00076FB/0xC0007709` are unresolved **MethodRef** usage tokens (metadata v27) at indices `0x3B4C/0x3B7D/0x3B84`, not TypeInfo. Added token decoder, two more synthetic tests, and strict original-value CI guards; [run 40086586352](https://github.com/despairarc000/cfmobileoffline/actions/runs/40086586352), job 120850670842, **SUCCESS**, with 16/16 synthetic tests and exact-original token assertions. The previous `TYPE_FIXTURES` are mock r1 pointers, not evidence of type identity. Next independently map the three MethodRef indices to generic methods, then audit the common callee and lifecycle. No APK/phone change.


## Run 10 checkpoint — 2026-10-24

**New code:** `knowledge-system/evidence/diagnostics/audit_grais_methodspec_e4.py` (exact-native-SHA, bounded read-only ELF32 `Il2CppMetadataRegistration` candidate scan) and `implementation/tests/test_grais_methodspec_e4.py` (16 synthetic positive/refusal tests). Added the stage to `.github/workflows/e4-readonly-replay.yml` and routed evidence in `knowledge-system/experiments/TEAM_GRAIS_METHODSPEC_E4_CANDIDATES.md`.

**New technical distinction:** IL2CPP v27 `MethodRef` source indices `0x3B4C/0x3B7D/0x3B84` are candidate **`methodSpecs` table indices**, not indices into the separate `genericMethodTable`. This mapping is based on public IL2CPP structure/lookup code and still needs the game's actual registration RVA, metadata method definitions and generic instantiation resolution. The scanner reports candidates, not verified managed identities. Zero/ambiguous candidates are unresolved, not proof of absence.

**Actually executed locally:** 16/16 synthetic tests PASS with a minimal local copy of the existing ELF mapping helper; original-ELF CI status must be checked. No original binary/metadata, E3 payload, E4 game hook, signed APK or phone behavior changed. Next: inspect original-ELF candidate report; independently prove registration callsite, method-definition identity and generic instantiation types before E4 injection.

**Run 10 follow-up:** Exact-original GitHub Actions run [40090564668](https://github.com/despairarc000/cfmobileoffline/actions/runs/40090564668) succeeded and found **six unconfirmed structural candidates** with suspicious address-like counts (e.g., 1,486,256/1,941,528). Do **not** treat them as metadata registrations. A stricter <=250,000 leading-count filter and sixteenth refusal test were added; check the later CI candidate count before proceeding. Runtime/managed identity remains unresolved.

**Run 10 verified CI conclusion:** [run 40090687794](https://github.com/despairarc000/cfmobileoffline/actions/runs/40090687794) **SUCCESS**, 16/16 MethodSpec synthetic tests passed; strict original-ELF scanner found **0 candidates**, not truncated. Prior six loose matches were spurious/ambiguous. Next run should locate the **actual metadata registration pointer from the native initialization call chain or trustworthy generated mapping**, not lower guards to force a match. No managed component identity, E4 hook or Android result has been established.


## Run 11 checkpoint — 2026-10-24

**One bounded native-evidence tooling correction:** `audit_grais_methodspec_e4.py` now accepts optional zero-count/NULL `metadataUsages`, with five synthetic positive/refusal tests and CI path triggers for the tool. Evidence and confidence: `knowledge-system/experiments/TEAM_GRAIS_METHODSPEC_E4_CANDIDATES.md` Run 11 appendix. The previous verified original scan remains zero strict candidates (run 40090687794) until fresh exact-native CI is inspected. Next: independently trace native metadata-registration initialization pointer, then resolve MethodSpecs against original hash-matched metadata. E3 unchanged, E4 not injected, no APK or device acceptance.


**Run 11 verified exact-original follow-up:** [CI 40094759527](https://github.com/despairarc000/cfmobileoffline/actions/runs/40094759527) SUCCESS, 21/21 MethodSpec synthetic tests PASS, native SHA gate PASS. With zero-count/NULL `metadataUsages` allowed, the exact-original scanner found **one structurally coherent candidate** at `0xF92FD4` (methodSpecs table `0xE97478`, count 15964, genericInsts count 1296, fieldOffsets/typeDefinitionsSizes both 4593, metadataUsages count 0). Three watched MethodRefs share method definition index **20570**, with distinct method-inst indices **1066/1100/1107**. Full evidence: `knowledge-system/experiments/TEAM_GRAIS_METHODSPEC_E4_CANDIDATES.md`. **Not independently callsite-confirmed.** Next: original native registration init-chain xref to `0xF92FD4`; resolve method definition and instantiation types from hash-matched metadata; then lifecycle. No E4 injection/APK/phone acceptance.

## Run 12 checkpoint — 2026-10-24

**One bounded read-only original-native tooling increment:** added `knowledge-system/evidence/diagnostics/audit_grais_registration_refs_e4.py`, `implementation/tests/test_grais_registration_refs_e4.py` (13 synthetic cases), a dedicated exact-original E4 CI stage, and `knowledge-system/experiments/TEAM_GRAIS_REGISTRATION_REFS_E4.md`. The tool verifies exact original native SHA and prior `0xF92FD4` MethodSpec row values before enumerating loader-relative pointer relocations into the candidate. It separately reports raw 32-bit matches without interpreting them as code references. **Original-ELF CI result is pending until explicitly inspected; no callsite or managed identity proof yet.** E3 unchanged; E4 not injected; no APK or Android acceptance. **Next:** inspect original relocation result, then trace the actual initialization call path rather than equating structural matches with a runtime registration.


**Run 12 verified original-ELF follow-up:** [CI 40098319051](https://github.com/despairarc000/cfmobileoffline/actions/runs/40098319051) **SUCCESS** (13/13 new synthetic tests, exact original native SHA and MethodSpec candidate guards). One and only one original `R_ARM_RELATIVE` relocation points to the candidate `0xF92FD4`: pointer slot `0xFFE588`, REL section 9, implicit addend `0xF92FD4`. One raw aligned word match at that same slot, no truncation. **Confirmed-static pointer reference, not registration callsite proof.** Next follow original ARM loads of `0xFFE588` into the actual initialization/registration call; then method-definition 20570 and instantiations 1066/1100/1107. E4 not injected, E3 unchanged, no APK or phone acceptance.


## Run 13 checkpoint — 2026-10-24

**New narrow original-native analysis tooling:** `audit_grais_registration_loads_e4.py` finds adjacent simple executable A32 literal/indexed loads targeting the previously confirmed registration pointer slot `0xFFE588`, with exact original native SHA and relocation/addend guards. `test_grais_registration_loads_e4.py` adds 14 synthetic/refusal cases; the existing E4 CI now runs synthetic and exact-original scan. Evidence: `knowledge-system/experiments/TEAM_GRAIS_REGISTRATION_LOADS_E4.md`; routed/indexed. Local 14/14 synthetic PASS using copied ELF helpers/fixture; **original-ELF CI not yet confirmed at commit time**. This is a syntactic scan, not verified callsite, CFG, managed identity or runtime behavior. No E4 injection, new APK or E3 phone acceptance. **Next:** inspect CI candidate RVAs, then trace reachable native registration argument flow; if zero, inspect nonadjacent/Thumb/alternate loads without loosening guards.


**Run 13 exact-original follow-up:** [CI 40102748392](https://github.com/despairarc000/cfmobileoffline/actions/runs/40102748392) SUCCESS, new synthetic 14/14 PASS, original SHA and registration relocation guards PASS. **0 adjacent A32 literal/indexed load candidates**, no truncation. This is bounded negative evidence for only that syntax, **not** absence of pointer use. Next inspect alternate/nonadjacent/Thumb addressing in original initialization and establish callsite argument provenance; E3/phone and E4 integration unchanged.


## Run 14 checkpoint — 2026-10-24

**Narrow native research/tooling change:** extended `audit_grais_registration_loads_e4.py` with a second bounded original-A32 PIC load pattern (`LDR literal; ADD PC; LDR [base]`) and 14 synthetic/refusal tests in `test_grais_registration_loads_e4.py`, keeping the previous adjacent scan. The exact original native SHA-256 and `0xFFE588 -> 0xF92FD4` relocation/addend guards are unchanged. The E4 GitHub Actions workflow now asserts and prints the separate PIC result. Original-ELF CI and the actual candidate count are **pending** until checked; no full registration callsite/MethodSpec managed identity/phone acceptance is claimed. E3 payload and APK unchanged. **Next:** inspect exact-original PIC scan; if positive, verify instruction boundaries, containing function and r0-r2 flow into the registration callee; if zero, investigate noncontiguous A32 and Thumb paths without relaxing guards.


**Verified exact-original follow-up (2026-10-24):** [GitHub Actions run 40107179881](https://github.com/despairarc000/cfmobileoffline/actions/runs/40107179881), job 120911182993, completed **SUCCESS** on the branch. All **28/28** registration-load synthetic tests passed (14 prior + 14 new). The original-native SHA and registration relocation/addend gates passed. Both A32 scans returned **zero** syntactic candidates: adjacent indexed 0 and contiguous PIC LDR/ADD/base-LDR 0, both `reported=[]`, `truncated=false`. This excludes only these two exact instruction patterns, not noncontiguous A32, Thumb, GOT-base variants or registration use. No native game hook, signed APK or phone test. **Next bounded task:** inspect a wider noncontiguous ARM/Thumb initialization sequence with real instruction-boundary and CFG checks before attributing `0xFFE588` to any registration callee.

## Run 15 checkpoint — 2026-10-25

**One bounded original-native research/tooling increment:** `knowledge-system/evidence/diagnostics/audit_grais_init_roots_e4.py` inventories ELF32 ARM `PT_DYNAMIC` initialization roots (`DT_INIT` and `DT_INIT_ARRAY`) with file-backed `PT_LOAD` pointers, section REL/RELA provenance, ARM/Thumb mode hints and exact original native SHA refusal. `implementation/tests/test_grais_init_roots_e4.py` adds 15 synthetic positive/refusal tests. Existing E4 workflow, ICM route, plan and experiment report were updated; PR #21 remains the single draft PR to `version3/implementation3`.

**Actually verified locally:** 15/15 synthetic unit tests PASS; Python compileall PASS. **Original-native CI result and exact original root addresses are pending**; the local original ELF was unavailable. Do not infer `il2cpp_codegen_register` or code reachability from a dynamic initializer address alone. **Next:** inspect the exact-original init-root inventory, then follow a bounded, mode-aware ARM/Thumb CFG from a loader-declared root to any load of registration slot `0xFFE588`; establish argument provenance before attempting E4 integration. Original APK/native/metadata and E3 payload untouched; E4 not injected, no signed APK, E3 phone acceptance pending.

**Run 15 exact-original verification:** [GitHub Actions 40111785536](https://github.com/despairarc000/cfmobileoffline/actions/runs/40111785536) **SUCCESS**, 15/15 new synthetic tests and native SHA guard PASS. ELF `DT_INIT` absent; `DT_INIT_ARRAY` has nine relocated, file-backed executable roots at `0x109064,0x109480,0x109520,0x109B94,0x109CD8,0x109DE8,0x109E88` (ARM) and `0x109FD8,0x10A010` (Thumb). All nine pointer slots `0xF95ED0..0xF95EF0` have `R_ARM_RELATIVE` relocations. This confirms initializer entry pointers, **not** registration callsite reachability. See `knowledge-system/experiments/TEAM_GRAIS_INIT_ROOTS_E4.md`. Next: bounded mode-aware ARM/Thumb CFG and register provenance from these roots to the registration pointer slot `0xFFE588`; do not inject E4 or claim gameplay acceptance.

## Run 16 checkpoint — 2026-10-25

Added `audit_grais_init_prefixes_e4.py` (Capstone A32/T32 bounded original-ELF initializer prefix disassembly), `test_grais_init_prefixes_e4.py` (synthetic ARM/Thumb/refusal tests), exact-native GitHub Actions gate and `TEAM_GRAIS_INIT_PREFIXES_E4.md` provenance. The original loader-root inventory was already verified in run 40111785536: seven ARM, two Thumb. **This new run's exact-original disassembly and synthetic Capstone tests remain pending CI inspection; local original ELF and Capstone were unavailable.** A linear prefix/call target is not a complete CFG or registration argument flow. E4 unpatched, E3 unchanged, no APK/phone acceptance. Next inspect CI, then trace one justified initializer call edge to the `0xFFE588` registration slot without inventing runtime ownership.

**Run 16 CI inspection:** [Actions 40116604032](https://github.com/despairarc000/cfmobileoffline/actions/runs/40116604032) failed before any job step; retry also failed before runner allocation. `steps=[]`, runner name empty, 0 billable milliseconds. An earlier run on the first code-only commit also failed before workflow edits. Root cause is not exposed by available log/annotation access; do not attribute it to tests, Capstone or billing without evidence. **No new tests or original prefix findings verified.** Keep branch/PR intact; next retry CI after investigating the run annotations or runner availability, then follow a justified original initializer call edge. No E4 injection or E3 phone acceptance.

## Run 17 checkpoint — 2026-10-25

**Narrow E4 native disassembly correctness fix:** Updated `audit_grais_init_prefixes_e4.py` to stop a bounded A32/Thumb linear initializer prefix at a non-call instruction writing PC (including LDR-PC and ADD-PC), rather than risk recording unreachable fall-through BL instructions. Ordinary conditional branch fall-through is still recorded but **not** represented as a complete CFG. Four Capstone-dependent synthetic cases were added in `test_grais_init_prefixes_e4.py`; the experiment record `TEAM_GRAIS_INIT_PREFIXES_E4.md` documents provenance, falsifiers and rollback.

**Verification:** Code and test files committed to the same work branch/draft PR #21. **No Capstone test pass or original-ELF disassembly is claimed:** local environment lacks Capstone and exact original native, and previous GitHub Actions attempts failed before runner allocation. The current new-head workflow result must be checked independently. Do not confuse a GitHub pre-run failure with a Python assertion failure. Exact-build APK/native/metadata hashes remain unchanged; E3 is host-tested/packaged only, E4 not injected, no signed APK or phone acceptance.

**Next:** inspect new-head Actions job and check-run annotations/runner availability; once runnable, verify four PC-write tests and nine original initializer prefixes under pinned Capstone and native SHA guard. Then select one real initialization call edge to trace to registration slot `0xFFE588` without assuming `il2cpp_codegen_register` identity.

## Continuation checkpoint — 2026-10-25, A32 conditional PC writes

**One narrow code correction:** the E4 initializer-prefix disassembler now retains the not-taken fall-through of *conditional A32* PC-writing instructions and records the transfer as an unfollowed branch. Added two synthetic regression tests for `LDRNE PC,[PC]` and `MOVNE PC,LR`; unconditional PC writes still stop. This avoids false-negative fall-through call inventories, but it is **not a CFG**, and Thumb IT-state is not reconstructed. Evidence and falsifiers: `knowledge-system/experiments/TEAM_GRAIS_INIT_PREFIXES_E4.md`.

**Execution status:** code committed on the existing `work/hourly-native-development-2026-10-24` branch / draft PR #21. The preceding head's Actions run `40121248133` failed with `steps=[]` and no allocated runner; no Python/Capstone tests ran. The local container lacks Capstone and the original ELF, and its package installation DNS failed. New-head CI must be checked independently; no original disassembly or Android behavior is claimed. Exact original APK/native/metadata SHA guards and immutable evidence unchanged.

**Next:** recover a runnable CI or Capstone-equipped environment; execute new synthetic tests and nine-root exact-original disassembly. Only then trace a justified initializer edge to relocation slot `0xFFE588`, establish argument provenance, and eventually resolve the managed generic component lookup. Do not patch E4, install a loose library, claim E3 device acceptance, or merge PR #21.


**New-head CI inspection (2026-10-25):** The synthetic-test-triggering commit `e84c933478b995f68bc1d47983870ae44eb3fd35` produced [Actions run 40125669044](https://github.com/despairarc000/cfmobileoffline/actions/runs/40125669044), **failure before any step**. Job `120966425317` reports `runner_id=0`, `runner_name=""`, `steps=[]`, created `2026-10-24T19:31:18Z`, completed `19:31:21Z` UTC. This verifies the persistent runner-allocation blocker, not a code/test failure. The current documentation-only head `988b5952283a59887dc7747b1f82e8bd51108592` has no associated PR-triggered run. All new Capstone tests and exact-original disassembly remain **unexecuted**.

## Continuation checkpoint — 2026-10-25, E4 CI stop-reason contract

**Narrow source/tooling fix:** reconciled `audit_grais_init_prefixes_e4.py` with the `e4-readonly-replay.yml` original-root validator. The scanner emits seven literal stop reasons, including `pc_write_or_indirect_transfer` for a non-call PC writer; the workflow omitted that reason and would have rejected a valid report once runners became available. The workflow now accepts exactly those seven reasons. New dependency-free `implementation/tests/test_grais_init_ci_contract_e4.py` extracts emitted reasons by Python AST and checks the CI whitelist, runs before dependency installation and is included in both workflow path filters.

**Verification boundary:** direct connected-repository source/CI contract comparison matched 7/7. Local isolated-fixture smoke test passed 1/1; deleting the PC-write reason made the test fail as intended. The full repository was not locally checked out; Capstone and the immutable original ELF remain unavailable in this runtime. Recent Actions jobs failed with no runner/steps, so neither real-repository test execution nor original disassembly is claimed. The check-run annotations endpoint was rejected by the connected GitHub fetch API. No source-evidence/raw, original APK/native/metadata, E3 patch, E4 payload or signed APK changed; no device acceptance.

**Next task:** confirm whether the new-head Actions job allocates a runner. If so, verify the new stdlib contract, full pinned-Capstone synthetic tests and nine exact-original ARM/Thumb initializer prefixes; only then trace one justified path to `0xFFE588`. If no runner is allocated, obtain actual GitHub Actions account/runner failure diagnostics without weakening the hash/bytes guards. Keep the same draft PR #21, never auto-merge.

**Post-change CI observation:** [run 40130400386](https://github.com/despairarc000/cfmobileoffline/actions/runs/40130400386) for workflow/test commit `a124f84101dc1d61632b68d4f4355c26c01dba32` ended `failure` before runner allocation. Job `120980702737` has `runner_id=0`, empty runner name and `steps=[]` (created 2026-10-24 20:34:39 UTC, completed 20:34:41 UTC). Thus even the new dependency-free contract test **did not execute in Actions**; the local isolated-fixture result and connector static cross-check are the only new verification. Precise runner refusal reason remains inaccessible. Do not attribute this failure to Capstone, scanner code, or billing without the missing annotations/account diagnostic.

## Continuation — 2026-10-25, Thumb IT-state fail-closed guard

**Code change:** E4's bounded ARM/Thumb original-initializer prefix scanner
now stops at a Thumb IT-family instruction instead of treating subsequent
predicated instructions as unconditional linear fall-through. New stop reason:
`thumb_it_state_not_tracked`. Added two Capstone synthetic cases, a
dependency-free IT mnemonic guard test and CI stop-reason whitelist update.
Source evidence and E3 native payload unchanged; E4 remains unpatched.

**Verification:** isolated local helper tests 2/2 PASS; this is **not**
full repository, Capstone or original-ELF verification. Latest previously
observed Actions head `b9732df8` run 40130482808 failed with zero runner
allocation and no steps. Inspect the new head's Actions result before claiming
tests. Original APK/native/metadata SHA guards preserved. No Android result.

**Next:** obtain actionable Actions runner failure annotations or a
Capstone-equipped environment, run both new synthetic cases and exact-original
nine-root inventory, then trace one evidence-backed initializer call toward
registration pointer slot `0xFFE588`. No merge or phone acceptance claim.


## Continuation — 2026-10-25, A32 conditional callsite provenance

**Narrow E4 source/test increment:** the original initializer-prefix scanner now explicitly tags ARM32 condition-gated call instructions with `conditional_a32_execution`, avoiding the unsupported inference that a decoded `BLNE` must execute. Reused the same pure predicate in conditional PC-write fall-through. Added one dependency-free helper regression and one Capstone-dependent synthetic `BLNE`/unconditional `BL` case. Changes are on the existing `work/hourly-native-development-2026-10-24` branch and PR #21 only; no branch or PR duplication.

**Verification:** isolated reproduction of the helper passed 1/1 locally and compiled, but not the full repository suite. Local Capstone 5.0.5 installation failed (DNS), and no exact original ELF was present. The [latest code-head Actions run 40139240819](https://github.com/despairarc000/cfmobileoffline/actions/runs/40139240819) failed before runner allocation (job 121007246577, no steps), so neither new Capstone test nor original nine-root disassembly ran. The precise Actions refusal reason is still unavailable. Claim level: confirmed code change; original-native/runtime interpretation unverified. See `knowledge-system/experiments/TEAM_GRAIS_INIT_PREFIXES_E4.md`.

**Next bounded task:** recover runnable CI or an environment with pinned Capstone and the exact original ELF; run all pending tests and disassemble the nine roots. Verify conditional callsite flags, then trace a genuine initialization path to registration slot `0xFFE588`. Preserve original SHA/bytes guards and E3 host-only/packaged, not phone-accepted boundary. No E4 injection, new APK, or device acceptance.

## Continuation — 2026-10-25, guarded linear callsite reachability

Added `linear_fallthrough_guarded` provenance to the existing E4 bounded ARM/Thumb initialization scanner. This distinguishes an unconditional BL instruction encountered *after* an earlier conditional branch/PC write from an unconditionally reachable call. Added synthetic Capstone and dependency-free helper tests; only a separately reproduced helper smoke test ran locally (1 method / 9 cases PASS). GitHub Actions runner still did not allocate on run 40139240819 (zero steps, unavailable job logs). No full repository/Capstone/original-ELF verification claimed. See `knowledge-system/experiments/TEAM_GRAIS_INIT_PREFIXES_E4.md`. Next: execute pending tests and exact-original nine-root decoding when runner/environment works, then investigate registration slot `0xFFE588` with verified call/dataflow. Original APK/native/metadata hash guards preserved, E3 host-only and packaged but not phone-accepted; no E4 hook, new APK or merge.

**Post-commit CI status:** code commit `adee2464f888b0a5749092b12223e4e6c7dddae9` is on draft PR #21. Both new-head Actions runs, [push 40143327180](https://github.com/despairarc000/cfmobileoffline/actions/runs/40143327180) and [PR 40143331256](https://github.com/despairarc000/cfmobileoffline/actions/runs/40143331256), failed with zero executed steps. No Capstone tests or original nine-root analysis ran. Next task is to obtain an executable runner or equivalent exact-original, Capstone-equipped environment; run the pending suites before extending any control-flow analysis or E4 native payload. Root cause of Actions refusal still unknown.

## Continuation — 2026-10-25, explicit E4 target invalidation

Implemented `cf_team_sensor_invalidate` as an **allocation-free native C host policy** that refuses mismatched generation, stale scan sequence and wrong target identity before clearing copied target memory. New C/Python harness verifies stale callbacks, repeated invalidation, new accepted scan, respawn reset and two-bot isolation. **Actually executed locally:** 1/1 new Python/C test PASS, sanitizer C run PASS, freestanding ARM32 object compilation PASS. GitHub source blobs match the locally executed files. The E4 workflow now runs sensor tests **before** optional Unicorn/Capstone installs, though GitHub runner allocation is still unresolved and no CI success is claimed for this change. Source evidence, original APK/native/metadata, E3 bytes and signed APK workflow remain untouched. **Next:** map authoritative TD/GRais target-death/despawn callback and stable identity/generation in the original evidence, then resume exact-native Capstone init-root tracing once CI works. No E4 injection or phone acceptance.

## Continuation — 2026-10-25, E4 accepted-sample invalidation token

**Narrow native C fix:** `cf_team_sensor_invalidate` now compares the owner's accepted-sample sequence token rather than the latest completed-scan sequence. `CFTeamSensor.accepted_sequence` survives empty/failed scans, changes on any new acceptance (including same ID), and clears on invalidation without resetting scan replay guards. Updated C/header and regression harness; no original game bytes, E3 or APK change. **Actual local exact-source verification:** 3/3 Python/C host tests PASS, ARM32 freestanding object PASS, ASan/UBSan invalidation harness PASS. GitHub Actions runner and exact original IL2CPP execution are not verified here; E4 remains unintegrated and E3 has no phone acceptance. Provenance/limits: `knowledge-system/experiments/TEAM_SENSOR_FRESHNESS_E4_HOST.md`. **Next:** map original TD/GRais authoritative death/despawn event and stable target identity/acceptance token lifecycle, then replay original ARM callback ordering before integration. Preserve immutable APK/native/metadata SHA guards and draft PR #21.

## Continuation — 2026-10-25, TD/AIHP death/respawn catalog gate

**Narrow E4 tooling increment:** added `audit_team_respawn_owner_e4.py` (read-only, exact native/metadata identity check on the recovered function catalog), nine synthetic refusal tests and early CI gate. The original catalog's six exact direct edges support an AIHP death-processing and `AIHP.s1.MoveNext -> TD.grup/blup -> TD.grss/blss` replacement candidate chain. Generated fields identify AIHP `id/ids`, iterator captured owner/ID, TD `jm`, and GRais `AIHP/fdis/id`. **This does not prove a runtime death callback, cross-spawn target identity, Unity Destroy timing or the `jm` branch execution.** Read `knowledge-system/experiments/TEAM_RESPAWN_OWNER_E4_CATALOG_GATE.md`.

**Actual verification:** locally executed 9/9 synthetic Python tests PASS and py_compile PASS; tested local source Git blob hashes match both committed source files. Separately checked the real 176-class catalog via connected GitHub: six required edges and fields present; source native/metadata identities match recorded exact build. The new Python CLI has **not** been run against the complete catalog or original ELF locally. GitHub Actions result pending; previous runs had zero allocated runner steps. No original APK/native/metadata/E3 change, no E4 hook or new signed APK, no Android acceptance.

**Next:** use the exact original ARM32 `AIHP.Update 0x77DF24` and `AIHP.<s1>d__19.MoveNext 0x59E3B8` to create a build-pinned read-only Unicorn replay of `jm=false` GR/BL replacement ordering and captured IDs (two load biases). Then prove whether a stable per-target identity/generation and acceptance-time token can be conveyed to `cf_team_sensor_invalidate`; do not connect a game hook without that evidence. Maintain this working branch and draft PR #21 only.

## Continuation — 2026-10-25, AIHP/TD exact-original A32 callsite gate

**Narrow native tooling increment:** `audit_team_respawn_callsites_e4.py` now independently checks the six prior catalogued AIHP/TD death/replacement edges against exact-original ARM32 A32 BL/BLX immediate instruction encodings, file-backed executable ELF PT_LOAD and the immutable native SHA-256; original metadata SHA is checked through the existing catalog gate. Added `test_team_respawn_callsites_e4.py`, early synthetic CI step, post-original-hash CI step, routed evidence and technical-plan note. **Actually executed locally:** 10/10 synthetic/refusal tests PASS, both modules py_compile PASS, tested source blob SHA matches GitHub. Original `libil2cpp.so` was unavailable locally, so **no original six-site decode, Unicorn replay, CI success or Android execution is claimed**. See `knowledge-system/experiments/TEAM_RESPAWN_CALLSITES_E4_ARM_GATE.md`.

**Next:** check whether GitHub Actions allocated a runner; execute the exact-original callsite audit, capture six decoded words and any mismatch without weakening guards. Then map the `TD.jm=false` branch and ID capture/destroy/replace ordering in `AIHP.Update 0x77DF24` and `AIHP.s1.MoveNext 0x59E3B8` with original-byte Unicorn replays at biases 0 and 0x40000000. E4 cannot be injected until authoritative identity/generation and callback owner are proven. Preserve original APK/native/metadata, E3, single draft PR #21 and clean main. No APK or phone acceptance.

**Post-commit CI observation:** [PR-triggered run 40158869763](https://github.com/despairarc000/cfmobileoffline/actions/runs/40158869763) completed with failure and its job 121065983053 returned `steps=[]` and no job logs URL. Thus the new original-byte gate and even its 10 synthetic tests **did not execute in GitHub Actions**. This is a pre-step CI execution blocker, not a diagnosed decoder failure. Continue with exact-original verification when a runner is available; do not bypass native SHA or instruction guards.

## Continuation — 2026-10-25, TD/AIHP A32 callsite attribution

One narrow read-only native-audit correction: source method and callsite must occupy the same unique file-backed executable PT_LOAD with in-bounds offsets; a numerically matching BLX Thumb-state transfer cannot pass as an A32 destination edge. Four new synthetic refusal tests and one changed BLX expectation are in the existing suite (14 total). Local reproduced-helper smoke verification: 10/10 PASS; not the complete repository suite or exact original ELF. See knowledge-system/experiments/TEAM_RESPAWN_CALLSITES_E4_ARM_GATE.md for provenance, confidence, falsifiers and rollback.

Next: execute 14/14 regression tests and the six exact-original ARM32 callsites once runner or hash-matched native access is restored, then trace AIHP.s1.MoveNext 0x59E3B8 ID capture, TD.jm=false and destroy/respawn order at two load biases. E4 not integrated; E3 host-tested and APK-packaged only, not phone-accepted. Preserve immutable original APK/native/metadata, clean main, and draft PR #21.

## Continuation — 2026-10-25, exact TD/AIHP respawn method signatures

**Narrow native integration evidence correction:** `audit_team_respawn_owner_e4.py` now rejects declaration substring matches and requires nine exact AIHP/iterator/TD method declarations. This prevents an altered TD.grup/blup three-argument or TD.grss/blss five-argument signature from passing the recovered-catalog gate. Four negative tests added (13 total). Confirmed-static provenance: 9/9 exact strings independently matched the connected repository's original-build catalog blob `067514266643ce88bd1957ca2c3a7a871f59f6b7`. No full Python suite, original six-site A32 audit, Unicorn replay or Android test executed in this run; CI runner allocation remains unconfirmed. See `knowledge-system/experiments/TEAM_RESPAWN_OWNER_E4_CATALOG_GATE.md`.

**Next:** run the 13 owner tests and six exact-original ARM32 callsites, then trace ID/sd/sid capture, TD.jm=false and destroy/respawn ordering in `AIHP.s1.MoveNext 0x59E3B8`. Preserve immutable original hashes, E3 host-only packaged-not-phone-accepted, E4 unintegrated, single draft PR #21 and clean main.


**Post-commit exact-source host verification (2026-10-25):** The two changed Python files were reconstructed locally and independently checked with `git hash-object` against the actual pushed Git blobs: audit `b1dee4221dd1895f2ec291fdcbbd8440b6a2933a`; test `a62fbb142f4af14a5f84307358de94b531afc484`. **13/13 actual committed-source Python unittest cases PASS**, including all four new negative cases; `py_compile` for the auditor PASS. This supersedes the earlier “tests not executed” statement for the *synthetic owner suite only*. The complete original catalog CLI, original ARM32 callsite auditor and Android game have not executed locally. New-head Actions push run [40165721383](https://github.com/despairarc000/cfmobileoffline/actions/runs/40165721383) and PR run [40165724394](https://github.com/despairarc000/cfmobileoffline/actions/runs/40165724394) both failed with `steps=null` before any executed test steps; runner cause remains unconfirmed. No original binary or APK modification.

## Continuation — 2026-10-25, bounded AIHP/TD pre-call instruction context

**One narrow original-native analysis tooling increment:** the existing exact-build A32 six-callsite auditor now captures at most twelve preceding 32-bit instruction words per callsite, stopping at the recovered source-method entry and staying within the same unique file-backed executable PT_LOAD. The report records the start RVA, raw little-endian words and SHA-256 of the pre-call window plus call instruction, explicitly labeled **linear context, not CFG or execution**. Three synthetic regression cases were added (suite now 17). The unchanged CI workflow already watches both changed files and runs the suite and original-ELF audit if a runner is allocated. Source, catalog and original native hash guards are unchanged. See `knowledge-system/experiments/TEAM_RESPAWN_CALLSITES_E4_ARM_GATE.md`.

**Verification boundary:** connector writes and GitHub blob identity are confirmed; full 17-test suite and six exact-original callsite windows have **not** executed in this run. Recent Actions jobs failed before runner allocation (zero steps), and the exact native binary is absent locally. No TD.jm branch/argument provenance or authoritative death/despawn callback has been established. No E4 hook, E3 change, signed APK, Android acceptance, new branch/PR or merge.

**Next:** run all 17 synthetic cases and the six original native windows; if passing, decode A32 `id/sd/sid` argument setup and TD.jm=false routing in `AIHP.s1.MoveNext 0x59E3B8`, then build bounded original-byte Unicorn scenarios at two load biases for capture/destroy/replacement order. Preserve source-evidence/raw and original APK/native/metadata SHA identities.

## Continuation — 2026-10-25, unique TD/AIHP ARM32 call-destination mapping

One bounded read-only native-audit fix: unlike source/callsite mapping, the prior destination guard accepted any executable PT_LOAD match. It now refuses zero or multiple file-backed executable mappings and records the uniquely resolved destination file offset for the six watched A32 BL edges. Added three synthetic tests (suite **20**). Source native and metadata SHA guards, expected call targets, method catalog and original inputs remain unchanged. Evidence: `knowledge-system/experiments/TEAM_RESPAWN_CALLSITES_E4_ARM_GATE.md`.

Verification boundary: GitHub commit/push does not mean the 20-case suite or original six-window audit executed. Run both when a runner or SHA-matched local native becomes available. Continue with original `AIHP.s1.MoveNext 0x59E3B8` register/argument and `TD.jm=false` destroy/replace ordering only after that gate; E4 remains unintegrated and E3 remains host-only/APK-packaged without phone acceptance. No raw/native/APK bytes modified.

**Post-push result:** committed source/test Git blobs `9ee3e94228b579762fcbb9b2e8870f015b0f56ce` / `e02935f09c404f173aa91b58650b6fea72339fbf` confirmed. Three isolated reproduced Python target-mapping cases passed; full committed 20-case suite and original six-callsite audit not run. PR Actions run [40172975864](https://github.com/despairarc000/cfmobileoffline/actions/runs/40172975864) failed before any steps (`steps=null`, no logs URL). Next: obtain executable runner or local original and run both gates, then inspect original A32 argument provenance. No E4 injection or phone acceptance.

## Continuation — bounded six-callsite CI evidence artifact (2026-10-25)

**One narrow highest-value unfinished tooling task:** the original TD/AIHP A32 callsite auditor already collected six pre-call windows but the GitHub Actions workflow discarded its `$RUNNER_TEMP` JSON after printing only a pass/fail line. Added a follow-on gate in `.github/workflows/e4-readonly-replay.yml` that rechecks all six watched RVAs, bounded/contiguous preceding words and each reconstructed little-endian window SHA-256, prints bounded provenance records, and uploads the report for seven days. This preserves evidence needed to investigate `AIHP.s1.MoveNext` `id/sd/sid` arguments and `TD.jm=false` routing **when an executable runner is available**. No original hash/byte guard was relaxed.

**Actual verification:** one stand-alone synthetic report passed the new validator, and five malformed variants were rejected (duplicate, digest mismatch, wrong word RVA, overlong context, missing callsite). The complete GitHub workflow, the existing 20-case repository callsite suite, six exact-original native windows, Unicorn replay and Android game have **not** run in this iteration. Workflow code commit `39d819c8d17a805feb73238dd372d1adb3671be3`; evidence report updated separately. Confidence: host synthetic validator only; no new original ARM execution result. The raw source evidence and local original APK/native/metadata remain immutable; E3 remains host-tested/APK-packaged but **not phone-accepted**; E4 remains unintegrated. Draft PR #21 is the only PR and targets `version3/implementation3`; no merge.

**Next:** inspect the new Actions run for actual allocated steps. If it executes, retrieve the six bounded callsite windows and validate their target/method identities before bounded original-byte `AIHP.s1.MoveNext` replay at two load biases. If runner allocation still fails, use an exact-hash original ELF in an executable local environment; do not infer original arguments from synthetic data. No standalone library installation or gameplay-success claim.

**Post-push CI check:** workflow-change commit `39d819c8d17a805feb73238dd372d1adb3671be3` produced [PR Actions run 40177011545](https://github.com/despairarc000/cfmobileoffline/actions/runs/40177011545), which **failed before any executable steps** (job 121119757630, `steps=null`). The bounded original callsite report was therefore **not** generated or uploaded; no CI/native evidence success is claimed. Branch remains ahead of upstream with no behind commits.


## Continuation — 2026-10-25, six-callsite report integrity before publication

Added `knowledge-system/evidence/diagnostics/validate_team_respawn_report_e4.py` (stdlib, read-only JSON consistency validator) and `implementation/tests/test_team_respawn_report_e4.py` (14 synthetic/refusal cases), wired both into the existing E4 workflow. This fixes a gap in the prior inline artifact gate: it checked window digests but not all six exact source/destination tuples, original SHA fields, A32 instruction decoding/opcode/mode and unsupported proof flags together. **Actual local verification:** 14/14 new tests PASS and Python compilation PASS; exact local tested files match committed Git blob SHA IDs `9f5b0a9efcebf12be69326c12a6f59fcbeee12ec` and `c2a40214ea504518eecb4bb9711c3e1f65cc3c87`. Local helper modules were reproduced from inspected repository code, not a full checkout. Report validation does not independently authenticate original ELF bytes.

A deliberate failed-job rerun of Actions 40177070460 (attempt 2) again ended pre-step; original six A32 windows, complete 20-test auditor suite, original Unicorn respawn replay, and Android gameplay remain **not executed**. GitHub check-run metadata reports two annotations, but this connector cannot retrieve their contents; do not infer a specific billing/runner cause. E4 is unintegrated, E3 is host-tested and APK-packaged without phone acceptance. Immutable original APK/native/metadata SHA guards and clean `main` unchanged; no duplicate PR or merge. **Next:** restore runner/exact original native execution; run both full test suites, obtain six exact original windows, then investigate `AIHP.s1.MoveNext 0x59E3B8` ID/sd/sid, `TD.jm=false` and destroy/replacement ordering before any E4 callback integration.
