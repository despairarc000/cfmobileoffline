# Build and sign original-build phone experiments

## E3: GR-team knife, visible chase and hops

**Host verified; phone pending.** GR bots deliberately use the verified 樱-GR knife/controller setup; BL remains the original comparison. Visible hops are bounded agent-height offsets, not ballistic jumps or obstacle traversal. No melee damage/new attacks. A separate green `E3 TEAM KNIFE / GR ONLY` label displays ACTIVE/EQUIP/CHASE/HOP/ASSET/ERR. Test Shanxi two-team respawn; join BL if you want to see enemy GR bots. ASSET0001 and increasing EQUIP show setup execution; CHASE/HOP plus matching visible actions are the test. [Evidence, limitations and rollback](../../knowledge-system/experiments/TEAM_MELEE_CHASE_E3_RESULTS.md).

This downloads **five small tooling files**, reuses the original local game and builds a **complete new signed APK**. It does not download the game or install automatically. Requires the existing gh/Python/jarsigner setup, persistent local signing key and about 2.2 GB free. This documentation resolves Version3 once; for a reproducible historical build use the exact published commit as patch_ref.

```bash
(
set -e
gh auth switch --hostname github.com --user despairarc000
patch_dir=$(mktemp -d "$HOME/cf-e3.XXXXXX")
patch_ref=$(gh api 'repos/despairarc000/cfmobileoffline/branches/version3%2Fimplementation3' --jq .commit.sha)
for file in implementation/native/patch_grai_recovery.py implementation/native/patch_team_melee_e3.py implementation/native/team_melee_chase_e3.json implementation/termux/build_grai_recovery.py implementation/termux/build_team_melee_e3.py
do
  mkdir -p "$patch_dir/$(dirname "$file")"
  gh api -H 'Accept: application/vnd.github.raw+json' "repos/despairarc000/cfmobileoffline/contents/$file?ref=$patch_ref" > "$patch_dir/$file"
done
output_apk="$HOME/storage/shared/cfmobileoffline/cf_team_melee_e3_$(date +%Y%m%d_%H%M%S).apk"
python3 "$patch_dir/implementation/termux/build_team_melee_e3.py" \
  "$HOME/storage/shared/cfmobileoffline/cf.apk" "$output_apk" \
  --keystore "$HOME/cfmobileoffline-test.keystore" --alias cfmobileoffline
printf '\nComplete signed APK: %s\nInstall this file manually to test E3.\n' "$output_apk"
)
```

Enter the existing keystore password at the signer prompt. Build success/signature verification does not establish Android installation or gameplay. The original remains unchanged. If Android reports a signature conflict, stop without uninstalling or deleting saves. Record the E3 label/counters and 20–30 seconds of GR knife/chase/hop behavior, including one death/respawn and match restart. Zero/absent counters, visible faults or a crash are failures to report, not accepted behavior.

**Controller correction (2026-10-19):** E1/E1D/E2 affect grAI. The user reported E2 unsuccessful in Shanxi two-team respawn mode; the original team chain uses TD/GRais outside these hooks. The older grAI commands do not create a team-bot fix. Read [controller routing](../../knowledge-system/findings/OFFLINE_AI_CONTROLLER_ROUTING.md) before another test. The separate E3 team diagnostic is supplied above; use E3 for this scenario.

Status: complete APK rebuilding and JAR/v1 signing verified on the host; Android install and gameplay remain untested. Reuse the local original APK. Python 3 and OpenJDK's `jarsigner` are required for the signed path; Python alone can create an unsigned archive for inspection.

From the repository root, or the extracted small Termux package:

```sh
python implementation/termux/build_grai_recovery.py \
  /path/to/cf_original.apk /path/to/cf_recovery_e1.apk \
  --keystore ~/cfmobileoffline-test.keystore --alias cfmobileoffline
```

Use your existing persistent local key. Enter its password at the terminal prompt. No password is stored in this package, Git, command arguments or the result receipt. If the key is unavailable, stop before installation; an unsigned APK is not the phone deliverable. Keep roughly 2.2 GB of additional free space for temporary and final APK copies, besides the original.

The builder verifies the exact original APK/native hashes, modifies only the selected native bytes, preserves the original and all bundle payload bytes, repairs the original bundle's demonstrated stale ZIP CRC metadata, removes the old signature records, and writes a new complete APK. Signing uses SHA256withRSA and SHA-256; the game targets SDK 29. The output `.apk.json` records hashes, signing status and phone_tested=false. It never installs or uninstalls anything.

The append stage leaves the old native local record unreferenced while the central directory has exactly one native entry. `jarsigner` may compact the final archive. Full ZIP CRC verification and independent native/metadata/bundle hash checks passed on the host. Signature verification does not establish Android compatibility.

Before changing the installed game, record an original-build baseline: same map/mode, bot count, weapon, comparable spawn and observation duration. Focus on a bot blocked while trying to roam, outside active shooting/reload and link traversal. Compare whether it resumes movement after being stationary for over two seconds. Also check ordinary movement, combat, reload, death/respawn and another unaffected bot.

Manually open only the complete signed APK when ready to test. If Android reports a signature conflict, stop; do not uninstall the existing game or lose saves. This package does not automate replacement of an installed app. Roll back to the preserved original/known-good complete APK using a signing-compatible path that preserves data.

E1 remains an experiment until the matched phone comparison passes. No ADB, Frida, root or emulator setup is required by this workflow.

## Visible diagnostic build (E1D)

For an obvious activation clue, build from the same original APK with the optional flag:

```sh
python3 implementation/termux/build_grai_recovery.py \
  ~/storage/shared/cfmobileoffline/cf.apk ~/storage/shared/cfmobileoffline/cf_recovery_e1d.apk \
  --keystore ~/cfmobileoffline-test.keystore --alias cfmobileoffline --diagnostic
```

Use the original filename/location you actually have. Use the same persistent signing key as your installed test build. The native hash guard refuses a previously patched APK. This creates a new complete signed APK, never an automatic installation. Keep around 2.2 GB free.

On a GR-mode match using grAI, look near the original score for green **E1 ON** and **RETRY 000000**. The first label confirms execution of the instrumented controller/HUD path. The number increases only when E1 requests another destination for a stationary non-arrived roaming bot. Normal roaming/reload/firing do not artificially increase it. It counts requests from all grAI bots in the current process, not successful recoveries or distinct bots. Counter values reset after the process exits.

Record a short video when RETRY increases: does a nearby stationary bot then resume useful movement? If the counter increases but bots remain blocked, report that as retry activation without recovery. If it stays zero, say zero rather than guessing whether E1 succeeded; the qualifying condition may never occur. If the label is absent, report the map/mode and a screenshot; a missing GR score label, unsupported controller or display-layout issue is possible. No Android display/layout has been verified yet.

E1D enables rich text/overflow on the score label and refreshes up to twice per scaled game second. Its extra UI/string work is diagnostic overhead; compare to plain E1 if performance changes. No phone debugging setup is required. Signature conflict: stop without uninstalling or deleting saves.


## E2: visible shoot/reposition test

This separate mode aims for an obvious two-shot burst, then a backward/sideways move toward a reachable cover candidate, then resumed firing. It is not combined with E1/E1D. If no occluded candidate exists, it can retreat along a complete path instead; hiding is not guaranteed. Melee switching and random stabs are not included because grAI's compatible knife model/animation/action path is not mapped. Host checks and full APK signing passed; phone behavior remains untested.

The user-confirmed original location is **~/storage/shared/cfmobileoffline/cf.apk**, directly under shared storage, not Download/Downloads. Reuse it; download only the small scripts/specification. The existing gh login must be despairarc000.

```bash
(
set -e
gh auth switch --hostname github.com --user despairarc000
patch_dir=$(mktemp -d "$HOME/cf-e2.XXXXXX")
patch_ref=$(gh api 'repos/despairarc000/cfmobileoffline/branches/version3%2Fimplementation3' --jq .commit.sha)
for file in implementation/native/patch_grai_recovery.py implementation/native/grai_recovery_e1.json implementation/native/grai_shoot_reposition_e2.json implementation/termux/build_grai_recovery.py
do
  mkdir -p "$patch_dir/$(dirname "$file")"
  gh api -H 'Accept: application/vnd.github.raw+json' "repos/despairarc000/cfmobileoffline/contents/$file?ref=$patch_ref" > "$patch_dir/$file"
done
python3 "$patch_dir/implementation/termux/build_grai_recovery.py" \\
  "$HOME/storage/shared/cfmobileoffline/cf.apk" \\
  "$HOME/storage/shared/cfmobileoffline/cf_shoot_reposition_e2.apk" \\
  --keystore "$HOME/cfmobileoffline-test.keystore" --alias cfmobileoffline --shoot-reposition
)
```

Enter the existing keystore password at the signer prompt. Requires Python, jarsigner and around 2.2 GB free. Open only the new complete signed output manually to install. If it already exists, choose another new output filename; the builder refuses overwriting. Stop on signature conflict without uninstalling or deleting saves.

Test 20–30 seconds of one bot fighting near an obstacle in a grAI mode. Look for a short burst, a roughly six-metre backward/sideways reposition (bounded to 2.5 s), then resumed shooting. Record whether it actually gets out of view; complete route admission does not guarantee cover. Check reload, death/respawn and ordinary movement too. If unchanged, report the exact map/mode so controller attachment can be checked. See [E2 evidence and limits](../../knowledge-system/experiments/GRAI_SHOOT_REPOSITION_E2_RESULTS.md).


