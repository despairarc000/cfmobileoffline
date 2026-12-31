# Local Termux source adapter for isolated timed-team respawn

**Source implementation complete; actual packaging refused before I/O.** This fills the local workflow architecture gap for the already scoped two-side respawn guard. It deliberately provides no owner-run game build command, APK or transformed native output. Source gate constants have no command-line or environment-variable override. The `--status` CLI reports HOLD without reading a game, accessing a key, allocating an output path or requiring device access.

## Why it is blocked

1. The independent projection confirms 4K file/virtual geometry but does not establish the actual Android loader; 16K strict page congruence fails in both original and projected native. Device loader evidence for this scope is missing.
2. Existing original EXIDX was preserved, but the newly added wrapper PCs resolve to the last original CANTUNWIND entry, not validated recovery coverage; the host byte roundtrip did not change that. No new unwind evidence. **No permission to remove or defeat the platform check.**
3. No exact independently verified, previously successfully played normal-speed rollback APK SHA + ordinary signer + observation pin is currently known.
4. Current installed exact single-base APK/package identity, same key and observation remain unverified.

Status must remain blocked even if every synthetic package test passes. The future immutable code-side admission must reference independent evidence matching the exact isolated candidate; a newly provided user JSON, synthetic test output, or positive signing result is not authorization to fill this gate.

## Implemented workflow after separate admission

- Pin exact existing original APK SHA/size and exact authorized Unity bundle stale CRC repair identity. Never normalize a different failed payload, copy any original signing records into the derivative, or change the original. Verify all 162 non-signature payload identities and every compression method.
- Require a separate known-working ordinary normal-speed rollback with code-pinned APK hash and observation. Compare **all original/rollback payloads**, including native and Android manifest, not merely the original library. Recheck actual signed rollback's identity and ordinary leaf certificate. Require current exact `pm path` single APK readable identity/hash plus the same verified certificate; an inaccessible/split/mismatched package is a refusal, not an excuse to uninstall.
- Verify existing user-controlled key fingerprint via the ordinary JDK certificate export; use the same verified certificate as rollback/current install. Passwords are entered locally and interactively, never captured or logged.
- Call only the exact source-pinned isolated native adapter [ff8c89a](https://github.com/despairarc000/cfmobileoffline/blob/ff8c89ae981306e64443158358e54762ae668cbf/research/ISOLATED_RESPAWN_NATIVE_ADAPTER_HOST.md). Require its exact 16,781,312-byte candidate digest, two linked entries, one RX page, unchanged other original byte ranges and no RW state. No Phase2 combined, observer, stationary, lethal-credit or other component is included.
- Rebuild a separate temporary ordinary ZIP with same non-target data and methods and exactly one replaced native. Check all six stored native members aligned to 4,096 bytes and other stored members to four bytes. Retain original assets and manifest. Use original independently verified CRC exception for the pinned stored bundle only. A corrupted or differently hashed bundle is a refusal.
- Normal local JAR signing with the pre-existing owner key; require positive SDK v1 verification, independent JAR cryptographic verification, one matching keytool leaf, no detached or modern signing block in the ordinary legacy workflow. Recheck payloads immediately after signing and again after any ordinary alignment helper. Verify exact native bytes each time. Never weaken verification based on older SDK version; the previous pinned parser has bounded supported v1 formatting.
- Recheck original/rollback/key and installed identity after generation; use exclusive new output and separate new receipt path, final byte hash readback. Only temporary/owned newly created files can be cleaned after a failure. Never install, uninstall or touch saves. Require sufficient local working space (~3.4 GB to hold temporary pre/post-alignment plus output independently).

Actual package output remains gated. These are implemented source paths, not evidence that a package has been produced or an Android update will work. The old exact combined Phase2 builder is **not** called: only its already reviewed ordinary signer/alignment helper functions are selected through exact source pins.

The future complete local artifact receipt schema `cf-local-isolated-respawn-package-v1` records original/output and rollback hashes, observed rollback pin, installed base/package/observation and signer, signer match, original rollback payload equivalence, all unchanged non-target payloads, native candidate verification before and after signing/alignment, stored-entry alignment and original/current identity rechecks. It still marks actual candidate installation/gameplay false; successful packaging does not certify gameplay. No actual artifact receipt exists now.

## Tests completed

The generated tiny ZIP fixtures (not game/native data) exercised the archive path with a corrupted *recorded* CRC whose exact opaque payload remains unchanged, one opaque replacement member, unrelated META-INF content and empty directory preservation, ordinary signature record filtering, all payload readback and 4,096-byte native layout. Seventeen adversarial fixture cases refused: unknown release gates before any path I/O, wrong rollback native/unrelated payload, different or missing signer, false/multiple/mixed signature scheme reports, mismatched stale payload digest, wrong entry count, unchanged replacement, changed source, tampered archive, unaligned stored entry and wrong declared changed set. Synthetic SDK report parser tests are **not a new cryptographic signature test**; previous JDK/signing helper provenance is separate. No actual vendor package, key, signer command, generated native or install in this work.

Actual public CLI `--status` returned blocked with four missing evidence classes. Attempting build with nonexistent paths exited before trying those paths, key use or output. [Fixture and status receipt](../evidence/receipts/ISOLATED_RESPAWN_LOCAL_PACKAGE_SOURCE.json).

## Source dependencies and developer-only fixture entry point

| Local source file name | Immutable provenance |
|---|---|
| build_packaging_control.py | d165d9feaf0d9743f11b041daa14769e87eeaba8:implementation/build_packaging_control.py |
| build_phase2_package.py | same commit:implementation/build_phase2_package.py (verified signer/alignment helpers only) |
| transform_isolated_respawn.py | ff8c89ae981306e64443158358e54762ae668cbf:implementation/transform_isolated_respawn.py |
| phase_layout_manifest.json | d165d9f:implementation/manifest.json, renamed locally |
| spawn_manifest.json | f3e94fe119c63a3f72dfd44dc4bb66cc9f342f49:implementation/spawn_manifest.json |

Source verifies exact digests before import; developer fixture tests use the same pinned old helper source. Python 3 standard library. Use `python3 -B implementation/build_isolated_respawn_package.py --status` to inspect gates; `test_build_isolated_respawn_package.py` is the synthetic developer regression, not a phone command for modification. Source and tests do not include old/modified binaries, key material or packages.

**Decision:** preserve HOLD. Await actual Android loader/unwind validation, exact previously played normal-speed rollback and verified current installed identity. No broad score freeze or repeated result-admission patch added; late score/reentry remain known separate behavior issues. Do not stack this guard into other recipes.
