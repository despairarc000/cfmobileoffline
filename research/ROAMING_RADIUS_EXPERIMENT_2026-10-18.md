# Experiment R1: widen the existing botpatch roaming radius (12 → 30)

**Status:** Source-controlled, fail-closed local APK experiment, tests passing on synthetic data. **No game on the user's phone has been rebuilt, installed, or shown to behave differently yet.** The previously confirmed symptom from the user is that offline bots stay in particular map areas most of the time.

## Existing native evidence and cause hypothesis

`grAI.NewDestination` (entry `0xCC9CEC`, native ARM32 original class) computes a random destination by taking the bot Transform's current position, adding `Random.insideUnitSphere * radius`, then calling Unity `NavMesh.SamplePosition`; on a successful sample it delegates to the original `NavMeshAgent.SetDestination`.

At file/native offset **`0xCC9D64`**, original native build has A32 VFP immediate **`0e0ab3ee`** = `vmov.f32 s0,#30`; the user's prior experimental `cf_botpatch.apk` has **`080ab2ee`** = `vmov.f32 s0,#12`. That shrank each local random destination candidate region significantly.

**Hypothesis R1:** if the user's observed small-area roaming comes from the existing **basic botpatch**, restoring its radius to 30 may produce wider candidate destinations, without interfering with original AI state, NavMesh path ownership or firing code.

**Important disconfirming case:** the original unpatched `cf.apk` **already has radius 30**. If bots behaved this way on the original, this radius restoration alone is *not* a fix. Larger target radii also do not guarantee roaming beyond NavMesh connectivity, increase destination selection frequency or ensure the bot chases enemies.

## The exact change

Input **only**: existing locally stored `cf_botpatch.apk` with verified original old-botpatch ARM native SHA:
`fc459343673783a836536b1f03400d0f62a0bc2a16e3379407c7b2cb7b5eabcd`

Native modification:

| Site | Old experimental instruction | New test instruction | Intended effect |
|---|---|---|---|
| `0xCC9D64` | `080ab2ee` / `vmov.f32 s0,#12` | `0e0ab3ee` / `vmov.f32 s0,#30` | Widen one random destination radius from 12 to original 30 |

Unchanged: prior `0.15` fire-timing edit at `0xCC961C`. Bot `act`, `zhu`, `Update` conditions, projectiles, Unity asset files and other gameplay systems unchanged.

`termux/roam_experiment.py` requires exact known source native SHA and expected opcodes; it refuses mismatched libraries and keeps the source APK untouched. It writes a separate test file `cf_roam30.apk`, never overwrites existing files, repacks only the changed ARM library, retains other APK entries, zipaligns, signs with a local test keystore and independently verifies the staged and final library SHA. **No native binary or APK is uploaded to GitHub.**

This is a **modest, reversible parameter experiment**, not new adaptive patrol/path recovery or improved enemy tracking. The second signing path now supports the user's existing Java `keytool` and `jarsigner` instead of requiring `zipalign` and `apksigner`.

## Real user-device preflight result

The user ran `roam_experiment.py check` and the original previous-botpatch `libil2cpp.so` fingerprint **matched exactly**: `fc459343673783a836536b1f03400d0f62a0bc2a16e3379407c7b2cb7b5eabcd`. Reported paths: input `/storage/emulated/0/cfmobileoffline/cf_botpatch.apk`; output `cf_roam30.apk`. Existing fire edit 0.15 would remain unchanged. Reported scratch requirement **2188 MiB**, current free **2800 MiB**, no automatic install, original APK untouched.

The original version of the test script returned `ready_to_build=false` because it required **both** `zipalign` and `apksigner`. However, the user clarified that a previous Termux APK patch had already used **OpenJDK 17** `keytool` + `jarsigner`, without either Android build tool. The repo now supports that fallback. With `zip`, `keytool`, and `jarsigner` present, the latest **read-only** `check` should report `signing_backend: jarsigner_v1_only` and no missing tools; actual result is pending a new phone check. Package installation may not be required. The earlier reported free storage remains 2800 MiB against 2188 MiB scratch, to be rechecked.

No APK has yet been built, signed, installed, or tested in gameplay. A separately signed APK may not be installable over the original without the same signing certificate; the script does not uninstall, install, or alter saves.

## On-phone workflow (no ADB or 1 GB downloads)

First, download just the script from the private repository and perform **read-only eligibility/build checks**. The default source and output paths match the project's already confirmed existing files:

```sh
gh api -H 'Accept: application/vnd.github.raw+json' 'repos/despairarc000/cfmobileoffline/contents/termux/roam_experiment.py?ref=feat%2Froam-radius-recovery-experiment' > ~/cfbridge/roam_experiment.py && python3 -m py_compile ~/cfbridge/roam_experiment.py && python3 ~/cfbridge/roam_experiment.py check
```

The result prints source native classification, radius change, available free storage and missing build tools. **Do not attempt build when `ready_to_build=false`.** A known original SHA will be explicitly rejected because original radius is already 30.

When preflight is valid and after understanding signer compatibility, the user can explicitly choose to build **without installing**:

```sh
python3 ~/cfbridge/roam_experiment.py build
```

The build prompts privately for the existing local test-keystore password, uses `zip` and `keytool` plus **either** (`zipalign` + `apksigner`) **or** `jarsigner`, requires around twice the source APK's size in free temporary space plus native extraction/headroom, and produces a distinct file `cf_roam30.apk`. The script does not launch, install, remove or modify any installed game or saves.

**Critical Android installation limit:** a different APK *filename* is not a different package ID. Android normally refuses installation over an existing installation if its signing certificate differs. Do **not** uninstall or overwrite a working game or delete saves merely to try this patch. A safely isolated test environment or compatible existing local test signing key must be established first. Passing Python CI or signature verification does not guarantee game startup.

## Reusing the earlier Termux `jarsigner` setup (validated in synthetic tests)

The new `termux/roam_experiment.py` detects `zip` + `keytool` and chooses between:
- **Preferred:** `zipalign` + `apksigner` if **both** Android SDK tools are available.
- **Existing Java fallback:** `jarsigner` (JAR APK signature scheme **v1 only**) when the Android tools are unavailable. It uses the existing private `~/cfmobileoffline-test.keystore`, if present, and prompts for its password. No hardcoded password is stored in source, CLI flags or GitHub.

The user's prior failure, `jarsigner: invalid entry crc-32`, arose from a stale CRC in a large Unity asset. In the fallback, the new script reads the compressed ZIP data in a streaming manner, calculates the true CRC and requires matching uncompressed size. It can repair **at most two** mismatched `assets/` entries, by rewriting the **central/local ZIP headers and any known data descriptor** of the **temporary unsigned APK only**; other entries, unexpected compression, bad sizes, encrypted entries or ambiguous descriptors are **refused**, not silently corrupted or mass-repaired. The actual Unity payload is not rewritten. Synthetic tests prove the CRC mismatch can be fixed before a mocked Java signer consumes the staged ZIP. This alone does **not** prove the Unity asset wasn't altered elsewhere before our patch.

**Android compatibility warning:** `jarsigner` signs using **v1**, whereas Android 11+ refuses v1-only APKs whose `targetSdkVersion` is **30 or higher**. See [Android's official documentation](https://developer.android.com/about/versions/11/behavior-changes-11#minimum-target-sdk-version) and [APK signing reference](https://developer.android.com/about/versions/11/behavior-changes-11). Moreover, native shared-library alignment and certificate identity may still prevent installation. We have **not** verified this APK's `targetSdkVersion`, actual Java-signed installability or any A/B gameplay improvements. Do not uninstall the working app to test this.

After pulling the updated script, **one read-only Termux check** is enough:

```sh
gh api -H 'Accept: application/vnd.github.raw+json' 'repos/despairarc000/cfmobileoffline/contents/termux/roam_experiment.py?ref=feat%2Froam-radius-recovery-experiment' > ~/cfbridge/roam_experiment.py && python3 -m py_compile ~/cfbridge/roam_experiment.py && python3 ~/cfbridge/roam_experiment.py check
```

Build later with `python3 ~/cfbridge/roam_experiment.py build` **only** if the phone preflight reports ready, and treat the v1 signed output as a test artifact until install compatibility is established.

## How to judge the experiment

Use one map/mode/bot count and two otherwise comparable offline rounds. Only when safe to execute:
- Are bots observed reaching other map zones more frequently, or do they remain around the same few spawn/patrol locations?
- Does each bot move beyond its initial local area *without* repeated stuck/in-place loops?
- Any newly invalid paths, unnatural jumps, crashes or FPS regressions?
- Is the currently installed version truly the old basic botpatch, not the unmodified original?

If there is no visible improvement, revert simply by **not deploying the test APK**; the original and existing botpatch files are unchanged. The next actual fix would need an evidence-backed native change to `grAI.Update` movement-goal scheduling and/or `NewDestination` selection/agent feedback, not another unverified flag flip.

## Validation status

The CI uses synthetic stand-in ZIP/APK bytes only; it tests the SHA/refusal path, 4-byte instruction change, unchanged fire-timer bytes, output immutability, duplicate-entry refusal, test signing command order (with mocks), and preservation of unrelated ZIP entries. No real `cf_roam30.apk` has been built in this repo; the real game binary remains on the user's phone only.
