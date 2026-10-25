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

**Executed locally:** initial 14/14 synthetic tests PASS and Python compilation PASS; after adding v27 token-decoder coverage, 16/16 local tests PASS. These tests use constructed ELF32 fixtures; they do not inspect the authentic original ELF.

**Original-ELF CI result:** subsequently verified in run 40086435881, as detailed below. Do not infer original relocation type or target-cell address from the synthetic tests. In particular, the tool reports `all_three_direct_relative_and_distinct` but does not silently assume it is true.

The original native, metadata, E3 payload/specification, and phone installation were not modified. E4 is still an unintegrated native C policy.

## Exact-original CI findings — 2026-10-24

GitHub Actions [run 40086435881](https://github.com/despairarc000/cfmobileoffline/actions/runs/40086435881), job `120850228004`, **SUCCESS**. The workflow verified the complete original native SHA-256, executed **14/14 synthetic relocation/refusal tests**, ran the new original-ELF audit, and retained passing preceding original ARM replays. The exact original ELF has these independently read relocation and cell values:

| GRais field | GOT slot | Relocation | Original target cell RVA | Original cell word | IL2CPP v27 usage classification |
| --- | --- | --- | --- | --- | --- |
| AIHP +0x50 | `0xFFEE70` | `R_ARM_RELATIVE`, REL, symbol 0 | `0xFD42E4` | `0xC0007699` | MethodRef, index `0x3B4C`, unresolved |
| cess +0x48 | `0xFFEE74` | `R_ARM_RELATIVE`, REL, symbol 0 | `0xFD43A4` | `0xC00076FB` | MethodRef, index `0x3B7D`, unresolved |
| fdis +0x4C | `0xFFEE78` | `R_ARM_RELATIVE`, REL, symbol 0 | `0xFD43C0` | `0xC0007709` | MethodRef, index `0x3B84`, unresolved |

All three native relocation targets are distinct and file-backed. The original `0x6A3B5C..0x6A3BDC` shared callee prefix SHA-256 is `0b46a0f4d2fa41557115ee010011b17c9e11d3fb679304076881120d4bf3bc7b`. A32 direct-BL word patterns in that bounded prefix target `0x25D980` and `0x25DA38`; they do not identify the full method.

**Important correction to the prior replay terminology:** these three original cells do **not** contain unresolved TypeInfo usage tokens. Their high three bits are `110` (usage kind 6, **MethodRef**) and their low bit is set. Under the metadata-v27 encoding, the source index is `(word & 0x1FFFFFFE) >> 1`. The earlier `TYPE_FIXTURES` in `replay_grais_cache_args_e4.py` are synthetic `r1` pointer values; that replay cannot establish real type arguments. The more accurate hypothesis is that `r1` carries a resolved generic **MethodInfo** reference for three distinct calls, potentially `GetComponent<T>`, but the exact generic methods and callee are **not yet resolved**. Do not treat `r1` as a proven `Il2CppClass*` type token.

Encoding cross-check: [Il2CppInspector MetadataUsage.cs](https://github.com/djkaty/Il2CppInspector/blob/master/Il2CppInspector.Common/IL2CPP/MetadataUsage.cs) and [IL2CPP metadata usage overview](https://katyscode.wordpress.com/2021/01/14/il2cppinspector-tutorial-working-with-code-in-il2cpp-dll-injection-projects/). These describe the v27 unresolved-token low bit and usage-kind/index decoding. The *original three words* above came from the exact project ELF CI, not those external sources.

A stricter follow-up GitHub Actions [run 40086586352](https://github.com/despairarc000/cfmobileoffline/actions/runs/40086586352), job `120850670842`, also completed **SUCCESS**. It ran **16/16** synthetic relocation/metadata-decoder tests and enforced exact-original `R_ARM_RELATIVE`, cell RVAs, MethodRef token words, v27 source indices and unresolved-token flags. The prior ARM replay stages remained passing. The native hash gate was not relaxed.

The audit now decodes v27 tokens and the stricter workflow requires the **exact three original relocations, cell RVAs, MethodRef words and indices**. This is static native evidence, **not** live MethodInfo pointer identity, a complete `0x6A3B5C` body trace, or a device result. Next resolve MethodRef source indices `0x3B4C/0x3B7D/0x3B84` against the authentic metadata-registration/generic-method tables, then verify the common callee contract before any E4 hook.

## Interpretation and next falsifiable test

The three slots are independently identified by original PC-relative loads, but **the managed type behind each remains unproven**. An `R_ARM_RELATIVE` relocation can establish how the loader adjusts a slot's pointer to a native cell; it cannot establish which managed class the cell represents or whether the cell has been initialized at runtime. An initially zero-filled cell is consistent with lazy runtime initialization, not proof of its type.

After original-ELF CI, inspect the exact three relocation entries, target-cell RVAs and shared callee prefix. Independently map the candidate cells to metadata registration/initialization references and inspect the common callee's actual control flow before claiming a typed Unity component lookup. Fail closed if any slot is unrelocated, aliased, symbol-bearing, or outside a mapped segment. Next, map `fdis` callback lifetime and TD/GRais death/respawn generation, then design a reversible E4 hook only after the ownership gates.

**Rollback:** revert this new read-only script, test, workflow additions and research links. No native binary or APK rollback is required.
