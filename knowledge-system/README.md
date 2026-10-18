# Knowledge system

Version branches store project memory in `knowledge-system/vault/`. Record source provenance, static findings, user observations, runtime test results, patch decisions, and unresolved questions. Use explicit labels such as `confirmed-static`, `confirmed-runtime`, `user-observation`, `inferred`, and `proposed`.

Do not copy large proprietary payloads into Git. Link to local paths or record hashes and extraction commands instead. A claim that a native patch works must include the tested APK hash, native-library hash, device result, and any install/signing constraints.

## Current branch scope

`main` and `version3/implementation3` are **research-only**. Version 3's four previously committed raw/recovered files are already tracked under `source-evidence/raw/`; preserve their exact contents in this snapshot, but do **not** add new vendor payloads or assume a private Git repository resolves third-party redistribution rights. Bot personality plans, native-policy proposals and historical patch records are not executable AI or demonstrated gameplay changes. Current implementation scaffolding is documentation-only.
