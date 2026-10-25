# E4 — original ARM32 GRais.Start component-cache call/store replay

Date: 2026-10-24. Branch: `work/hourly-native-development-2026-10-24`; draft PR #21 targets `version3/implementation3`.

**Scope:** new executable read-only original-byte ARM32 **two-instruction pair** replay. This is **not a full GRais.Start execution**, a verified `r4 == GRais.this` proof, a real Unity GetComponent call, live fdis ownership, a patch, or phone acceptance. It deliberately avoids claiming those outcomes.

## Provenance and guarded target

- Immutable original APK SHA-256: `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`.
- Immutable original ARM32 `libil2cpp.so` SHA-256: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`.
- Immutable original metadata SHA-256: `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`.
- Provenance: [previous exact-ELF probe](TEAM_GRAIS_START_E4_PROBE.md), [original TD owner audit](TEAM_FDIS_E4_OWNER_GATE.md), `knowledge-system/vault/OFFLINE_AI_FUNCTION_CATALOG.json`. The previous probe was verified in Actions run 40070452976. Recovered field names are metadata, not original source.
- This experiment additionally verifies the **full original ELF hash**, ELF32 ARM PT_LOAD mapping, original two words at each call/store site, direct A32 BL target and exact STR field/base/value encoding before executing a single instruction.

| Candidate | BL RVA / expected word | STR RVA / expected word | Destination |
| --- | --- | --- | --- |
| `GRais.AIHP` | `0xD184C8 / ebe62da3` | `0xD184CC / e5840050` | `[r4 + 0x50] <- r0` |
| `GRais.cess` | `0xD184E0 / ebe62d9d` | `0xD184E4 / e5840048` | `[r4 + 0x48] <- r0` |
| `GRais.fdis` | `0xD184F8 / ebe62d97` | `0xD184FC / e584004c` | `[r4 + 0x4C] <- r0` |

All three BLs target original RVA `0x6A3B5C`. **The called function's managed identity and the actual runtime returned component types are not yet established.** These are pair-level control/data flow experiments.

## Implementation and falsifiers

- New `knowledge-system/evidence/diagnostics/replay_grais_start_cache_e4.py` maps only each original pair and a mock return target into Unicorn A32, with separate fixture object and stack. No vendor bytes are written back.
- The fixture explicitly seeds `r4` with an artificial object. The mock at `0x6A3B5C` supplies three values (null and two distinct non-null fixture pointers), deliberately clobbers caller-scratch registers and VFP d0-d7, and returns through the original BL link register.
- For each of three sites, two load biases (`0` and `0x40000000`) and three return values, assert exactly one store to the expected field, all other object bytes unchanged, precise branch/return trace, SP and callee-saved r4-r11/VFP d8-d15 preservation. Expected **18 bounded scenarios**.
- New `implementation/tests/test_grais_start_cache_e4.py` has **eight pure-Python synthetic tests** for the exact pair guard and refusal on tampered BL/field/base/condition/length or wrong whole-ELF identity.
- CI `.github/workflows/e4-readonly-replay.yml` runs those tests and the original-ELF Unicorn pair replay, then retains the existing `fdis` replay and owner audits.
- **Falsifiers:** unexpected original words/BL target, incorrect object-field store, duplicate/unexpected write, bad LR/PC/SP or callee-saved state, nonidentical outcomes across biases, or missing original ELF all fail closed. Do not relax source hash/bytes guards to force green.

## Verification checkpoint

- **Executed locally:** 8/8 pure-Python tests passed against a *local shim* of the imported probe module (not the original repository probe), and `py_compile` passed for the new files. Local environment lacks the original ELF, Unicorn and network package installation; this does **not** establish original-ELF replay.
- **Original-ELF CI: VERIFIED SUCCESS.** GitHub Actions [run 40074672277](https://github.com/despairarc000/cfmobileoffline/actions/runs/40074672277), job **120815379987**, completed on 2026-10-24. Inspected job steps and decoded logs: exact original native SHA-256 verified, **8/8** new synthetic refusal tests PASS, **18/18** original A32 two-instruction call/store Unicorn scenarios PASS (three field pairs × three mock returns × two load biases; six null-return cases). Existing 12/12 static probe, 15/15 owner audit, 16/16 E4 seam/recorder tests and 32/32 original-ELF perception/iterator cases also passed. The common component call at `0x6A3B5C` was mocked, and `r4` was seeded as a fixture: **full Start, live pointer identity, real Unity GetComponent, Shanxi and Android remain unverified**.
- **Unchanged:** E3 original-native patch specification, signed APK/device installation, immutable `source-evidence/raw/`, and Android gameplay. No E4 hook, output APK or runtime instrumentation was built.

## Next bounded gate

1. Independently establish **r4 provenance** by tracing the original `GRais.Start` prologue and intervening writers, not by seeding a fixture and calling it runtime `this`.
2. Resolve the shared `0x6A3B5C` call target to an original IL2CPP/Unity component lookup with recovered metadata and argument setup; then replay a larger original-byte call sequence including argument preparation, null/failure branches and field-store execution.
3. Map `fdis` sensor instance lifecycle and `AIHP` destroy/recreate to prevent old callbacks from writing new spawn epochs. Capture accepted target position only at scan acceptance, never after losing sight.
4. Only after those gates design a separate reversible, exact-build E4 payload and complete signed APK; Android acceptance must be measured on the actual game.

**Rollback:** revert this replay script, synthetic tests, workflow additions, ICM route/index/report and scheduled checkpoint. No original game artifact has been modified.
