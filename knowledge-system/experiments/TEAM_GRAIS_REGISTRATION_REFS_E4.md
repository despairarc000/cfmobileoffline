# E4 — original ARM32 metadata-registration pointer-reference audit

Date: 2026-10-24. Branch: `work/hourly-native-development-2026-10-24`, existing draft PR #21 targeting `version3/implementation3`. This is **read-only ELF research**, not an E4 hook or a playable APK.

## Narrow question

Does the exact original `libil2cpp.so` contain loader-relative pointer relocations whose addend is the unique **structural** metadata-registration candidate `0xF92FD4`? Such a reference would independently corroborate that the address is intentionally referenced by native data, but **not** prove which initialization function consumes it.

## Source and confidence

- Immutable original APK SHA-256: `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`.
- Immutable original ARM32 native SHA-256: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`.
- Immutable original `global-metadata.dat` SHA-256: `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`.
- Prior original-ELF CI [40094759527](https://github.com/despairarc000/cfmobileoffline/actions/runs/40094759527) identified one **structural candidate**, not an independently established runtime registration: RVA `0xF92FD4`, MethodSpecs `0xE97478`, watched MethodRef source indices `0x3B4C/0x3B7D/0x3B84` with method-definition `20570` and method-inst indices `1066/1100/1107`. See [prior report](TEAM_GRAIS_METHODSPEC_E4_CANDIDATES.md).
- Evidence labels: **confirmed-static/high** for exact original prior scanner outputs; **inferred/medium** for candidate registration identity; **unresolved** for original registration callsite, managed method identity and Unity runtime pointer ownership.

## Concrete implementation

`knowledge-system/evidence/diagnostics/audit_grais_registration_refs_e4.py` independently parses original ELF32 ARM section relocations and distinguishes `SHT_REL` implicit addends from `SHT_RELA` explicit addends. It records only `R_ARM_RELATIVE` (23), symbol-index-zero relocations that point **exactly** to `0xF92FD4`; rejects malformed sections, duplicate or unaligned matching pointer relocations. A separate bounded raw-word scan reports coincidental/unrelocated words without calling them pointer evidence. It rechecks the full original native SHA, structural registration candidate, and three prior MethodSpec row values before reporting.

`implementation/tests/test_grais_registration_refs_e4.py` provides **13 synthetic** cases for REL/RELA, symbol/type exclusion, different target, duplicate, alignment, malformed headers, raw-word handling, limit and exact-build refusal. `.github/workflows/e4-readonly-replay.yml` runs both the synthetic tests and original-native audit, prints actual matches, and **does not require a positive count**. A zero match is legitimate negative evidence for this particular relocation mechanism, not proof that the registration is unused.

## Verification and limitations

At initial commit, original-ELF CI is **pending**; no relocation reference count is asserted before its output is inspected. A passing synthetic test cannot establish original binary callsite identity. Even a real pointer relocation cannot establish that `il2cpp_codegen_register` receives it, nor resolve `GetComponent<T>` or the three component types. No Android/Unity gameplay, Shanxi controller runtime, death/respawn ownership, E4 injection, signed APK, or E3 phone acceptance is claimed.

## Falsifier and exact next task

Inspect original-ELF CI results. If relocation pointers exist, trace their **actual ARM32 loads/calls** through native initialization to a register argument of `il2cpp_codegen_register`; verify the same RVA at the call boundary and identify code-registration/options arguments. If no relocation exists, inspect PC-relative literal/data references and the exact initialization chain instead of loosening the build guard. Then resolve method-definition `20570` and method-inst `1066/1100/1107` against the exact SHA-matched metadata. Only afterward investigate per-spawn GRais/fdis lifecycle and E4 integration.

**Rollback:** revert the new read-only script, tests, CI stage, report, routing/handoff and technical-plan additions. No immutable evidence, vendor library, original APK, E3 payload, signing key, or device log was changed.
