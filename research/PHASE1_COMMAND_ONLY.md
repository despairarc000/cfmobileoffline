# Phase 1 — confirm the real bot controller (command-only / existing APK)

**Checkpoint:** The native bot controller is still only partially understood. This phase collects the first safe local evidence: verified game native SHA, ELF32 function-window call hints, optional phone/ADB/Frida capability status, and then (ONLY on a compatible authorized runtime) a bounded read-only activity trace. The preparation commands **do not run Frida or alter/install any APK.**

## Fast start: ONE authenticated script download + ONE command

Run in native Termux, reusing the game already here:

```sh
cd ~/storage/shared/cfmobileoffline
gh auth status || gh auth login
gh api -H 'Accept: application/vnd.github.raw+json' 'repos/despairarc000/cfmobileoffline/contents/termux/phase1_start.sh?ref=feat%2Fphase1-native-diagnostics' > phase1_start.sh
bash -n phase1_start.sh && bash phase1_start.sh
```

If `gh` or Python is not installed:

```sh
pkg install -y gh python
```

`phase1_start.sh` downloads **only** `phase1_probe.py` and `phase1_activity_template.js` (small scripts) into the same `cfmobileoffline` folder; they are pulled from the existing private GitHub repository using your authorized account.

The bootstrap then runs three read-only/preparatory steps:

1. `python3 phase1_probe.py inspect cf.apk` — ZIP-stream the ~16.8 MB IL2CPP library **into memory only**; verify full SHA-256 exact original/patched version; parse ELF32/PT_LOAD; sample bounded ARM-mode BL call windows around BP.AddAI, BP.grss, grAI.Start, grAI.Update, NewDestination, checkTargetDirForMe, raw and kd; save small JSON summary privately.
2. `python3 phase1_probe.py doctor` — check if local `adb` and Frida CLIs exist; if authorized ADB is connected, list architecture and possible CrossFire package names. This does **not** grant root, run Frida, access the game's process, or change settings. It may report `authorized=false` when wireless debugging has not been connected.
3. `python3 phase1_probe.py prepare cf.apk` — create a private, build-prologue-guarded, Frida 17-compatible observation script at `~/cfbot_local/phase1/phase1_activity.js`. **Prepare never attaches, instruments, modifies or installs the game.**

Outputs are:
- Brief JSON from `inspect` and `doctor` printed in Termux.
- `~/cfbot_local/phase1/phase1_report.json` — source-only and local ELF call hints, no binary dump.
- `~/cfbot_local/phase1/phase1_activity.js` — generated from local 16-byte function entry checks. Keep private, do not commit.
- Original `cf.apk` and `cf_botpatch.apk` completely unchanged.

If `inspect` prints **`"status":"unknown"`**, STOP. Existing RVAs cannot safely be used in that binary; generating a trace is refused. The tool recognizes the same two library hashes your previous Termux inspection already reported, but this must be reconfirmed from the current file.

## What does the static function report mean?

For each method, it reports how many *probable* ARM-mode immediate BL call instructions appear in a bounded virtual-address range; it lists repeat targets and calls that point to another known start RVA.

- **Useful:** prioritizes `grAI.Update` callers, potential connections to `NewDestination`, and `BP.AddAI`/spawn routines for deeper *local* disassembly.
- **Not proof:** it does not parse control-flow graphs, indirect calls, Thumb mixed-mode functions, function boundaries, IL2CPP generic wrappers or symbol names. Linear scanning can misidentify embedded literal pool words as code. A direct BL target is not evidence that the function executes in an offline match.
- Function RVAs must be mapped through ELF PT_LOAD headers; file offsets and runtime ASLR load addresses must not be assumed equal.
- **No binary uploaded.** The report is a derived call-summary only.

The generated Frida script additionally compares 16 bytes at each of four entry points with the locally verified original APK. This is only a **prologue check**, not a full runtime library hash; a different build could share these bytes. It refuses an obvious mismatched runtime, but live instrumentation still requires a matching installed package and permission to attach.

## Live runtime gate — do not skip

The `doctor` report tells us whether ADB is connected and Frida CLI installed. **It does not establish that Frida can attach**. Normal Frida injection on Android usually needs a rooted test environment with a working compatible frida-server; otherwise Frida Gadget requires a separately instrumented app signed with a test key and carefully isolated from existing saves. ADB over wireless debugging alone is insufficient.

Do **not** uninstall, resign or overwrite the installed game just for this phase. If root and a compatible authorized Frida runtime already exist, test a *small* hook set, verify Android process architecture and match the actual installed game ELF fingerprints before deploying the generated script. If not, Phase 1 can still continue by studying the local static ARM function/call report, while planning a separate non-root test environment.

The prepared script has only four `Interceptor.attach` observation hooks:
- `BP.AddAI` (potential bot-spawn entry; not validated active)
- `grAI.Start` (potential per-instance initialization)
- `grAI.Update` (potential per-frame controller)
- `grAI.NewDestination` (wander calls)

It emits 5-second aggregate counts and anonymous bot pointer grouping (no raw pointer log), with no setters/memory writes/action modification. This is not a guarantee against performance overhead or a crash if ABI/build assumptions are wrong; stop if game stability degrades. It does NOT measure actual NavMesh status, successful paths, aiming direction, shooting, or team identity.

Frida official docs: https://frida.re/docs/android/ ; https://frida.re/docs/javascript-api/ ; https://frida.re/docs/gadget/

## What to return after running the commands

Paste the printed **`inspect` summary** and **`doctor` summary** here. Keep the original APK, private generated script and native ELF on your phone. No requirement to upload a game binary, 1 GB APK, keystore, or unredacted device identifiers.

From those two outputs, the next decisions are:
1. Is `grAI.Update` statically connected to `NewDestination` or other key native calls in its sampled entry window?
2. Is `BP.AddAI` worth tracing as a spawn/profile interception site?
3. Does the phone have a feasible authorized live debugging route, or should we proceed with local ARM32 static disassembly of the missing `Start`, `Update`, coroutine iterator and `jiaodu` functions?

## Project validation

```sh
python3 -m unittest discover -s tests -v
python3 tools/context_router.py --validate
```

These are repo-developer commands after cloning the **small** private repository; no game download. GitHub CI runs the same tests on the feature branch. Passing tests do not mean real runtime tracing succeeded.

**Phase 1 success criterion:** a verified match of the local APK version, function/call-level evidence identifying the live `grAI` actor and the actual spawn/navigation/coroutine command owners; live evidence is still pending until recorded on device.
