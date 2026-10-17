#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
# Command-only Termux workflow for private GitHub repo; never downloads game.
REPO='despairarc000/cfmobileoffline'
REF='feat/local-apk-reuse-safe-patching'
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PATCHER="$ROOT/local_apk_patch.py"
RECOVER="$ROOT/recover_installed_apk.sh"

usage() {
  cat <<'HELP'
CrossFire Mobile Offline — command-only Termux toolkit
  bash ~/cfbot/cfbot.sh setup                    install tools and small scripts
  bash ~/cfbot/cfbot.sh find                     find existing APK files
  bash ~/cfbot/cfbot.sh packages                 list possible installed game IDs
  bash ~/cfbot/cfbot.sh recover PACKAGE          recover single installed APK over local ADB
  bash ~/cfbot/cfbot.sh inspect /path/game.apk   check APK compatibility (read-only)
  bash ~/cfbot/cfbot.sh patch /path/game.apk     create separate signed test APK
  bash ~/cfbot/cfbot.sh doctor                   check tools
  bash ~/cfbot/cfbot.sh update                   update small toolkit scripts
NOTE: dynamic bot personalities are NOT integrated into the game; only TWO historical constants are patched.
HELP
}
need_file() {
  [ -s "$1" ] || { echo "Missing toolkit file $1; run: bash ~/cfbot/cfbot.sh setup" >&2; exit 2; }
}
download_file() {
  local remote="$1" dest="$2" tmp
  tmp="${dest}.tmp.$$"
  mkdir -p "$(dirname "$dest")"
  if ! gh api -X GET -H 'Accept: application/vnd.github.raw+json' \
    "repos/$REPO/contents/$remote?ref=$REF" > "$tmp"; then
    rm -f -- "$tmp"; return 1
  fi
  [ -s "$tmp" ] || { rm -f "$tmp"; echo "Empty download: $remote" >&2; return 1; }
  case "$dest" in
    *.py) python3 - "$tmp" <<'PY'
import ast, sys
ast.parse(open(sys.argv[1], encoding="utf-8").read())
PY
      ;;
    *.sh) bash -n "$tmp" ;;
  esac
  mv -f -- "$tmp" "$dest"
  echo "Downloaded: $dest"
}
setup() {
  command -v pkg >/dev/null || { echo 'Use native Termux, not proot Ubuntu.' >&2; exit 1; }
  pkg install -y gh python zip zipalign apksigner openjdk-21 android-tools
  gh auth status >/dev/null 2>&1 || {
    echo 'Private GitHub access requires login to despairarc000 or another authorized account.'
    gh auth login
  }
  download_file termux/local_apk_patch.py "$PATCHER"
  download_file termux/recover_installed_apk.sh "$RECOVER"
  echo 'Ready: bash ~/cfbot/cfbot.sh find'
  echo 'If Downloads access is denied: termux-setup-storage'
}
find_apks() {
  local dir path normalized count=0
  declare -A seen=()
  echo 'Local APKs already on your phone (no download):'
  for dir in "$HOME/storage/downloads" "/sdcard/Download" "/sdcard/Documents"; do
    [ -d "$dir" ] || continue
    while IFS= read -r -d '' path; do
      normalized=$(readlink -f -- "$path" 2>/dev/null || printf '%s' "$path")
      if [ -n "${seen[$normalized]:-}" ]; then continue; fi
      seen["$normalized"]=1
      count=$((count + 1))
      printf '  %s\n' "$path"
      printf '  Inspect: bash ~/cfbot/cfbot.sh inspect %q\n' "$path"
    done < <(find -L "$dir" -maxdepth 3 -type f -iname '*.apk' -print0 2>/dev/null)
  done
  [ "$count" -gt 0 ] || echo 'No APK found. If installed, try packages then recover.'
}
doctor() {
  local name missing=0
  for name in gh python3 zip zipalign apksigner keytool adb; do
    if command -v "$name" >/dev/null 2>&1; then
      echo "[OK] $name"
    else
      echo "[MISSING] $name"
      missing=1
    fi
  done
  [ "$missing" -eq 0 ] || echo 'Run: bash ~/cfbot/cfbot.sh setup'
  [ "$missing" -eq 0 ]
}
case "${1:-help}" in
  help|-h|--help) usage ;;
  setup) setup ;;
  update)
    command -v gh >/dev/null && gh auth status >/dev/null 2>&1 || {
      echo 'Run: pkg install gh && gh auth login' >&2; exit 1;
    }
    download_file termux/cfbot.sh "$ROOT/cfbot-new.sh"
    mv -f "$ROOT/cfbot-new.sh" "$ROOT/cfbot.sh"
    setup
    ;;
  find) find_apks ;;
  packages)
    command -v adb >/dev/null || { echo 'Run setup first.' >&2; exit 1; }
    adb devices
    echo 'Possible package IDs:'
    adb shell pm list packages | grep -iE 'cross|fire|cf' || true
    ;;
  recover)
    [ "$#" -eq 2 ] || { echo 'usage: bash ~/cfbot/cfbot.sh recover PACKAGE' >&2; exit 2; }
    need_file "$RECOVER"
    [ -d "$HOME/storage/downloads" ] || {
      echo 'Grant storage permission: termux-setup-storage' >&2; exit 1;
    }
    bash "$RECOVER" "$2" "$HOME/storage/downloads/cf-recovered.apk"
    ;;
  inspect)
    [ "$#" -eq 2 ] || { echo 'usage: bash ~/cfbot/cfbot.sh inspect /path/game.apk' >&2; exit 2; }
    need_file "$PATCHER"
    python3 "$PATCHER" inspect "$2"
    ;;
  patch)
    [ "$#" -eq 2 ] || { echo 'usage: bash ~/cfbot/cfbot.sh patch /path/game.apk' >&2; exit 2; }
    need_file "$PATCHER"
    source_apk="$2"
    case "$source_apk" in
      *.apk) output_apk="${source_apk%.apk}-basic-botpatch.apk" ;;
      *) echo 'APK path must end in .apk' >&2; exit 2 ;;
    esac
    python3 "$PATCHER" inspect "$source_apk"
    echo 'Only TWO experimental native values change (not dynamic personalities).'
    echo "Separate output APK: $output_apk"
    if [ -z "${CFPATCH_KEY_PASS:-}" ]; then
      read -r -s -p 'Private TEST keystore password (not GitHub password): ' CFPATCH_KEY_PASS
      echo
    fi
    [ -n "$CFPATCH_KEY_PASS" ] || { echo 'Empty test password refused.' >&2; exit 1; }
    export CFPATCH_KEY_PASS
    python3 "$PATCHER" patch "$source_apk" "$output_apk"
    unset CFPATCH_KEY_PASS
    ;;
  doctor) doctor ;;
  *) echo "Unknown command: $1" >&2; usage; exit 2 ;;
esac
