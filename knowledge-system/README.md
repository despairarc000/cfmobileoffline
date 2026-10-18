# Knowledge system

Version branches store project memory in `knowledge-system/vault/`. Record source provenance, static findings, user observations, runtime test results, patch decisions, and unresolved questions. Use explicit labels such as `confirmed-static`, `confirmed-runtime`, `user-observation`, `inferred`, and `proposed`.

Do not copy large proprietary payloads into Git. Link to local paths or record hashes and extraction commands instead. A claim that a native patch works must include the tested APK hash, native-library hash, device result, and any install/signing constraints.
