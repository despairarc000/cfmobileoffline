# Independent isolated-respawn loader and unwind preflight

**Disposition: 4KiB projected loading geometry plausible; explicit unwind-coverage NO-GO; device delivery HOLD.** This is an independent read-only audit of the existing [native adapter ff8c89a](https://github.com/despairarc000/cfmobileoffline/blob/ff8c89ae981306e64443158358e54762ae668cbf/research/ISOLATED_RESPAWN_NATIVE_ADAPTER_HOST.md), not a new transform. The complete existing user-authorized native archive was read into memory and matched length 16,776,768 and SHA-256 `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`; no vendor bytes written or returned. The exact previously authored layout and spawn manifests were independently hash-matched. No candidate bytes were materialized, no changes to APK, signing, permissions or integrity, no actual loader/unwinder/device execution.

## New independent evidence: the old unwind index cannot describe the authored wrappers

The original ELF has 29 section headers, including `.ARM.exidx` and `.ARM.extab`. The `.ARM.exidx` section address/offset/size matches the original sole PT_ARM_EXIDX. No original `.eh_frame`, `.debug_frame` or related named section was found in this section table. Its exact index bytes hash to `5042ec9062e9c2aaaf76d699abc5f91ee7d5bcdfe4f031c4902545dc6b457d5a`, 48,929 entries, nine duplicate starts, final entry CANTUNWIND at 0xd26764. This corroborates, rather than replaces, the archived [prior range census](OWNER_ELF_LAYOUT_2026-12-31.md). Original repeated starts are **not** a new-wrapper excuse to rewrite or reorder all existing unwind entries; original semantics at duplicates remain unresolved.

From exact authored [spawn manifest](https://github.com/despairarc000/cfmobileoffline/blob/f3e94fe119c63a3f72dfd44dc4bb66cc9f342f49/implementation/spawn_manifest.json), a bounded conservative CFG exploration enumerated **99 original authored wrapper instruction-address / incoming stack-depth states** (both conditional arms explored, no stock engine code executed):

- 94 states with 16 bytes of saved stack frame.
- 5 states with original caller SP.
- All three possible normal exits have original stack restored (1 ordinary return, 2 stock tail transfers).
- Zero of the 99 states lie in an original allocated executable section. That missing section association is not by itself a runtime loader refusal: program segments, not section names, govern mapping.

The new RX at 0x1081000 lies well past the original terminal entry. Applying the documented equality/predecessor lookup behavior in [AOSP Android 12 libunwindstack ElfInterfaceArm::FindEntry / StepExidx](https://android.googlesource.com/platform/system/unwinding/+/refs/heads/android12-mainline-conscrypt-release/libunwindstack/ElfInterfaceArm.cpp) to the exact index word identities: **99/99 states select its terminal CANTUNWIND**, whether tested as wrapper relative virtual addresses or projected file offsets. This is a conservative model of the cited lookup, not an invocation of the owner's Android unwinder, actual normalized PC or proof of a live crash. AOSP's EXIDX step treats the no-unwind status as a finished stack trace; the [Arm EHABI](https://github.com/ARM-software/abi-aa/blob/main/ehabi32/ehabi32.rst) distinguishes no-unwind from successful frame unwind. The guard has no internal linked calls in this reviewed authored CFG and ordinary exits restore SP, so this is not evidence of ordinary C++ throw-through frequency or Android launch failure. A fault, signal/crash recording or unwind while inside the guard can still need correct caller context.

**No valid new-wrapper unwind entry or coverage exists.** Merely adding one generic unwind descriptor for the entire wrapper would not establish correct asynchronous stack recovery: incoming stack depth differs in the prologue/body/epilogue. A future validated solution needs correct actual stack-state ranges, correct treatment for all wrapper exits, trustworthy discovery by the real unwinder, preservation of original index/sentinel/duplicate semantics, and independent exception/frame tests. An authored ordinary-call return test cannot replace this. This audit intentionally does not generate a new executable or propose to drop original unwind info.

## Android loader prerequisites (conditional geometry, not a load certificate)

The existing adapter relocates the PHDR table and adds exactly one RX segment. The auditor projects only these descriptor values from exact old ELF + authored plan, independently of the adapter's writer; existing original DYNAMIC and string-table section file extents and linked section type are checked, as is original PT_DYNAMIC offset/RVA/size agreement. Original ELF e_shoff/shnum bounds remain inside the original file.

| Selected static check | Original | Projected adapter |
|---|---|---|
| 4KiB LOAD congruence, alignment, bounded file spans, disjoint page-rounded VM ranges | pass | pass |
| Strict 16KiB form of same alignment/congruence/nonoverlap tests | fail | fail |
| Nonzero aligned PHDR file range, nine entries below table-size bound | pass (8 entries) | pass (9 entries) |
| PT_PHDR uniquely first, table fully covered by a readable file-backed LOAD with matching offset | pass | pass |
| New wrapper unwind | not a new wrapper | **missing; HOLD** |

Published [AOSP Android16 linker ElfReader](https://android.googlesource.com/platform/bionic/+/android16-release/linker/linker_phdr.cpp) reads PHDR/section table extents, DYNAMIC, LOAD alignment and mapped PT_PHDR; its explicit PT_PHDR route checks whether the loaded table fits a file-backed LOAD. The independently verified static checks are consistent with that selected path on **4KiB** geometry. They do not execute bionic, reserve/map address space, resolve libraries or relocations, check target Android API/ABI, verify package alignment/extraction mode or signer, or certify original/new runtime behavior. The owner reported a 4KiB page argument earlier, not a trustworthy independently measured actual environment in this audit. No 16KiB compatibility mode conclusion or change is implied. Android APK-native mapping/extracted-file behavior, native ABI availability, loader runtime and verified signed fallback remain separate prerequisites.

## Reproduction

Source: [audit_respawn_unwind.py](../../implementation/audit_respawn_unwind.py). Stdlib only. Provide authorized local exact original library and the two existing authored immutable manifest files. No network calls in the script, no ELF/manifest modification.

```sh
python3 -B implementation/audit_respawn_unwind.py "$ORIGINAL_NATIVE" "$PHASE2_LAYOUT_MANIFEST" "$SPAWN_MANIFEST"
PYTHONPATH=implementation python3 -B -m unittest discover -s implementation/tests
```

Required input file SHA-256:
- original native: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`
- prior Phase2 layout manifest (d165d9f): `258166d57ae5f35f4dd4bfc3dbdf9d33885720730b6ee4675268fafc72090eeb`
- isolated spawn manifest (f3e94fe): `7cf5a0a9e13c3874d43088305f3a1dcd15f44dff60746590746393841f7fbdf6`

Actual original read-only audit passed its stated geometry/index checks; five independent helper fixture test methods passed (lookup boundaries, duplicate equality selection, PREL31 endpoints/rejection, absent/mismatched PHDR file backing, 4KiB vs 16KiB distinction). [Machine receipt](../evidence/manifests/ISOLATED_RESPAWN_UNWIND_PREFLIGHT_2026-12-31.json). Test result is source inspection plus a modeled original index lookup and authored wrapper CFG, not runtime unwind or loaded Android code. No owner action induced.
