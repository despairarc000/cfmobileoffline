# E4 — original GRais.Start GOT relocation and callee-prefix audit

Date: 2026-10-24. Working branch: `work/hourly-native-development-2026-10-24`. Draft PR #21 targets `version3/implementation3`. **Read-only native analysis, not a gameplay patch, live Unity trace, or Android acceptance.**

## Source/build identity

- Original APK SHA-256: `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`.
- Original ARM32 native SHA-256: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`.
- Original metadata SHA-256: `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`.
- Previous original-ARM replay: [TEAM_GRAIS_CACHE_ARGS_E4_REPLAY.md](TEAM_GRAIS_CACHE_ARGS_E4_REPLAY.md) verified the **three GOT slot RVAs**, `0xFFEE70/74/78`, through literal loads and mocked type arguments. It did **not** resolve original type pointers.

## New executable work

- `knowledge-system/evidence/diagnostics/audit_grais_got_reloc_e4.py`: exact-native-hash gate; independent ELF32/ARM section/program-header parsing; watches the three original GOT slots in `SHT_REL/SHT_RELA` without modifying them; distinguishes `R_ARM_RELATIVE` with symbol index zero from symbol-bearing or other relocation types; follows original file-backed/BSS pointer-cell candidates only when safe; rejects duplicate watched relocations and invalid ELF bounds; hashes and records the first `0x80` bytes at original shared call target `0x6A3B5C`, with possible A32 direct-BL word patterns. It **does not** label the target as `GetComponent<T>` or resolve managed types.
- `implementation/tests/test_grais_got_reloc_e4.py`: 14 synthetic positive/refusal cases covering relative pointer cells, duplicate/invalid relocation entries, ELF bounds, zero-filled cells, aliased cells, RELA vs REL, symbol-bearing relocations and unknown original hashes.
- `.github/workflows/e4-readonly-replay.yml`: runs the 14 tests and the exact-original native audit; logs the three watched relocation classifications and candidate target-cell addresses. Output is exclusively in `$RUNNER_TEMP` and the workflow logs; no proprietary native/APK artifact is uploaded.

## Verification and evidence status

**Executed locally:** 14/14 synthetic tests PASS and Python compilation PASS. These tests use constructed ELF32 fixtures; they do not inspect the authentic original ELF.

**Original-ELF CI result:** pending verification at the time this record was first committed. Do not infer original relocation type or target-cell address from the synthetic tests. In particular, the tool reports `all_three_direct_relative_and_distinct` but does not silently assume it is true.

The original native, metadata, E3 payload/specification, and phone installation were not modified. E4 is still an unintegrated native C policy.

## Interpretation and next falsifiable test

The three slots are independently identified by original PC-relative loads, but **the managed type behind each remains unproven**. An `R_ARM_RELATIVE` relocation can establish how the loader adjusts a slot's pointer to a native cell; it cannot establish which managed class the cell represents or whether the cell has been initialized at runtime. An initially zero-filled cell is consistent with lazy runtime initialization, not proof of its type.

After original-ELF CI, inspect the exact three relocation entries, target-cell RVAs and shared callee prefix. Independently map the candidate cells to metadata registration/initialization references and inspect the common callee's actual control flow before claiming a typed Unity component lookup. Fail closed if any slot is unrelocated, aliased, symbol-bearing, or outside a mapped segment. Next, map `fdis` callback lifetime and TD/GRais death/respawn generation, then design a reversible E4 hook only after the ownership gates.

**Rollback:** revert this new read-only script, test, workflow additions and research links. No native binary or APK rollback is required.
