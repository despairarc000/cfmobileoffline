# Version 3 — Codex offline-AI implementation branch

`version3/implementation3` is the active branch for turning authentic reverse-engineering evidence into a better offline bot AI. It is not a conventional source-code project: the original game is Unity IL2CPP, and the original C# source is unavailable.

## Required workflow

Codex must review, reverse-engineer, research, and study the current behavior before deciding the architecture. `TECHNICAL_PLAN.md` starts empty and is Codex’s responsibility to write. The plan may be revised or locked as evidence improves.

After the plan identifies a bounded first milestone, Codex copies the relevant original file or binary into `implementation/` and works on that copy. Immutable raw evidence remains under `source-evidence/raw/`. The implementation branch may then contain guarded patch specifications, tests, APK rebuilding/signing tools, and implementation reports, provided they are build-pinned and reversible.

## Evidence available

- `source-evidence/raw/libil2cpp.so`: original ARM32 IL2CPP native library.
- `source-evidence/raw/global-metadata.dat`: original IL2CPP metadata.
- `source-evidence/raw/dump.cs`: raw generated recovery output.
- `source-evidence/raw/script.json`: raw method/address map.
- `knowledge-system/evidence/extracts/`: curated navigation extracts.
- `knowledge-system/evidence/diagnostics/`: read-only diagnostic tooling.
- `knowledge-system/vault/`: research, handoffs, findings, and test records.

## First implementation milestone

Design and demonstrate one genuinely adaptive bot decision inside the actual offline game using the original movement and combat systems. Do not claim success from static analysis, a Python simulation, or a parameter-only patch. Keep the original APK, working copies, output APKs, keystore, and device data outside Git.
