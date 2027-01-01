# Independent Verification Report

**Harness:** `patch-work/verify/verify_specs.py`  
**JSON report:** `patch-work/verify/pre_check.json`

## 1. Immutable Originals & Repo Cleanliness
- `lib/armeabi-v7a/libil2cpp.so`: **PASS** — SHA-256 `ED5B510562D576B4607790A5D8741920C3C08A256EFB223D95AC045C3455408E` (16,776,768 B)
- `assets/bin/Data/Managed/Metadata/global-metadata.dat`: **PASS** — SHA-256 `CFC2B0DEBD688F23FF5731039808C17BCE6462F725314CAA823724136E4D6C36` (3,550,160 B, v27, 6,979 literals)
- `assets/bin/Data/data.unity3d` (958,070,689 B), `../cf.apk` (1,062,994,494 B), `../Original.xapk` (768,008,878 B): untouched
- `cfmobileoffline` (`main` @ `b646772d8004`): **PASS** (`clean=True`)

## 2. Cross-Lane Byte, ELF32 & ARM32 Verification (`verify_specs.py --all`)
- **Discovered:** 19 JSON spec files, 96 byte-patch entries
- **Result:** **96 PASS / 0 FAIL / 0 COLLISIONS / 0 PARSE_ERRORS**
- Every `orig_hex` matches `libil2cpp.so` at its exact `LOAD#1` (`R-X`, `vaddr == file_offset`) offset.
- All ARM32 instructions, branch/call targets (`PF_X` & 4-byte aligned), and PIC literal pools decode cleanly.

## 3. Lane `--dry-run` & Fail-Closed Matrix

| Lane | Script / Check | Entries | Result | Notes |
|---|---|---:|---|---|
| `i18n` | `patch_metadata_i18n.py --dry-run` & `--out` + `verify_specs.py --metadata` | 104 SAFE literals | **PASS** | `3550160 -> 3550796` B, SHA-256 `77E93662...`, 6,979 valid UTF-8 literals; corrupted input exit 3 |
| `input-touch` | `patch_input_touch.py --dry-run` | 17 (1,940 B) | **PASS** | Caves `0xE2A780`, `0xD87A6C` |
| `weapons` | `patch_weapons.py --dry-run` | 24 (1,364 B) | **PASS** | Caves `0xE2B13C`, `0xD929A8`, `0xE346EC`, `0xD8C1F0`, `0xE2A2F0` |
| `combat-fx` | `patch_combat_fx.py --dry-run` | 8 (1,220 B) | **PASS** | Caves `0xD868AC`, `0xD8E58C`, `0xD93AAC` |
| `spawn-death` | `patch_spawn_death.py --dry-run` & `patch_timers.py --dry-run` | 13 + 2 | **PASS** | Caves `0xE35904`, `0xE2F1A8`, `0xE2B6A0` |
| `bots-ai` | `patch_bots_damage.py --dry-run` & `patch_bots_behavior.py --dry-run` + `side_branch_ports.json` | 18 + 4 + 10 | **PASS** | Caves `0xE3216C..`, `0xE2CE48`, `0xE32D10`, `0xE33384` |
| `builder` | `apply_patches.py --dry-run` & `--apply` (temp) | 96 (all 16 specs combined) | **PASS** | Combined 96-entry `--apply` SHA-256 `74FE850E...`; corrupted `libil2cpp.so` exit 2; in-place overwrite exit 2 |

## 4. Caveats & Integration Notes
1. **`data.unity3d` asset-side dependencies** (documented by lanes, not native-patchable): baked Chinese UI/weapon text (`i18n`), `as3.<jusss>` scope overlay `m_RaycastTarget` (`input-touch`), per-sniper/grenade prefab config (`weapons`), tracer material since `Shader.Find` is stripped (`combat-fx`), and elevated spawn markers (`spawn-death`, mitigated by native ground-snap).
2. **`bots-ai` `c342c3e` HOLD**: Excluded as intended due to 12/12 `TD.kes` round-end scope defect.
