# Build and sign the E1 phone experiment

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
  ~/storage/downloads/cf.apk ~/storage/downloads/cf_recovery_e1d.apk \
  --keystore ~/cfmobileoffline-test.keystore --alias cfmobileoffline --diagnostic
```

Use the original filename/location you actually have. Use the same persistent signing key as your installed test build. The native hash guard refuses a previously patched APK. This creates a new complete signed APK, never an automatic installation. Keep around 2.2 GB free.

On a GR-mode match using grAI, look near the original score for green **E1 ON** and **RETRY 000000**. The first label confirms execution of the instrumented controller/HUD path. The number increases only when E1 requests another destination for a stationary non-arrived roaming bot. Normal roaming/reload/firing do not artificially increase it. It counts requests from all grAI bots in the current process, not successful recoveries or distinct bots. Counter values reset after the process exits.

Record a short video when RETRY increases: does a nearby stationary bot then resume useful movement? If the counter increases but bots remain blocked, report that as retry activation without recovery. If it stays zero, say zero rather than guessing whether E1 succeeded; the qualifying condition may never occur. If the label is absent, report the map/mode and a screenshot; a missing GR score label, unsupported controller or display-layout issue is possible. No Android display/layout has been verified yet.

E1D enables rich text/overflow on the score label and refreshes up to twice per scaled game second. Its extra UI/string work is diagnostic overhead; compare to plain E1 if performance changes. No phone debugging setup is required. Signature conflict: stop without uninstalling or deleting saves.

