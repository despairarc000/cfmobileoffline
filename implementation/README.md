# Temporary stationary team-respawn diagnostic package

**Temporary test only.** The existing earlier Phase 2 death and stale-action guards remain. New uniquely labeled `CFTeamNoMove` / `entry-stationary-v1` marker and independent speed-setter guard are intended to make ordinary team-respawn bots visibly stationary while living in the narrow reviewed TDM context. Exactly reviewed voluntary roam/aim speed arguments 6/3 become zero; preserve offmesh speed4, idle/unknown values, interruption, other modes and engine ownership. This is not a general movement/animation rewrite, immobilization of all actors, or adaptive-Bot improvement; expected effects must be verified on phone. Bots may still rotate, animate or traverse explicitly preserved special links. Prior package/source untouched.

Known experimental risk: original exception-index duplicate-start evidence preserved, no new unwind coverage for injected frames, and no actual Android loader/runtime proof. If the build doesn't move or crashes, preserve all prior inputs, no forced reinstall or deletion. No other game behavior is intentionally changed.

## Exact authored sources

- `build_stationary_package.py` SHA `5427a22e00ae09bfcbaf6069e4d1eabd7130e9daee53a4ccd933570ef84011a9`.
- `build_packaging_control.py` byte-identical authored helper from [b139b8e](https://github.com/despairarc000/cfmobileoffline/blob/b139b8e6a8f01efe2418b7288e992098710bd146/implementation/termux/build_packaging_control.py), SHA `a7c4747d92d5742103965a0cb71d6d8a71eea2542cfc8e47e38a822dff2d144c`.
- `transform_stationary_elf.py` and `manifest.json` unchanged authored files from [06ef4d950793b855c6e594a6a6acdda68346d5e7](https://github.com/despairarc000/cfmobileoffline/tree/06ef4d950793b855c6e594a6a6acdda68346d5e7/implementation), SHA `2f2f0d45176d9b7649fd0ed522d8906980f5004f25780e4889f3da88b532c53f` and `9a37c5dbec50a27b52218ddaaf32a438a71a71e8e4af69407e287690c268150c`. Adapter pins and verifies identities.
- Synthetic stationary transformer test fixture identical from that publication. No original/modified APK or vendor game binaries/assets are distributed.

Native exact old owner APK/lib identity only. Candidate native +8,640 bytes; only six old byte spans (two ELF fields + four exact reviewed native entry transfers) and four disjoint authored RX component ranges, unique marker, private RW initially zero, all other prefix bytes and unused append unchanged. Four component SHA/word hashes independently verified against fixed recipe. Old BSS/RELRO/GOT/EXIDX unaffected. Not an arbitrary patch engine; cannot use previous modified native as original.

The local package adapter is a separate variant of [d165d9f](https://github.com/despairarc000/cfmobileoffline/tree/d165d9feaf0d9743f11b041daa14769e87eeaba8). All common archive, signer and alignment code unchanged. All 161 non-target non-signature payloads checked against original before and after signing and alignment. Exact source recheck, output exclusive, current owner signing key unchanged, SDK positive ordinary v1 verification when present, independent single-leaf DER certificate identity, optional previous signed control comparison. If prior control absent, tiny disposable signer-compatibility fixture checks tools before large local rebuild; owner actual key prompted only for final signer. Standard v1-only alignment fallback only where compatible, signatures and payload bytes preserved and reverified. Refuse unexpected source/output/geometry/signature/verification. No protections changed.

## Local test package preparation (after owner approves this temporary behavior)

Download the four pinned original authored files above from this immutable commit into one directory and verify exact SHA values. Existing original APK/control and any previously installed build remain untouched. Require about 2.4 GB additional space. Existing owner key defaults to `$HOME/cfmobileoffline-control-20261231.keystore`, alias `cfmobileoffline-control`; enter your current password privately when prompted. No key generation for final APK, no cloud APK transfer.

```sh
B="$HOME/storage/shared/cfmobileoffline"
O="$B/cf-team-stationary-test-v01-$(date +%Y%m%d_%H%M%S).apk"
set --
if [ -f "$B/cf-control-signed-freshkey.apk" ]; then
  set -- --control "$B/cf-control-signed-freshkey.apk"
fi
python3 -B build_stationary_package.py "$B/cf.apk" "$O" "$@"
```

No automatic install, uninstall or device action. Send only resulting JSON receipt. It states the temporary movement-zero test is intended and marker expected, not that the marker/gameplay was observed. The complete APK is created **only locally**.

If owner prefers the earlier patch-only method rather than a complete local package, use only the pinned transformer and manifest according to the separate native-source instructions; they can produce a verified owner-local native working copy without signing or APK rebuilding. It is not a standalone installable Android application or permission to alter an installed app. Keep original and previous outputs intact.

## Verification boundaries

Packaging synthetic tests: 54/54 passed, including prior normal signer/DER/preflight/refusal coverage, four independently verified transfer slots and combined stationary authored synthetic fixture through archive packaging. No actual APK/native game binary, signing key or Android operation exercised here. Separate stationary source receipt recorded 1,800 encoded host A/B pairs (128 intended speed-zero changes, 1,672 unchanged), 1,024 unique marker and 1,024 all-four-slot coexistence cases; 17/17 stationary structural and prior 16/16 regression tests. See upstream immutable verification. These tests are not original Android movement or actual integrated app behavior. Actual local candidate SHA, signer, loading, visible movement, and marker remain unverified.
