# Touch: repair the stale-widget lifecycle bug in the host model

**Result:** An old widget-disable notification can no longer interrupt a newly acquired joystick/look/button contact in the revised Python research model **when the notification carries its original binding**. A genuine disable still clears its own widget and fresh controls remain usable. This is a source and regression-test improvement, not a diagnosis or fix of the Android game's multitouch bug. No APK was built or changed. Main stays documentation-only.

## What changed

The [existing model](../evidence/diagnostics/PLAYER_POINTER_OWNERSHIP_CONTRACT_2026-12-31.md) accepts `disable(name)` with no way to tell which instance/generation sent it. The [red-team counterexample](CROSS_COMPONENT_SYNTHETIC_REPAIR_REDTEAM_2026-12-31.md) is real in that model. The new comparison accepts an origin-qualified widget close; to reopen requires the exact closed predecessor and consecutive successor. A duplicate old close/open cannot mutate a current contact. A scene transition is likewise qualified and invalidates old assignments; each new-scene widget needs a separately confirmed bind. No global input lock; an unrelated held control remains independent. The comparator uses one serialized producer session and an already-authenticated scene/contact/binding source; there is no claim Unity provides them.

Raw Unity PointerUp/EndDrag cannot terminate the model's physical contact on their own. `stock_callback_only` leaves the original UI event untouched; this host adapter does not implement press-to-drag target transfer or predict the native widget's held state during it. A separate already-qualified true contact up/cancel terminates only its own normalized capture. A raw callback and subsequent independently identified physical lift are not duplicate evidence. The [original native admission](PLAYER_POINTER_NATIVE_ADMISSION_2026-12-31.md) explains why.

## Actual test results

Run from **this branch's checkout**, no network, approved game materials, phone or dependencies needed:

```sh
python3 -B implementation/touch_lifecycle/verify.py
```

The runner loads the pre-existing repository-authored comparator only after matching its pinned Python SHA-256. It executes the exact pre-existing lease suite against both its old and revised interfaces; only its synchronous test producer resolves fixture widget names into already-issued bindings. The revised public API does not offer an unqualified disable. New tests replay delayed lifecycle **messages carrying the original source token**, not merely a chronological single-touch story.

| Distinct test set | Result |
|---|---|
| Previously archived lease histories | All 2,391 matched the baseline results; regression coverage, **not new research cases** |
| Old disable counterexample reproduced | Fresh capture incorrectly cleared on 3/3 roles in the old comparator |
| Stale close/open, predecessor mismatch and old touch reordered | 144/144 (six ordered pairs of independent controls × 24 permutations); both still moved and then released independently |
| Explicit new-scene binding and late prior-scene controls | 6/6 |
| Raw Unity notification versus qualified contact terminal supplied later | 24/24, including remaining-finger positive controls; no actual dispatch occurred |
| Adversarial limit: mislabel old disable with the **current** binding | 3/3 lose the fresh contact as expected. The adapter **cannot authenticate a mislabel**. Never look up a current binding to label a delayed callback. |

Implementation: [lifecycle adapter](../../implementation/touch_lifecycle/lifecycle.py), [reproducer](../../implementation/touch_lifecycle/verify.py). The input comparator is the unchanged fenced Python fixture from documentation base `b646772d8004bd74cb5d9bfddc9b1895f3adb25e`, SHA-256 `e0186d53ef3b5908a45e9e07e6749e2922b47f29898205a269a603d6e9b10183` (without a fence/trailing newline). Test evidence is deliberately synthetic; it is not a patch, new original-code execution, stock call routing or an Android outcome. Rollback: keep the prior branch, no installed app state is touched.

## A small original-metadata cross-check

We also tested the tempting claim that a simple managed setting is visibly disabling multitouch. Case-insensitive literal search of the complete [pinned declaration dump](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L154976) (Git blob `18e35c9841947b2a511c5f5e0bbf88292ed4a53b`) returned **no** `multiTouchEnabled` or `simulateMouseWithTouches` spelling. It does contain `touchSupported` at 154976, 155065, 173979, 174018, plus [legacy UI real-touch/fake-input method declarations](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L174464-L174473). These are **declaration-level observations only**. This neither proves a runtime setting value nor establishes that a particular input module/route is active; names can be stripped and native/unmanaged code is outside this search. Do not propose a one-line flag flip from this.

## Decision

**GO as host-model correction; HOLD the Android input repair.** The actual user's failing gesture, selected HUD, role bindings, drag/press routing and availability of origin-scoped lifecycle events remain unknown. If the owner supplies a working/failing combination, match its independent move/look/action outputs to the active consumer. If both values stay valid when motion fails, investigate the actual controller rather than replacing listener semantics. No new phone action or reinstall is required by this result.
