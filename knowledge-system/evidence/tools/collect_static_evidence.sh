#!/usr/bin/env bash
set -euo pipefail

# Creates a local evidence directory. It intentionally does not git add, upload,
# or modify the original APK. Usage:
#   ./knowledge-system/evidence/tools/collect_static_evidence.sh /path/to/original.apk /path/to/output

if [ "$#" -ne 2 ]; then
  echo "usage: $0 ORIGINAL.apk OUTPUT_DIR" >&2
  exit 2
fi
APK=$1
OUT=$2
[ -f "$APK" ] || { echo "original APK not found: $APK" >&2; exit 1; }
command -v unzip >/dev/null || { echo 'missing unzip' >&2; exit 1; }
command -v sha256sum >/dev/null || { echo 'missing sha256sum' >&2; exit 1; }
mkdir -p "$OUT/raw" "$OUT/recovered"

cp -f "$APK" "$OUT/raw/original.apk"
unzip -p "$APK" lib/armeabi-v7a/libil2cpp.so > "$OUT/raw/libil2cpp.so"
unzip -p "$APK" assets/bin/Data/global-metadata.dat > "$OUT/raw/global-metadata.dat"

# Copy raw recovery outputs if the standard analysis workspace is present.
for p in \
  /home/ubuntu/apk_work/tools/Il2CppDumper-release/run/output/dump.cs \
  /home/ubuntu/apk_work/tools/Il2CppDumper-release/run/output/script.json \
  /home/ubuntu/apk_work/grAI_definition.txt \
  /home/ubuntu/apk_work/grAI_key_methods_arm.txt; do
  if [ -f "$p" ]; then cp -f "$p" "$OUT/recovered/"; fi
done

sha256sum "$OUT/raw/original.apk" "$OUT/raw/libil2cpp.so" "$OUT/raw/global-metadata.dat" "$OUT"/recovered/* 2>/dev/null | tee "$OUT/SHA256SUMS.txt"
cat > "$OUT/README.txt" <<EOF
This is an authentic local evidence package for static review.
It contains the original APK plus extracted native/metadata inputs and raw recovery outputs.
Do not commit or upload it without an explicit storage decision; it may contain vendor material.
The original APK is: $APK
EOF
printf 'created evidence package: %s\n' "$OUT"
