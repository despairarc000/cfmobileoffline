# Independent local release-receipt and signer-output QA

**A stricter read-only diagnostic and receipt reviewer, not a package or Android release.** The [previous local baseline preflight](https://github.com/despairarc000/cfmobileoffline/blob/7873814001832e6b08eb0917d5150b16e3c34db6/implementation/README.md) can establish individual file relationships but never rollback or installation permission. The isolated-respawn packager separately retains its hard evidence gates. No real APK/native or phone accessed by this QA wave.

## Exact parser compatibility findings

Executed the exact authored parser functions from [old Phase2 signer helpers](https://github.com/despairarc000/cfmobileoffline/blob/d165d9feaf0d9743f11b041daa14769e87eeaba8/implementation/build_phase2_package.py) and [wave 2 preflight](https://github.com/despairarc000/cfmobileoffline/blob/26ba5478451b8042377963382cec750a55db8cf3/implementation/local_baseline_preflight.py), extracting only reviewed functions using AST after independent full source SHA checks. Twelve synthetic process-output cases matched their expected distinctions. No real apksigner/JAR/certificate verification was performed in this replay.

| Case | Old exact v1 packager parser | Previous report-only baseline parser |
|---|---|---|
| Positive v1, one explicit digest | digest accepted | digest reported |
| Positive v1, explicit one signer but absent display digest | **separate** JAR leaf required; not success by itself | unknown |
| Colon-separated valid digest | normalized | unknown |
| No positive Verifies line, contradictory stderr error, or SDK signer-range lineage | rejected in three deliberate fixtures | digest was reported |
| Nonzero exit, explicit DOES NOT VERIFY, two signers, all-false scheme, conflicting scheme | rejected | unknown |
| Valid-looking v1+v2 report | old scope rejects modern schemes deliberately | reported, not a legacy v1 receipt |

The three contradictory examples are supplied fixture transcripts, **not evidence the owner's actual SDK printed them** or that any genuine signed file was misclassified. SDK version 0.9 alone cannot establish the missing display digest or error cause. The old fallback computes a JAR leaf only after positive v1 report and independent ordinary JAR verification and layout checks; do not treat presence of a key or fingerprint command as a verified signature. The read-only checker does not implement that fallback and leaves digest-unavailable results unknown.

## Corrected, still read-only source

The revised baseline parser requires explicit positive verification plus nonzero-exit/error rejection from both streams, rejects signer-range lineage, normalizes supported plain/colon/spaced digest formats, and records `verifier_output_profile=positive-report-unambiguous-single-digest-v2`. This ensures a new strict receipt is distinguishable from the earlier weaker report-only format. It is still ordinary SDK output evidence, not a cryptographic verification independent of the SDK. A general successfully verified modern scheme can be reported without reclassifying it as accepted for the separate legacy-v1-only packager. No JAR/signing/zipalign invocation was added to the diagnostic.

For an already-returned baseline receipt, [reviewer](release_receipt_gate.py) recomputes the full retained-payload count/hash and compression relationship, package/version fields, single installed hash relation and strict recognized signer identity. It detects contradiction (e.g. typed true flag with unequal hash, identical bytes with conflicting certificate, wrong original/count/provenance, or an invented authorized flag) and distinguishes incomplete from complete *reported* relation. Older report-only signer evidence is incomplete rather than presumed false. Receipt text is never authenticated or sufficient for package release. Even a synthetically complete reported baseline always returns `release_status=HOLD`, `trial_authorized=false`, `rollback_verified=false`. No actual file or device is read by the receipt reviewer.

## Optional corrected one-command workflow

Only two source files change/download (24,350 bytes total, 1,417 bytes more than prior wave); the existing original and all retained files remain unchanged. Reuse prior SHA-verified comparator if already available. Do not require repeating an earlier run just because an SDK digest field was unknown; the owner may first return any already collected receipt. Neither tool creates an APK or asks for a password.

```sh
(
set -eu
D=$(mktemp -d "$HOME/cf-baseline-check.XXXXXX")
cd "$D"
R=ac9b3fc209f735ec303d37f6c8976d91f37eb922
for F in control_payload_audit.py local_baseline_preflight.py; do
  gh api -H 'Accept: application/vnd.github.raw+json' "repos/despairarc000/cfmobileoffline/contents/implementation/$F?ref=$R" > "$F"
done
printf '%s\n' \
 'bb221f001953da93870b21a517bbc480c7109afe3dd340e05c71f0b68e61bfe6  control_payload_audit.py' \
 '1f77dad6232f17c1e9f620aa4959bc260146da2b1b5c3bdd5ff955b609713cb7  local_baseline_preflight.py' | sha256sum -c -
python3 -B local_baseline_preflight.py "$HOME/storage/shared/cfmobileoffline/cf.apk" --installed --signing
)
```

The prior workflow's bounded candidate discovery, local hashing and optional existing SDK/pm commands are unchanged. No new game downloads, no installation. Multiple candidates require an explicit known `--control` choice, not arbitrary selection. If there is already a receipt, review it locally from a UTF-8 JSON file smaller than 32 KiB (`python3 -B implementation/release_receipt_gate.py received.json` in the repository checkout); no APK needed. Readable output can be shared manually if desired; never send key, raw cert chain, password, or raw game.

## Actual tests

- **27 new tests** (19 receipt review and 8 strict parser/workflow tests) pass. Includes malformed/contradictory reported evidence, explicit positive/negative parser outputs, unresolved older display, and profile binding.
- **29** prior comparator tests and **27** prior workflow methods rerun successfully, with one expected stricter failure status changed from unknown signer to missing positive verification. Regressions are not new independent experiments. The prior comparator bytes are unchanged; the combined synthetic read-only fixture still executes it through the workflow.
- **12** independent exact old/new signer parser comparison cases passed. In-memory source execution under the read-only host, then repeated from exact remote readback at [ac9b3fc](https://github.com/despairarc000/cfmobileoffline/tree/ac9b3fc209f735ec303d37f6c8976d91f37eb922/implementation). No Android device, actual signing, package verification, alignment or runtime executed.

Reproduce from this branch checkout: `python3 -B -m unittest discover -s implementation -p 'test_*.py'`. Parser comparison: `python3 -B research-models/replay_legacy_signer_output.py <pinned-d165d9f-build_phase2_package.py> <pinned-26ba547-local_baseline_preflight.py>`; exact source SHA gates required.

**Independent HOLD:** the package adapter's hard gates must remain: trustworthy loader and real unwind, exact previously playable normal-speed rollback hash + signer + observation, same verified currently installed single APK identity and ordinary package/version/signature/alignment, actual named-candidate behavior authority and safe non-destructive return. JSON flags and synthetic passes cannot unlock them. This diagnostic does not implement or invoke the package builder.
