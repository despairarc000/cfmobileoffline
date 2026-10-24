# E4 — original ARM32 registration-slot load-xref gate

Date: 2026-10-24. Branch: `work/hourly-native-development-2026-10-24`; existing draft PR #21 to `version3/implementation3`. **Read-only research tooling, not a native gameplay hook.**

## Question and provenance

The original native ELF has one verified `R_ARM_RELATIVE` pointer slot at `0xFFE588` whose implicit addend is the structural IL2CPP metadata-registration candidate `0xF92FD4`. Prior original-ELF CI [40098319051](https://github.com/despairarc000/cfmobileoffline/actions/runs/40098319051) verified this static relationship. The next bounded question is whether an executable ARM32 instruction sequence **syntactically loads this slot**.

Exact immutable SHA-256: APK `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`; native `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`; metadata `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`. Inputs remain immutable.

## Implementation and evidence levels

`audit_grais_registration_loads_e4.py` verifies the exact original native SHA, the previous relocation site and original addend, and scans executable file-backed ARM32 PT_LOAD words for **adjacent** `LDR Rd,[PC,+/-imm12]` then `LDR Rt,[PC,+/-Rd]` with a resolved target equal to `0xFFE588`. It rejects malformed/non-executable scan ranges, mismatched registers/conditions, shifted indexed operands, and unknown binaries. Output is bounded, read-only, and explicitly labels **candidate syntactic xrefs**, not reachable instructions or argument flow. No disassembler, CFG, Thumb handling, alternate/nonadjacent load sequence or actual `il2cpp_codegen_register` call is proven.

Local verification: **14/14 synthetic tests PASS** with copies of the repository's ELF mapping helpers and fixture, plus Python compilation. Original ELF was **not locally available**; original-ELF CI must be inspected before claiming any authentic instruction xref. No native/game/APK bytes were changed. Confidence: confirmed-static/high for the previously verified relocation, synthetic-tested for the new decoder, **unresolved** for any new original-xref count and actual registration callsite.

## Falsifier and next task

Inspect the exact-original CI JSON and candidate instruction RVAs. If candidates exist, independently decode the containing function, establish reachability, and trace the loaded pointer through register arguments to the native registration call. If zero, investigate nonadjacent, Thumb or other GOT/PC-relative patterns without weakening the SHA or relocation guards. Only then resolve method definition 20570 and instantiations 1066/1100/1107 against the hash-matched original metadata and address GRais/fdis per-spawn lifetime.

**Acceptance boundary:** E3 remains host-tested and APK-packaged but not phone-accepted; E4 is not injected. No signed APK or on-device gameplay was produced. Rollback: revert the new diagnostic, tests, workflow, route, report, plan and handoff; originals are untouched.


## Verified original-native CI follow-up — 2026-10-24

[GitHub Actions run 40102748392](https://github.com/despairarc000/cfmobileoffline/actions/runs/40102748392), job `120898083156`, completed **SUCCESS** at original-ELF commit `544ad09a5e056c8589f7e3454d496b18b0d9efea`. The 14/14 new synthetic/refusal tests passed on the repository checkout; the exact-original SHA and `0xFFE588 -> 0xF92FD4` relocation/addend gates passed. The executable A32 adjacent literal/indexed load scan returned **0 candidates**, `reported=[]`, `truncated=false`. This is **confirmed-static negative evidence only for this specific two-instruction addressing pattern**. It does not mean the pointer is unused, the structural candidate is false, or no registration call exists. Nonadjacent loads, Thumb, ADR/add, GOT-base addressing and reachable CFG remain unexamined.

**Revised exact next task:** inspect native initialization code for alternate/nonadjacent GOT or PC-relative addressing of `0xFFE588`; validate any candidate with actual ARM/Thumb instruction boundaries and trace the pointer to the registration-call argument. Do not lower hash/relocation guards or treat a syntactic match as reachability. No E4 injection, new APK or phone test.

## Follow-up — PIC literal / ADD PC / base LDR syntax (2026-10-24)

**Scope / proposed verification:** Extend the same exact-native SHA and relocation-gated read-only audit to the common contiguous A32 PIC idiom: `LDR Roff,[PC,#imm]`; `ADD Rbase,PC,Roff`; `LDR Rd,[Rbase,+/-imm12]`. The first literal is treated as a signed displacement; PC in the ADD is the second instruction's address plus 8. Require matching condition codes, no shifted ADD operand, no writeback/byte load/PC destination, a file-backed literal, and a resolved target of `0xFFE588`. Report all syntactic candidates, bounded to 64 printed entries. Preserve the original adjacent scanner separately. This is **not** a full ARM/Thumb disassembler or CFG proof; executable ranges may contain literal pools or Thumb instructions.

**Verification status at commit:** New synthetic positive/negative/refusal tests and CI original-ELF scan are added. Do not claim a real candidate count until the new CI run completes. Original/native/APK and E3 are unchanged. The falsifier is a zero-result exact-original PIC scan; next investigate noncontiguous A32 sequences and Thumb with instruction-boundary validation, or trace any reported candidate to registration arguments. Confidence: high for the prior hash-pinned relocation; synthetic-only for new decoder; unresolved for runtime use.


**Verified exact-original follow-up (2026-10-24):** [GitHub Actions run 40107179881](https://github.com/despairarc000/cfmobileoffline/actions/runs/40107179881), job 120911182993, completed **SUCCESS** on the branch. All **28/28** registration-load synthetic tests passed (14 prior + 14 new). The original-native SHA and registration relocation/addend gates passed. Both A32 scans returned **zero** syntactic candidates: adjacent indexed 0 and contiguous PIC LDR/ADD/base-LDR 0, both `reported=[]`, `truncated=false`. This excludes only these two exact instruction patterns, not noncontiguous A32, Thumb, GOT-base variants or registration use. No native game hook, signed APK or phone test. **Next bounded task:** inspect a wider noncontiguous ARM/Thumb initialization sequence with real instruction-boundary and CFG checks before attributing `0xFFE588` to any registration callee.
