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

This is a **modest, reversible parameter experiment**, not new adaptive patrol/path recovery or improved enemy tracking.

## Real user-device preflight result

The user ran `roam_experiment.py check` and the original previous-botpatch `libil2cpp.so` fingerprint **matched exactly**: `fc459343673783a836536b1f03400d0f62a0bc2a16e3379407c7b2cb7b5eabcd`. Reported paths: input `/storage/emulated/0/cfmobileoffline/cf_botpatch.apk`; output `cf_roam30.apk`. Existing fire edit 0.15 would remain unchanged. Reported scratch requirement **2188 MiB**, current free **2800 MiB**, no automatic install, original APK untouched.

`ready_to_build=false` because **only** `zipalign` and `apksigner` are missing from PATH; they are available in official Termux packages (`apksigner` requires a Java runtime). User is instructed to install both using `pkg install -y zipalign apksigner`, then rerun the **read-only** `check`. Package installation may consume the approximately 612 MiB of spare headroom, so a new space check is mandatory before attempting `build`.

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

The build prompts privately for a local test-keystore password, uses local zip/zipalign/apksigner/keytool, requires around twice the original APK's size in free temporary space plus native extraction/headroom, and produces a distinct file `cf_roam30.apk`. The script does not launch, install, remove or modify any installed game or saves.

**Critical Android installation limit:** a different APK *filename* is not a different package ID. Android normally refuses installation over an existing installation if its signing certificate differs. Do **not** uninstall or overwrite a working game or delete saves merely to try this patch. A safely isolated test environment or compatible existing local test signing key must be established first. Passing Python CI or signature verification does not guarantee game startup.

## How to judge the experiment

Use one map/mode/bot count and two otherwise comparable offline rounds. Only when safe to execute:
- Are bots observed reaching other map zones more frequently, or do they remain around the same few spawn/patrol locations?
- Does each bot move beyond its initial local area *without* repeated stuck/in-place loops?
- Any newly invalid paths, unnatural jumps, crashes or FPS regressions?
- Is the currently installed version truly the old basic botpatch, not the unmodified original?

If there is no visible improvement, revert simply by **not deploying the test APK**; the original and existing botpatch files are unchanged. The next actual fix would need an evidence-backed native change to `grAI.Update` movement-goal scheduling and/or `NewDestination` selection/agent feedback, not another unverified flag flip.

## Validation status

The CI uses synthetic stand-in ZIP/APK bytes only; it tests the SHA/refusal path, 4-byte instruction change, unchanged fire-timer bytes, output immutability, duplicate-entry refusal, test signing command order (with mocks), and preservation of unrelated ZIP entries. No real `cf_roam30.apk` has been built in this repo; the real game binary remains on the user's phone only.
