# E4 — hash-pinned ELF32 dynamic initialization root inventory

Date: 2026-10-25. Branch: `work/hourly-native-development-2026-10-24`; existing draft PR #21 to `version3/implementation3`. **Read-only native evidence tooling, not an E4 gameplay hook.**

## Why this is the next bounded task

Previous exact-original CI [40107179881](https://github.com/despairarc000/cfmobileoffline/actions/runs/40107179881) found zero matches for two narrow adjacent A32 load syntaxes. That result does **not** establish that the original metadata-registration slot `0xFFE588` is unused. Searching every 32-bit executable word also cannot establish instruction boundaries or reachable ARM/Thumb functions. Before attempting noncontiguous register dataflow or CFG analysis, enumerate loader-declared initialization roots.

## Immutable provenance and scope

- Original APK SHA-256: `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`.
- Original `libil2cpp.so` SHA-256: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`.
- Original metadata SHA-256: `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`.
- Confirmed-static prior evidence: `R_ARM_RELATIVE` slot `0xFFE588` points to structural registration candidate `0xF92FD4`; neither callsite nor managed identity proven.
- New `audit_grais_init_roots_e4.py` validates exact native SHA before original audit, reads ELF32 ARM `PT_DYNAMIC`, enumerates `DT_INIT` and `DT_INIT_ARRAY/DT_INIT_ARRAYSZ`, reads file-backed pointers through `PT_LOAD`, checks watched section relocations, reports ARM/Thumb low-bit mode hints and executable-range membership. It refuses malformed/duplicate tags, invalid bounds, unbacked array entries and duplicate watched relocations. JSON output is exclusive-create.
- `implementation/tests/test_grais_init_roots_e4.py` exercises synthetic ARM/Thumb roots, no/empty arrays, missing/wrong/duplicate relocations, null/nonexecutable entries, malformed headers/tags/sizes and unknown-hash refusal.

## Verification and claim confidence

**Locally executed:** 15/15 synthetic Python unit tests PASS and Python compilation PASS in a local staging tree. This is *synthetic-tested*, not an original-ELF finding. The original native binary was not available locally; the existing GitHub Actions E4 workflow is wired to run this tool against the repository's hash-matched immutable original ELF. **Do not claim original root addresses or CI success until that run is inspected.**

**Confirmed-static/high**: prior exact-original relocation `0xFFE588 -> 0xF92FD4`, from [40098319051](https://github.com/despairarc000/cfmobileoffline/actions/runs/40098319051). **Unresolved**: actual dynamic initializer roots on this original binary; reachable ARM/Thumb instruction boundaries, init-to-registration call path, method definition 20570 identity, generic instantiations 1066/1100/1107, GRais/fdis runtime pointer identity and respawn lifecycle. A loader-declared initializer is a potential entry, **not** proof that it reads the registration slot.

## Falsifiers, rollback and exact next task

Inspect the new exact-original CI output. If the tool reports roots, select the root most plausibly leading to IL2CPP registration and decode a **bounded** ARM/Thumb control-flow slice from that root, respecting low-bit mode, instruction boundaries, branches and register clobbers; only then trace the slot `0xFFE588` to an actual registration call argument. If no dynamic roots are present, investigate `JNI_OnLoad` or other entry paths without inventing a callsite. If the ELF format differs, fix only the demonstrable parser assumption with fresh refusal tests; never bypass the exact native hash guard.

Rollback: revert the new read-only tool, tests, CI wiring, report and knowledge/plan updates. Original evidence, E3 payload, APK packaging, vendor binaries and keys are untouched. E4 remains unlinked/uninjected. E3 has host packaging but **no phone gameplay acceptance**; signed full APK and explicit device observation remain required.

## Verified exact-original GitHub Actions result — 2026-10-25

[GitHub Actions run 40111785536](https://github.com/despairarc000/cfmobileoffline/actions/runs/40111785536), job `120924854668`, completed **SUCCESS** against the exact native SHA. The new **15/15** synthetic/refusal tests passed in CI. The original ELF has **no DT_INIT** and an initializer array of **9 entries**, slots `0xF95ED0..0xF95EF0`, all file-backed executable targets with `R_ARM_RELATIVE` (symbol 0) relocations. The array supplies seven ARM-mode and two Thumb-mode function-pointer hints:

| Slot | Raw pointer | Decoded function RVA | Mode hint |
| --- | --- | --- | --- |
| 0xF95ED0 | 0x109064 | 0x109064 | ARM |
| 0xF95ED4 | 0x109480 | 0x109480 | ARM |
| 0xF95ED8 | 0x109520 | 0x109520 | ARM |
| 0xF95EDC | 0x109B94 | 0x109B94 | ARM |
| 0xF95EE0 | 0x109CD8 | 0x109CD8 | ARM |
| 0xF95EE4 | 0x109DE8 | 0x109DE8 | ARM |
| 0xF95EE8 | 0x109E88 | 0x109E88 | ARM |
| 0xF95EEC | 0x109FD9 | 0x109FD8 | Thumb |
| 0xF95EF0 | 0x10A011 | 0x10A010 | Thumb |

**Confidence: confirmed-static/high** for these loader-declared pointers and relocation records; **unresolved** for which initializer registers IL2CPP, whether it reads `0xFFE588`, and any reachable path/callee. The Thumb low bit is a mode hint, not proof that all instructions in a downstream call graph use that mode. **Exact next task:** bounded disassembly from these nine roots, preserving A32/T32 boundaries and branch/call targets, then establish the original registration argument flow. No E4 native injection, APK or device test.
