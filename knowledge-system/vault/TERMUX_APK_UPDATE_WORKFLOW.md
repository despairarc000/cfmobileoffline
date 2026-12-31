# Termux — native Unity IL2CPP APK rebuild and phone test contract

**This is an APK patching project, not a conventional source-code build or standalone .so installer.** The original Android Unity APK is approximately 1 GB and remains local. The IL2CPP-compiled ARM32 gameplay code is inside `lib/armeabi-v7a/libil2cpp.so`. We do not possess the original Unity C# project. Recovered `dump.cs` and `script.json` are generated evidence, **not original source**.

## Inputs and strict separation

- Immutable original local APK: `cf_original.apk`. Keep original APK and native SHA-256 recorded.
- Version 3 authentic raw native/IL2CPP evidence: `source-evidence/raw/libil2cpp.so`, `global-metadata.dat`, `dump.cs`, `script.json`.
- Curated analysis, original instruction bytes, RVAs, behavior hypotheses: `knowledge-system/`.
- Native patch specifications: explicit build identity, ABI, RVA/file offset, expected original bytes, replacement bytes, and rationale. No unchecked offsets.
- Local Termux rebuilding: operates on a **copy of the original APK** and temporary extracted native library; never alters immutable inputs.
- Read-only runtime tracing and phone test reports: distinguish static findings from verified observations.
- Adaptive AI architecture: **proposal only**, not implemented by existing parameter patches.

## Current delivery gate (2026-12-31)

The [unchanged-control record](LOCAL_PACKAGING_CONTROL_2026-12-31.md) contains an unsigned receipt matching all 162 retained non-signature payloads **and** a separate owner report that a signed control played a match. The owner also observed the deliberate zero-speed effect in a different diagnostic. Neither identifies a currently installed normal-speed rollback build or verifies a repair. Use the [isolated local-delivery decision](ISOLATED_LOCAL_DELIVERY_ADMISSION_2026-12-31.md): new gameplay trials remain **HOLD**. The general historical procedure below is not an instruction to rebuild, install or uninstall anything now. The owner keeps the original locally as `cf.apk`; `cf_original.apk` below is a historical name for an immutable base, not a required rename.

## Exact local patch/rebuild procedure

1. Preserve the original game as `cf_original.apk`; verify and record APK and native SHA-256.
2. Confirm this is the exact supported APK/ARM32 `libil2cpp.so` build and metadata pairing.
3. Map the relevant IL2CPP method, ARM32 instructions, RVA and file offset; record expected and replacement bytes, reason and predicted behavior.
4. Use a guarded patch specification/script that **refuses any unexpected original bytes or hash**. Fail closed; do not patch unknown builds.
5. In Termux copy `cf_original.apk` to a **new output APK filename**.
6. Extract **only** `lib/armeabi-v7a/libil2cpp.so` from the copied APK to a temporary file.
7. Verify the native library identity and exact original bytes.
8. Modify only that temporary native library according to the guarded specification.
9. Replace **only** the `lib/armeabi-v7a/libil2cpp.so` entry in the copied APK. Leave the large Unity asset payload and all other game data untouched.
10. If `jarsigner` reports `invalid entry crc-32`, inspect and cautiously repair the **known stale ZIP CRC metadata** for the affected existing archive entry, without altering its uncompressed asset bytes. Verify archive integrity and document the correction.
11. Remove old APK signature files from `META-INF/` as appropriate, without removing unrelated game content.
12. Sign the **complete rebuilt APK** with Termux/OpenJDK `jarsigner` using the existing persistent local keystore `~/cfmobileoffline-test.keystore` and alias `cfmobileoffline`. Obtain the password interactively or from a secure local environment; **never store it in Git or logs**.
13. Verify signing and Android compatibility. `jarsigner` provides JAR/v1 signing; Android 11+ may reject v1-only signing when `targetSdkVersion >= 30`. Do not claim installability until checked on the target device; use compatible signing tooling when necessary.
14. **Manually install the complete signed APK**, never a standalone `.so`. Signature mismatch with an existing installation may block an in-place update; do not uninstall the original or lose saves without explicit user approval.
15. Test the APK on the phone. Record APK hash, patched native hash, device/build identity, scenario, expected result, observed result, failures and rollback.

## Bandwidth and install clarification

Termux can keep the original 1 GB APK **locally** and reuse it each iteration. Small **patch specifications or implementation scripts** can be transferred to Termux rather than downloading the whole APK. This does **not** imply copying a modified `.so` into an installed app, hot-swapping game code, or skipping complete signed APK installation for normal non-rooted Android. The signed APK is the installable output.

## Historical parameter experiments — not adaptive AI

- `grAI` fire re-engagement `0.35 -> 0.15`.
- `grAI` wandering radius `30.0 -> 12.0`; restoring `30.0` is a comparison experiment.

These are controlled parameter changes only. They do not implement NavMesh recovery, pursuit, strafing, crouching, memory, or tactical decision-making.

## Agent responsibilities

Astra and Sol: native reverse-engineering architecture, confidence of function/field relationships, missing ABI/runtime evidence. Codex: guarded native patch specifications, repo updates, reproducible Termux scripts and tests **on a separately authorized implementation branch**. The user tests **complete signed APKs** on the phone.

Do not commit APKs, modified APKs, Unity asset bundles, signing keystores, credentials, or unverified claims of runtime success. The raw files already present on Version 3 are historical evidence, not permission to add more vendor artifacts.
