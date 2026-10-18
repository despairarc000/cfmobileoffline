# Source evidence package

This private branch contains the exact raw inputs needed for deep static review under `raw/`:

- `raw/libil2cpp.so`: original ARM32 Unity IL2CPP native library.
- `raw/global-metadata.dat`: original IL2CPP metadata.
- `raw/dump.cs`: raw IL2CPP recovery output.
- `raw/script.json`: raw method/address map.

These are authentic recovery inputs, not hand-translated summaries. Their hashes are recorded in `MANIFEST.json`. The original 1 GB APK is intentionally not committed to Git because it is unnecessarily large for model review and includes the same payloads plus the Unity asset archive. Use `collect_static_evidence.sh` when exact APK-level testing or extraction is needed.

Astra/Sol can review the raw native library, metadata, dump, and script map from this directory. Codex should use them to verify offsets and method mappings before writing a patch. Do not modify these files in place; generate a new evidence set when the APK build changes.

## Preservation and rights boundary

These four original/recovered files are **currently tracked in Version 3**. They were committed before this cleanup despite broad gitignore patterns; an ignored path can remain tracked. This task preserves them exactly as requested and does not download, publish, or replace their bytes. A private repository does not inherently grant rights to host/redistribute third-party code. Do not move them to `main`, upload more vendor material, or alter repository history without a separate explicit review.

The local evidence collector is for locally authorized source verification, not bot runtime integration.
