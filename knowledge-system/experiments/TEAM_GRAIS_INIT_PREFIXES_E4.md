# E4 — bounded ARM/Thumb original initialization-prefix disassembly

Date: 2026-10-25. Working branch: `work/hourly-native-development-2026-10-24`. Single draft PR #21 to `version3/implementation3`. **Read-only executable tooling, not a gameplay hook or a complete CFG.**

## Claim, confidence, provenance

**Confirmed-static/high (prior exact-original CI):** [40111785536](https://github.com/despairarc000/cfmobileoffline/actions/runs/40111785536) verified nine loader-declared initialization roots: A32 `0x109064, 0x109480, 0x109520, 0x109B94, 0x109CD8, 0x109DE8, 0x109E88` and Thumb `0x109FD8, 0x10A010`. The original ELF's native SHA-256 is `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`; original APK `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`; original metadata `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`.

**Proposed, not yet verified on exact original:** `audit_grais_init_prefixes_e4.py` uses pinned Capstone 5.0.5 to decode a bounded, contiguous prefix at each verified dynamic initializer. It enforces A32/T32 alignment, executable/file-backed bounds, exact original SHA, a 256-byte/64-instruction budget per root, and explicit stop at return/indirect or unconditional transfers. It records direct/indirect callsites and branch sites without following them. Synthetic tests cover both instruction modes, BL targets, indirect BLX refusal, decode budgets, alignment and unknown-hash rejection.

**Important limitation:** A linear prefix is **not** a control-flow graph. Conditional branches, callees, indirect targets and out-of-prefix code are not followed. A direct BL target is a decoded static call edge, not proof of actual execution or register arguments. Capstone decoding cannot establish which IL2CPP registration pointer is passed to which function. The pointer slot `0xFFE588` and structural registration candidate `0xF92FD4` remain *unconnected to a verified callsite*. No MethodRef managed identity, `GRais` runtime owner or respawn lifecycle is established.

## Verification

- New Python synthetic test module: `implementation/tests/test_grais_init_prefixes_e4.py`. GitHub Actions installs pinned `capstone==5.0.5` and runs it, then audits the exact immutable original ELF in `source-evidence/raw/libil2cpp.so`. The workflow checks the nine-root and two-Thumb contract, refusal flags, and strict SHA.
- **At initial commit:** local Python environment did not have Capstone or the original ELF. No local Capstone execution or original-ELF outcome is claimed. Inspect CI job logs before reporting counts or original call targets.
- Output is JSON written exclusively to runner temp; no original input is modified or emitted as a binary. E3 patch bytes, signed APK packaging and source-evidence are unchanged.

## Falsifiers, rollback, next bounded gate

A failed Capstone install, invalid synthetic BL target, zero/invalid decode at an original root, or unexpected original SHA must be reported and fixed with tests—not bypassed. Inspect exact-original decoded call targets and choose the most plausible initializer call edge for **bounded control-flow successor traversal and register-value provenance**. Specifically, determine whether a reachable instruction loads slot `0xFFE588` and passes its contents to an independently identified registration callee. If no such edge is found within these prefixes, expand a justified branch/callee only; do not claim absence from a bounded negative result.

Rollback: revert the diagnostic, tests, workflow and documentation commits. E4 is not injected. E3 is host-tested and packaged but **not Android gameplay-accepted**. Acceptance still requires a separately signed complete APK and explicit on-device validation.

## GitHub Actions execution blocker — 2026-10-25

[Run 40116604032](https://github.com/despairarc000/cfmobileoffline/actions/runs/40116604032) **FAILED before any step executed**, including its retry attempt. The GitHub Actions job reported `steps=[]`, an empty runner name, and **0 billed runner milliseconds**; its check run has two annotations whose content could not be retrieved through the connected GitHub endpoint. Earlier new-branch runs also failed before runner allocation, including [40116518724](https://github.com/despairarc000/cfmobileoffline/actions/runs/40116518724), which predates the workflow edit. Thus there is **no evidence that the new Python tests, Capstone install or exact-original disassembly executed**, and the precise infrastructure/account or validation cause remains unconfirmed. Do not report test passes or decoded call targets. Next: inspect GitHub's run/check annotations or Actions account/runner availability; once a runner starts, inspect the synthetic and original-ELF stages and correct any actual code failure. This is not an Android acceptance result.

## Follow-up: PC-writing instruction boundary guard (2026-10-25)

**Change / confidence:** Confirmed-code-change; **execution unverified**. The earlier linear prefix inventory stopped at BX/POP-PC/MOV-PC and unconditional B, but could continue decoding past other PC-writing instructions such as A32 `LDR PC, [PC]` or `ADD PC, PC, #imm`. Such a continuation could incorrectly label a subsequent BL as a fall-through callsite even though control already transferred.

`audit_grais_init_prefixes_e4.py` now checks Capstone's register-write set and stops at non-call PC writers, retaining a separately recorded linear fall-through for ordinary conditional branches. A failure to obtain register-access information raises `AuditError` instead of silently assuming continuity. Four new synthetic tests cover LDR-PC and ADD-PC termination, a PC-reading STR that must **not** terminate, and conditional BNE fall-through inventory. Existing exact-original SHA, initializer relocation checks and no-patch policy are unchanged.

**Verification boundary:** These tests depend on pinned Capstone 5.0.5; the available local container has no Capstone, no original ELF and cannot fetch Python packages. GitHub Actions was failing before runner allocation in the preceding run, so neither these new Capstone tests nor original-native disassembly are claimed to pass. The new test file is already included in the existing E4 workflow path filters. Treat the intended PC-write classification as a testable hypothesis until Capstone execution confirms it.

**Falsifier / next gate:** If Capstone 5.0.5 does not report PC in the write set for the synthetic LDR/ADD encodings, revise the instruction classifier with a verified operand-based fallback and regression test; do not suppress the failure. First restore runnable CI (inspect the job's check-run annotations/runner entitlement), then run all new tests and hash-pinned original initializer inventory. Only after that inspect call edges toward `0xFFE588`. No E4 injection, APK packaging, phone test or E3 acceptance occurred.

## A32 conditional-PC-write correction — 2026-10-25

**Scope / evidence level:** code-reviewed hypothesis with two newly added synthetic regression cases; **not yet executable-test-confirmed**. Capstone A32 exposes a condition code on instructions such as `LDRNE PC,[PC]` and `MOVNE PC,LR`. The previous prefix scanner terminated unconditionally on these PC writes, omitting their *not-taken* fall-through and potentially missing a reachable BL. The scanner now records a conditional PC transfer as an unfollowed alternate successor and continues the linear not-taken path. Unconditional LDR/ADD/MOV-to-PC still stop; Thumb IT-state conditionality is deliberately **not** inferred. This correction is not a CFG, registration-pointer flow proof, or runtime observation.

**Changes:** `knowledge-system/evidence/diagnostics/audit_grais_init_prefixes_e4.py` and `implementation/tests/test_grais_init_prefixes_e4.py` (two additional A32 conditional PC-write cases). **Provenance:** exact original build remains APK SHA-256 `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`, native SHA-256 `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`, metadata SHA-256 `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`; original bytes untouched.

**Verification boundary:** last checked PR-head Actions run [40121248133](https://github.com/despairarc000/cfmobileoffline/actions/runs/40121248133) failed before runner allocation: job `120953042767`, `steps=[]`, `runner_id=0`, no logs (blob 404). Check-run annotations were not accessible through the connected API. No Capstone package was available in the local execution container, and package installation failed due to network DNS failure. **Neither the new tests nor exact-original initializer disassembly have passed in this run.** Do not treat this CI failure as a test assertion failure or assume its cause is billing.

**Falsifier / exact next task:** restore runner allocation or a Capstone-equipped trusted environment, execute the complete `test_grais_init_prefixes_e4.py` suite including both conditional cases, then run the exact-native SHA-pinned nine-root disassembly. Check whether the A32 condition codes and PC-write groups behave as assumed; fix any failing cases without weakening guards. Only then select a real initializer call edge to trace toward `0xFFE588`. Rollback: revert the two scanner/test commits and this documentation update. E3 host-only/packaged, E4 not injected, no APK or phone acceptance.

## CI report-contract correction — 2026-10-25

**Confirmed-static/high (source and workflow inspection):** the prefix scanner added `pc_write_or_indirect_transfer` as a legitimate stop reason when a non-call instruction writes PC, but the original-ELF CI report whitelist still accepted only the preceding six reasons. Once runners resume, an initializer that correctly stops at an unconditional LDR/ADD-to-PC could therefore fail CI **after successful disassembly**, falsely suggesting a native analysis error. This is a validator mismatch, not new original-game evidence.

**Change:** the existing `.github/workflows/e4-readonly-replay.yml` now includes that seventh reason. Added `implementation/tests/test_grais_init_ci_contract_e4.py`, a Python-standard-library AST test that extracts literal `stop` assignments from `disassemble_prefix` and requires an exact set match with the workflow's report gate. CI runs this test before installing Capstone and includes its path in push/PR filters. It does not bypass exact-original SHA checks, broaden original binary matching, or change game code.

**Verification:** connector-based inspection of the actual branch scanner/workflow confirmed all seven emitted reasons equal all seven allowed reasons. A local isolated fixture run of the new test passed **1/1**, and removing the new reason produced the expected failure. This is **contract-test validation on a fixture**, not execution against a checked-out full repository, Capstone decoding, original-ELF disassembly or Android testing. GitHub Actions had been failing before runner allocation; a new-head run still requires independent inspection.

**Next falsifiable gate:** run the stdlib contract test in a real checkout and then execute the full Capstone regression suite and nine-root original-ELF audit on a functioning runner. If CI still fails with no steps, inspect runner/account availability rather than attributing it to the decoder. Only after verified original call edges trace the registration pointer `0xFFE588`. Rollback: revert the CI/test and documentation commits. E3 unchanged and phone-unaccepted; E4 not injected, no APK generated.

## Thumb IT-state safety gate — 2026-10-25

**Scope / evidence confidence:** source-level defensive change and dependency-free
isolated helper smoke test; **no exact-original or Capstone disassembly execution**.
The existing linear Thumb prefix scanner did not track the predicate state of
`IT`, `ITT`, `ITE` and longer IT blocks. A call or PC transfer immediately
after IT could be incorrectly classified as unconditionally reachable. The
scanner now records the IT instruction and stops with
`thumb_it_state_not_tracked` before interpreting predicated successors.
This intentionally loses potential downstream callsites rather than invent
reachability. It does not claim a complete CFG or registration argument flow.

Two Capstone-dependent synthetic cases were added: an IT-EQ followed by BL
must stop before reporting the BL; a Thumb NOP followed by BL and BX must
still report the call. The dependency-free CI-contract suite additionally
tests the exact IT mnemonic vocabulary and the workflow stop-reason contract.
The workflow whitelist now includes the new stop reason. An isolated local
helper fixture passed 2/2 checks, but **repository-wide tests and both
Capstone cases remain unexecuted** because the available local environment
cannot install Capstone and Actions jobs still fail before runner allocation.
The most recent observed head job for `b9732df8`, run 40130482808, has
`runner_id=0` and `steps=[]`; the cause of the pre-run failure is unknown.

**Provenance:** immutable original native SHA-256
`ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`;
APK `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`;
metadata `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`.
No original/native/APK bytes, E3 payload, keys or device logs changed.

**Falsifier / next:** restore an executable runner or a Capstone-equipped host,
run the new two synthetic instruction tests and nine hash-pinned original
prefixes; if Capstone emits different IT mnemonic forms, update the
conservative guard only with verified decoder output. Trace a justified
initializer edge to relocation slot `0xFFE588` only after verified decoding.
Rollback: revert this scanner/test/CI/documentation commit. No E4 injection,
signed APK, or E3 phone acceptance.


## A32 conditional-call provenance gate — 2026-10-25

**Scope and confidence:** confirmed source-code change; isolated host helper verification only. The prefix scanner previously recorded syntactically decoded A32 calls without an explicit indication that an ARM condition might suppress the call. This could invite a reader to interpret a `BLNE` edge as unconditional. `audit_grais_init_prefixes_e4.py` now emits `conditional_a32_execution` for each decoded call, using the Capstone condition code and an independently testable helper. The same helper is reused for conditional A32 PC-write fall-through classification. A conditional call remains only a *possible* callsite, not a proven runtime edge. Thumb IT blocks remain fail-closed.

**Test provenance:** `test_grais_init_ci_contract_e4.py` adds one stdlib-only helper classification case covering ARM conditional, ARM always, invalid condition and Thumb modes; `test_grais_init_prefixes_e4.py` adds a Capstone-dependent A32 `BLNE` followed by unconditional `BL` regression. A locally reproduced isolated helper fixture passed **1/1** and Python compiled; this was not a full-repository test. Capstone 5.0.5 and the exact original native are unavailable in the local container; pip failed due to DNS resolution. New-head GitHub Actions [40139240819](https://github.com/despairarc000/cfmobileoffline/actions/runs/40139240819) failed before steps/runner allocation (job 121007246577, steps null), so **neither the new Capstone case nor the nine original initializer prefixes executed**. The runner refusal cause remains unconfirmed. No callsite or registration path has been newly proven.

**Immutable provenance:** APK SHA-256 `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`; native SHA-256 `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`; metadata SHA-256 `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`. No original binary, E3 patch, APK or signing key was changed.

**Falsifier / exact next task:** obtain a runnable pinned-Capstone environment and execute both the stdlib contract suite and the full A32/Thumb synthetic prefix suite, then the hash-pinned original nine-root disassembly. Confirm `BLNE` is decoded with the expected ARM condition and annotated correctly. If not, revise the classifier without weakening original hash checks. Only then follow an evidence-backed initializer edge toward `0xFFE588` and verify registration argument provenance. Rollback: revert this scanner/test change and its records. E4 not injected; E3 host-tested/packaged but not Android-accepted.


## Continuation — 2026-10-25, conditional-fallthrough provenance

**Code change (not original-binary evidence):** The bounded A32/T32 init-prefix scanner now records `linear_fallthrough_guarded` on each decoded callsite after an earlier conditional branch or conditional PC write. This is distinct from `conditional_a32_execution`: an unconditional BL after BNE/LD RNE PC is not unconditionally reached on the straight-line prefix. Thumb CBZ/CBNZ and conditional B suffixes are included conservatively. Calls remain syntactic sites only; this flag is not a CFG, predicate solver, runtime trace or proof that a callee returns.

**Provenance and confidence:** Confirmed source edit and local *standalone helper reproduction* (1 unittest method, 9 cases PASS); actual repository Capstone synthetic tests and original ELF disassembly **not executed**. Exact original SHA pins remain unchanged. CI run 40139240819 was checked: job 121007246577 has zero steps, and the job log endpoint returned BlobNotFound; root cause of runner failure is not established. New regression cases cover BNE→BL and conditional LDR PC→BL; the dependency-free contract test covers ARM/Thumb conditional jump vocabulary.

**Falsifier / next gate:** Execute full `test_grais_init_ci_contract_e4.py` and `test_grais_init_prefixes_e4.py` with pinned Capstone, then the exact-original nine-root audit after restoring an Actions runner or equivalent exact-build environment. Reject this annotation if the decoded BNE/BL fixture does not produce the guarded flag. Do not infer that registration slot `0xFFE588` is reached. No E4 injection, native/APK modification, E3 phone acceptance, or Android test.

**Post-commit verification status (2026-10-25):** commit `adee2464f888b0a5749092b12223e4e6c7dddae9` was confirmed on the existing draft PR #21. New-head [push run 40143327180](https://github.com/despairarc000/cfmobileoffline/actions/runs/40143327180) and [PR run 40143331256](https://github.com/despairarc000/cfmobileoffline/actions/runs/40143331256) both failed before any steps (`steps=[]`). Thus **0 Capstone regression tests and 0 original ELF scans executed in these runs**. The local 1-method/9-case smoke test remains an independently reproduced helper only; it does not certify the repository tests. Preserve the exact-build guards and do not promote this claim without runner-backed evidence.
