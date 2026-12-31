# Original timed result re-entry and mutable summary score

**New original ARM host result-path execution.** This extends the [two-lifetime interaction](TEAM_CROSS_LIFE_RESULT_INTERACTION.md). It resolves whether the post-latch score write is merely a memory change or can flow into original result requests. No patch, APK, engine integration or deployment.

Prior [atlas](https://github.com/despairarc000/cfmobileoffline/blob/7632645f4e9b5b051160b324aaeb8dbf6bdfa8a9/knowledge-system/vault/ORIGINAL_MATCH_LIFECYCLE_ATLAS_2026-12-31.md) already identified the static reads and asymmetric threshold. This is a new execution test, not a new static finding. Original bounded windows from owner archive b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f matched native Git blob 2401fc1c29241fdfddc91938141e3197adf004a2. Exact window hashes are embedded in the read-only replay. The earlier death-receiver harness is pinned at `a9d7a338c69d4471f87d43f19c52a60f889b08f2`; its real original ARM spans are used unchanged. Actual world objects, timer values, frame value, preference value, sprite/audio references, engine calls and asynchronous delivery are controlled stand-ins. Full native hash was not recomputed for this archive-window run; supplied local reproduction input must match it.

## Results: not an immutable settlement snapshot

Original **full TD.Update** (with an ordinary non-frame-five callback) receives elapsed timer zero, calls full **TD.jies**, writes kes=1, requests original Image sprite/audio updates and original result coroutine. We then execute **TD.bujis.MoveNext** state 0, including the original overlay-activation and five-scaled-second wait requests. Compare either no late callback or deliver actual original damage and death processing before state 1. Execute next TD.Update, then deliver pending result coroutine continuations and repeat terminal entries. Two relocation biases, two sides and two supplied preference values. No candidate guards used.

| Original outcome | Histories |
|---|---:|
| No-late control: initial fens=9999, later persist call receives 9999, below-10000 scene selected | 8 |
| Late original body-designated player-attributed death raises fens=9999→10000, later persist call receives 10000, above-threshold scene selected | 16 |
| Of late histories, fen reaches 150 from initial 149:149 tie: TD.Update re-enters result despite kes=1, switches requested sprite and audio reference, and requests another result coroutine | 4 |
| Matched fent reaches 150 from tie: no re-entry due to existing kes check | 4 |
| Remaining late deaths, held below faction threshold: no re-entry | 8 |

Total **24** histories, not a count of actual matches. The count and pointer args of mock persistence (original 0xcff9d0) and scene request (original 0xcffa54) are controlled observations: no real PlayerPrefs write, rendering, audio playback or scene transition occurred. The actual sprite/audio content and displayed winner label were not identified; we know only that the original branch switched selection relative to the earlier call. The original coroutine can finish twice if both requests are supplied; real Unity cancellation after first scene request may prevent duplicate persistence/transition. Terminal re-entry of each iterator does not repeat those operations in this fixture.

Result persistence uses live TD.fens after the wait. In these supplied near-threshold histories, the original late score therefore changes **both** the value passed to persistence and the chosen scene-call argument (the atlas identifies zongfen/msui/msui2 strings). Result admission is not a score freeze. The first faction's threshold bypass can additionally change result presentation request and enqueue a second result coroutine. This narrows the user-visible risk more concretely than the prior two-actor ledger-level test. We cannot say that the actual Android engine displays the new sprite or changes final payout, nor that these conditions are the user's current bug.

**Next:** avoid interpreting a late replacement-only guard as complete end-of-match repair. Independently evaluate preserving original initial result admission while rejecting unintended re-entry, along with the intended post-admission settlement contract. Decide whether final faction/summary score should freeze at result admission or permit qualified pre-admitted work to settle before final publication. The latter is a separate behavior/product decision; this evidence alone does not authorize dropping all late valid deaths or cloning the first winner branch. No source change in this report.

[Reproduction fixture](../research-models/team_result_reentry.py) and [receipt](../evidence/receipts/TEAM_RESULT_REENTRY_HOST.json).

```sh
python3 -B research-models/team_result_reentry.py /path/to/exact-owner-native /path/to/a9d7a338/implementation
```

Requires Python, Unicorn 2.1.4, Keystone 0.9.2, Capstone 5.0.6. No owner phone action.
