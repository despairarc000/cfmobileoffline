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
