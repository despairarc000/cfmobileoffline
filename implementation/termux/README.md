# Termux patch kit

This kit avoids extracting the approximately 1 GB APK for every edit. It patches only the stored `lib/armeabi-v7a/libil2cpp.so` entry, then signs a new test APK.

## One-time setup

```sh
pkg update
pkg install python unzip zip openjdk-17
```

Install `apksigner` using the Android build-tools package available for your Termux setup. Keep the resulting `apksigner` command on `PATH`.

Copy these files into the same directory as your local APK:

- `grai_patch.json`
- `inject_grai_patch.sh`

Make the script executable:

```sh
chmod +x inject_grai_patch.sh
```

## Patch the local APK

From the directory containing `cf.apk`:

```sh
./inject_grai_patch.sh cf.apk cf_botpatch.apk
```

The original `cf.apk` is never overwritten. The script:

1. Extracts only `lib/armeabi-v7a/libil2cpp.so` to a temporary directory.
2. Verifies both exact original byte sequences.
3. Applies the two 4-byte changes in `grai_patch.json`.
4. Updates only that APK ZIP entry.
5. Repairs the known stale CRC metadata on `assets/bin/Data/data.unity3d` in-place; the 958 MB payload is not rewritten.
6. Removes the old APK signature files.
7. Signs and verifies `cf_botpatch.apk` with a local test key.

A test keystore is created once at `~/cfmobileoffline-test.keystore`. Keep it if you want to update the same test installation later; otherwise Android may require uninstalling the previous test APK.

## Install

Open `cf_botpatch.apk` from the file manager, or use:

```sh
termux-open cf_botpatch.apk
```

If Android reports a signature conflict, uninstall the original package or an older test build first. This is for the offline/private test build only. The patch is build-specific and the script intentionally refuses unexpected bytes.
