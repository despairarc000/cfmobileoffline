# CFBridge — low-data GitHub ↔ Termux diagnostics

**Status:** A restricted, user-initiated worker, verified in four on-phone tasks (Issues #10–#13). **Not SSH**, not unrestricted remote command access, not a background ChatGPT process, not an Android game patch. The user controls when the Termux process runs and can stop it using Ctrl+C. The worker only runs five audited read-only operations on the known local CrossFire APK directory.

## Data usage, realistic expectations

- Downloading the two **small text scripts** (worker and Phase 1 analyzer) is on the order of tens of KB plus HTTPS overhead. No 1 GB game download, native ELF upload, or APK replacement.
- **On-demand:** run once when a GitHub task is queued. Between checks, it transfers **zero** data.
- **Polling:** with `watch --minutes 30`, the worker makes about 48 small GitHub issue-list queries daily. When idle, the author-filtered response may still include unrelated issues or pull requests, so bandwidth can be higher than an empty response. Idle usage should usually be **well below a few MB/day**, but network headers, authentication overhead, carrier accounting, GitHub response changes and retries vary; this is **not a hard data guarantee**.
- A task result is capped at roughly 5.5 KB of serialized diagnostic output, plus a short GitHub issue comment. `phase1_static` reads ~16.8 MB **locally** from the game APK; local storage reads are not mobile data.
- One-time `pkg install` of missing Termux packages can download many MB; skip installation if `gh` and `python3` already exist (as on the user's current phone).
- Termux's Android background process may be killed. The bridge does not promise 24/7 uptime or execution after closing Termux.

## One-time install — commands for native Termux

Use the authenticated `despairarc000` account. Avoid sharing the token stored by `gh`.

```sh
cd ~/storage/shared/cfmobileoffline
gh auth status
python3 --version
mkdir -p ~/cfbridge
chmod 700 ~/cfbridge
gh api -H 'Accept: application/vnd.github.raw+json' 'repos/despairarc000/cfmobileoffline/contents/bridge/termux_worker.py?ref=feat%2Ftermux-github-bridge' > ~/cfbridge/worker.py
gh api -H 'Accept: application/vnd.github.raw+json' 'repos/despairarc000/cfmobileoffline/contents/termux/phase1_probe.py?ref=feat%2Ftermux-github-bridge' > ~/cfbridge/phase1_probe.py
gh api -H 'Accept: application/vnd.github.raw+json' 'repos/despairarc000/cfmobileoffline/contents/termux/phase2_flow.py?ref=feat%2Ftermux-github-bridge' > ~/cfbridge/phase2_flow.py
python3 -m py_compile ~/cfbridge/worker.py ~/cfbridge/phase1_probe.py ~/cfbridge/phase2_flow.py
chmod 600 ~/cfbridge/worker.py ~/cfbridge/phase1_probe.py ~/cfbridge/phase2_flow.py
python3 ~/cfbridge/worker.py setup
```

`setup` verifies GitHub authentication and prepares the local worker directory. **No label-management permission is required.** The scripts do **not** auto-update: running a future version requires a deliberate user download/review.

If `gh` or `python3` is missing, first run `pkg install -y gh python` (extra download), then `gh auth login` if not already logged in.

## Self-test: create one harmless task and execute it

```sh
gh issue create -R despairarc000/cfmobileoffline --title '[CFBRIDGE] Initial health check' --body $'CFBRIDGE_TASK_V1\n{"action":"health"}'
python3 ~/cfbridge/worker.py once
gh issue list -R despairarc000/cfmobileoffline --state closed --limit 5
```

The worker runs the task and posts a sanitized result as a comment on the issue, then closes it. Verify the result in the GitHub issue history. The test action checks the worker only; it does not contact the game or upload any APK.

## Upgrading an existing Phase 1 bridge to the optional Phase 2 static analyzer

No new packages, ADB, Frida or APK downloads. Only these two small text files change:

```sh
gh api -H 'Accept: application/vnd.github.raw+json' 'repos/despairarc000/cfmobileoffline/contents/termux/phase2_flow.py?ref=feat%2Ftermux-github-bridge' > ~/cfbridge/phase2_flow.py
gh api -H 'Accept: application/vnd.github.raw+json' 'repos/despairarc000/cfmobileoffline/contents/bridge/termux_worker.py?ref=feat%2Ftermux-github-bridge' > ~/cfbridge/worker.py
python3 -m py_compile ~/cfbridge/phase2_flow.py ~/cfbridge/worker.py
chmod 600 ~/cfbridge/phase2_flow.py ~/cfbridge/worker.py
```

An issue with the exact task body `CFBRIDGE_TASK_V1` followed on a new line by `{"action":"phase2_flow"}` can then be processed with `python3 ~/cfbridge/worker.py once`. Only when explicitly invoked; it is not executed automatically by ChatGPT.

## Phase 2.1: Refresh the existing analyzer only

The Phase 2 baseline was verified on the original on-phone APK in Issue #13. The upgraded source reports **lexical-only** comparisons and nearby field loads around four exact branch sites. The pre-installed bridge worker already recognizes `phase2_flow`; you do **not** need to re-download it. One small script refresh:

```sh
gh api -H 'Accept: application/vnd.github.raw+json' 'repos/despairarc000/cfmobileoffline/contents/termux/phase2_flow.py?ref=feat%2Ftermux-github-bridge' > ~/cfbridge/phase2_flow.py
python3 -m py_compile ~/cfbridge/phase2_flow.py
```

Then when a new `phase2_flow` issue is queued and the user chooses to process it, run `python3 ~/cfbridge/worker.py once`. The Phase 2.1 result contained `analyzer_revision: flag-sources-v2` and is recorded in `research/PHASE21_DEVICE_OPERAND_EVIDENCE_2026-10-18.md`. The `instance-register-v3` revision completed on the user's original APK in Issue #15. It identified a candidate early `mov r10,r0` and offsets matching `grAI.act` / `grAI.zhu`. The new `field-access-v4` revision performs bounded, read-only A32 byte access checks within known bot methods, prioritizing writes to these candidate fields. **No game patch, runtime trace or full pointer/dataflow analysis.** The original-SHA `field-access-v4` successfully ran as Issue #16, confirming 11 candidate act/zhu accesses in `grAI.add`, `Update`, `kidd`. The new `write-context-v5` syntax-checked and CI-tested version lists all candidate write sites and preceding immediate-value and base-pointer hints. It still does not prove full dataflow or runtime behavior. The user refreshes only `phase2_flow.py` for v5; worker remains installed. Only mnemonic-level decoded operands and small nearby offsets are posted; no native code bytes or game files.

## Normal use

**Most data-efficient:** When ChatGPT has queued tasks via your connected private GitHub repo, manually run:

```sh
python3 ~/cfbridge/worker.py once
```

**Hands-off while Termux stays active:** The worker checks every 30 minutes, or choose any integer between 15 and 120:

```sh
python3 ~/cfbridge/worker.py watch --minutes 30
```

Press Ctrl+C to stop. There is **no always-on service**, cloud SSH tunnel, forced auto-start, or battery wake lock installed. The worker remains subject to Android background restrictions.

**Local status (zero network):**

```sh
python3 ~/cfbridge/worker.py status
```

## Task format for ChatGPT / connected GitHub

Create a private GitHub issue in `despairarc000/cfmobileoffline` with:
- issue author **exactly** `despairarc000`,
- title beginning `[CFBRIDGE] `,
- **exactly two lines** of body:

```text
CFBRIDGE_TASK_V1
{"action":"apk_status"}
```

Allowed actions, all read-only:
- `health`: test the bridge is operational; no device identity reported.
- `apk_status`: stream only `lib/armeabi-v7a/libil2cpp.so` from `cf.apk` and `cf_botpatch.apk`, report recognized native SHA-256/build. Never uploads file contents.
- `phase1_static`: use the locally installed Python analyzer to summarize ARM32 probable direct-call edges for the previously verified original build. Reads game APK locally in memory, returns tiny source-derived function summaries only. No game process attach.
- `phase2_flow`: read local original SHA-matched ELF and report bounded ARM branch/BL control-flow conditions and guarded 90-degree angular gate candidate from `grAI.raw`; no code bytes, APK or device identifiers uploaded. Requires a deliberate one-time update of `worker.py` and download of `phase2_flow.py`.
- `runtime_precheck`: check only whether ADB/Frida command-line tools are installed and ADB authorized, **without** returning IP, serial, contacts, package list, or executing Frida.

The strict parser ignores requests from any other author, pull requests, invalid titles, unknown actions, extra JSON fields, URLs/paths/shell arguments, multi-line injection attempts or oversized tasks. Only three approved tasks run per cycle; duplicate issues are guarded by private local receipts. Results are shared as **private GitHub issue comments**, not encrypted, so authorized collaborators can read summaries. No native game code or user files are uploaded.

## Security limits

The worker holds only existing GitHub CLI session access and does **not** expose SSH, accept network connection requests, run arbitrary instructions from GitHub issues, download dynamic executable tasks, start Frida, install packages or modify/re-sign APKs. A malicious user who gains control of the device or full GitHub account could still alter local scripts/credentials; keep the phone and GitHub access secure. Author filtering and a command allowlist reduce—but do not eliminate—the consequences of compromised GitHub credentials.

All actions are limited to the user's offline game/research files and metadata. Adding any new operation requires reviewed code + tests + a separate deliberate installation of the updated script.

## Developer validation

```sh
python3 -m unittest discover -s tests -v
python3 tools/context_router.py --validate
```

Actual worker/GitHub issue loop needs real authenticated Termux; GitHub CI tests use mocked responses and a synthetic ZIP game library. No Android gameplay or unrestricted SSH control is implied.

## Current 2026-10-18 milestone: Phase 2.4 verified

[Issue #17](https://github.com/despairarc000/cfmobileoffline/issues/17) successfully returned the `write-context-v5` report against the original native SHA. One `grAI.add` path sets `zhu=1` and `act=1` together; one `grAI.Update` path clears both. The `grAI.kidd` write to offset 0x24 has **unverified base-object identity** due to multiple intervening r6 assignments. Evidence: `research/PHASE24_DEVICE_FLAG_TRANSITIONS_2026-10-18.md`.

**No further diagnostic task is currently queued.** The next improvement gate is a reproducible **in-game movement observation** rather than blindly patching these unknown state flags. This worker does not install, launch, instrument or alter the user's game.
