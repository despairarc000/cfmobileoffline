#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

# Recover a single-package installed APK over local ADB (not internet).
# Split-package installs are deliberately refused.
if [ "$#" -ne 2 ]; then
  echo "usage: $0 PACKAGE.NAME DESTINATION.apk" >&2
  exit 2
fi
PACKAGE=$1
DEST=$2
if ! [[ "$PACKAGE" =~ ^[A-Za-z0-9_.]+$ ]]; then
  echo 'Invalid package identifier.' >&2
  exit 2
fi
command -v adb >/dev/null || { echo 'Missing adb. Set up local wireless debugging/ADB first.' >&2; exit 1; }
if [ -e "$DEST" ]; then
  echo "Output exists, refusing overwrite: $DEST" >&2
  exit 1
fi
mapfile -t PATHS < <(adb shell pm path "$PACKAGE" | tr -d '\r' | sed -n 's/^package://p')
if [ "${#PATHS[@]}" -ne 1 ]; then
  echo "Expected one APK file, found ${#PATHS[@]}." >&2
  echo 'If multiple files are shown, this is a split APK install; do not patch only base.apk.' >&2
  echo 'If zero files are shown, verify package name and adb permissions.' >&2
  exit 1
fi
REMOTE=${PATHS[0]}
if ! [[ "$REMOTE" == /*.apk ]]; then
  echo 'Unexpected installed package path; refusing.' >&2
  exit 1
fi
mkdir -p "$(dirname "$DEST")"
TEMP="${DEST}.incomplete.$$"
trap 'rm -f -- "$TEMP"' EXIT
# Direct device->Termux copy via adb exec-out. Does NOT contact the Internet.
echo "Copying $REMOTE from installed app through local ADB (no Internet download)."
adb exec-out cat "$REMOTE" > "$TEMP"
python3 - "$TEMP" <<'PY'
import sys, zipfile
try:
    with zipfile.ZipFile(sys.argv[1]) as archive:
        assert 'AndroidManifest.xml' in archive.namelist(), 'missing AndroidManifest.xml'
except Exception as error:
    raise SystemExit(f'Not a readable installed APK: {error}')
PY
mv -- "$TEMP" "$DEST"
trap - EXIT
echo "Recovered: $DEST"
echo "Check before patching: python3 local_apk_patch.py inspect '$DEST'"
