# Command-only Termux setup (private repo, no 1 GB download)

All steps below are **commands to type in Termux**. No ZIP download, file manager, manual extraction, or copying script files. The GitHub repository is private, so these commands use the GitHub CLI login. They retrieve only small scripts, **never the game APK**.

## 1 — Install GitHub CLI and log into an account with repository access

```sh
pkg update -y && pkg install -y gh
gh auth status || gh auth login
```

When GitHub prompts for login, authenticate as `despairarc000` (or an account granted access to the private `cfmobileoffline` repository). Do not paste passwords or access tokens into a ChatGPT conversation.

## 2 — Download the command toolkit straight into Termux

```sh
mkdir -p ~/cfbot
gh api -X GET -H 'Accept: application/vnd.github.raw+json' 'repos/despairarc000/cfmobileoffline/contents/termux/cfbot.sh?ref=feat%2Flocal-apk-reuse-safe-patching' > ~/cfbot/cfbot.sh
bash -n ~/cfbot/cfbot.sh && bash ~/cfbot/cfbot.sh setup
termux-setup-storage
```

Approve Android's storage permission once if prompted. `setup` installs the needed small Termux packages and fetches `local_apk_patch.py` and `recover_installed_apk.sh` automatically through the authenticated GitHub CLI. No `git clone` and no manual downloads.

## 3 — Find the existing game file

```sh
bash ~/cfbot/cfbot.sh find
```

The command prints paths to local APK files and generates a ready-to-copy `inspect` command for each one. Select the CrossFire APK, not a different installed app. Then inspect using the exact path printed, for example:

```sh
bash ~/cfbot/cfbot.sh inspect '/sdcard/Download/CrossFire_Mobile_Offline_9.99_.apk'
```

That example filename is **not guaranteed** to be on your phone. Only use a path reported by `find`.

## 4 — If no APK file exists, but CrossFire is installed

Authorize ADB first, using Android's Developer options → Wireless debugging. On the same phone, pairing/connection commands can use loopback where supported:

```sh
adb pair 127.0.0.1:PAIRING_PORT
adb connect 127.0.0.1:DEBUGGING_PORT
adb devices
bash ~/cfbot/cfbot.sh packages
```

Replace the port placeholders with those displayed by Android. Copy the exact package identifier displayed for CrossFire, then:

```sh
bash ~/cfbot/cfbot.sh recover YOUR.ACTUAL.PACKAGE
bash ~/cfbot/cfbot.sh inspect ~/storage/downloads/cf-recovered.apk
```

Recovery is a **local ADB copy from the installed APK**, not an Internet download. If the installed game uses multiple split APK files, recovery refuses to create a broken base-only archive. ADB permissions or missing installer data may also block recovery.

## 5 — Patch a verified original APK (optional)

Only proceed if `inspect` says `"state": "original"`. If it says `patched`, those two edits already exist; if it says `unknown`, do not force offsets.

```sh
bash ~/cfbot/cfbot.sh patch '/sdcard/Download/CrossFire_Mobile_Offline_9.99_.apk'
```

Or, for an APK recovered in step 4:

```sh
bash ~/cfbot/cfbot.sh patch ~/storage/downloads/cf-recovered.apk
```

The command asks for a **local test-keystore password** in a non-echoing terminal prompt, repacks the existing APK into a **different filename**, aligns it, signs it, and verifies it. It never overwrites or uninstalls the original.

Storage: expect roughly **2+ GB of temporary free space**, depending on APK and native library size. This process avoids downloading 1 GB from the Internet but still needs local copies. The resulting APK has a new signing certificate and may not install as an update to an older differently signed app. Back up saves before considering any uninstall.

## Other commands

```sh
bash ~/cfbot/cfbot.sh doctor
bash ~/cfbot/cfbot.sh update
bash ~/cfbot/cfbot.sh help
```

## Crucial distinction

**The current binary patch changes only two values**: fire-decision timing from 0.35 to 0.15, and random destination radius from 30 to 12. It does **not** implement the Python camper, rusher, sweaty-player personalities, or squad tactics within Unity. That needs further build-specific native development and on-device testing. The toolkit must not be represented as a completed dynamic-bot APK.
