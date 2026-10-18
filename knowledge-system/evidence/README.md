> **Correction:** Version 3's four authentic raw native/IL2CPP artifacts live at repository root `source-evidence/raw/` (unchanged blobs). They are immutable research inputs, not editable implementation copies. See `knowledge-system/NATIVE_IL2CPP_PROJECT_CONTRACT.md`.

# Source evidence — Version 3

- `raw/libil2cpp.so`: original ARM32 native game library (16,776,768 bytes)
- `raw/global-metadata.dat`: original IL2CPP metadata (3,550,160 bytes)
- `raw/dump.cs`: generated IL2CPP class/method dump (7,160,449 bytes)
- `raw/script.json`: generated native method/address map (17,723,232 bytes)
- `manifests/MANIFEST.json`: original hashes and source build identity.
- `extracts/`: curated small recovered code/disassembly snippets.
- `diagnostics/frida_trace_grai_movement.js`: read-only, unvalidated tracing helper.
- `tools/collect_static_evidence.sh`: locally creates evidence copies; no APK modifications.

**These are original/recovered evidence inputs, not a functional bot AI.** All four raw Git blob SHAs were preserved in the relocation. The original ~1GB APK is not tracked. Keep vendor rights/redistribution review separate.
