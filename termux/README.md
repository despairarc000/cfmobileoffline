**Preferred workflow: [Command-only start](COMMAND_ONLY_START.md).** Every step, including downloading this private repo's small scripts, runs from Termux with `gh` authentication; no ZIP extraction or 1 GB redownload.

# Termux — reuse local CrossFire Mobile Offline APK

Start with **[LOCAL_APK_REUSE.md](LOCAL_APK_REUSE.md)**.

This kit **does not download the 1 GB game again**. It either uses an APK already in Download/Files or can attempt to recover an already-installed single-package APK through authorized local ADB.

## Read-only compatibility check

```sh
python termux/local_apk_patch.py inspect /sdcard/Download/cf.apk
```

Only an exact native SHA-256 match of the previously analyzed original build can be patched. Already-patched and unknown native builds are identified and refused.

## Build the two-constant experimental APK

After installing Python, zip, Java keytool, and Android build tools `zipalign` + `apksigner` on PATH:

```sh
export CFPATCH_KEY_PASS='YOUR_PRIVATE_LOCAL_TEST_PASSWORD'
python termux/local_apk_patch.py patch /sdcard/Download/cf.apk /sdcard/Download/cf-basic-botpatch.apk
unset CFPATCH_KEY_PASS
```

The historical `inject_grai_patch.sh ORIGINAL.apk OUTPUT.apk` convenience entry point now calls the same guarded Python script. The old unsafe zip-update-without-alignment flow has been replaced.

The patcher:
1. Streams the native library from the APK and verifies its exact full-build SHA-256.
2. Copies only the native library to a temporary workspace.
3. Applies the known 0.35-to-0.15 fire timer and 30-to-12 wander radius edits.
4. Verifies the exact expected patched library SHA-256, then updates a local copy of the APK.
5. Performs `zipalign -P 16` before signing with a private persistent test keystore.
6. Verifies APK signature, alignment and embedded library hash.

No original APK is overwritten. Temporary local APK copies may require **2+ times the APK size in free disk space**; no download from the Internet is performed.

**Important:** This still does not implement the Python mixed-personality bots in Unity. The [dynamic prototype](../experimental/dynamic_squad.py) remains separate. Native integration needs real `grAI` control-flow evidence and Android testing.

Never uninstall the installed game before backing up saves/data. New test-key signatures normally cannot upgrade an existing differently signed installation. The private test key must never be uploaded to GitHub.
