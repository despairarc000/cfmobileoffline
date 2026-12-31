# Isolated respawn: explicit unwind alternatives, independent rejection tests

**Result: HOLD, not a device-safe alternative.** This read-only continuation of [prior loader/unwind preflight](ISOLATED_RESPAWN_UNWIND_PREFLIGHT_2026-12-31.md) compares actual original EXIDX metadata with the exact existing authored wrapper. No transformed/executable vendor image, relocated table bytes, APK, signing or device operation. Re-read authorized original archived native into memory, verified full SHA-256 and both immutable authored manifest hashes. Scope is the same fictional game's isolated spawn guard; no game code implementation changed.

## Frameless alone does not solve unwind discovery

At the proposed new RX location, original EXIDX lookup for all 99 examined wrapper instruction states selects its terminal CANTUNWIND. Eliminating local saves in a hypothetical frameless source would make a finish-only stack recipe simpler; it **would not make that recipe discoverable** while the original index remains untouched. The existing guard also preserves r1/r2/r3/ip and APSR to respect the original side-specific transfers. Releasing these as mere ABI-volatile scratch at the isolated internal call boundary is not established equivalent. Do not claim a frameless rewrite is safe or implemented.

## Explicit per-range recipe appears mechanically correct in a narrow fixture

The authored wrapper CFG contains 9 contiguous unambiguous stack-depth ranges (0 or 16 bytes), plus two gap/end boundaries. Candidate recipe concept is finish for depth 0; advance virtual SP by 16 then finish for depth 16. As described in [Arm EHABI frame unwinding instructions](https://github.com/ARM-software/abi-aa/blob/main/ehabi32/ehabi32.rst#103frame-unwinding-instructions), finish supplies the return location from LR when PC was not otherwise restored. Those recipes leave r4–r11 untouched; the wrapper saves only the volatile r1/r2/r3/ip set, LR not overwritten. This model does not restore volatile values or claim full crash-context fidelity, actual exception personality behavior, ISA interruption midway through a write, or compliant per-function table segmentation. It tests a **candidate interpretation of instruction-address ranges** in the cited lookup style; actual EHABI function/fragment representation and actual Android normalization are additional prerequisites.

- 396/396 modeled stack/return/callee-saved-register cases pass when the appropriate range-specific recipe is selected (99 incoming PC-depth states × 4 supplied virtual contexts).
- A uniform finish-only recipe fails 376/396; a uniform +16 recipe fails 20/396 (prologue/epilogue). Both include positive controls and explain why one function-wide generic unwind record is inadequate for all asynchronous instruction PCs in this model.
- 269/269 sampled 4-byte PC locations in two projected non-code holes/end padding retain no-unwind markers. No runtime unwinder invocation or verified Android exception/out-of-band trace.

## Newly found fatal regression in naïve EXIDX relocation + append

A prospective table holding every old index entry in exactly the old order, old terminal marker retained, plus 11 appended range/gap markers, has 48,940 entries / 391,520 bytes. Original 48,929 entries were individually rebase-checked as integer PREL31 relative displacement arithmetic to one hypothetical equal file/virtual-origin table location; 34,687 original external descriptor targets and all original first-word targets can retain decoded identities, and the 8,649 compact/5,593 CANTUNWIND descriptor values are position-independent. **No table was serialized or materialized.** The hypothetical placement is not an approved PHDR/section mapping. The actual loader and unwinder may expose additional file-vs-VA normalization constraints.

This numerical success hides a semantic regression. [AOSP Android12 FindEntry](https://android.googlesource.com/platform/system/unwinding/+/refs/heads/android12-mainline-conscrypt-release/libunwindstack/ElfInterfaceArm.cpp) returns immediately on equal-address comparison. Merely increasing the count changes midpoint choices even for intact old duplicate rows. In the exact owner's nine repeated-start pairs, **5/9 select a different descriptor identity** after the appended 11 markers. Precisely four previously selected CANTUNWIND records become compact/external and one previously selected external becomes CANTUNWIND. Across 97,840 comparisons at all distinct old starts and the byte preceding each, these are the only five exact-start differences; zero start-minus-one changes. Counts are conditional on the modeled AOSP lookup, not actual crashes or a universal implementation guarantee. Keeping original row order/relative pointer targets alone demonstrably fails compatibility in this model.

A very narrow count-neutral alternative was checked before considering broader table alteration: omit only a strictly increasing interior boundary in the hypothetical new table, after the final original duplicate, where both the preceding and current descriptor are identical CANTUNWIND. This might preserve old early duplicate midpoint behavior without altering unwindable rows. We found **zero eligible adjacent CANTUNWIND boundaries after the last duplicate**, not even one of the required eleven. No original entries were removed. Do not introduce fabricated padding markers, reorder duplicates, alter old exception semantics, or assume an undocumented count adjustment is portable.

## Decision / next justified work

- No GO for a frameless-only rewrite or simple relocated EXIDX+append.
- A synthetic compact recipe and source-level per-PC proof are not evidence of EHABI compliance or actual unwinding.
- A wrapper-only DWARF CFI strategy could preserve original EXIDX counting and may be relevant for Android stacktrace collection (cited AOSP Step checks DWARF before EXIDX), but it is **not proof the EHABI language exception unwinder would cover a new frame**. It was not implemented or evaluated here. If further work is warranted, first validate exception/unwind semantics in a clean separately compiled ARM32 fixture with actual assembler/linker/real unwinder behavior, then decide whether original index compatibility and every live release gate can be maintained. Do not turn a missing new-unwind gate into a waived requirement.
- No new owner command or APK, no delivery allowed by this report.

## Reproduce

Stdlib only. Same exact authorized local original library and original Phase2-layout and authored spawn manifests as the [prior preflight](ISOLATED_RESPAWN_UNWIND_PREFLIGHT_2026-12-31.md). The implementation calls that prior auditor; no native image writer.

```sh
python3 -B implementation/compare_respawn_unwind_alternatives.py "$ORIGINAL_NATIVE" "$PHASE2_LAYOUT_MANIFEST" "$SPAWN_MANIFEST"
PYTHONPATH=implementation python3 -B -m unittest discover -s implementation/tests -p 'test_unwind_alternatives.py'
```

Four distinct new pure helper test methods pass (separated interval/gap, ambiguous per-PC depth rejection, two compact SP/LR recipes, signed PREL31 endpoints). Actual read-only index comparison and 396-case synthetic stack exercise results in [machine receipt](../evidence/manifests/ISOLATED_RESPAWN_UNWIND_ALTERNATIVES_2026-12-31.json). [Source](../../implementation/compare_respawn_unwind_alternatives.py). Original native and all vendor evidence remain unchanged.
