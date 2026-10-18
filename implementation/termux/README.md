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
