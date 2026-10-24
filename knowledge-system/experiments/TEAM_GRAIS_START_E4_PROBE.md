# E4 — GRais.Start original ARM32 sensor-cache write probe

Date: 2026-10-24. Branch: `work/hourly-native-development-2026-10-24`; existing draft PR #21 targets `version3/implementation3`.

**Status: new executable read-only native instruction probe and synthetic regression tests. Exact original-ELF probe output is pending CI verification. No runtime pointer equality, Unity API semantics, IL2CPP hook, modified native, signed APK, or Android gameplay acceptance.**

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

**Not yet verified:** GitHub Actions completion of the new probe against `source-evidence/raw/libil2cpp.so`; actual direct `STR` candidate addresses and their CFG reachability; original-byte Unicorn `GRais.Start` cache replay; live pointer equality or Shanxi mode; Android acceptance. The previously reported 32 original-ELF perception/iterator cases are separate prior CI evidence and are not claimed to have been rerun in this local test.

Reproduce against the exact original library in a checked-out repository:

```sh
python -m unittest discover -s implementation/tests -p 'test_grais_start_e4.py' -v
python knowledge-system/evidence/diagnostics/probe_grais_start_e4.py \
  source-evidence/raw/libil2cpp.so \
  knowledge-system/vault/OFFLINE_AI_FUNCTION_CATALOG.json \
  --output /tmp/grais-start-e4-new.json
```

## Next falsifiable gate

Inspect the actual original-ELF candidate report and independent A32 disassembly around the `+0x4C` store. Determine the true `this` base register and the original `GetComponent` call/return path, including null/failure cases and method metadata initialization. Then execute a **bounded original-byte Unicorn replay** of that path with mocked Unity component calls at two load biases, asserting the exact `GRais.fdis` pointer assignment and no unexpected writes. Only after that should E4 design a per-spawn epoch/lifecycle gate and a reversible ARM32 payload. A host replay will still not prove actual Android execution.

**Rollback:** remove this probe/test/report and the workflow/route/index entries. `source-evidence/raw/`, E3 native specification, original APK and phone installation remain unchanged.
