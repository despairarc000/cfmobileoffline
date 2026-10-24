# E4: original fdis.cha completed-scan replay instrumentation

Date: 2026-10-24. Working branch: `work/hourly-native-development-2026-10-24`. Draft PR: #21 targeting `version3/implementation3`.

**Current status (2026-10-24 follow-up): read-only original-ELF replay verified by GitHub Actions. The initial implementation's partial local test status is retained below as historical context. No IL2CPP hook, patch, new APK, or Android gameplay acceptance.** Existing E3 native specification and payload remain unchanged.

## Exact evidence boundary

Original APK SHA-256: `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`.
Original native SHA-256: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`.
Original metadata SHA-256: `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`.

The prior [exact-excerpt seam audit](TEAM_FDIS_E4_SEAMS.md) pinned `fdis.Updates` 0x9FD778–0x9FD8B4 and `fdis.cha` 0x9FD8D0–0x9FDA88 to original bytes. This iteration does **not** change that evidence. It instruments the existing [read-only original-ELF replay](../evidence/diagnostics/replay_team_perception_lifecycle.py) and adds an isolated [completion-event recorder](../evidence/diagnostics/fdis_e4_scan_trace.py).

## Implemented changes

- `CompletedScanTrace` recognizes only the three audited original ARM `pop {...,pc}` return instructions: `0x9FDA34` = `no_acceptance`, `0x9FDA70` = `bot_accepted`, `0x9FDA84` = `player_accepted`. It records the cached flags and target pointer for **diagnostic comparison only**. Crucially, it does **not** infer a fresh acceptance from stale `se/pl/sde`.
- The Unicorn `UC_HOOK_CODE` callback now observes these return RVAs. Each direct `cha` or `Updates` replay resets the recorder and requires exactly one completed-scan event; non-scan iterator replays must not emit a scan event. Missing or duplicate completions raise an assertion.
- The existing fourteen `cha` fixture scenarios now declare an independent expected exit classification. Both load biases (0 and 0x40000000) should produce **28 classified scan cases**; the existing four iterator cases remain separate. The report adds `scan_exit` and `exit_rva` to scan results. This is an **expected outcome of the modified replay**, not a claimed completed original-ELF run this turn.
- Added [ten recorder tests](../../implementation/tests/test_fdis_e4_scan_trace.py): mapping versus exact-byte audit, stale bot/player flags, bot/player accepted, duplicate/missing completion, irrelevant instruction, malformed flags, reset isolation, and replay syntax/instrumentation presence.
- Added [read-only CI workflow](../../.github/workflows/e4-readonly-replay.yml) to require the original ELF's exact SHA, run E4 tests and the 32 original ARM scenarios, and reject absent/wrong binaries. It writes only an ephemeral result in `RUNNER_TEMP`, with no binary artifacts or game modification.

## Verification performed versus pending

**Executed in this automation environment:** 8/8 pure-Python `CompletedScanTrace` behavior tests passed. They were run against a local copy of the exact new helper and test logic. The two repository-dependent tests (audit linkage and replay syntax) were **not run locally**, because this container does not have the entire repository checkout. The prior six seam tests were not rerun here.

**Not executed here:** original-ELF Unicorn replay, full ten-test suite, CI workflow completion, native integration, APK packaging and Android gameplay. The local container has neither the original ELF nor `unicorn`/`pyelftools`; package installation failed because external package resolution was unavailable. GitHub workflow was committed; no successful workflow result has yet been observed. Do not update `TEAM_PERCEPTION_LIFECYCLE_REPLAY.json` or mark a new 32-case pass without actual original-ELF output.

Reproduce in a compatible checked-out environment:

```sh
python3 -m pip install unicorn==2.1.4 pyelftools==0.32
python3 -m unittest discover -s implementation/tests -p 'test_fdis_e4_*.py' -v
python3 knowledge-system/evidence/diagnostics/replay_team_perception_lifecycle.py \
  source-evidence/raw/libil2cpp.so --output /tmp/fdis-e4-original-replay.json
```

The replay itself verifies the **entire** original ELF SHA-256 before execution. No standalone patched native library is installed.

## Interpretation and next gates

**Confirmed-static**: the exact original exit instructions and branch topology are pinned by the previous seam audit. **Host-verified pure helper**: one classified event can be recorded without consulting stale flags. **Unverified integration**: the modified replay must still execute on the complete original ELF with mocked Unity API boundaries; actual Android mode/controller execution remains unknown.

An exit event is not yet a usable `CFTeamScan` for the E4 native C policy. The implementation still lacks an authenticated per-bot `fdis`/GRais association, a per-spawn epoch and scan sequence, monotonic timestamp, stable target identity, target-alive snapshot, and target position captured only on a true acceptance. Cached `sde` is not a substitute. The replay's raw `target_pointer` is a fixture address, not a stable identity.

**Next bounded task:** verify CI/full original-ELF replay results and fix any failures without weakening guards; then map exact `fdis` ownership and lifecycle/target-position capture in TD/`GRais` before proposing an ARM hook. E3 phone acceptance remains a separate pending gate.

## Subsequent original-ELF CI verification (2026-10-24)

This section supersedes the earlier pending-CI statement for the original replay without retroactively changing what was run in the initial automation environment.

GitHub Actions [run 40062733423](https://github.com/despairarc000/cfmobileoffline/actions/runs/40062733423), job 120779508426, completed successfully against commit `2e94f41c3bbc120e9f6c06b508e7283f13f80834`. The job log confirms **16/16** Python E4 seam/recorder tests PASS, exact original `libil2cpp.so` SHA-256 verification, and **32/32** full original-ELF Unicorn scenarios PASS: 28 `fdis.cha` scan cases and four iterator cases at load biases `0x0` and `0x40000000`. Empty scans with stale cached bot/player flags correctly emitted `no_acceptance` events in the replay.

A second [run 40066745733](https://github.com/despairarc000/cfmobileoffline/actions/runs/40066745733), job 120791501638, independently reran those 16+32 tests and passed a new **15/15** static TD/GRais/fdis prefab owner-audit test suite. See [owner gate](TEAM_FDIS_E4_OWNER_GATE.md). All these results are **host evidence with mocked Unity APIs**, not native E4 injection or Android/actual Shanxi gameplay.
