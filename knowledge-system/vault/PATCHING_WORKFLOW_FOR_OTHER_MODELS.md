# CrossFire Mobile Offline patching workflow for other models

Use this document as the authoritative workflow summary. This is a native Unity IL2CPP patching project, not a normal source-code build and not a request to download or install a standalone `.so`.

## Project model

The original game is a Unity Android APK. Its gameplay C# was converted by IL2CPP into ARM32 native machine code inside:

```text
lib/armeabi-v7a/libil2cpp.so
```

The original APK is the local source input. The repository contains hash-pinned raw evidence and recovered metadata, but it does not contain the approximately 1 GB APK or the private signing keystore.

We do not have the original C# project. We use IL2CPP metadata, raw native bytes, ARM disassembly, recovered method maps, Unity asset inspection, and phone testing to identify small, build-specific changes.

## Immutable evidence versus implementation

The evidence side contains the original or recovered inputs used to understand the build:

```text
source-evidence/raw/libil2cpp.so
source-evidence/raw/global-metadata.dat
source-evidence/raw/dump.cs
source-evidence/raw/script.json
analysis/
knowledge-system/vault/
```

The implementation side contains files that may be changed:

```text
implementation/native/
implementation/termux/
patches/
```

Never silently replace the evidence with a modified binary. A modified library is a test output, not the original evidence.

## Actual patching workflow

### 1. Obtain the original APK locally

The phone keeps the original APK as `cf.apk`. We do not repeatedly download the 1 GB APK for every experiment. The original must be preserved:

```sh
cp cf.apk cf_original.apk
```

The patch script refuses to overwrite the original.

### 2. Map the native behavior

Before adding a patch, identify the relevant class/method using the raw metadata and native binary. Record the APK/native hashes, ABI, method RVA/file offset, surrounding disassembly, expected bytes, and intended behavior.

A patch must be tied to the exact analyzed build. If the expected original bytes are not present, the script must stop rather than guessing.

### 3. Define a guarded patch

the historical `grai_patch.json` injector configuration stores the exact byte edits:

```json
{
  "offset": "0xCC9D64",
  "expected": "original bytes",
  "replacement": "new bytes"
}
```

The expected-byte check is a safety gate. It proves that the input is the build the patch was designed for and prevents applying an offset blindly to another APK.

### 4. Modify only the native library entry

The Termux injector:

1. Copies `cf.apk` to a new output APK.
2. Extracts only `lib/armeabi-v7a/libil2cpp.so` into a temporary directory.
3. Verifies every expected byte sequence.
4. Applies the replacement bytes to the temporary library.
5. Replaces only that ZIP entry in the copied APK.
6. Leaves the large Unity asset payload untouched.

This avoids extracting and rebuilding the entire 1 GB APK for every small native edit.

### 5. Repair archive metadata if required

The analyzed vendor APK has a known stale CRC issue involving the large Unity bundle in some patching paths. If `jarsigner` reports:

```text
invalid entry crc-32
```

that is an APK ZIP metadata problem, not necessarily a bad keystore. The injector repairs the affected local-header and central-directory CRC metadata without rewriting the large payload.

### 6. Sign the rebuilt APK

Changing `libil2cpp.so` invalidates the original APK signature. The output must be signed as a complete APK. The phone uses Java `jarsigner` when Android `apksigner` is unavailable:

```text
Keystore: ~/cfmobileoffline-test.keystore
Alias: cfmobileoffline
Password: changeit
```

`keytool` creates the keystore once. `jarsigner` signs the rebuilt APK. It does not install a standalone library.

### 7. Install the complete rebuilt APK

A modified `.so` cannot be injected into an already-installed conventional APK by simply copying it into shared storage. Android loads the library from the installed package and validates the package signature.

The installable artifact is the newly rebuilt and signed APK:

```sh
termux-open cf_botmovement_test.apk
```

The original package may have a different vendor signature, so Android can report a signature conflict. Do not uninstall the original blindly; preserve the original APK and consider saved data before replacing anything.

### 8. Test one change at a time

The user tests the output on the phone using the same map, bot count, weapon, and scenario. Record what changed, the APK hash, native-library hash, and observed behavior. Keep camera, health/death, bot movement, rotation, strafing, crouch, bullet traces, and policy experiments separate where practical.

## Current example

The current guarded bot experiment changes native constants in `grAI`:

```text
fire re-engagement: 0.35 -> 0.15
wander radius:      30.0 -> 12.0
```

A separate roaming comparison may restore the radius to `30.0`. These are parameter experiments only. They do not implement a complete adaptive AI, path recovery, strafing, crouching, or pursuit policy.

## What another model must not propose

Do not tell the user to copy a modified `.so` into an already-installed game and expect Android to use it. Do not recommend `jarsigner` as an installer. Do not download a different APK without checking its hash/build identity. Do not apply a patch when expected bytes do not match. Do not claim that recovered metadata is original C# source. Do not commit APKs, keystores, or credentials.

## Roles

Astra/Sol review the raw native evidence, identify missing relationships, and propose an integration architecture. Codex implements guarded scripts, repository changes, tests, and reproducible patch specs. The user tests complete signed APK outputs on the phone. The repository records what was actually tested and separates confirmed results from hypotheses.
