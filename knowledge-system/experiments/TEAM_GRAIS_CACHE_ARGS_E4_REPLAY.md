# E4 — original GRais.Start typed-argument/GOT replay

Date: 2026-10-24. Working branch: `work/hourly-native-development-2026-10-24`. Draft PR #21 targets `version3/implementation3`. **Read-only original ARM32 host execution; no E4 native injection, modified ELF/APK, or Android gameplay acceptance.**

> **Follow-up correction (2026-10-24):** The exact original GOT relocation audit established that the three file-backed cells contain **unresolved IL2CPP metadata-v27 MethodRef tokens** `0xC0007699`, `0xC00076FB`, `0xC0007709` (source indices `0x3B4C`, `0x3B7D`, `0x3B84`), **not TypeInfo tokens**. The emulator's `TYPE_FIXTURES` are arbitrary stand-in `r1` pointer values; their variable name does not establish the runtime argument type. `r1` may be a resolved generic `MethodInfo*`, but the exact methods and common callee remain unresolved. See [the original-ELF GOT audit](TEAM_GRAIS_GOT_RELOC_E4_AUDIT.md) and its CI evidence. The six prior original-instruction scenarios remain valid for register/dataflow behavior, not managed type identity.

## Provenance and method boundary

- Immutable original APK SHA-256: `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`.
- Immutable original ARM32 `libil2cpp.so` SHA-256: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`.
- Immutable original metadata SHA-256: `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`.
- Original `GRais.Start` method starts at `0xD17F88`. This replay executes **only** the contiguous 18 original A32 instructions `0xD184B8..0xD184FC` (exclusive end `0xD18500`), not the complete Start method or the shared callee body.
- Before execution, `replay_grais_cache_args_e4.py` checks the **entire** original ELF SHA-256 and the exact 18 original opcode words. It uses actual PT_LOAD mappings and R_ARM_RELATIVE relocations in Unicorn. It does not overwrite recovered evidence.

## Confirmed original instruction path

The original code performs three consecutive six-instruction sequences: PC-relative literal load, PC-indexed GOT load, type-pointer-cell dereference into `r1`, `MOV r0,r4`, `BL 0x6A3B5C`, and `STR r0,[r4,#field]`.

| Recovered field candidate | Literal RVA | GOT slot RVA | Call RVA | Store RVA/offset |
| --- | --- | --- | --- | --- |
| `GRais.AIHP` | `0xD185E4` | **`0xFFEE70`** | `0xD184C8` | `0xD184CC / +0x50` |
| `GRais.cess` | `0xD185E8` | **`0xFFEE74`** | `0xD184E0` | `0xD184E4 / +0x48` |
| `GRais.fdis` | `0xD185EC` | **`0xFFEE78`** | `0xD184F8` | `0xD184FC / +0x4C` |

The three consecutive GOT slot RVAs above were computed from **exact original file-backed PC-relative literals** and observed in the successful original-ELF CI replay. The three original relocated GOT target addresses were also required to be aligned, mapped, and distinct. The replay **replaces only the emulator's three target-cell contents** with distinct synthetic type-pointer fixtures; therefore it does **not** identify the original runtime type pointers, their classes, or the actual managed method at `0x6A3B5C`. The original instruction pattern is consistent with a typed component lookup, but the callee identity remains **unresolved**.

## New code and executed verification

- `knowledge-system/evidence/diagnostics/replay_grais_cache_args_e4.py`: executes the original 18 A32 instructions and intercepts each shared `BL` at the actual target RVA; checks `r0 == fixture GRais receiver`, distinct expected `r1` fixture arguments, exact LR/return sites, exactly three writes to the intended fields, no other object writes, callee-saved general/VFP registers, SP, final PC and ASLR load bias.
- `implementation/tests/test_grais_cache_args_e4.py`: **14 synthetic guard/refusal tests** for changed literal/GOT/type dereference, receiver, call, store, truncation, GOT alias/alignment, signed PC-relative offsets and unknown native SHA.
- `.github/workflows/e4-readonly-replay.yml`: executes both the synthetic tests and the exact-original ELF replay. JSON evidence is written exclusively to the temporary runner directory.

GitHub Actions **run [40082561168](https://github.com/despairarc000/cfmobileoffline/actions/runs/40082561168), job 120838929288: SUCCESS**. The new synthetic test step passed **14/14**. The original ELF replay passed **6/6 scenarios** (two load biases `0` and `0x40000000` × three independent component-return vectors: all null, all distinct nonnull, mixed). Each scenario executed 18 original A32 instructions plus three intercepted/mock call entries; the preceding E4 and original `fdis` replay gates also passed. A local preflight of the same 14 tests used temporary import stubs, so **CI with the repository's actual modules** is the authoritative synthetic result. Original ARM/Unity internal-call implementation, full Start execution and device acceptance were not tested.

## Confidence and boundaries

**High / confirmed-static + host original ARM execution:** the three original argument setup/call/store sequences execute as modeled under relocation-aware original ELF mapping with controlled pointer fixtures. The original GOT slot RVAs are distinct and the three call/store fields remain separate.

**Unresolved:** actual IL2CPP type identities behind the GOT slots, exact identity/side effects of the shared callee `0x6A3B5C`, true `GRais.this` in a live Shanxi match, lifetime of `fdis` across death/respawn, coroutine cancellation, E4 sensor freshness integration, and actual Android gameplay. The mock callee returns arbitrary controlled values; no real `GetComponent` result is claimed. This test does not prove that the original game initializes all three components correctly.

**Next bounded test:** independently trace each original GOT slot through the native relocation/metadata references to identify its type, and audit `0x6A3B5C` for a type-safe component-lookup contract. Compare recovered `GRais` field declarations and prefab component identities. Fail closed on aliases, mismatched type ownership or unexpected ABI behavior. Only after that design an E4 per-spawn epoch and reversible hook; obtain a complete signed APK and on-phone observations before claiming gameplay success.

**Rollback:** revert the new diagnostic, tests, workflow edits, this record and its ICM route. Original evidence, E3 native spec and APK are unchanged.
