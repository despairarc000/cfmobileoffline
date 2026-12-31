# Packaging control technical plan

Owner: Dot • Branch: `work/packaging-control-2026-12-31` • 2026-12-31

## Goal and evidence

Before changing the offline team's bot behavior, isolate ordinary local packaging and signing risk using the exact immutable original that Carlo confirmed exists on his phone. No new APK download; the only transferred update is our original small text tool. No native or Unity payload patch, no game launch or device operation.

- User-confirmed original APK SHA-256: `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`; 1,062,994,494 bytes per archived manifest.
- Local copy: `$HOME/storage/shared/cfmobileoffline/cf.apk` (read-only).
- The December 9.99 research diary names a different full APK SHA `4e4022a1…4edeeb`, with same native and metadata but different Unity bundle. Never infer archive compatibility from the native hash.
- Historical Version 3 [Termux guide](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/implementation/termux/README.md) and [E3 host receipt](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/experiments/TEAM_MELEE_CHASE_E3_PACKAGE.json) demonstrate local small-file iteration and host signing, not unchanged gameplay or Android success. The old builder requires a native transform, and its retained-entry metadata checks are pre-signing.
- The old exact APK's stored Unity bundle has documented stale ZIP CRC 0xbdcc3e03; actual CRC 0x57863c9a and payload SHA `3b6c075214542e7f7b2cd80beaf6f044bccd13d97f749ea30265bbec2a079530` are pinned by the historical evidence. Merely changing checksum metadata without independently verifying actual data is unacceptable.

## Design decision

An independent, small Python standard-library control builder is preferable to invoking the gameplay patch wrapper with a supposed no-op (would retain its native transformation assumptions). Require exact full input hash and size, new output/receipt paths, sufficient additional storage, unique names and readable unencrypted ZIP records. Stream the input into a separate fresh archive, dropping only ordinary JAR signing records. Normalize the documented stale bundle entry's ZIP CRC only after its stored bytes verify against both the known actual CRC and SHA-256. The old local header must also match the documented metadata. No other entry gets a checksum exception. No new content or original byte modifications.

Independently read back hashes/sizes for **every** retained non-signing entry. Compare again after optional ordinary signing with existing owner-controlled local Java signing key, using an interactive password prompt and standard JAR verification. Reject unexpected payloads, missing entries, bad CRCs, hash mismatches, key/tool failures, stale destinations or any input changes. Reject rather than suppress integrity checks. Preserve original; output remains local. JAR/v1 verification and package integrity are not Android signature/ABI/alignment or install guarantees. Record evidence separately.

## Acceptance gates

1. Host fixture tests (no vendor files or music): valid stale-metadata normalization, unchanged source and payloads, non-signature META-INF retained, wrong hashes/CRCs, duplicate/invalid metadata, additions/mutations, standard alignment, output collision, missing original, ordinary signer invocation and rejection. A mocked signer does not establish cryptographic signing.
2. User's actual local base hash rechecked by the builder. Build local control only with enough storage; preserve original, no install.
3. Actual package receipt must confirm no non-signature payload changes; signing and optional Android SDK signature/alignment checks must be recorded distinctly. If signature conflict or unsupported modern Android occurs, stop without uninstalling, altering saves, root or circumventing a check.
4. Only after separate install authorization on a suitable isolated device/emulator, baseline original vs signed control use the same ordinary offline Shanxi two-team respawn mode and comparable settings. Record opening, movement, bot interactions, death, scoring, respawn, exit/re-entry/crashes. Do not treat host/package tests as match behavior.
5. Future behavior experiments belong to a separately authorized implementation plan, not this branch.

## Present status

16 deterministic synthetic in-memory tests passed; no actual game files, cryptographic signing or device tested by this lane. Read-only execution permitted fixtures in memory only, not local filesystem integration. The local control command is for a packaging check, not for installation. A phone workflow requires Python 3.8+, optional existing OpenJDK jarsigner/key and at least 2.4 GB extra available storage besides the original. No automatically executed install or output transfer.
