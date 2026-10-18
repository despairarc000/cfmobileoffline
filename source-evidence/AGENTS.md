# Source evidence

`raw/` contains the exact ARM32 native library, IL2CPP metadata, raw dump, and method/address map for the pinned private build. These files are intentionally vendored on the private version3 branch so Astra, Sol, and Codex can inspect authentic inputs rather than only curated translations. Do not modify them in place.

`MANIFEST.json` records hashes and the original APK path. `collect_static_evidence.sh` creates a local package containing the 1 GB original APK and the same extracted inputs for APK-level work. Do not commit the APK, modified APKs, Unity bundles, or private keystores to normal Git history.

**Current branch rule:** This is a frozen research-evidence snapshot. The four existing tracked raw files are retained by the user's request, but may contain third-party content and their presence is not a redistribution clearance. Add no new vendor binaries, APKs, Unity bundles or private keys, and do not rewrite Git history without an explicit separate decision. No bot-AI implementation is permitted on this branch.
