# E4 — GRais.Start original ARM32 sensor-cache write probe

Date: 2026-10-24. Branch: `work/hourly-native-development-2026-10-24`; existing draft PR #21 targets `version3/implementation3`.

**Status: original native ARM32 field-write candidate scan verified by GitHub Actions on the exact original ELF; 12 synthetic probe tests and 32 prior original-ELF perception/iterator scenarios also passed in the same run. This is confirmed-static instruction evidence, NOT runtime pointer equality, Unity API semantics, IL2CPP hook, modified native, signed APK, or Android gameplay acceptance.**

## Original provenance and research question

Original APK SHA-256: `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`.
Original ARM32 native SHA-256: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`.
Original IL2CPP metadata SHA-256: `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`.

The recovered function catalog pins `GRais.Start` to `0xD17F88` and fields `cess +0x48`, `fdis +0x4C`, `AIHP +0x50`. The next recovered `GRais.jump` method begins at `0xD185FC`. This gives a **bounded static scan window**, not an independently established complete control-flow graph or proof that each instruction executes. The previous owner audit proves serialized prefab co-location but cannot establish the managed `fdis` pointer stored by `GRais.Start`.

## Implementation

- New [read-only probe](../evidence/diagnostics/probe_grais_start_e4.py) verifies the **entire** original native SHA-256 and catalog source hashes/field/method identities before reading native bytes.
- Parses the original ELF32 little-endian ARM program headers and maps the exact `0xD17F88..0xD185FC` RVA interval through one file-backed `PT_LOAD`, rather than assuming RVA equals file offset.
- Scans A32 instruction words for direct `STR` word with positive immediate pre-index/no writeback to offsets `0x48/0x4C/0x50`. Emits candidate instruction RVA, original word, source/base registers, eight surrounding instruction words and nearest preceding immediate `BL` target. A nonzero `fdis` candidate count is required; absence is a **fail-closed request for manual audit**, not evidence the field is never written.
- Other encodings (`STM`, `STRD`, register-offset stores), conditional reachability, real call arguments, managed field/object identity, and Unity `GetComponent` return values are **not** decoded or inferred. A nearby `BL` is contextual evidence, not proof it returns a sensor.
- Refuses unknown native hashes, changed recovered layouts, invalid ELF program-header bounds and ambiguous/missing load mappings; output uses exclusive create to avoid overwriting evidence.
- New [regression tests](../../implementation/tests/test_grais_start_e4.py) cover ARM encoding, false positives, branch targets, ELF mapping, catalog tampering and unknown-build refusal.
- The existing [E4 read-only CI workflow](../../.github/workflows/e4-readonly-replay.yml) now runs the 12 synthetic tests and then this original-ELF probe before the existing `fdis` scan replay. Results are kept in the runner's temporary directory, not committed or uploaded as proprietary bytes.

## Verification status

**Executed in this iteration:** `python -m unittest discover -s implementation/tests -p test_grais_start_e4.py -v` against the locally reconstructed exact new script/test files: **12/12 PASS**. These tests use synthetic A32/ELF fixtures; they do **not** establish the actual `GRais.Start` write location.

**Initial local checkpoint (superseded by the CI result below):** The original ELF was not available in the local container, so the original-byte probe, CFG reachability and Unicorn `GRais.Start` cache replay were not executed locally. The previous 32 original-ELF perception/iterator cases were not rerun locally. CI subsequently established the candidate instruction RVAs and repeated those 32 cases; CFG reachability, actual runtime pointer equality, Shanxi execution and Android acceptance remain unverified.

Reproduce against the exact original library in a checked-out repository:

```sh
python -m unittest discover -s implementation/tests -p 'test_grais_start_e4.py' -v
python knowledge-system/evidence/diagnostics/probe_grais_start_e4.py \
  source-evidence/raw/libil2cpp.so \
  knowledge-system/vault/OFFLINE_AI_FUNCTION_CATALOG.json \
  --output /tmp/grais-start-e4-new.json
```


## Subsequent exact-original-ELF CI evidence (2026-10-24)

GitHub Actions [run 40070452976](https://github.com/despairarc000/cfmobileoffline/actions/runs/40070452976), job **120802554442**, completed **successfully**. It verified the full original native SHA, ran **12/12** new probe unit tests, **15/15** TD/GRais/fdis owner tests, **16/16** E4 scan/seam tests, and **32/32** original-ELF Unicorn perception/iterator scenarios (28 scan paths and four iterator resumes, two load biases). Unity APIs remain mocked in the Unicorn tests. The GRais.Start field-write probe itself is **static original-byte scanning**, not original-ARM execution.

The exact original native scan interval `0xD17F88..0xD185FC` has SHA-256 `8ff3781bdfc78aa27a96e1884db2fc7c6fb26e8e15b1616a0701a5c13ec66da4`. It found these three direct A32 `STR` candidates (each is `r0` to `[r4, #field_offset]`):

| Candidate field | Store RVA | Original ARM word | Immediately preceding BL |
| --- | --- | --- | --- |
| `GRais.AIHP +0x50` | `0xD184CC` | `e5840050` | `0xD184C8 → 0x6A3B5C` |
| `GRais.cess +0x48` | `0xD184E4` | `e5840048` | `0xD184E0 → 0x6A3B5C` |
| `GRais.fdis +0x4C` | **`0xD184FC`** | **`e584004c`** | **`0xD184F8 → 0x6A3B5C`** |

**Confidence: high / confirmed-static for original instruction bytes and proximity.** The repeated call target `0x6A3B5C` is a concrete common call-site candidate, **not yet identified as a particular `GetComponent<T>` implementation** by original instruction replay or metadata resolution. `r4` has not yet been independently proven to equal the executing managed `GRais.this` in all paths, and `r0` has not yet been proven to contain the matching live `fdis` component. The scan is not a complete CFG and cannot establish live object lifetime or callback ownership.

**Subsequent bounded gate completed (2026-10-24):** [E4 cache pair replay](TEAM_GRAIS_START_E4_CACHE_REPLAY.md) executed the original **two A32 words per BL/STR pair**, with mock returns at `0x6A3B5C` and fixture `r4`, across two load biases. GitHub Actions run 40074672277 verified 18/18 scenarios and 8/8 refusal tests. This verifies instruction-pair mechanics, **not** the full `0xD184E0..0xD18500` sequence, real `r4` provenance, call identity, actual managed field ownership or Android gameplay. The next experiment is to resolve those remaining original initialization relationships before any production hook.

## Next falsifiable gate

Inspect the actual original-ELF candidate report and independent A32 disassembly around the `+0x4C` store. Determine the true `this` base register and the original `GetComponent` call/return path, including null/failure cases and method metadata initialization. The isolated BL/STR pair replay has now passed, but the **full original initialization path has not been replayed**. Next execute a larger original-byte Unicorn path including actual `r4` setup, call arguments, null/error branches and intervening writers. Only after that should E4 design a per-spawn epoch/lifecycle gate and a reversible ARM32 payload. A host replay will still not prove actual Android execution.

**Rollback:** remove this probe/test/report and the workflow/route/index entries. `source-evidence/raw/`, E3 native specification, original APK and phone installation remain unchanged.
