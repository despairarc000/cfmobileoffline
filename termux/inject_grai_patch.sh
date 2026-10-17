#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
# Compatibility entry point for the original two-constant offline test patch.
# Use the safety-hardened Python patcher, including SHA guard + zipalign.
# This does NOT load experimental dynamic personality Python into the APK.
if [ "$#" -ne 2 ]; then
  echo "usage: $0 ORIGINAL.apk OUTPUT.apk" >&2
  echo "Set CFPATCH_KEY_PASS and install zipalign/apksigner first." >&2
  exit 2
fi
SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec python3 "$SCRIPT_DIR/local_apk_patch.py" patch "$1" "$2"
