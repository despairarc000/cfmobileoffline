# CrossFire Mobile Offline — local packaging-control approach

Branch: `work/packaging-control-2026-12-31`. Owner: Dot (local packaging-control lane). Parent: the documentation backup `main`, 77fce065e11f25e413b55b9ee277018225fe07e2.

This independent approach isolates ordinary APK packaging/signing from gameplay changes before future bot experiments. It is not a bot implementation, an authorization to modify game behavior, or an Android runtime proof.

Review `IDEA_PLAN.md`, `knowledge-system/README.md`, `knowledge-system/icm/ROUTES.json`, `knowledge-system/NATIVE_IL2CPP_PROJECT_CONTRACT.md`, and the local update workflow first. Keep immutable local input/evidence distinct from original authored tools. Document provenance, exact APK and payload hashes, plan, failure boundaries, and tests in the branch-owned `TECHNICAL_PLAN.md` before implementation. A small tool may package only a separately named local copy for the authorized exact base; do not alter executable/asset payloads, protected data, signature-verification code, device settings, installed apps or saves. Normal local signing uses an existing owner-controlled key with interactive password entry. Stop on signature conflicts or failed verification. Do not install, uninstall, or deploy automatically.

Only branch-owned original tooling, synthetic tests, and documentation may be committed here. Never commit APKs, asset bundles, original/modified native payloads, signing keys, passwords, private device records, or generated signed builds. Do not push branch implementation to `main`. Leave `version3/implementation3` untouched. Require expected-parent non-force ref updates. Keep synthetic host evidence, local package integrity, Android installation, and actual match observations separate.

No gameplay changes are in scope; plan and verified local packaging control must precede separately authorized experiments. No external game download. A successful host test is not permission to install.
