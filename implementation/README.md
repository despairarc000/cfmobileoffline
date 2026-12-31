# Local normal-control and installed-identity preflight (read-only)

**One small tool, no APK generation or install.** This extends the [full retained-payload comparator](https://github.com/despairarc000/cfmobileoffline/blob/72537477541c878b89f494325553e033abf9d5e2/knowledge-system/vault/NORMAL_CONTROL_PAYLOAD_IDENTITY_2026-12-31.md) into one owner-local diagnostic. It inventories only candidate `cf-control*.apk` names beside the specified original, compares one existing file if unambiguous, optionally identifies the original package and asks Android for that package's path, and optionally checks already-existing public signatures using the installed SDK verifier. It does not search other apps, install anything, ask for a key/password, produce or sign an APK, or upload data.

## One command for the existing phone files

The existing Termux workflow uses `$HOME/storage/shared/cfmobileoffline/cf.apk`. With already-installed `gh`, Python and access to the private project, this fetches only **22,933 bytes** of authored Python source, checks their source digests and runs one read-only diagnostic. The flags for package identity and ordinary signature verification are optional and do not install tools. No user action is needed if the result is not desired; this is not a prerequisite to retain the working original. Local file hashing may read several GB and can take time; no GB-scale downloads or generated copies.

```sh
(
set -eu
D=$(mktemp -d "$HOME/cf-baseline-check.XXXXXX")
cd "$D"
R=26ba5478451b8042377963382cec750a55db8cf3
for F in control_payload_audit.py local_baseline_preflight.py; do
  gh api -H 'Accept: application/vnd.github.raw+json' "repos/despairarc000/cfmobileoffline/contents/implementation/$F?ref=$R" > "$F"
done
printf '%s\n' \
 'bb221f001953da93870b21a517bbc480c7109afe3dd340e05c71f0b68e61bfe6  control_payload_audit.py' \
 '423fe131d0e27b5b8c5fa7ec1b27e3a688aa46dfb1cf172ab720a3c885ca3321  local_baseline_preflight.py' | sha256sum -c -
python3 -B local_baseline_preflight.py "$HOME/storage/shared/cfmobileoffline/cf.apk" --installed --signing
)
```

If multiple candidate names are reported, it does **not** guess which is signed or hash every gigabyte file. The original identity and optional current installed-package information remain useful. An explicit `--control "$HOME/storage/shared/cfmobileoffline/<your-retained-file>.apk"` appended to the same Python command can select one known retained control instead. A filename merely supplies a prospective file, not evidence of signed/normal gameplay. The script will never overwrite existing outputs. If tools are absent or signatures/Android paths unrecognized, leave those fields unknown. Do not uninstall, rebuild, re-sign, give a password, change Android permissions, or force a different tool to make a test pass. Copying the small JSON stdout is optional; it contains hashes, scoped reasons, known-folder basenames, package/version metadata and no signing keys or raw logs. Absolute installed path and raw command output are not exported.

## What the result means

- `original.status=EXACT_OWNER_ORIGINAL`: authenticated exact size/hash. The prior comparison checks all retained entries (162 in the pinned profile) and storage methods, not just native and count. Only one candidate is evaluated. `PAYLOADS_MATCH` is **logical payload** equality, not exact ZIP layout, signing or installed identity.
- `discovery`: bounded 256-entry scan of this one directory and at most 12 qualifying candidate names; symlink entries and unrelated files not inspected. Multiple or limited discovery results remain unselected. Discovery does not prove the file exists elsewhere or that it was used before.
- `installed`: original package derived from existing `aapt`/`apkanalyzer` if available; `pm path` queried only for that exact package. If exactly one readable ordinary `/data/app/...apk` path is returned and stable, a full SHA can be compared with original or verified prospective control. Split APKs, hidden/denied/unsupported paths and missing tools remain unknown. There is no shell parsing, ADB, root or package enumeration. The read-only tool does not report the absolute path.
- `signing`: existing `apksigner verify --verbose --print-certs` only; ordinary successful return, one recognizable signer and a known true reported scheme. Older/ambiguous outputs are not converted to a pass. If identical complete installed/control bytes were actually read, the same SDK signature receipt applies; otherwise one readable current base may be verified independently. Same certificate does not establish Android signature-lineage/update rules, storage alignment, save compatibility or feasible non-destructive return. No requirement to create a signature or furnish a password. This is a narrower receipt than Android's actual installation behavior.
- `trial_authorized`, `rollback_verified`, and `gameplay_verified` are always false. A completed diagnostic's exit status 0 does not mean all checks passed. Do not claim any candidate barrier was cleared just because a previous user said a control worked. The live trial remains **HOLD** until actual control/rollback and named gameplay candidate requirements are checked.

## Executed verification

Source commit [26ba547](https://github.com/despairarc000/cfmobileoffline/tree/26ba5478451b8042377963382cec750a55db8cf3/implementation). Python 3.12.16, **27/27** authored orchestration checks and **29/29** prior comparator fixture tests passed from exact published source. The 29 are regression reruns, not new investigations. The combined test executed the actual pinned comparator through the workflow on two small independent synthetic local files; the input and installed-identity/signature scenarios use mocked SDK/pm responses, not real signatures or phone actions. Reproduced no-candidate/ambiguity, wrong-original refusal before Android queries, exact candidate/cert comparison with no duplicate hash, missing tools, split/unreadable/changed path, mismatched package version/cert, old/unrecognized verification output and invalid names. Source bytes were executed in process memory in the read-only host test environment; the sibling digest check saw exact published comparator contents. `python3 -B -m unittest discover -s implementation -p 'test_*audit.py'` reruns the preserved prior test; `python3 -B -m unittest discover -s implementation -p 'test_local_baseline_preflight.py'` runs the new tests from a normal checkout. No actual original or owner phone accessed; no actual Android signature verification or performance benchmark achieved.

**Scope separation:** the visual sample reader and touch scene/module tools handle different evidence. They are not included in this baseline preflight; use their own separately pinned diagnostics only as warranted. No source or implementation merged to main by this branch.
