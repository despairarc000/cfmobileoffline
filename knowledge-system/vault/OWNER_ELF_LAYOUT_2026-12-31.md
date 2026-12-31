# Owner-local ELF layout receipt — 31 December 2026

**Evidence level: user-observation (owner-reported static tool receipt).** On 31 December at 07:36 UTC the owner posted output after running the [pinned read-only tool at 23b59d1](https://github.com/despairarc000/cfmobileoffline/blob/23b59d14a6c11f1e36949cafb7342041b71cbac9/implementation/collect_elf_layout.py). The tool's SHA-256 verification was reported OK. The [unaltered JSON body of the receipt](../evidence/manifests/OWNER_ELF_LAYOUT_RECEIPT_2026-12-31.json) preserves all measured fields and explicit false/unresolved values; shell prompt and local path excluded. No owner archive or vendor payload was transferred. The optional signed-control path was not supplied.

## New observations

- The owner's actual original archive/native hashes match the older pinned input (not the separate Softonic bundle); source SHA rechecked. ELF32 little-endian ARM ET_DYN, eight program headers, mapped PHDR, original RX/RW permissions, reported 4096-byte page congruence and disjoint page-rounded virtual ranges. This matches the earlier historical E3 geometry reconstructed from its metadata, but is now owner-local static evidence.
- Original first RX LOAD: offset/VA 0, file/memory size 16,121,904. Original RW LOAD: offset 16,125,648; VA 16,129,744; file size 649,244; memory size 1,169,968. Both p_align 4096. Original next page-aligned file offset 16,777,216 (0x1000000); next VM boundary 17,301,504 (0x1080000). These are original-layout boundary facts, not authorization or proof of a new segment mapping.
- Existing `liblog.so` NEEDED; `__android_log_print` undefined function import symbol index 569, exactly one reported R_ARM_JUMP_SLOT (22) at relocation index 77, relocation RVA 1,064,264, writable/non-executable target RVA 16,774,940, 1,089 PLT REL entries. This establishes import relocation metadata, not the resolved PLT instruction address or logger-call ABI.
- All six original stored ARMv7 .so entries have nonzero offsets modulo 4096: 2,388, 1,756, 1,692, 1,336, 3,520, 2,616 respectively in receipt order. No assertion about native extraction settings, working signed control alignment, or cryptographic verification. Original and separately signed unchanged control are owner-reported playable; do not reinterpret that as proven direct APK mmap or change manifest/security settings to force it.

## EXIDX diagnostic remains unresolved

Actual PT_ARM_EXIDX RVA/file offset 13,789,028, length 391,432 (48,929 records). The checker refused the index with `exidx_unsorted_or_duplicate_start`. The failure is deliberately broad: the v1 checker decoded a PREL31 target, stripped the low Thumb bit, and required each normalized address to be strictly greater than its predecessor. It exits on the first equality or decrease and did not preserve the offending pair or characterize the remainder. Therefore this result alone does **not** prove the original table malformed, an actual descending raw target, or that any repeated entries are safe/legitimate.

The Arm EHABI [index ordering requirement](https://github.com/ARM-software/abi-aa/blob/main/ehabi32/ehabi32.rst) requires increasing function addresses; [AAELF32 PREL31](https://github.com/ARM-software/abi-aa/blob/main/aaelf32/aaelf32.rst) permits a Thumb bit in its relocated target. The cited [AOSP ARM unwinder](https://android.googlesource.com/platform/system/unwinding/+/refs/heads/android12-mainline-conscrypt-release/libunwindstack/ElfInterfaceArm.cpp) decodes sign-extended relative targets and binary-searches those values. Hence distinguish raw duplicate, raw descending, normalized duplicate with differing Thumb bit, and conflicting unwind descriptor classification before interpreting the error. A terminal CANTUNWIND entry or mapped range alone cannot prove safe unwinding through a newly added wrapper.

**Follow-up completed without another phone test.** See [bounded archived EXIDX census](#bounded-archived-exidx-census-and-diagnosis) below. The original owner's v1 receipt is unchanged; its refusal has an independently characterized cause.

## Native experiment gate

Keep original RW ownership unchanged. Isolated RX and RW are a proposed placement architecture, not a shipped observer. The exact linked wrapper, correct logger dispatch/interworking, unwind and unchanged dependency analysis, ordinary signed APK package integrity, verified native ZIP alignment and loading mechanism, and actual runtime evidence remain separately necessary. A successful static receipt does not authorize modification, execution, signing or app installation. No 16KiB support claimed.

## Bounded archived EXIDX census and diagnosis

**Evidence level: confirmed-static, bounded archived metadata range only.** The original Git blob at the immutable [historical Version 3 manifest commit](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/evidence/manifests/MANIFEST.json) identifies the same native length and SHA reported by the owner. The authorized archive returned **HTTP 206** with exactly the requested 391,432-byte exception-index range (13,789,028 through 14,180,459 inclusive; total file length 16,776,768). Only that range was read; no whole native/APK was retrieved or independently rehashed in this pass. Range SHA-256: `5042ec9062e9c2aaaf76d699abc5f91ee7d5bcdfe4f031c4902545dc6b457d5a`. The [metadata-only census](../evidence/manifests/ARCHIVED_EXIDX_ORDER_CENSUS_2026-12-31.json) exports counts, bounded start addresses and descriptor classes, not raw index words or executable bytes.

Method: interpret each eight-byte record's first word as a signed 31-bit relative value at its own virtual location. Compare the resulting raw targets and their low-bit-cleared addresses separately; classify the second word as CANTUNWIND, compact form or an external table reference (external identity compares its decoded address, not raw relative bits). This is an encoding/order census, not executable unwind semantics.

| Metric | Count |
|---|---:|
| Total entries | 48,929 |
| Raw descending adjacent pairs | 0 |
| Raw equal adjacent pairs | 9 |
| Normalized descending adjacent pairs | 0 |
| Normalized equal adjacent pairs | 9 |
| Distinct Thumb-bit aliases | 0 |
| Odd decoded targets | 0 |
| First-word reserved-bit violations | 0 |
| Targets outside original mapped RX LOAD | 0 |
| CANTUNWIND entries | 5,593 |
| Compact encodings | 8,649 |
| External references | 34,687 |
| Equal-address adjacent pairs with identical descriptor identity | 0 |
| Equal-address adjacent pairs with differing descriptor identity | 9 |

**Diagnosis:** The v1 receipt is correctly refusing strict uniqueness, but its combined error obscures the specific cause. It is not a falling address sequence or Thumb-bit normalization alias. There are nine actual repeated-start pairs. All nine have differing encoded descriptor identity, not proven semantically different unwind behavior. Every one of the first eight bounded examples has a CANTUNWIND record immediately followed at the same start by a compact or external encoding. The final entry is index 48,928, CANTUNWIND, target RVA 13,789,028 (same as the original index-table RVA), consistent with the independently observed terminal boundary. It is not the earlier equality failure.

Using the cited AOSP equality-returning binary-search logic and just the recorded table count and indices, modeled exact-address searches of the first eight duplicate pairs select the earlier CANTUNWIND member in four and the later non-CANTUNWIND member in four. This is an algorithmic consequence of those recorded indices under that implementation, **not** a statement that a physical Android unwinder followed those paths or that normal original gameplay is broken. No attempt to normalize, sort, delete or modify native entries was made. Do not silently deduplicate or certify the original entries as semantically interchangeable.

This resolves the ordering discrepancy without requiring the owner to run another scan. Original ELF/ZIP geometry conclusions are unchanged; original EHABI duplicate semantics, correct future wrapper-specific exception/unwind behavior, actual Android loader, package signing and runtime remain separate gates. The original terminal CANTUNWIND is not a verified unwind recipe for an appended wrapper.
