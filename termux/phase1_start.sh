#!/data/data/com.termux/files/usr/bin/bash
# Phase 1: COMMAND-ONLY, uses existing cf.apk, downloads only small project scripts.
set -euo pipefail
WORK="$HOME/storage/shared/cfmobileoffline"
APK="${1:-$WORK/cf.apk}"
ROOT="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
REPO="despairarc000/cfmobileoffline"
REF="feat/phase1-native-diagnostics"

[ -f "$APK" ] || { echo "Original local game APK not found: $APK" >&2; exit 2; }
command -v gh >/dev/null || {
  echo "Install GitHub CLI: pkg install -y gh" >&2; exit 2;
}
command -v python3 >/dev/null || {
  echo "Install Python: pkg install -y python" >&2; exit 2;
}
gh auth status >/dev/null 2>&1 || {
  echo "Log into GitHub account with repo access: gh auth login" >&2; exit 2;
}

get_small_file() {
  local remote="$1" destination="$2" tmp="${2}.part.$$"
  echo "Fetching small research script: $remote"
  if ! gh api -H "Accept: application/vnd.github.raw+json" \
    "repos/$REPO/contents/$remote?ref=$REF" > "$tmp"; then
    rm -f -- "$tmp"
    echo "GitHub access failed (private repository?)" >&2
    exit 2
  fi
  if [ ! -s "$tmp" ]; then
    rm -f -- "$tmp"
    echo "GitHub returned an empty script; no commands executed." >&2
    exit 2
  fi
  case "$destination" in
    *.py) python3 - "$tmp" <<'PY'
import ast, sys
ast.parse(open(sys.argv[1], encoding="utf-8").read())
PY
      ;;
  esac
  mv -- "$tmp" "$destination"
}

get_small_file termux/phase1_probe.py "$ROOT/phase1_probe.py"
get_small_file termux/phase1_activity_template.js "$ROOT/phase1_activity_template.js"

echo
echo "=== Step 1: verify actual APK and examine known ARM function windows ==="
python3 "$ROOT/phase1_probe.py" inspect "$APK"
echo
echo "=== Step 2: check debugging/Frida capabilities (no root attempt) ==="
python3 "$ROOT/phase1_probe.py" doctor
echo
echo "=== Step 3: prepare guarded script (DO NOT ATTACH automatically) ==="
python3 "$ROOT/phase1_probe.py" prepare "$APK"
echo
echo "PHASE 1 STATIC CHECK FINISHED"
echo "No APK was modified, signed, installed, or downloaded."
echo "Private report: $HOME/cfbot_local/phase1/phase1_report.json"
echo "No live game trace has run; device capabilities must be reviewed first."
