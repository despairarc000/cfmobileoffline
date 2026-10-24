# E4 — MethodRef source indices to MethodSpec candidates

Date: 2026-10-24. Branch: `work/hourly-native-development-2026-10-24`. Draft PR #21 -> `version3/implementation3`. **Read-only native analysis. No E4 hook, modified original, signed APK or phone acceptance.**

## Claim and source identity

The original ARM32 native `libil2cpp.so` SHA-256 is `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`. Original APK SHA-256 is `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`; original `global-metadata.dat` SHA-256 is `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`.

Previous exact-original CI identified three **unresolved IL2CPP v27 MethodRef** cells at `0xFD42E4`, `0xFD43A4`, `0xFD43C0`, carrying tokens `0xC0007699`, `0xC00076FB`, `0xC0007709`. Their decoded source indices are `0x3B4C`, `0x3B7D`, `0x3B84`. See [GOT relocation audit](TEAM_GRAIS_GOT_RELOC_E4_AUDIT.md).

**External layout hypothesis, medium confidence / inferred for this build:** Unity IL2CPP's `MethodRef` usage is a generic-method reference whose decoded index addresses an `Il2CppMethodSpec` in `Il2CppMetadataRegistration.methodSpecs`, **not** the registration's separate `genericMethodTable`. The `Il2CppMethodSpec` record has three signed 32-bit indices: method definition, class generic instantiation, method generic instantiation. See upstream `GlobalMetadata.cpp` `GetGenericMethodFromIndex` and Il2CppDumper's `Il2CppMetadataRegistration`/`Il2CppMethodSpec` definitions:

- https://github.com/Rigyuki/il2cpp/blob/main/vm/GlobalMetadata.cpp
- https://github.com/Perfare/Il2CppDumper/blob/master/Il2CppDumper/Il2Cpp/Il2CppClass.cs

These external references explain the **candidate structure**, not the original game's registration RVA, method names, generic types or runtime pointers.

## New executable audit

`knowledge-system/evidence/diagnostics/audit_grais_methodspec_e4.py`:

1. Refuses any ELF whose **complete SHA-256** differs from the original native. Uses the existing ARM32 ELF PT_LOAD parser to translate RVA to file-backed bytes; never changes input.
2. Searches 4-byte-aligned file-backed PT_LOAD addresses for a plausible **eight count/pointer-pair** 32-bit metadata registration. This is deliberately a **heuristic candidate scan**, not discovery of the actual registration call site. Every count and pointer is bounded; absent/BSS/unmapped/misaligned tables are rejected.
3. Reads only three `Il2CppMethodSpec` rows from candidate `methodSpecs` tables at the source indices above. Rejects invalid method-definition or generic-instantiation indices; reports whether all three reference the same method definition and distinct method instantiations, **without assuming either is true**.
4. Caps reported candidates and reports truncation. If no candidates are found, the result is **unresolved**, not proof the metadata-registration table is absent. Strict file-backed/pointer assumptions may yield false negatives.
5. Explicitly reports `registration_identity_confirmed=false`, `generic_method_identity_confirmed=false`, `component_type_identity_confirmed=false`, `runtime_component_pointer_confirmed=false`, `android_gameplay_verified=false`, `native_or_apk_modified=false`. Candidate addresses and rows are **not validated runtime identities**.

The scanner does **not** parse `global-metadata.dat` or identify `GetComponent<T>` yet. It cannot establish which generic method or component each row names. Even if all three share a method-definition index, that alone would not prove `GetComponent<T>`.

## Verification and confidence

**Executed locally:** 16/16 synthetic tests PASS (Python 3) using a minimal local copy of the existing ELF segment helper; syntax compilation PASS. Cases include valid rows, candidate search, different method-definition indices, bad table pointer/count, invalid generic instantiation, negative method definition, non-generic rows, misalignment, unmapped metadata usages, malformed ELF, unknown original SHA and candidate limit. This is **not** original-ELF verification. The committed GitHub Actions workflow runs the same suite using the actual repository helper and scans the exact original ELF, but **its result must be checked separately**.

**Evidence label:** `confirmed-static` for previous original GOT MethodRef tokens; `proposed/inferred` for matching these indices to a particular registration table until the exact original scanner output and actual registration call-site linkage are inspected. No confirmed-runtime or gameplay evidence.

## Smallest next falsifiable test

Inspect the exact-original CI JSON/log for structural candidate count and the three MethodSpec rows. If unique and structurally plausible, independently locate the original `Il2CppMetadataRegistration` registration call site and verify its pointer equals the candidate RVA; validate method-definition index against the hash-matched `global-metadata.dat` method definitions and resolve generic instantiation indices to the three managed component types. If none/ambiguous, improve the locator rather than guessing. Then map `fdis` lifetime through TD/`GRais` death/respawn and design a reversible E4 hook only after ownership gates.

**Rollback:** revert the read-only script, synthetic tests, workflow stage and this report. Original ELF, metadata, E3 payload and APK remain unchanged.


## Original-ELF CI feedback and tightened false-positive gate

GitHub Actions [run 40090564668](https://github.com/despairarc000/cfmobileoffline/actions/runs/40090564668) **SUCCESS** (exact original SHA verified, existing ARM replays and initial 15 synthetic MethodSpec tests passed). The first structural scanner returned **six candidates, zero truncation**. They are **not confirmed registration tables**: examples have methodSpecsCount 1,486,256 and 1,941,528, with address-like neighboring count values and three unrelated apparent method definitions; other candidates contain zero/overlapping records. Those are warning signs of interpreting unrelated native data as a registration structure, not evidence of six genuine registrations.

The scanner was tightened to reject address-like counts above a conservative 250,000 for the five leading registration fields, with an additional refusal regression (now 16 synthetic cases). **This threshold is heuristic, not a verified count for this game.** The stricter original-ELF CI run must be inspected before reporting its candidate count. A zero result would mean **no candidate under the strict filter**, not that MethodSpec resolution is impossible.

The next gate remains an independently located native registration callsite and `global-metadata.dat` cross-check. Do not treat heuristic candidates as resolved methods or patch the game from these addresses.


### Stricter original-ELF result (verified)

GitHub Actions [run 40090687794](https://github.com/despairarc000/cfmobileoffline/actions/runs/40090687794) completed **SUCCESS**. The exact original native SHA gate passed; the committed **16/16** MethodSpec synthetic tests passed in the repository checkout. The stricter original-ELF candidate scan returned **0 candidates**, `scan_truncated=false`. This is a **negative result for this specific heuristic**, not evidence that the original has no `Il2CppMetadataRegistration`. It prevents misreporting the six loose, suspicious matches as resolved methods.

**Next corrective direction:** stop relying on count-only pattern scanning. Identify the actual native metadata registration pointer from the original registration initialization call chain or a trustworthy generated mapping, then decode `methodSpecs` using that anchored pointer. Confirm the target layout and `global-metadata.dat` method/instantiation indices before labeling any component. No E4 hook is authorized by these results.


## Run 11 — optional metadataUsages layout correction (2026-10-24)

**Claim (medium confidence, inferred from published IL2CPP layout):** The final `Il2CppMetadataRegistration.metadataUsagesCount` may legitimately be zero, with a NULL pointer. The previous structural scanner rejected all zero counts and dereferenced every pointer, which could exclude a real generated registration. Sources: https://reimu.moe/2024/06/09/IL2Cpp-String-Literals/ and https://katyscode.wordpress.com/2020/12/27/il2cpp-part-2/. Neither proves the exact original game's count.

**Concrete native tooling:** `audit_grais_methodspec_e4.py` now accepts (0, NULL) only for the optional final metadata-usages pair. Nonempty NULL and unmapped non-NULL pointers are still rejected; all original-native SHA, MethodSpec index and file-backed table guards remain. Five new synthetic tests cover acceptance, discovery and refusals. CI now triggers on the scanner/test paths and reports whether a candidate has empty metadata usages.

**Confidence/provenance:** High for the former scanner's source-code exclusion bug; medium for this external layout applying to the Unity 2020.3/v27 binary; unverified for any newly discovered original registration candidate until fresh CI. The previous exact-original strict scan returned **0 candidates** in run 40090687794. Do not mistake structural matches for registration-callsite proof or component identity.

**Falsifier / next task:** Inspect the new exact-original CI count and any rows, then independently anchor the true metadata-registration pointer through original native initialization before resolving MethodSpec definitions and generic type instantiations. No E4 hook, signed APK, E3 modification or Android gameplay result. **Rollback:** revert the scanner/tests/workflow and this documentation update. Immutable source artifacts remain untouched.


### Run 11 exact-original CI result — unique structural candidate, not callsite proof

[GitHub Actions run 40094759527](https://github.com/despairarc000/cfmobileoffline/actions/runs/40094759527), job 120874574706, completed **SUCCESS** on the exact original native SHA `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`. All **21/21 MethodSpec synthetic tests** passed (the prior 16 plus five new optional-metadata-usages cases), and the original-ELF read-only scan found **one structural candidate**, `scan_truncated=false`:

| Original candidate field | Observed value |
| --- | --- |
| Candidate registration RVA | `0xF92FD4` |
| `genericClassesCount` | 1,815 |
| `genericInstsCount` | 1,296 |
| `genericMethodTableCount` | 15,096 |
| `typesCount` | 10,760 |
| `methodSpecsCount` | 15,964 |
| `methodSpecs` table RVA | `0xE97478` |
| `fieldOffsetsCount` / `typeDefinitionsSizesCount` | 4,593 / 4,593 |
| `metadataUsagesCount` | **0**, pointer NULL |

All three watched MethodRef source indices now decode into rows of this **candidate** table:

| Source index | MethodSpec RVA | Method-definition index | Class-inst index | Method-inst index |
| --- | --- | --- | --- | --- |
| `0x3B4C` | `0xEC3C08` | 20570 | -1 | 1066 |
| `0x3B7D` | `0xEC3E54` | 20570 | -1 | 1100 |
| `0x3B84` | `0xEC3EA8` | 20570 | -1 | 1107 |

**Claim / confidence:** High for the *hash-matched scanner output* and row values; **medium, inferred** that this unique coherent structure is the actual `Il2CppMetadataRegistration`. Three identical method-definition indices with distinct method-instantiation indices, sensible counts, and equal type-layout counts strengthen the hypothesis but do **not** prove the native registration callsite or that method definition 20570 is `GetComponent<T>`.

**Next falsifier:** Independently trace the original `s_Il2CppCodegenRegistration` / `il2cpp_codegen_register` initialization path to prove it passes `0xF92FD4` as metadata registration. Then resolve method definition 20570 and generic instantiation types 1066/1100/1107 against the exact SHA-matched `global-metadata.dat`. No runtime pointer/respawn proof, no E4 hook, no signed APK or phone acceptance. The original and E3 remain unchanged.
