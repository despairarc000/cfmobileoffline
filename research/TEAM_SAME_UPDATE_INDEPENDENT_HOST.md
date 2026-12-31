# Independent same-Update result guard review: origin scope and accepted request

**Retain HOLD.** Reviewed the unchanged same-Update candidate at `30c3fac1c6351b537bde8a62bff2eaef1e12eb65`. The original 360-history evaluation is not counted again. This new test reads full original native evidence into RAM, validates its exact full fingerprint and all five pinned authored sources, reproduces the same-Update wrapper SHA at both load biases, and replays only six targeted new scenario families. All 48 pairs execute original TD.Update and original jies instructions using the prior bounded engine stubs. No device, engine lifecycle, actual callback rejection or scope transition observed.

The original conditional timer-transfer site at 0x4FA79C is a BLEQ to jies. Candidate preserves the condition, calls the original result method and then evaluates the current TD singleton, result/cleanup flags and mode. Original jies sets kes=1 at its early store, reaches the result request call at 0x4FAD70 on the tested normal paths, and returns. Candidate checks only post-return state, not the originating mode/owner or actual engine request acceptance.

| New fixture family (8 pairs each, both biases/sides/preferences) | Stock attempted / mock accepted | Candidate attempted / mock accepted |
|---|---:|---:|
| Active ordinary control | 2 / 2 | 1 / 1 |
| Stable mode 7 with original timer call exercised | 2 / 2 | 2 / 2 |
| Stable mode 8 with original timer call exercised | 2 / 2 | 2 / 2 |
| Mode 8→1 **injected inside first original request callback** | 2 / 2 | 1 / 1 |
| Foreign TD singleton→current TD **injected inside first callback** | 2 / 2 | 1 / 1 |
| First request **mock-rejected while its call returns normally** | 2 / 1 | 1 / 0 |

All candidate cases entered the actual same-Update wrapper (instrumentation hook counted exactly one entry; starting kes=0). Both stable unsupported selector families preserve the stock continuation. Prior unqualified cases starting kes=1 did not exercise this timer wrapper; these are genuine new controls. Scope-change histories show the predicate can suppress a call originating outside its advertised qualification **if** those values change inside first callback. The guard is post-return-only, not origin and return authentication. Neither state change is claimed reachable live.

The last row is a deliberately supplied acceptance counterexample. The original request call returns with mocked null/no accepted iterator; original jies still takes its ordinary return. Stock then retries the second request and the mock accepts it. The candidate returns without retry, so no iterator is accepted. It still preserves first original sprite/audio call requests. This distinguishes a **request invocation** from **accepted request**, not a claim that Unity actually drops requests under the observed game state. The original method returning normally alone does not establish acceptance. If real behavior guarantees acceptance for ordinary qualified states, independent evidence may discharge this counterexample; absent that evidence the candidate cannot be sold as complete result admission correction.

## Durable outcome

- **16** stable undesired-mode controls with actual wrapper entrance retained identical stock behavior.
- **16** supplied origin-scope mismatch histories suppressed based on post-return identity.
- **8** supplied request-rejection histories omit stock's only mock-accepted result.
- **8** active controls suppress the same-Update duplicate as designed.

Stack and preserved registers stayed consistent at each tested complete original manager return. Actual scene epoch, result iterator scheduler/acceptance, post-return state lifetime and Android behavior remain unverified. No modified game output, guard source change, or package. The narrower same-Update idea remains preferable to cross-frame global tail suppression, but only when its missing origin/acceptance evidence is handled rather than inferring success from a normal return. Do not mix this correction with late respawn or score freeze.

## Reproduction inputs

[Read-only test](../research-models/independent_result_guard.py), [receipt](../evidence/receipts/TEAM_SAME_UPDATE_INDEPENDENT_HOST.json). Python with assertions enabled; existing Unicorn/Capstone/Keystone. Exact native source from original repository archive commit `b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f`, 16,776,768 bytes, SHA-256 `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`.

Inputs:
- `result_guard.py` and `test_result_guard.py` at `30c3fac1c6351b537bde8a62bff2eaef1e12eb65/implementation/`;
- `team_result_reentry.py` at `6c3e2a0296655c78639f1cd33c2b28126e4ddea0/research-models/`;
- `lethal_hit_guard.py` and `test_lethal_hit_guard.py` at `a9d7a338c69d4471f87d43f19c52a60f889b08f2/implementation/`.

The test accepts paths explicitly (named options from source PIN names, and exact native as first argument). It refuses mismatched sources instead of interpreting arbitrary receipt text. All original state and mocks remain in host memory.
