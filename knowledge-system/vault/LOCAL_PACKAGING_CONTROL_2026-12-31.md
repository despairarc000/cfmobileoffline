# Local no-gameplay-change packaging control — 2026-12-31

**Evidence level: user-observation (owner-reported local tool receipt).** The owner executed the pinned tool against the exact locally retained older APK on a phone. This is a successful **unsigned packaging** result, not an independently inspected APK, signature verification or game runtime. No game archive, raw device log, signer/key or credential is included.

## Provenance

- Control [tool and tests at b139b8e](https://github.com/despairarc000/cfmobileoffline/commit/b139b8e6a8f01efe2418b7288e992098710bd146), dedicated `work/packaging-control-2026-12-31` approach branch; source SHA-256 `a7c4747d92d5742103965a0cb71d6d8a71eea2542cfc8e47e38a822dff2d144c`, 16/16 synthetic host tests. The owner reports the pinned unsigned command completed.
- The [Version 3 original manifest](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/evidence/manifests/MANIFEST.json) independently documents the same exact earlier original APK identity (1,062,994,494 bytes). The [historical package findings](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/experiments/TEAM_MELEE_CHASE_E3_RESULTS.md) document the older bundle identity and earlier host CRC normalization. Do not transfer these claims to the distinct December Softonic APK/bundle, or mistake either build's static findings for real team-match behavior.
- This independent documentation check read the tool constants and stored evidence, and validates consistency of the owner's reported fields. It did not read or reproduce the actual owner APK bytes or contact the device.

## Owner's unsigned result

| Field | Value |
|---|---|
| Input APK SHA-256 | `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209` |
| Separate output APK SHA-256 | `ded1268e3732079dbe4ceea30dd9ef56820afadc66dc0534c1cba62389502f02` |
| Non-signature entries verified | 162 |
| All retained non-signature payloads match | true |
| Bundle payload SHA-256 | `3b6c075214542e7f7b2cd80beaf6f044bccd13d97f749ea30265bbec2a079530` |
| Documented stale CRC normalized | true |
| JAR/v1 signature verified | false |
| Android alignment verified | false |
| Android install verified | false |
| Actual gameplay verified | false |
| Install action | none |

The input and bundle hashes exactly match the pinned builder safeguards and archived old build. The result is consistent with its unsigned path: local repackage, independent byte-hash/size check of all retained non-signature entries, original hash recheck and output readback; no gameplay payload altered according to this owner-reported receipt. The different whole-output APK hash is expected because ZIP packaging and ordinary prior signing metadata differ.

## Historical unsigned-to-signed gate (not a request to rebuild)

At the unsigned stage the proposed check was to run the same pinned [local packaging guide](https://github.com/despairarc000/cfmobileoffline/blob/b139b8e6a8f01efe2418b7288e992098710bd146/implementation/termux/README.md) on the exact preserved local base, output to a new signed control name, use only the owner's already-existing local signing key and ordinary signer if available, and provide the new receipt. Passwords stay private. Requires at least 2.4 GB additional free even while the unsigned output exists; do not overwrite the original or existing outputs. The owner may choose to remove only the generated unsigned control after saving its receipt if space is constrained. Apply standard Android signature/alignment verification if those SDK tools are actually available; stop on any failure or missing compatibility evidence. JAR verification alone does not show compatibility with the installed package certificate or current Android. No device install/uninstall authorized by this evidence.

**Bot research status unchanged:** team-mode controller ownership and behavior need original vs separately authorized unchanged-gameplay matched phone encounters. Package proof does not establish local match launch, control, AI decision improvements, death/respawn, or performance. No independent bot runtime success is claimed; the separate subsequent owner report below is retained.

## Subsequent owner report (same date)

The owner subsequently reported that the signed unchanged-gameplay control entered and played a match on the phone. Label: **user-observation** only. The unsigned receipt above is unchanged. No signed-output hash/receipt, independent signature or alignment verification, exact displayed map/mode, complete round/re-entry, controller trace or behavior/telemetry was supplied to this research wave. The report supports a playable control but not a verified bot-system or performance result. See [the canonical original architecture map and open acceptance gates](ORIGINAL_BOT_ARCHITECTURE_2026-12-31.md).

## Subsequent exact original native layout receipt

See [owner-local ELF receipt](OWNER_ELF_LAYOUT_2026-12-31.md): original ELF page geometry and liblog relocation are now owner-reported static findings, original stored .so ZIP offsets are not page aligned, original exception-index order remains unresolved. No signed-control receipt or Android loader proof was added.
