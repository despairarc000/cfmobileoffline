# Source evidence

`raw/` contains the exact ARM32 native library, IL2CPP metadata, raw dump, and method/address map for the pinned private build. These files are intentionally vendored on the private version3 branch so Astra, Sol, and Codex can inspect authentic inputs rather than only curated translations. Do not modify them in place.

`MANIFEST.json` records hashes and the original APK path. `collect_static_evidence.sh` creates a local package containing the 1 GB original APK and the same extracted inputs for APK-level work. Do not commit the APK, modified APKs, Unity bundles, or private keystores to normal Git history.
