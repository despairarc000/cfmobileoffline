# Implementation workspace

Use this directory for reproducible tools and integration work on the version branch. `native/` contains runtime tracing and future ARM/IL2CPP integration tools. `termux/` contains the small APK injector and patch specification used on the phone. `tests/` is for host-side regression tests and patch refusal checks.

Do not place APKs or extracted vendor binaries here. Use `../source-evidence/collect_static_evidence.sh` to build a local evidence package from the original APK. Read the local `AGENTS.md` in `native/` or `termux/` before changing those areas.
