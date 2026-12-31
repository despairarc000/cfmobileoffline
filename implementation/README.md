# Phase 2 combined native bot-guard package

**Experimental gameplay build, not diagnosis-only or full adaptive intelligence.** It combines three reviewed native entry transfers in one exact owner-local ELF:
1. One-shot observer marker `CFTeamPhase2` / `entry-p2-v1`.
2. Team-respawn confirmed-death movement-stop guard: permits the existing movement-stop routine to run on an otherwise-skipped callback under the reviewed strict lifetime/health conditions.
3. Team-respawn stale-target action guard: suppresses reviewed erroneous targetless new firing requests, preserves independently due reloads and unaffected cases.

The branch's local package source does not introduce new bot AI, aiming technique, damage, scoring, animation, replacement or retirement policy. The source transforms only the pinned original native member. The original EXIDX duplicate-start issue is preserved, not modified. There is **no new verified unwind coverage**; exceptions or backtraces crossing new frames may fail or truncate. This is not a production or Android runtime success claim.

## Pinned source and recipe

- `build_phase2_package.py` SHA-256 **a7610ffe1e97132b746cb5733b40aa5d23577c6d91f158869aab2489be205791**.
- `build_packaging_control.py` byte-identical authored dependency from [b139b8e6](https://github.com/despairarc000/cfmobileoffline/blob/b139b8e6a8f01efe2418b7288e992098710bd146/implementation/termux/build_packaging_control.py), SHA-256 `a7c4747d92d5742103965a0cb71d6d8a71eea2542cfc8e47e38a822dff2d144c`.
- `transform_phase2_elf.py` and `manifest.json` exact authored copies from [ecebf47f21458ce8d4c466fb64708cd4e8674e94](https://github.com/despairarc000/cfmobileoffline/tree/ecebf47f21458ce8d4c466fb64708cd4e8674e94/implementation), SHA-256 respectively `7327a1f545118ee981faa53fdd054747e3463a88cf21d9367b4f23fe53285773` and `258166d57ae5f35f4dd4bfc3dbdf9d33885720730b6ee4675268fafc72090eeb`.
- `tests/test_transform_phase2_elf.py` exact authored synthetic fixture from the same commit. No vendor file in this branch.

Adapter verifies all authored dependency hashes. Exact source old APK SHA `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`, native SHA `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`. Native 16,776,768 → 16,785,408 bytes (+8,640). Only five old prefix spans (two ELF fields and three reviewed gameplay entry words) and reviewed appended RX/RW pages allowed. Independent checks include exact before/after entry-word SHA, 144/412/380-byte wrapper-slot identities, all padding and RW initially zero, unchanged old mappings/metadata/other code and no RWX. Whole candidate SHA computed from owner's exact original locally.

## Local package generation (after project approval)

Use only the four pinned authored files above in one local directory. Verify source hashes before running. Original APK, signed control and existing outputs remain untouched. Require about 2.4 GB additional working space. Default signing key `$HOME/cfmobileoffline-control-20261231.keystore`, alias `cfmobileoffline-control`. Enter the existing password privately when the standard signer prompts; never share it or the key. The example filename identifies the phase2-combined-v01 build; the Android package manifest/version is unchanged as required by the non-target payload gate.

```sh
B="$HOME/storage/shared/cfmobileoffline"
O="$B/cf-phase2-combined-v01-$(date +%Y%m%d_%H%M%S).apk"
set --
if [ -f "$B/cf-control-signed-freshkey.apk" ]; then
  set -- --control "$B/cf-control-signed-freshkey.apk"
fi
python3 -B build_phase2_package.py "$B/cf.apk" "$O" "$@"
```

The comparator is optional if the previous separately signed control is still present; the tool compares actual verified signer certificate and exact original native if supplied. No comparison is claimed when missing. Any signature or certificate failure is a stop, never uninstall or erase data.

The tool verifies all 161 unchanged non-target payloads before and after ordinary signing, exact candidate native plus unchanged compression methods, known stale bundle CRC only after payload hash/CRC verification, and original source hash recheck. All stored native ZIP payloads must be 4096-aligned, other stored payloads 4-aligned. SDK verify if available; if official zipalign absent, an ordinary v1-only signed ZIP alignment copy can preserve every entry including signature records and must pass re-verification; modern/unknown signing blocks, descriptors, gaps and detached signature sidecars refused. No protection changes. Only a local APK and JSON receipt are produced; no install/uninstall, no Android proof. Send the JSON receipt only. No whole APK re-download.

## Evidence boundaries

Death guard [9978617](https://github.com/despairarc000/cfmobileoffline/tree/9978617d247a5912459c4d8c60d1eb2b6ca8187e): 30,960 encoded host comparisons (216 eligible changes, 30,744 unchanged). Separately stale guard [6819fd7](https://github.com/despairarc000/cfmobileoffline/tree/6819fd7618b504d13d5f65855fed5f51176594e7): author-reported 9,888 pairs (24 eligible suppression, 9,864 unchanged); independent source payload reproduction, not independent original-library full replay. Combined source verification 16/16 authored synthetic tests and actual-placement whole-page coexistence 1,024/1,024; see its separate verification receipt. These are not an actual generated owner binary. These are host experiments, not physical Android playback.

Packaging suite:
```sh
python3 -B -m unittest discover -s implementation/tests -p test_build_phase2_package.py -v
```

54/54 host synthetic fixtures passed, including exact published combined transformer's authored synthetic package integration and three component mutation refusals. Common ZIP/sign/ordinary-v1 alignment proof functions are byte-identical to old b140d8e helper path; production loader pin/manifest identities verified before publish. No actual native payload, game APK, cryptographic signing key, SDK or phone operation executed in this lane. Actual owner package candidate SHA, ordinary signer results, native loader, marker and gameplay guard outcomes pending.

## Signer verification compatibility update

Owner previously reported refusal `Expected one verified APK signer` after the older narrow apksigner stdout digest parser. The old signed-control file is no longer present. The reported SDK CLI version `0.9` is also the version string in current [AOSP ApkSignerTool](https://android.googlesource.com/platform/tools/apksig/+/master/src/apksigner/java/com/android/apksigner/ApkSignerTool.java). Actual failed candidate display output was not captured, so the exact cause is not promoted to an observed invalid-certificate claim.

Revised source requires positive normal SDK v1 verification if SDK available, one signer and no conflicting/unexpected modern scheme or negative report. It compares a standard SDK digest (ordinary contiguous/colon/space forms, both streams) to independently hashed keytool RFC leaf DER. If verified v1 one-signer count is explicit but display digest absent, plain JAR/v1 archive layout plus previous full JAR signature verification and independently read one-signer DER leaf are necessary. Nonzero SDK return, malformed/conflicting/multiple/unknown identity, no normal certificate verifier and signature failures are all refusals. Android compatibility remains unproven. It never skips optional supplied control certificate comparison.

With no control supplied, the same normal verifier is first exercised on a tiny disposable local non-game signing fixture (only local original manifest entry and dummy text; random temporary key, no owner's password; all deleted). This preflight catches local tool incompatibility before gigabyte repack. Then the actual complete APK is signed with the owner's existing key as before. No candidate output from a failed run is accepted or installed.

Additional synthetic cases exercise SDK stdout/stderr variants, duplicate identical display lines vs multiple/conflicting signers, positive one-signer v1-only digest fallback, negative/unknown reports, tool nonzero errors, malformed certificate PEM/DER, independent leaf mismatch, and absent normal cert tooling. Actual OpenJDK 21 standard jarsigner (via jdk.jartool module) signed a disposable synthetic JAR: derived leaf DER SHA256 matched keytool textual SHA256; signing that synthetic archive with a second throwaway key produced two signer chains. Actual SDK tool and owner APK/device were not available in this host lane. No native transformer/dependency/manifest was changed.
