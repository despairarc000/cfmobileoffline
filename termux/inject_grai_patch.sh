#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

# Usage:
#   ./inject_grai_patch.sh cf.apk cf_botpatch.apk
#
# The APK is not fully extracted. Only lib/armeabi-v7a/libil2cpp.so is copied
# to a temporary directory, patched, and written back into a ZIP copy.

if [ "$#" -ne 2 ]; then
  echo "usage: $0 ORIGINAL.apk OUTPUT.apk" >&2
  exit 2
fi

INPUT=$1
OUTPUT=$2
SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PATCH_JSON="$SCRIPT_DIR/grai_patch.json"
TARGET='lib/armeabi-v7a/libil2cpp.so'

command -v unzip >/dev/null || { echo 'missing unzip; install with: pkg install unzip' >&2; exit 1; }
command -v zip >/dev/null || { echo 'missing zip; install with: pkg install zip' >&2; exit 1; }
command -v python3 >/dev/null || { echo 'missing python; install with: pkg install python' >&2; exit 1; }
command -v apksigner >/dev/null || { echo 'missing apksigner; install Android build tools once' >&2; exit 1; }
[ -f "$INPUT" ] || { echo "input not found: $INPUT" >&2; exit 1; }
[ "$INPUT" != "$OUTPUT" ] || { echo 'refusing to overwrite the original APK' >&2; exit 1; }

KEYSTORE=${KEYSTORE:-$HOME/cfmobileoffline-test.keystore}
KEY_ALIAS=${KEY_ALIAS:-cfmobileoffline}
KEY_PASS=${KEY_PASS:-changeit}

if [ ! -f "$KEYSTORE" ]; then
  command -v keytool >/dev/null || { echo 'missing keytool; install with: pkg install openjdk-17' >&2; exit 1; }
  echo "Creating local test keystore: $KEYSTORE"
  keytool -genkeypair -v \
    -keystore "$KEYSTORE" \
    -storepass "$KEY_PASS" \
    -keypass "$KEY_PASS" \
    -alias "$KEY_ALIAS" \
    -keyalg RSA -keysize 2048 -validity 10000 \
    -dname 'CN=CrossFire Mobile Offline Test,O=Local Mod'
fi

WORK=$(mktemp -d "${TMPDIR:-/data/data/com.termux/files/usr/tmp}/cfpatch.XXXXXX")
cleanup() { rm -rf "$WORK"; }
trap cleanup EXIT
mkdir -p "$WORK/lib/armeabi-v7a"

unzip -p "$INPUT" "$TARGET" > "$WORK/$TARGET"

python3 - "$WORK/$TARGET" "$PATCH_JSON" <<'PY'
import json, pathlib, sys
path = pathlib.Path(sys.argv[1])
spec = json.loads(pathlib.Path(sys.argv[2]).read_text())
data = bytearray(path.read_bytes())
for patch in spec['patches']:
    off = int(patch['offset'], 0)
    expected = bytes.fromhex(patch['expected'])
    replacement = bytes.fromhex(patch['replacement'])
    actual = bytes(data[off:off + len(expected)])
    if actual != expected:
        raise SystemExit(
            f"refusing patch {patch['name']}: at {patch['offset']} "
            f"expected {expected.hex()}, found {actual.hex()}"
        )
    data[off:off + len(replacement)] = replacement
path.write_bytes(data)
print('patched:', path)
for patch in spec['patches']:
    print(' ', patch['name'], patch['offset'], patch['expected'], '->', patch['replacement'])
PY

cp "$INPUT" "$WORK/unsigned.apk"
# The replacement has the same size as the original stored ZIP entry.
# Updating only this entry avoids reading/extracting the rest of the APK.
(
  cd "$WORK"
  zip -q -0 -u unsigned.apk "$TARGET"
)

# Remove old v1 signature files before generating a new signature.
zip -q -d "$WORK/unsigned.apk" 'META-INF/*.SF' 'META-INF/*.RSA' 'META-INF/*.DSA' 'META-INF/MANIFEST.MF' >/dev/null 2>&1 || true

apksigner sign \
  --ks "$KEYSTORE" \
  --ks-pass "pass:$KEY_PASS" \
  --key-pass "pass:$KEY_PASS" \
  --ks-key-alias "$KEY_ALIAS" \
  --out "$OUTPUT" \
  "$WORK/unsigned.apk"
apksigner verify --verbose "$OUTPUT"

echo "created: $OUTPUT"
echo "sha256: $(sha256sum "$OUTPUT" | awk '{print $1}')"
