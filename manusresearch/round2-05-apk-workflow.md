# APK builder and signing audit

**Audit ID:** `round2-05-apk-workflow`  
**Subject:** APK builder and signing audit only  
**Repository:** `/tmp/cfmobileoffline-version3`  
**Branch observed:** `version3/implementation3` (HEAD observed as `70f8b15d18e7286c5708b83133f05bb3b78415e7`)  
**Audit date:** 2026-10-18  
**Report status:** static/forensic audit; no APK was built, patched, signed, installed, or executed by this audit

## Executive verdict

**Overall conclusion — MEDIUM confidence for the supplied historical host result; HIGH confidence for the code-path observations; Android acceptance remains UNKNOWN.**

The current builder is deliberately a **copy-and-rebuild** tool, not a loose-library installer. `build_grai_recovery.py` refuses a non-matching original APK SHA-256, refuses same-path or pre-existing outputs, copies the original to a separate temporary file, transforms only the exact `lib/armeabi-v7a/libil2cpp.so` payload, removes three named old signature records from the new central directory, repairs the one documented stale Unity-bundle CRC, validates ZIP readback and CRCs, optionally signs the complete temporary APK, and publishes the result with exclusive creation. It never installs, uninstalls, overwrites the source APK, or writes a loose `.so` into an installed app. These code facts are **HIGH confidence** from `implementation/termux/build_grai_recovery.py:22-101`.

The supplied E1 receipt records both an unsigned and a jarsigner-verified output, native readback, metadata/bundle preservation, and full ZIP CRC checks (`knowledge-system/experiments/GRAI_RECOVERY_E1_EVIDENCE.json:1273-1300`; `GRAI_RECOVERY_E1_RESULTS.md:14-18`). Those are useful **host-execution records**, but the APKs, keystore, command transcript, tool versions, and manifest/certificate dumps are not in this checkout; the recorded source APK path is absent in this environment. Therefore this audit cannot independently rerun the positive build or verify the current APK bytes. Confidence in the fact that the record says those checks passed is **HIGH**; confidence that a currently available artifact will reproduce them is **MEDIUM/LOW**.

The native replacement is guarded more strongly than the archive-level preservation checks: `patch_grai_recovery.py` requires the exact original native SHA-256, exact bytes at three non-overlapping ranges, and the expected candidate output hash (`implementation/native/patch_grai_recovery.py:14-37`; `implementation/native/grai_recovery_e1.json:4-24`). The APK builder verifies the native readback but does not itself require a metadata entry/hash pairing or record output metadata/bundle hashes in its receipt. Preservation is supported by the byte-for-byte copy strategy and the supplied E1 readback claim, not by a complete per-entry hash manifest in the builder. **Confidence: HIGH for native guard; MEDIUM for independently evidenced metadata/bundle preservation; LOW for reproducibility from this checkout alone.**

Signing is **not Android acceptance**. The builder invokes `jarsigner` with SHA-256/SHA256withRSA and verifies `jar verified`, which is a JAR/v1 result (`build_grai_recovery.py:76-84`). The repository records target SDK 29 and package `com.gz.cfm` (`GRAI_RECOVERY_E1_EVIDENCE.json:15-19`), so the workflow's explicit warning about v1-only signing at `targetSdkVersion >= 30` is not directly triggered by the recorded target. However, no current manifest dump, certificate fingerprint, APK Signature Scheme v2/v3/v4 result, `apksigner verify`, `zipalign` result, installed-package certificate, or target-device install/update result is present. Whether the output can update the installed game without data loss is therefore **UNKNOWN**, especially because the smoke test used a local verification-only key (`GRAI_RECOVERY_E1_EVIDENCE.json:1286-1300`).

## Scope, exclusions, and evidence classification

### In scope

This report audits exactly one subject: the APK builder and signing workflow, including:

- copy-only/source-preservation behavior;
- guarded native replacement and the native entry's ZIP treatment;
- the known stale CRC repair;
- META-INF removal and `jarsigner` behavior;
- ZIP readback/integrity checks;
- native, metadata, Unity bundle, and whole-APK hash evidence;
- recorded Android package/SDK facts and signature compatibility;
- what still must be accepted on a phone.

### Explicit exclusions

- I did **not** access, inspect, hash, or modify anything under `/tmp/cfmobileoffline-version3/source-evidence/raw/`.
- I did not build, patch, sign, install, launch, or runtime-test an APK.
- I did not modify implementation files or any source evidence.
- Generated names (`grAI`, method labels, path IDs, and similar labels) are treated as metadata, not proof of original source or live runtime ownership.
- Host tests, JSON receipts, ZIP/ELF facts, and static inspection are reported as host/static/forensic evidence, not Android runtime evidence.

### Evidence paths used

| Evidence | Ranges/fields | What it establishes | Evidence label | Confidence in audit use |
|---|---:|---|---|---|
| `implementation/termux/build_grai_recovery.py` | 1-101 | Actual builder guards, copy/rewrite order, CRC repair, signature invocation, readback, receipt, cleanup | Static code | **HIGH** |
| `implementation/termux/README.md` | 1-24 | Intended command, host status, SDK/signing caveat, preservation claims, phone procedure | Documentation | **HIGH** for stated scope; MEDIUM for claims not backed by local artifact |
| `implementation/termux/AGENTS.md` | 1-6 | No-overwrite, copy-only, complete-APK signing and reporting requirements | Scoped instruction | **HIGH** |
| `knowledge-system/vault/TERMUX_APK_UPDATE_WORKFLOW.md` | 1-48; especially 15-31 | Authoritative rebuild/sign/install contract and v1 warning | Workflow contract | **HIGH** |
| `implementation/native/patch_grai_recovery.py` | 9-37, 51-60 | Exact native hash/byte guards, output hash, exclusive output | Static code | **HIGH** |
| `implementation/native/grai_recovery_e1.json` | 1-24 | Original/candidate native hashes, three replacement ranges, watchdog, payload hash | Patch specification | **HIGH** for declared bytes/hashes |
| `knowledge-system/evidence/manifests/MANIFEST.json` | 1-18, 22-37 | Original APK hash/size claim and native/metadata artifact identities | Manifest | **HIGH** as a recorded claim; APK itself unavailable here |
| `knowledge-system/experiments/GRAI_RECOVERY_E1_EVIDENCE.json` | 1-19, 42-49, 1273-1300 | Recorded source identity, package/SDK, bundle CRC facts, unsigned/signed output receipts | Supplied host/forensic record | **HIGH** for what is recorded; MEDIUM/LOW for independent reproduction |
| `knowledge-system/experiments/GRAI_RECOVERY_E1_RESULTS.md` | 5-35 | Interpretation of host results and explicit no-phone boundary | Results record | **HIGH** |
| `implementation/tests/test_grai_recovery.py` | 81-95 | Negative builder tests only: wrong input, existing output, same path | Host test source | **HIGH** |
| `manusresearch/round2-04-host-tests.md` | 103-129, 131-168 | Independent audit of positive-builder/signing test gaps and acceptance requirements | Prior audit | **HIGH** |
| `knowledge-system/evidence/README.md` | 1-14; `evidence/manifests/README.md:1-3` | APK is local-only and not tracked | Provenance policy | **HIGH** |

The older `manusresearch/06-native-apk-evidence.md` was also read for contradictions. Its statements that no builder/output existed (`:6`, `:20`, `:133-135`) are stale relative to the current checked-in builder and later E1 receipt; they should not override the current implementation/evidence files.

## 1. Source APK identity and pairing

### Recorded identities

The manifest records the original APK as:

- local-only path `/home/ubuntu/apk_work/CrossFire_Mobile_Offline_9.99_.apk`;
- size `1,062,994,494` bytes;
- SHA-256 `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`.

See `knowledge-system/evidence/manifests/MANIFEST.json:7-18` and the matching source fields in `GRAI_RECOVERY_E1_EVIDENCE.json:6-10`. The builder hard-codes the same hash at `build_grai_recovery.py:9` and refuses any other source at `:27`.

The local-only source APK and extracted files at the manifest's `/home/ubuntu/apk_work/...` paths were absent in this audit environment. The repository README explicitly says the approximately 1 GB APK is not tracked (`knowledge-system/evidence/README.md:14`; `knowledge-system/evidence/manifests/README.md:1-3`). Thus:

- **HIGH:** the source hash is consistently recorded in the current files;
- **HIGH:** the builder fails closed on a different source hash;
- **UNKNOWN:** whether a currently available user APK is byte-identical to that hash;
- **UNKNOWN:** whether the APK contains the exact native/metadata pair represented by the repository evidence until the APK is obtained and extracted.

### Pairing strength and gap

The builder reads `lib/armeabi-v7a/libil2cpp.so` from the source ZIP and passes its bytes to `transform` (`build_grai_recovery.py:30-35`). Because `transform` checks the complete native input hash, the builder does enforce the exact native candidate hash once it has accepted the exact APK hash. This is a strong transitive guard for the native entry, **HIGH confidence**.

The builder does not similarly locate or hash `global-metadata.dat`, nor does it compare the APK's metadata to `source_metadata_sha256` (`GRAI_RECOVERY_E1_EVIDENCE.json:12-14`). It also does not assert an APK package/version identity before transforming. The experiment record says the original metadata hash was preserved in signed-output readback (`GRAI_RECOVERY_E1_RESULTS.md:16`), but the output receipt has no `output_metadata_sha256` field. Exact metadata pairing therefore remains a **MEDIUM-confidence supplied result**, not a builder-enforced invariant.

**Falsifiable next test:** on a read-only copy of the authorized original APK, list the exact metadata entry name; extract both native and metadata entries; assert source APK hash, native size/hash, metadata size/hash, package name, version code/name, and manifest SDK values before allowing a build. Record those values in a versioned receipt.

## 2. Copy-only behavior and publication safety

### What the code does

The copy-only design is explicit:

1. Resolves source and destination and rejects `src == dst` or any pre-existing destination (`build_grai_recovery.py:22-25`).
2. Rejects a pre-existing receipt alongside the destination (`:25-26`).
3. Validates the source hash before opening the archive (`:27`).
4. Opens the source read-only, checks ZIP names, reads the native entry, and computes the patched native bytes without modifying the source (`:30-38`).
5. Copies the entire source byte stream to a new `*.building` file (`:39-43`).
6. Modifies only the temporary file's bundle local-header CRC and appends a new central directory/native entry (`:43-62`).
7. Optionally signs the temporary complete APK, then publishes it with `dst.open('xb')`, flush, and `fsync` (`:76-92`).
8. Deletes the temporary file in `finally`, including error paths (`:94-95`).

The README and scoped instructions agree: preserve the local original, create a new output, sign the complete APK, never install/uninstall, and never copy a loose `.so` into an installed app (`implementation/termux/README.md:1-3,13-23`; `implementation/termux/AGENTS.md:1-6`; workflow `:21-35`). The checked-in builder test verifies three refusal cases and source/destination preservation (`implementation/tests/test_grai_recovery.py:81-95`).

**Conclusion — HIGH confidence:** the code is copy-only under normal operation and refuses to overwrite source/output/receipt paths. The test evidence is narrower than the code: the checked-in test exercises only negative refusal behavior, not a valid positive build (`round2-04-host-tests.md:123-126`).

### Residual publication risks

These do not overturn the copy-only conclusion but matter for a production-grade workflow:

- The receipt is written after output publication (`build_grai_recovery.py:86-92`). A crash between APK publication and receipt creation can leave a valid output without a receipt; a pre-existing output is correctly protected, but recovery is manual.
- The script does not independently re-hash the source after the copy. A concurrent external mutation of the source during copying is unlikely under normal use and constrained by the initial hash, but no source file lock or post-copy whole-source comparison is present.
- `temp` is a deterministic sibling name and a pre-existing `*.building` path causes refusal (`:39-41`), which is safer than clobbering but requires manual cleanup.
- The builder does not install or uninstall; phone acceptance must be a separate, explicit action (`:97-101`; README `:21-23`).

**Falsifiable next test:** use a synthetic, hash-gated fixture or the authorized APK copy to inject failures after copy, after CRC repair, after signing, and before receipt creation; assert source bytes remain unchanged, temporary files are removed, and a partial destination is never mistaken for a completed receipt-bearing artifact.

## 3. Native replacement and ZIP-entry treatment

### Native transform guard

The E1 specification declares:

- original native SHA-256 `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`;
- candidate native SHA-256 `446fca226cae97c1edd3303209bfcdbacbbb0bab6b8df21cc02b4c874d371bdc`;
- one 4-byte hook replacement at offset `13407528`;
- one 240-byte payload replacement at offset `16121920`;
- one 8-byte RX-size replacement at offset `100`.

See `implementation/native/grai_recovery_e1.json:4-24`. `transform` checks the complete input hash, validates bounds/non-overlap, checks each expected byte span, applies only the three spans, and checks the complete output hash (`patch_grai_recovery.py:14-37`). It refuses unsupported original/candidate direction and repeated application. **Conclusion — HIGH confidence:** the native mutation itself is exact-build and exact-byte guarded.

The builder obtains the source native `ZipInfo`, requires it to be `ZIP_STORED`, transforms `z.read(NATIVE)`, removes the old central-directory native record from the retained list, and writes exactly one new native central-directory entry with the patched bytes (`build_grai_recovery.py:30-37,49-62`). It preserves the original native compression method requirement and uses a same-sized replacement, so the native content is not recompressed. The new local record is appended, while the old native local record remains as unreferenced bytes in the copied archive; the receipt records this fact as an offset (`GRAI_RECOVERY_E1_EVIDENCE.json:1273-1284`). The README describes the same structure (`implementation/termux/README.md:17`). **Conclusion — HIGH confidence:** the central directory should expose exactly one native entry, but the old local record is physical dead space rather than deleted bytes.

### Alignment and loader-facing detail

The builder adds a ZIP extra field to the new native local record to align the uncompressed native payload on a four-byte boundary (`build_grai_recovery.py:57-61`) and verifies the resulting payload alignment (`:72-75`). This is a package-layout invariant, not proof of Android loader success. The native implementation README explicitly says no ARM unwind-table entry is added and leaves exception/unwind and actual Unity-call behavior to device validation (`implementation/native/README.md:17-19`).

**Falsifiable next test:** extract the new native entry with two independent ZIP readers, verify its size/hash/bytes, inspect its local-header flags and offset, load the ELF with Android-compatible tooling, and run a package-level validator. Do not infer runtime safety from alignment or a Unicorn host result.

## 4. Stale CRC handling

### What is repaired

The source evidence records the Unity bundle entry `assets/bin/Data/data.unity3d` as 958,070,689 bytes with:

- central-directory CRC `bdcc3e03`;
- local-header CRC `bdcc3e03`;
- actual CRC `57863c9a`;
- `archive_modified: false` for the source archive.

See `GRAI_RECOVERY_E1_EVIDENCE.json:42-49`. The builder pins those values at `build_grai_recovery.py:12-14`, refuses an original with a different bundle CRC or a compressed native (`:33-35`), rewrites only the bundle local-header CRC (`:43-48`), and updates the retained bundle `ZipInfo.CRC` before writing the new central directory (`:49-54`). The README and results correctly describe this as metadata repair, not payload decode/rewrite (`implementation/termux/README.md:15-18`; `GRAI_RECOVERY_E1_RESULTS.md:16-18`).

**Conclusion — HIGH confidence:** the intended repair changes the local and output central-directory CRC metadata from the known stale value to the recorded actual value, while the bundle payload bytes remain copied from the source. The source's `archive_modified:false` and the output's `bundle_crc_metadata_repaired:true` are not contradictory: the former describes the original; the latter describes the rebuilt output.

### Limits of the CRC guard

The builder uses a hard-coded known-good CRC rather than computing the bundle CRC from `z.read(BUNDLE)` before changing the header. The exact source APK hash guard makes that acceptable for the pinned build, but it is not a general stale-CRC repairer. It checks the local-header magic and old CRC at the expected offset (`:45-48`), but does not independently compare the local-header filename, method, flags, compressed size, uncompressed size, or local/central offsets before writing. The source hash is the primary protection.

It also does not create a bundle hash in the output receipt. The supplied results say the bundle SHA-256 stayed `3b6c0752...079530`, but that is a host result in prose/JSON source fields, not a per-output receipt field. **Conclusion — MEDIUM confidence** for the historical output payload-preservation claim; **HIGH confidence** that the code writes only CRC metadata under the exact source guard.

**Falsifiable next test:** compute and record, before and after, the bundle uncompressed SHA-256 and byte count; compare local and central CRC fields with an independent ZIP parser; assert only four CRC bytes in the copied bundle local header and the corresponding central-directory CRC metadata differ among bundle records.

## 5. META-INF and signing audit

### Old signature removal

The builder retains every central-directory entry except the native entry and exactly these three names:

```text
META-INF/MANIFEST.MF
META-INF/CERT.SF
META-INF/CERT.RSA
```

This is declared at `build_grai_recovery.py:12` and applied at `:49-56`. This is enough for the common fixed-name JAR/v1 signature produced by one common alias, and the E1 result records that the signed output verified. **Confidence: HIGH** that those exact three names are removed from the new central directory.

There is a material completeness caveat: the code does not scan for all old signature artifacts. It may retain other `META-INF` files such as a differently named `*.SF`, `*.RSA`, `*.DSA`, or `*.EC` record, or unrelated metadata that a package consumer considers signature-related. The workflow says remove old APK signature files “as appropriate” (`TERMUX_APK_UPDATE_WORKFLOW.md:26-29`), but the implementation hard-codes only three names. If the original APK uses exactly those names, this is harmless; that fact is not currently inspectable because the APK is absent. **Conclusion — MEDIUM confidence** for complete old-signature cleanup; **UNKNOWN** for the actual source archive.

### JAR/v1 signing behavior

When a keystore is supplied, the builder checks that `jarsigner` exists and the keystore file exists (`build_grai_recovery.py:28-29`), invokes:

```text
jarsigner -sigalg SHA256withRSA -digestalg SHA-256 <temporary-apk> <alias>
```

and then runs `jarsigner -verify`, requiring `jar verified.` in stdout (`:76-84`). The password is entered interactively, not put in command arguments/environment/receipt (`:78-80`; README `:13`). The complete APK—not a loose native file—is signed. The supplied signed smoke record reports output SHA-256 `adaf59df7d88b72b531e2a9ebc407e07ece445af5e1245480bb2d0249f50226e`, size 1,063,002,775 bytes, `signed_with_jarsigner:true`, and `phone_tested:false` (`GRAI_RECOVERY_E1_EVIDENCE.json:1286-1300`).

**Conclusion — HIGH confidence:** the documented host signing result is a JAR/v1 verification result using a local verification-only key, not proof of APK Signature Scheme v2/v3/v4 compatibility or update compatibility. The workflow explicitly warns not to claim installability from `jarsigner` alone (`TERMUX_APK_UPDATE_WORKFLOW.md:28-31`).

### Missing signing evidence

No current record contains:

- the signer certificate SHA-256 fingerprint;
- whether the user’s installed `com.gz.cfm` is signed by the same certificate;
- certificate lineage or proof of an authorized update key;
- `apksigner verify --verbose --print-certs` output;
- v2/v3/v4 signature status;
- `zipalign` status;
- package versionCode/versionName comparison;
- target device Android release/security policy;
- an install/update result or preserved-data check.

The local key used in the smoke test is explicitly not the user's phone key (`GRAI_RECOVERY_E1_EVIDENCE.json:1299`; `GRAI_RECOVERY_E1_RESULTS.md:15`). A signature mismatch must remain a hard stop; do not uninstall the installed game merely to make a differently signed APK install (`README.md:21`; workflow `:29-31`).

## 6. ZIP integrity and preservation checks

### Checks present in the builder

The code performs these checks:

- rejects duplicate source names before rewriting (`build_grai_recovery.py:30-33`);
- requires native `ZIP_STORED` and the known original bundle CRC (`:33-35`);
- after rewrite, rejects duplicate output names (`:63-65`);
- verifies native readback equals the patched bytes (`:64-66`);
- for every retained non-native/non-old-signature entry, checks unchanged `header_offset`, `file_size`, `compress_size`, and `compress_type` (`:66-70`);
- runs `ZipFile.testzip()` and rejects any reported CRC failure (`:70-71`);
- verifies new native local-header payload alignment (`:72-75`);
- optionally verifies the JAR/v1 signature after signing (`:80-84`).

The host result says full ZIP CRC checks passed and independent readback preserved native, metadata, and bundle hashes (`GRAI_RECOVERY_E1_RESULTS.md:16-18`). **Conclusion — HIGH confidence:** the builder has meaningful archive-integrity checks and the supplied host record reports a successful run.

### What is not proved by those checks

The per-entry comparison is structural, not a byte/hash comparison. It checks offsets, sizes, compressed sizes, and compression type, but does not compare the uncompressed bytes or CRC/hash of every unrelated entry. For the intended flow, the initial byte-for-byte copy and narrow local-header edit make broad accidental changes unlikely; however, the code does not independently prove this with a full per-entry hash manifest. In particular:

- metadata preservation is not asserted in the builder itself;
- bundle payload preservation is not asserted in the builder itself;
- unrelated entry CRCs are checked indirectly by `testzip`, not compared to an original per-entry record;
- ZIP central-directory comments, extra fields, flags, and external attributes are not compared for every retained entry;
- there is no second ZIP implementation or Android package parser in the builder;
- no valid-source positive builder test exists in the checked-in `test_grai_recovery.py`; its builder test is refusal-only (`:81-95`).

The prior host-test audit correctly rates APK build/preservation as **MEDIUM supplied historical evidence / LOW checked-in regression coverage** (`manusresearch/round2-04-host-tests.md:121-129`).

**Falsifiable next test:** create a source/output entry manifest containing name, method, flags, sizes, CRC, local-header offset, extra fields, and SHA-256 of uncompressed data for every retained entry; compare it after unsigned and signed stages, with explicit exceptions for the repaired bundle CRC, replaced native, removed old signer entries, and signer-added entries.

## 7. Native, metadata, bundle, and whole-APK hash preservation

| Artifact or stage | Recorded value | Source/evidence | Audit conclusion |
|---|---|---|---|
| Original APK | `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`, 1,062,994,494 bytes | `MANIFEST.json:7-18`; E1 JSON `:6-10` | **HIGH as recorded; not locally rerunnable here** |
| Original native | `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e` | E1 JSON `:12`; patch spec `:4` | **HIGH guard identity** |
| Candidate native | `446fca226cae97c1edd3303209bfcdbacbbb0bab6b8df21cc02b4c874d371bdc` | patch spec `:24`; E1 receipts `:1277,1290` | **HIGH for pinned candidate/readback claim** |
| Original metadata | `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36` | `MANIFEST.json:31-37`; E1 JSON `:13` | **HIGH source identity; output preservation only supplied host claim** |
| Original `sharedassets3.assets` forensic hash | `7cebb06bec5f8d34c2eae4912cd3c578749a4901a452b28c8180c9265c08f4bc` | E1 JSON `:14` | **HIGH as source record; not an explicit builder assertion** |
| Unity bundle payload | `3b6c075214542e7f7b2cd80beaf6f044bccd13d97f749ea30265bbec2a079530`, 958,070,689 bytes | E1 JSON `:42-49`; results `:16-18` | **MEDIUM output preservation claim; CRC metadata intentionally changes** |
| Bundle source CRC | central/local `bdcc3e03`; actual `57863c9a` | E1 JSON `:42-49`; builder `:13-14` | **HIGH known stale metadata case** |
| Unsigned output APK | `78ec49836f9a6d66bdf6436020ecce319117e478128ea90e4143bb89fa8a3b6a`, 1,079,771,103 bytes | E1 JSON `:1273-1284`; results `:14` | **MEDIUM supplied host receipt** |
| Signed output APK | `adaf59df7d88b72b531e2a9ebc407e07ece445af5e1245480bb2d0249f50226e`, 1,063,002,775 bytes | E1 JSON `:1286-1297`; results `:15-16` | **MEDIUM supplied JAR/v1 host receipt; not Android acceptance** |

Two details need careful interpretation:

1. The output APK hash must differ from the source because the native entry, CRC metadata, central directory, removed signatures, and signer-added records differ. A whole-APK hash change is expected and not a preservation failure.
2. The signed output is smaller than the unsigned output according to the receipt, and the README says `jarsigner` may compact the final archive (`implementation/termux/README.md:17`). This is not by itself evidence of payload loss; it is a reason to require post-signing per-entry hash checks, which the code does not perform after `jarsigner` beyond JAR verification.

**Important provenance caveat — MEDIUM/LOW:** the E1 JSON is a result record, not a self-contained transcript. It has no builder command line, Python/OpenJDK/jarsigner versions, commit ID, output artifact, per-entry manifest, or independently verifiable certificate dump. The prior host audit records the same gap (`round2-04-host-tests.md:113-117`).

## 8. Android target SDK and signature compatibility

### Recorded package facts

The experiment evidence records:

- Unity header `2020.3.12f1c1`;
- metadata version 27;
- Android package `com.gz.cfm`;
- min SDK 19;
- target SDK 29.

See `GRAI_RECOVERY_E1_EVIDENCE.json:15-19`. No extracted `AndroidManifest.xml`, `aapt2 dump badging`, `apkanalyzer`, or package dump is present in the checkout. Treat target SDK/package values as **recorded forensic metadata**, not as a fresh parse of a currently present APK.

### Compatibility conclusion

The workflow states that `jarsigner` provides JAR/v1 signing and warns that Android 11+ may reject v1-only signing when `targetSdkVersion >= 30` (`TERMUX_APK_UPDATE_WORKFLOW.md:28-30`). The recorded target 29 is below that documented threshold, so the specific `>=30` warning is not directly triggered by the recorded build. **Confidence: MEDIUM**, because the target value is not currently independently parsed and the target device/API level is unknown.

This does **not** prove installability or update compatibility. At minimum, acceptance still depends on:

- the actual manifest/package/version values in the built output;
- the target device's Android version and package installer policy;
- the APK's complete signature scheme(s), not just JAR/v1;
- the installed app's signing certificate matching the key used for the update;
- certificate lineage, if relevant;
- alignment and native ABI/load acceptance;
- whether the selected mode actually uses the patched native code;
- data/save compatibility and rollback.

No current evidence establishes these. **Conclusion — UNKNOWN for phone install/update compatibility.**

## 9. What phone acceptance still needs

The phone gate should be treated as a sequence of falsifiable checks, not as an implied consequence of a `jarsigner` result.

### A. Re-establish exact artifact identity before transfer

1. Obtain the authorized original APK without modifying it.
2. Verify its whole-file SHA-256 equals `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209` and its size equals 1,062,994,494 bytes.
3. List the APK entries and verify `lib/armeabi-v7a/libil2cpp.so` is the expected uncompressed entry.
4. Extract and verify native size/hash against `ed5b...5408e`; verify the exact metadata entry and hash against `cfc2...d6c36`.
5. Parse and record package, versionCode/versionName, min/target SDK, supported ABIs, and original certificate fingerprint.
6. Record the build tool versions and exact command line. Keep passwords out of logs and Git.

**Pass condition:** every identity check matches. Any mismatch is a hard stop; do not patch an unexpected build.

### B. Independently validate the rebuilt APK

1. Verify the signed output whole-file hash and receipt.
2. Run an independent ZIP check and `testzip`/equivalent.
3. Verify exactly one `lib/armeabi-v7a/libil2cpp.so` central entry, candidate native hash, expected size, and valid local-header bounds/alignment.
4. Verify metadata, `sharedassets3.assets`, and `assets/bin/Data/data.unity3d` uncompressed hashes and sizes are unchanged.
5. Verify the bundle CRC metadata is corrected to `57863c9a` while its payload hash remains unchanged.
6. Verify old signature records are absent and the new signer records are present.
7. Run Android-compatible signature verification (for example `apksigner verify --verbose --print-certs` where available), not only `jarsigner -verify`; record v1/v2/v3/v4 status, certificate fingerprint, and alignment/package-parser results.

**Pass condition:** no unexplained entry/hash/signature difference exists. A JAR/v1-only result is insufficient evidence by itself.

### C. Confirm update-key and data safety before installation

1. Identify the currently installed `com.gz.cfm` package and its signing certificate fingerprint using a read-only device/package-manager path.
2. Compare that certificate with the certificate in the complete rebuilt APK.
3. If they differ, stop. Do not uninstall the original or erase saves merely to force installation.
4. Preserve the original complete APK and its whole/native hashes for rollback.
5. Confirm there is a data-preserving, signing-compatible installation path before opening the candidate.

### D. Perform matched baseline/candidate gameplay acceptance

The results document already gives the right scope (`GRAI_RECOVERY_E1_RESULTS.md:24-35`). Record device model, Android release/build, map/mode, weapon, difficulty, bot count, spawn/obstruction, observation duration, source/candidate APK hashes, native hashes, expected behavior, observed behavior, failures, and rollback.

Minimum scenarios:

- original baseline and E1 candidate in the same map/mode and comparable spawn;
- a clearly non-combat bot stationary outside active shooting/reload/link traversal and blocked short of its goal;
- whether it resumes useful movement after more than two seconds;
- unobstructed ordinary movement;
- an unaffected second bot;
- active combat, target loss, firing/reload, and path-pending/off-mesh cases;
- death/respawn and save/data behavior;
- crashes, frame-time/performance, and repeated runs.

A retry call is not success unless the real agent obtains a usable destination and exhibits useful movement. The host replay explicitly mocks Unity/NavMesh calls and cannot establish this (`round2-04-host-tests.md:70-101`).

### E. Rollback and acceptance rule

Accept only a bounded result that is actually observed on the phone and does not introduce regressions. Roll back to the preserved known-good complete APK if installation conflicts, startup fails, movement does not improve, the selected mode does not use the intended controller, combat/death/save behavior regresses, or repeated runs are inconsistent. Do not promote the result to an adaptive-AI claim: the E1 patch is a bounded native experiment, not the wider adaptive architecture (`TERMUX_APK_UPDATE_WORKFLOW.md:37-42`; `GRAI_RECOVERY_E1_RESULTS.md:20-22`).

## Contradictions and resolved cautions

1. **Current builder/evidence versus older `06-native-apk-evidence.md`.** The older report says no APK builder/output existed (`06-native-apk-evidence.md:6,20,133-135`), while current checked-in code and E1 evidence record a builder and host outputs. This is a stale-report contradiction, not a code contradiction. Use the current implementation/evidence, but retain the absence of local output artifacts as a current limitation.
2. **README says independent native/metadata/bundle checks passed versus builder receipt fields.** The results record says independent readback passed (`GRAI_RECOVERY_E1_RESULTS.md:16`), but the builder receipt stores only original/output APK hashes and patched-native hash (`build_grai_recovery.py:91-92`). This is not necessarily a false result; it is a reproducibility/receipt-completeness gap. **MEDIUM confidence.**
3. **`archive_modified:false` versus CRC repair.** The source bundle record's `archive_modified:false` describes the original source archive (`GRAI_RECOVERY_E1_EVIDENCE.json:42-49`); the output receipt's `bundle_crc_metadata_repaired:true` describes the rebuilt output (`:1273-1297`). These are different stages and not contradictory.
4. **“Signed and verified” versus “phone-tested:false.”** The evidence explicitly separates host JAR/v1 verification from Android testing (`GRAI_RECOVERY_E1_EVIDENCE.json:1286-1300`; README `:1-3,17-23`). There is no logical contradiction, but operational wording could create false confidence if shortened to “installable APK.”
5. **Three fixed META-INF names versus workflow “as appropriate.”** The workflow's general instruction is broader than the implementation's fixed `OLD_SIGNATURES` set. Actual source signature-file naming is unknown without the original APK. **MEDIUM confidence risk.**
6. **Recorded target SDK 29 versus missing manifest.** Target SDK 29 is present in the experiment evidence, but no manifest dump is retained. Treat it as a recorded claim pending direct parse. **MEDIUM confidence.**

## Explicit unknowns

- Whether the authorized APK currently available to the user is the exact recorded source hash.
- Whether the APK's metadata entry is the exact hash-pinned `global-metadata.dat` pairing.
- The exact source and output package versionCode/versionName and all manifest flags.
- The actual old META-INF signature filenames and whether any non-three signer records remain.
- The original installed app's certificate, key lineage, and update compatibility.
- Whether the signed output has v2/v3/v4 signatures or only JAR/v1.
- Whether the output is zipaligned and accepted by the target Android package parser.
- Whether stale CRC repair is accepted by every relevant package consumer.
- Whether the selected phone mode instantiates the metadata-labelled `grAI` path.
- Whether a real `SetDestination` call succeeds and produces movement after a retry.
- Whether native unwind/exception behavior, startup, respawn, saves, performance, and multi-bot behavior are safe.
- Whether the historical host receipt was generated from the exact current commit and tool versions; the JSON has no commit ID or command transcript.

## Priority next actions

1. **P0 — Exact pairing:** obtain the authorized original APK and independently verify whole APK, native, metadata, package, SDK, ABI, and certificate identity before any new build.
2. **P0 — Signature compatibility:** compare the candidate certificate with the installed package; run `apksigner verify --verbose --print-certs` (or equivalent Android-compatible verifier) and record v1/v2/v3/v4, alignment, and package-parser results.
3. **P0 — Preservation receipt:** add a read-only entry manifest/hash comparison for native, metadata, bundle, `sharedassets3.assets`, and every retained entry; explicitly record repaired CRC metadata and signer-added/removed records.
4. **P1 — META-INF robustness:** inspect the actual original archive and remove all old signature artifacts by recognized signature-file pattern while preserving unrelated META-INF content; add a test fixture for non-default signer filenames.
5. **P1 — Positive builder regression:** run the valid-source path with the exact artifact and record Python/OpenJDK/jarsigner/build-tool versions, command line, zero skips, output hashes, and receipt; keep the original untouched.
6. **P1 — Phone install/update:** use a complete signed APK only, with a data-preserving signing-compatible path; stop on certificate conflict rather than uninstalling.
7. **P1 — Matched runtime gate:** perform baseline/candidate tests covering blocked stationary recovery, negative action/path/link controls, combat/reload, death/respawn, unaffected bot, performance, and rollback. Treat all results as phone observations, not inferred from host replay.

## Bottom line

**HIGH confidence:** the current Python builder is copy-only, fails closed on the pinned source/native identity, replaces only the intended native central entry, repairs the one known stale bundle CRC without intentionally rewriting bundle payload bytes, validates basic ZIP integrity, signs the complete APK, and never installs or overwrites the original.

**MEDIUM confidence:** the supplied E1 host receipt demonstrates a successful unsigned build and a JAR/v1-signed smoke output with native/metadata/bundle preservation claims. The record is not independently reproducible here because the APK outputs, keystore, manifest/certificate dump, tool versions, and command transcript are absent.

**LOW/UNKNOWN:** complete old-signature cleanup for arbitrary META-INF names, Android signature-scheme compatibility, update-key compatibility with the installed app, package-parser acceptance, data preservation, and all phone/runtime/gameplay behavior.

The next valid acceptance milestone is therefore **not** “jarsigner verified.” It is: exact APK/native/metadata pairing, independent signed-package verification, certificate-compatible data-preserving installation, and a recorded matched phone comparison with rollback evidence.
