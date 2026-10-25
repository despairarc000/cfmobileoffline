# E4 AIHP/TD original A32 respawn callsite gate

Date: 2026-10-25. Branch: `work/hourly-native-development-2026-10-24`.
**Read-only native instruction audit; no native patch, signed APK, device observation or E4 IL2CPP hook.**

## Provenance and claim level

- Original APK SHA-256: `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`.
- Original ARM32 native SHA-256: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`.
- Original metadata SHA-256: `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`.
- Static source: `knowledge-system/vault/OFFLINE_AI_FUNCTION_CATALOG.json` (blob `067514266643ce88bd1957ca2c3a7a871f59f6b7`), original TD/AIHP owner report `TEAM_RESPAWN_OWNER_E4_CATALOG_GATE.md`.
- Confidence **high** for the six catalogued direct edges and their source identities; **unverified** for matching each original ARM instruction word because this run lacked the exact native file locally and GitHub Actions execution is not confirmed.

## Narrow native audit

`audit_team_respawn_callsites_e4.py` requires the exact original native SHA, validates ELF32 ARM file-backed executable PT_LOADs using the existing initialization-root parser, checks the catalog native/metadata identity and six exact call edges, then independently decodes the six A32 callsite words as BL or BLX immediate. It refuses non-call branches, unexpected decoded targets, unaligned/non-executable sites, non-executable targets, malformed ELF and mismatched original native SHA. A conditional BL is marked conditional; decoded instructions are **not** a CFG, proof of reachability or evidence that a Unity callback actually fired. A BLX immediate records the Thumb destination mode.

Watched original callsites: `AIHP.Update 0x77DF94/0x77DFD0`, `AIHP.s1.MoveNext 0x59E6C8/0x59E764`, `TD.grup 0x4FB754`, `TD.blup 0x4FB978`. Their catalogued destinations are respectively `0x77E004,0x77E108,0x4FB550,0x4FB774,0x4FAFE0,0x4FB298`.

## Verification and falsifiers

**Actually executed locally:** 10/10 stdlib synthetic instruction/refusal tests PASS and both new Python modules compile. Git blob SHA of locally tested source matches pushed code: `86035ccb12d8cc2bb0cb94eff5650d2d4633cfbe`; test blob `50741d9941673b00ceba608c0a5c18030dfa33a4`. This is **synthetic decoding**, not execution of original game bytes. The CI workflow includes the new tests before optional pip dependencies and the exact-original audit after the immutable native SHA gate; **CI status and actual original six instruction encodings are not yet verified**.

If the original code at any catalogued callsite is Thumb, an indirect call, a different target, or not file-backed executable, the audit deliberately refuses rather than guessing. Its failure requires a fresh exact-original disassembly/metadata reconciliation, **not weakening guards**.

Next bounded native step: run the original-byte gate, capture its six actual words/decoded destinations, then trace the conditional `TD.jm=false` path and ID argument capture in `AIHP.s1.MoveNext` under Unicorn at two load biases with explicitly mocked Unity/TD calls. Only after proving authoritative per-spawn identity, death/destroy/replacement order and fdis lifetime may an E4 invalidation hook be considered. E3 remains host-tested and APK-packaged, **not phone-accepted**. No original files, native payload, vendor binaries or APKs were changed.

Rollback: revert only the new audit, synthetic test, workflow wiring and knowledge records. Original evidence and E3 bytes remain untouched.

## 2026-10-25 follow-up: A32 source attribution and ISA-state refusal

**Scope:** read-only audit correctness, not a new original-game result. The earlier callsite check allowed a matching executable instruction word without establishing that the catalogued source method was in the same file-backed executable mapping. It also accepted a numerically matching BLX-immediate Thumb destination for these A32 method targets. The new guard requires one unique shared executable PT_LOAD with valid file bounds and rejects Thumb-mode transfers to the six catalogued A32 destinations. It does not establish complete method extent or CFG reachability.

**Provenance and confidence:** high for these guard gaps from inspection of the prior audit; high for isolated host helper behavior (10/10 scenarios passed with a locally reproduced helper using the new predicates). The full 14-test repository suite and exact-original ELF audit have NOT executed here. A previously observed Actions run 40158906828 failed before any steps (runner_id=0, steps=[]). Falsifier: run the exact original SHA-pinned six-site audit; if any actual watched destination is Thumb or source and site occupy different executable segments, reconcile original ISA/method evidence instead of bypassing guards.

**Next:** restore executable CI or exact-original local ELF verification; run all 14 tests and the six original callsites. Then analyze AIHP.s1.MoveNext ID/TD.jm=false/destroy-replacement ordering with original bytes and mocked calls. No E4 injection, E3 change, signed APK or Android acceptance.

## 2026-10-25: bounded pre-call A32 word provenance (read-only)

**Scope:** original instruction *context capture*, not ARM execution, a CFG, a decoded register/stack trace, or evidence of live TD/AIHP respawn. The existing exact-native SHA-256, catalog method signatures/edges, ELF32 file-backed executable mapping, call-target and ARM-state refusal gates remain mandatory.

For each of the six watched A32 BL callsites, the auditor now emits up to twelve preceding 32-bit instruction words (little-endian hex), starting no earlier than the recovered source-method entry, plus the start RVA and SHA-256 of the window **including** the verified call instruction. It reads only within the unique source/callsite executable PT_LOAD mapping. The report explicitly marks the sequence as linear, not a proven execution path. This prepares a falsifiable input for later `id/sd/sid` register/stack provenance research; it does **not** assign argument ownership from undecoded words.

Three new synthetic tests cover method-entry truncation, the 12-instruction cap, exact word order/endian and SHA-256. **Verification pending:** no original ELF is mounted in this execution environment and GitHub Actions has been failing before runner steps; neither the full 17-case Python suite nor original six windows has been executed for this increment. No new APK, E4 injection or Android acceptance. E3 remains host-tested and packaged, not phone-accepted.

**Next falsifiable test:** execute the 17-case synthetic suite and exact-native six-callsite audit on an allocated runner or hash-matched local original. Preserve six callsite words, window start/words/digests and failure details. Only then analyze A32 argument preparation and `TD.jm=false` control flow with a bounded original-byte Unicorn replay. Do not treat a linear word window as an actual branch path.

**Post-commit verification note:** A separately reproduced Python helper for the newly added bounded-window logic passed 3/3 synthetic scenarios (method boundary/digest, twelve-word cap, little-endian word/digest). This was **not** an execution of the complete committed module or its 17-case suite. GitHub source/test blobs confirmed as `1c15b9bcb86495154288beb0f160a78d88640104` and `046cde995cd08db35dc7d2e391b3b7015a3fb6c3`. [PR run 40169363818](https://github.com/despairarc000/cfmobileoffline/actions/runs/40169363818) failed before any steps (job 121096893365, runner_id=0, steps=[]); no original ARM audit ran. Original raw native and metadata Git blobs remain `2401fc1c29241fdfddc91938141e3197adf004a2` and `c8e26faa8a10c65db32b8d791919d72643a5bcb3`, respectively. This is byte-identity preservation, not a new runtime result.

## 2026-10-25: unique original A32 destination mapping gate

**Scope and provenance:** Read-only auditor correction based on inspection of the existing exact-build ELF32/PT_LOAD mapping code, original native SHA-256 `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e` and the six catalogued AIHP/TD edges. The previous source/callsite mapping required uniqueness but destination validation only required *any* executable mapping. An overlapping executable destination mapping could therefore pass without a unique file offset. The new gate requires exactly one in-bounds file-backed executable destination mapping and reports `decoded_target_file_offset` for subsequent byte-provenance inspection.

**Confidence:** high for the identified static validation gap and the deterministic refusal contract; **not verified** against the original native ELF, live Unity/IL2CPP, or Android. Three synthetic cases cover a valid target in a separate mapping, duplicate executable destination mappings, and a destination mapping beyond the file. The suite now contains **20** cases; successful execution of all 20 and the six original windows is still pending CI or an exact-original local checkout. A matching decoded branch is not proof of CFG reachability or `TD.jm=false` execution.

**Falsifier/next:** execute `python -m unittest discover -s implementation/tests -p test_team_respawn_callsites_e4.py -v` and the SHA-pinned original callsite auditor. If the exact ELF has overlapping executable destination mappings, investigate the ELF layout rather than weakening the guard. Preserve raw evidence, E3, and the signed-APK phone-acceptance boundary. Rollback: revert this auditor/test/report increment; no original bytes or payload were changed.

**Post-push verification (2026-10-25):** GitHub source blob `9ee3e94228b579762fcbb9b2e8870f015b0f56ce` and test blob `e02935f09c404f173aa91b58650b6fea72339fbf` were fetched and confirmed to contain the committed guard and all three new tests. A separately reproduced Python target-mapping helper passed **3/3 isolated scenarios**; this was **not** execution of the committed 20-test suite. [PR Actions run 40172975864](https://github.com/despairarc000/cfmobileoffline/actions/runs/40172975864) failed with job 121107570319 reporting `steps=null` and no logs URL. Therefore no Actions test, original ARM32 callsite audit or Android acceptance is claimed.

## CI evidence preservation gate (2026-10-25)

**Narrow tooling change:** the existing exact-build A32 six-callsite audit now has a follow-on GitHub Actions step that validates the bounded original-byte report before publishing it to the *private workflow's* logs and a seven-day workflow artifact named `e4-team-respawn-callsites-original-a32`. It checks the six exact callsite RVAs, uniqueness, at most twelve preceding words per site, contiguous aligned RVAs and a recomputed SHA-256 over little-endian preceding words **plus** the call instruction. The artifact contains the auditor's bounded JSON, **not** the original native library, APK, metadata, signing material or device logs. This is a diagnostic output only, not a new patch or a way around the native SHA, ELF, catalog or expected-callsite guards.

**Provenance / confidence:** the original six callsite identities and original build hashes are recorded above; the workflow edit is at commit `39d819c8d17a805feb73238dd372d1adb3671be3`. High confidence in the intended deterministic report validation; **unverified** on original native bytes because recent GitHub Actions jobs failed before runner allocation. A local stand-alone Python copy of the validator passed **one synthetic valid fixture and five deliberate refusal cases** (duplicate site, wrong digest, wrong word RVA, >12 words, missing site). This is not execution of the complete committed workflow, the 20-case callsite suite, original ARM32 instructions or Android gameplay. The workflow's own verification and artifact upload remain pending.

**Next falsifier:** when an Actions runner is available, confirm the 20 synthetic callsite tests and exact-original six-callsite audit, inspect the published six bounded windows and independently decode `AIHP.s1.MoveNext` argument setup. Only then attempt original-byte Unicorn replay of the `TD.jm=false` GR/BL replacement paths and death/destroy ordering at two load biases. If any byte/digest/ELF/edge guard fails, investigate the discrepancy; never bypass it. No E4 IL2CPP integration, new signed APK or E3 phone acceptance is claimed.

**Rollback:** revert only the workflow evidence-publication step and this documentation. Immutable original APK/native/metadata and E3 payload remain untouched.


## 2026-10-25: fail-closed original-callsite report publication gate

**Narrow implementation/tooling change:** Added `validate_team_respawn_report_e4.py` and 14 synthetic regression tests. The E4 workflow now runs these tests before optional dependencies and validates the original-callsite JSON **before** printing its bounded instruction windows and uploading the artifact. The validator independently checks the six pinned AIHP/TD source/callsite/target tuples, original native/metadata identity fields, decoded A32 call word and ARM mode, condition/opcode consistency, 12-word window bounds/order, and SHA-256 over little-endian words including the call. Duplicate sites, mismatched targets, tampered windows and unsupported runtime/Android claims fail closed. It consumes the existing read-only audit output; it does not patch a native library.

**Verification/provenance:** 14/14 synthetic/refusal tests PASS locally on the exact newly committed validator and test blobs (Git blob IDs `9f5b0a9efcebf12be69326c12a6f59fcbeee12ec` and `c2a40214ea504518eecb4bb9711c3e1f65cc3c87`); Python compilation PASS. The local harness used reproduced pinned helper definitions for `EDGES` and `decode_a32_call`, so it is **not** a complete checkout execution. The actual six-site original-ELF report remains unavailable. CI rerun of prior failed run 40177070460 (attempt 2) again failed before steps; its exact root cause is not proven. The validator checks *self-consistency* only: a fabricated JSON report can have internally consistent hashes. Authenticity still depends on the separate original native SHA, ELF mapping and recovered-catalog gates in the producer. No new APK, original-byte replay, E4 hook or Android test.

**Next falsifier:** obtain an allocated GitHub runner or exact hash-matched local original native, run the full 20-test A32 auditor suite plus the new 14-test report suite and six-site exact-original audit, and publish the report only after both gates pass. Then disassemble the `AIHP.s1.MoveNext` ID/sd/sid argument setup and `TD.jm=false` branch with explicit CFG/replay limits. Original APK/native/metadata and E3 remain untouched; E3 still has no phone acceptance. Rollback: revert only the validator/test/workflow/knowledge additions.
