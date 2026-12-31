# Phase4 provisional initial binder source correction

The prior authored witness at [3a33f16](https://github.com/despairarc000/cfmobileoffline/commit/3a33f16164400db003c73e55906c79c881f83dee) expected binder r0 to hold TD. The original initial calls don't have that ABI. Re-reviewed 13 exact pinned original narrow ranges from historical archive b2a9ec0, all hashes independently reproduced. Source-only, no Android or original game execution. The full original native fingerprint is recorded in the manifest; narrow-range run does not rehash the entire ELF.

| Caller | Established original argument/context |
|---|---|
| Initial GR, return 0x4f9e78 | TD.chus restores manager r10 from parent frame at 0x4f9e1c, before binder call. r0 equals initial item saved at incoming stack word 0. |
| Initial BL, return 0x4fa138 | TD.chus restores manager r10 at 0x4fa0b4, before binder call. r0 equals saved roster index at stack word 1. |
| Replacement GR/BL, returns 0x4fb758 / 0x4fb97c | At binder entry both r0 and r1 hold the freshly returned root. The replacement body's initial manager register r5 has been overwritten. No current replacement manager is independently authenticated at that seam. |

Native initial staging now checks the real selected caller AND restored r10/current manager and the appropriate incoming stack alias. Subsequent authored provisional health/controller/terminal gates and round commit remain. Do not infer actual live actor identity from this static relationship or trust unqualified r0. Replacement now explicitly invalidates the selected scope instead of issuing a fresh birth with unsupported manager authority. This is an intentional fail-closed narrowing; previous tests of hypothetical distinct replacement now test withheld admission instead, not per-pointer reuse discrimination.

## Verification

Actual encoded old displaced original sites and new authored wrapper were compared in the bounded host interpreter with source-shaped native input registers and supplied Unity field readback contexts. 164 ordered fixture histories across both sides and biases (41 per side/address), 128 APSR/GE families; 2,044 exact register, flags, VFP, stack, continuation matches and 2,044 write-boundary checks. Initial birth served in four positive initial-round fixtures. Four wrong-parent-manager and four fabricated-r0 histories rejected. All selected replacement attempts refused rather than promoted, including subsequent old callbacks. Counts overlap prior suites and are not live engine evidence.

New authored block 4,380 bytes, SHA-256 4536ae200d030e2398fa73b91494317def51f3347299045098b7884a77aec238. No original source bytes included. The generator checks the hypothetical placement and source/manifest identity. The optional local CLI verifies the full exact original ELF and scoped executable windows before executing the fixture. This turn used independently verified private archive ranges (not entire ELF).

```sh
node generate_lifetime.js
node test_lifetime_host.js /path/to/owner-authorized/exact/libil2cpp.so
```

## Next admission requirement

Replacement requires a separately ordered authentic current manager entry (TD.grup/blup) with call origin, actor slot, same manager and scene/round epoch, joined to the subsequent clone/binder return and completed actor root/Start/registry evidence. The old removal request still is not completion or quiescence. No actual replacement life should be minted until those joins are proved. The initial witness also does not supply scene membership, real clock, initialized lifecycle, retirement completion or actuator authority. LIVE_READY, removal confirmed and origin time valid stay zero. No policy connection, patch delivery, native insertion or APK. No changes to main or upstream source.
