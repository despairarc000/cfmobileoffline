**Command-only installation, downloading, recovery, and patching: [COMMAND_ONLY_START.md](COMMAND_ONLY_START.md).** This is the recommended step-by-step Termux procedure. The older instructions below provide additional technical context.

# Reuse your existing CrossFire Mobile Offline APK (no Internet download)

**Scope:** This kit reuses an APK already on your Android phone. Its native patch still changes only two verified-offset values (fire-timing increment 0.35 -> 0.15, random destination radius 30 -> 12). It does **not** install the Python camper/rusher/dynamic-squad prototype inside Unity.

## 1. Locate your existing APK

In Termux:

```sh
termux-setup-storage
find "$HOME/storage/downloads" /sdcard/Documents -maxdepth 2 -type f -iname '*.apk' 2>/dev/null
```

Use the actual path you find. If the original APK file was deleted but the game is installed, an authorized local ADB connection may recover the installed APK **without any Internet download**.

```sh
pkg install android-tools python
adb shell pm list packages | grep -i -E 'cross|fire|cf'
adb devices
bash termux/recover_installed_apk.sh YOUR.ACTUAL.PACKAGE /sdcard/Download/cf-recovered.apk
```

First pair/connect wireless debugging so adb shows an authorized device. Replace the placeholder with the exact Android package name. This operation copies bytes locally through ADB, which can still take storage and transfer time. If the installation is split across multiple APKs, or Android denies reading the installed APK, the recovery helper stops: it will **not** create a broken base-only package.

## 2. Inspect before any patch

```sh
pkg install python zip unzip openjdk-17
python termux/local_apk_patch.py inspect /sdcard/Download/cf-recovered.apk
```

- `original`: native SHA-256 matches the previously analyzed build. Two basic native edits are eligible.
- `patched`: those two edits are already present. No repeat patch is necessary.
- `unknown`: different or custom-patched build. The tool refuses fixed offsets and requires new analysis.
- Missing `lib/armeabi-v7a/libil2cpp.so`: this could be a split APK, unsupported architecture, or another game.

The inspection streams only that library; it does not extract the 1 GB game or modify the APK.

## 3. Create an isolated APK with the existing two-value patch (optional)

Install Android build tools that expose current `zipalign` and `apksigner` on Termux's PATH (the zipalign version must support `-P 16`). Verify:

```sh
zipalign -h
apksigner --version
```

With the original APK file available:

```sh
export CFPATCH_KEY_PASS='YOUR_PRIVATE_TEST_KEY_PASSWORD'
python termux/local_apk_patch.py patch /sdcard/Download/cf-recovered.apk /sdcard/Download/cf-basic-botpatch.apk
unset CFPATCH_KEY_PASS
```

The patcher verifies the full original library SHA-256, original bytes, and the exact expected resulting SHA; replaces only the temporary copied library; checks the rebuilt archive; performs `zipalign -P 16` **before** signing; verifies the test APK signature and alignment; and leaves the original APK untouched. It refuses to overwrite output files. The persistent test keystore is saved in your Termux home and should not be shared.

**Storage warning:** This avoids a new download but still needs free local space for roughly two additional APK-sized working files plus temporary library space. Android normally refuses an in-place update over an installation signed with another certificate. **Back up saves/data before considering uninstalling anything.** Device installation and actual bot gameplay remain untested.

## 4. Dynamic personalities are a separate native development milestone

`experimental/dynamic_squad.py` models independently different bots, mixed camper/rusher/sweaty traits, target memory and squad tactics in Python. ARM32 Unity/IL2CPP does not load Python classes as game bot logic. Native integration requires identifying the real `grAI` movement/target/fire ownership, verifying actual calling conventions and runtime values, and implementing an appropriate replacement or hook. The existing two 4-byte patches cannot implement cover, flanking, team coordination, or individual personalities.

The saved `tools/frida_trace_grai_movement.js` may support further diagnostics on a compatible test device. Until those native hooks and gameplay tests exist, **do not label this as dynamic bots working inside the APK**.

Android documentation for alignment and signing: https://developer.android.com/tools/zipalign
