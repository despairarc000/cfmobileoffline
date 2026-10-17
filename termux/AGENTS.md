# Termux tooling
Phone workflows are command-only and must reuse the user's existing local \`cf.apk\`; never download the original ~1 GB game through scripts.

- Keep \`cf.apk\`, \`cf_botpatch.apk\` and signing keystores local, never commit or upload.
- Read-only \`inspect\` before patching; exact native SHA + expected instruction bytes; fail closed on unknown versions or prior edits.
- Preserve original files, generate distinct outputs, align before signing, verify archive/signature; never silently uninstall the app or discard saves.
- Avoid printing/storing login tokens. The GitHub repo is private, use authenticated \`gh\` for *small scripts only*.
- Clearly distinguish existing two-constant patch from actual native dynamic-bot integration.
- Frida may require a compatible rooted device/Gadget and user-authorized debugging; a script existing in this repo is not an active trace.
- Unit-test scripts with synthetic fixture ZIPs. A mocked-signature passing test is not proof of a valid APK.
