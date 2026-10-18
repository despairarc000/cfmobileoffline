# Termux local APK update workflow — research / operating instructions

**Status:** Documented workflow only. No patcher, bot AI, keystore, or APK is committed in `main` or `version3/implementation3`. Commands below are illustrative; do not run against an installed game without checking the device's signature, Android version, target SDK, backup and free space.

## Goal

Download only a small changed native library or binary patch from a future implementation branch, not the original ~1 GB APK every iteration. Keep the original APK local in Termux and reuse it as the immutable base for repacking. The working modified file lives in `implementation/` on an authorized development branch; `knowledge-system/evidence/` remains unmodified source evidence.

## Conventional unrooted Android limitations

- A regular installed APK is signature-verified. **Copying a new `.so` into the installed app from Termux is generally not permitted without root/debug access or an app designed for hot updates.**
- `jarsigner` signs a ZIP/APK with JAR/v1 signing. It **does not install** a library into an existing app and may be insufficient for Android 11+ when `targetSdkVersion >= 30`.
- Prefer Android SDK `apksigner` with a compatible v2/v3 signing scheme where available. Check the installed Android version and APK target SDK before choosing a signing path.
- A modified APK signed with a different certificate usually **cannot be installed as an update** over the original app. Do not uninstall an existing installation without backing up saves and confirming package identity.
- Updating a signed APK generally requires rebuilding, signing, verifying and installing a new APK (even if only the `.so` changed). This is different from downloading the full original APK again.

## Repeatable local workflow (future authorized implementation branch)

1. Retain an **unchanged** local copy of the original APK and its SHA-256 in Termux.
2. Download only the changed `.so` (or verified small patch file) from the development branch to a separate staging directory. Verify exact original library hash and expected bytes.
3. Make a **new** APK copy locally, replacing only the correct ABI path (for this build `lib/armeabi-v7a/libil2cpp.so`). Preserve original ZIP structure and verify that unmodified entries match the base APK.
4. Sign with a **persistent** local signing key and a signature scheme supported by the target device and app; verify using Android build tools, e.g. `apksigner verify --verbose` if available. Avoid creating a new key each iteration.
5. Install the rebuilt APK as an update **only if package ID, certificate, and platform compatibility match**. Keep user data and the original APK safe. Never assume `jarsigner` alone guarantees installability.
6. Compare one-change-at-a-time gameplay behavior and keep hashes/logs. Roll back by restoring a known-good build using the same compatible signing identity, subject to Android version and downgrade restrictions.

## Historical observations

Prior local experiments used OpenJDK `keytool`/`jarsigner` with a test key. A Unity asset ZIP CRC anomaly required cautious temporary archive metadata handling in that local workflow. A successful ZIP test or JAR signature does **not** establish Android install/update compatibility. No on-device hot-swap or verified delta update mechanism has been established for this game.

## Possible future optimization

If a rooted/test/debug environment is deliberately approved, a different runtime loader/hot-reload mechanism may be possible, but it is **not** currently present and must not be promised. A local APK cache avoids repeatedly downloading the 1 GB game; it does not by itself avoid rebuilding and installing the updated APK.

**Do not store signing credentials or original third-party game payloads in the knowledge repository.**
