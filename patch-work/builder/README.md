# CFAPK Guarded Patch & APK Rebuild Tooling (`patch-work/builder`)

Stdlib-only Python tooling designed to run identically on **Windows** and **Termux / Android** without modifying immutable originals (`lib/armeabi-v7a/libil2cpp.so`, `assets/bin/Data/Managed/Metadata/global-metadata.dat`, `assets/bin/Data/data.unity3d`, `../cf.apk`, `../Original.xapk`, or `cfmobileoffline/main`).

## Pinned Target Identities

| Target | Expected SHA-256 |
|---|---|
| `lib/armeabi-v7a/libil2cpp.so` | `ED5B510562D576B4607790A5D8741920C3C08A256EFB223D95AC045C3455408E` |
| `assets/bin/Data/Managed/Metadata/global-metadata.dat` | `CFC2B0DEBD688F23FF5731039808C17BCE6462F725314CAA823724136E4D6C36` |

## Files

- `elf_il2cpp_helper.py` — ELF32 ARM PHDR parser (`vaddr <-> file_offset`, byte read/verify, executable zero-run code-cave scanner), `global-metadata.dat` v27 parser (string literals, images, types, fields, methods), and optional read-only `dump.cs` / `script.json` lookup from `cfmobileoffline` (`origin/version3/implementation3`).
- `patch_spec_schema.json` — JSON Schema for single patch specs or multi-patch manifests.
- `apply_patches.py` — Master guarded fail-closed patch runner (`--dry-run`, `--apply`, `--rollback`).
- `rebuild_apk.py` — Local APK copy, entry replacement, stale ZIP CRC-32 repair, `META-INF` signature stripping, and interactive signing command runner/emitter.

---

## 1. `elf_il2cpp_helper.py`

### Windows (PowerShell)
```powershell
$py = "C:\Users\USER\AppData\Local\Programs\Python\Python313\python.exe"
& $py patch-work\builder\elf_il2cpp_helper.py self-test
& $py patch-work\builder\elf_il2cpp_helper.py elf-summary
& $py patch-work\builder\elf_il2cpp_helper.py meta-summary
& $py patch-work\builder\elf_il2cpp_helper.py vaddr-to-offset 0xD12D74
& $py patch-work\builder\elf_il2cpp_helper.py read --vaddr 0xD12D74 --size 16
& $py patch-work\builder\elf_il2cpp_helper.py caves --min-size 64 --align 4
& $py patch-work\builder\elf_il2cpp_helper.py inspect-type AIHP
& $py patch-work\builder\elf_il2cpp_helper.py evidence 'FP_Lookpad\$\$OnDown'
```

### Termux (Android)
```bash
python3 patch-work/builder/elf_il2cpp_helper.py self-test
python3 patch-work/builder/elf_il2cpp_helper.py read --vaddr 0xD12D74 --size 16
python3 patch-work/builder/elf_il2cpp_helper.py inspect-type AIHP
```

---

## 2. `apply_patches.py` & `patch_spec_schema.json`

`apply_patches.py` is **fail-closed**:
- Refuses any SHA-256 mismatch against the pinned binary hashes.
- Refuses any mismatch between `rva` (via ELF32 PHDR mapping) and `file_offset`.
- Refuses any mismatch between `orig_hex` and the bytes currently at `file_offset`.
- Refuses any `orig_hex` / `patch_hex` byte-length mismatch or overlapping byte ranges across specs.
- Refuses to write into any protected original path; always writes copies into `--out-dir` and emits `apply_receipt.json` + `rollback_manifest.json`.

### Windows (PowerShell)
```powershell
$py = "C:\Users\USER\AppData\Local\Programs\Python\Python313\python.exe"

# Validate one or more spec files or directories (dry run, writes nothing)
& $py patch-work\builder\apply_patches.py --patches patch-work\weapons\ patch-work\input-touch\ --dry-run

# Apply validated specs to copies in an output directory
& $py patch-work\builder\apply_patches.py --patches patch-work\weapons\ --apply --out-dir patch-work\builder\out

# Roll back from the generated rollback_manifest.json and verify restoration to pinned original SHA-256
& $py patch-work\builder\apply_patches.py --rollback --rollback-manifest patch-work\builder\out\rollback_manifest.json --out-dir patch-work\builder\out_rollback
```

### Termux (Android)
```bash
python3 patch-work/builder/apply_patches.py --patches patch-work/weapons/ --dry-run
python3 patch-work/builder/apply_patches.py --patches patch-work/weapons/ --apply --out-dir ./out_patched
python3 patch-work/builder/apply_patches.py --rollback --rollback-manifest ./out_patched/rollback_manifest.json --out-dir ./out_rollback
```

---

## 3. `rebuild_apk.py`

Follows `cfmobileoffline/knowledge-system/vault/TERMUX_APK_UPDATE_WORKFLOW.md`:
- Copies `--input-apk` to a new `--output-apk` (never modifies `--input-apk`).
- Verifies original `lib/armeabi-v7a/libil2cpp.so` and/or `global-metadata.dat` SHA-256 before replacing.
- Strips only old signature files from top-level `META-INF/` (`MANIFEST.MF`, `*.SF`, `*.RSA`, `*.DSA`, `*.EC`, `SIG-*`).
- Supports `--inspect-crc` (read-only) and `--repair-crc` to fix known stale ZIP CRC-32 metadata without modifying uncompressed asset bytes.
- Prints or interactively runs `jarsigner` (Termux) or `zipalign` + `apksigner` (Android SDK). **Passwords are never accepted on CLI, saved, or logged.**

### Windows (PowerShell)
```powershell
$py = "C:\Users\USER\AppData\Local\Programs\Python\Python313\python.exe"

# Read-only CRC inspection of the original APK
& $py patch-work\builder\rebuild_apk.py --input-apk ..\cf.apk --inspect-crc

# Dry-run validation + print signing commands
& $py patch-work\builder\rebuild_apk.py --input-apk ..\cf.apk --lib patch-work\builder\out\libil2cpp.so --dry-run

# Build rebuilt unsigned APK (with CRC repair if needed) and print signing commands
& $py patch-work\builder\rebuild_apk.py --input-apk ..\cf.apk --output-apk .\cf-rebuilt-unsigned.apk --lib patch-work\builder\out\libil2cpp.so --repair-crc --receipt .\rebuild_receipt.json --sign-mode print
```

### Termux (Android)
```bash
# Build rebuilt unsigned APK on Termux and interactively sign with jarsigner
python3 patch-work/builder/rebuild_apk.py \
  --input-apk ../cf.apk \
  --output-apk ./cf-rebuilt-termux.apk \
  --lib ./out_patched/libil2cpp.so \
  --repair-crc \
  --sign-mode jarsigner \
  --ks ~/cfmobileoffline-test.keystore \
  --ks-alias cfmobileoffline
```

> **Android 11+ (`targetSdkVersion >= 30`) Note:** `jarsigner` produces JAR/v1 signatures only. When targeting Android 11+ devices that enforce APK Signature Scheme v2+, use `--sign-mode apksigner` (which runs `zipalign -f -p` followed by `apksigner sign --v1-signing-enabled true --v2-signing-enabled true`).
