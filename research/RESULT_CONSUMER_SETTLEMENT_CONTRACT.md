# Original result consumer semantics and independent summary contract

**New bounded original ARM evidence; no game changes.** Continues [original result re-entry and persistence](https://github.com/despairarc000/cfmobileoffline/blob/6c3e2a0/research/TEAM_RESULT_REENTRY_HOST.md). That work established a conditional original TD path: a late legitimate death could change live fens from 9999 to 10000 after result admission, subsequently changing the persisted value and scene request. The first faction threshold could re-request the result when kes was already set. This wave looks downstream instead of changing the death or spawn guards.

## 1. The summary is not merely a decorative label

Fully rehashed the original owner archive's native file and method/string map from the private source-evidence branch `b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f`: native SHA-256 `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`; script map SHA-256 `003a9328531c129813b71313bd5de49e1cf34d4fb4649a4f97b19e7b1f38dccf`. Declarations archive dump hash also confirmed `8c51f2d02ad6502646ee6e461c51bda3823cf54c354b2bb199eee7eff490a172`. No original assets exported. [Static scanner](../research-models/scan_result_pref_consumers.py) and [receipt](../evidence/receipts/RESULT_PREF_CONSUMER_STATIC.json) found nine bounded method candidates among 90 method candidates referencing PlayerPrefs integer functions. Inspect particular call arguments rather than treating every GetInt in a same-method match as reading zongfen. Example TD.jiesd reads type separately. This scope is not an exhaustive indirect call graph.

| Consumer | Verified original actions (mocked actual service replay below) |
|---|---|
| `fens.Start` 0x9fdd78 | Reads zongfen **three times**: 0x9fddf8 score text ("我的分数", my score); 0x9fde58 derives experience text ("获得经验", experience gained) via binary64 multiply by 0.2; 0x9fdec4 repeats the lookup and multiplication and stores a string to saas+0x14. String-formatting and Text methods are not reimplemented as actual Unity/.NET here. |
| `fens.ups` 0x9fdf34 | Loads cached saas, parses it, converts to integer, reads jingyan at 0x9fdfc0, adds the result and requests SetInt 0x9fdfd8; rereads jingyan to ssdd+0x18 and requests newmain 0x9fe02c. For positive tested values the addition truncates the parsed single-precision value. This is an explicit later action, not a Start reward; actual UI event attachment unverified. |
| `jie.Start` 0xcd1b60 | Requests cursor state and sss1 coroutine, reads zongfen once at 0xcd1c1c, copies fen+0x1c and requests score text; writes lvse=fen at 0xcd1c84. Computes gz+0x20 from fen via signed multiply/high arithmetic. For tested nonnegative values >=10, requests text with reward GZ=floor(fen/10), reads old gzs and requests additive SetInt at 0xcd1d2c. For <=9 requests zero-reward text and does not add. No conclusion about actual persistence or negative/out-of-range economy. |

No original scene-to-component reference was available proving fens.Start or jie.Start is attached to a particular msui/msui2 scene. Do **not** assert which screen displays, which reward is granted in a match, that both consumers should run, or which winner image is selected. The score consumer evidence is real and separate from scene placement.

## 2. New original callback replay

Original encoded spans hashed individually and entire native fingerprint checked. 48 Start entries and 18 fens.ups entries (66 total, across two relocation biases; not repeated matches). Six stable input values; three inconsistent injected GetInt histories per bias; three supplied repeat/delivery histories per bias, including recreated consumers with the first supplied persisted balance transferred. Source retains exact original arithmetic and branches; mocks emulate pointer-return strings, text requests, positive numeric parse/format abstractions, PlayerPrefs get/set, cursor, coroutine request and scene request. Warm metadata-init paths are supplied; no actual rendering, persistence, game events, scene load, user data or payout. The deliberately injected changing preferences *inside a synchronous Start* are not a measured possible Unity schedule; they demonstrate what each separate load owns under imposed inconsistent data.

| Supplied value | XP display math before formatting | Explicit later `ups` integer-add request | `jie.Start` GZ delta |
|---:|---:|---:|---:|
| 9 | 1.8 | 1 | 0 |
| 9999 | 1999.8 nominal | 1999 | 999 |
| 10000 | 2000 | 2000 | 1000 |
| 60000 | 12000 | 12000 | 6000 |

Example injected reads [10000,10000,9999]: first score and experience presentation use 10000; saas uses 9999, and later ups requests +1999. The cache indeed controls that action, not the first displayed score. In the supplied two-delivery case [10000,10000], jie requests two +1000 increments; separately recreated second consumer does so with the first persisted balance. This is a conditional additive request result, not a claim that Unity invokes Start twice on a living component or that duplicate manager coroutine requests actually create two result scenes.

[Original consumer replay source](../research-models/result_summary_consumer.py); [receipt](../evidence/receipts/RESULT_SUMMARY_CONSUMER_HOST.json). Original source was pinned and read back exactly at `6bb27ce63f06e21a138168847ea35da8694e4b04`; all 66 original calls re-executed with matching JSON. Whole original native SHA checked each run.

## 3. Per-mode score contract is not universal

Source-level comparisons supplement earlier atlas and 6c3e2a0; they are not new host runs of separate mode managers.

| Original result producer | Persisted summary input / destination | Distinct constraints |
|---|---|---|
| TD timed (ordinary sa1) | Delayed bujis rereads live fens (+0x58) after five-second wait, persists raw, checks current fens again against 10000 for msui/msui2. | First result sprite/audio request derives from faction counters and type preference, not this later personal summary alone. Late bookkeeping and result-display identity have different owners. |
| TD elimination (sa7, jm=true) | Final jiesd persists raw fens directly; intermediate round bujiss instead goes to local reset/chus. | Intermediate round presentation is not a final summary. |
| GR FFA (sa8) | bujis after six-second wait persists **60000** at 0xcf6260 and requests msui2. | GR.rlss can continue to change, but saved summary constant is distinct. Do not substitute team live or frozen fens. |
| dz melee (sa4) | On reviewed threshold tail at 0x9fa8dc–0x9fa974, multiplies own fens+0x48 by 100, persists; rereads and multiplies for route threshold. | Preserve original mode-specific arithmetic; no general TD guard or new reward formula. |
| mos (selector0 family) | resd conditional branch at 0xcf20bc–0xcf22d8 writes own zonfe+0x88 and rereads for threshold 10000. | Full admission/alternate path and actual game role remain unknown. |
| Additional KNIFE.Update candidate | ren+0xC >=30, reads duhp-linked field+0x40, persists zongfen, requests msui. | Primary mode/routing and exact field semantics not established, so do not fold into dz automatically. |
| TZ/other distinct modes | TZ.sheng writes own summary text, chu separately returns to menu; fenst/ZJ have other timer/failure/victory presentation. | No assumption these follow the same preference/scene consumer path. |

## 4. Compare two settlement policies with the same live ledger

The authored [snapshot model](../research-models/result_snapshot_contract.py) is an **evaluation contract**, not a patch. Eight cross-product histories and two independent controls explicitly supply trusted epoch/credit IDs, positive request/no-request acknowledgments, callback order and settlement authority. No such complete runtime authority is proved. It compares:

- **First admitted score:** retain the observed original faction snapshot and personal summary score at successful admission; later legitimate accounting still updates live score. It presents a consistent frozen result but changes stock post-wait persistence semantics.
- **Settled publication score:** retain the distinct observed outcome request, keep live accounting, capture the personal score and derive scene from **one snapshot at qualified publication**. This better preserves the observed stock delayed capture and avoids two independent live reads, but only with a defined publication boundary; no guarantee all outstanding work is done at five seconds.

With initial 9999 and one legitimate point after result admission but before publication, the first policy emits 9999/msui and second emits 10000/msui2; both retain every supplied legitimate score/credit in the live ledger, including further post-publication credit, and keep the published value stable. Duplicate result attempts, duplicate presentation or publication delivery and duplicate same-channel consumer requests are rejected within fixture authority. Explicit no-request evidence permits a new attempt; unknown pending/failed partial admission does not. A positive pre-admission late-credit control prevents a failed attempt's earlier counter state from becoming the winning snapshot. These tests do not supply real admission receipts, guarantee engine delivery, choose whether a new round/match actually begins, or authorize both reward channels; each model channel represents a hypothetical supported consumer, and actual selection is unresolved.

For the current project, **preserve stock scoring/credit, keep admission repair scoped, and study single consistent capture at publication** first. Never replace score semantics to prevent duplicates. Do not discard legitimate late callbacks, confuse kes store with actual admitted result coroutine, suppress a verified fallback after genuine no-request, or select a destination from a different value than persisted. Title/UI actor identity and reward requests require separate evidence. No change to spawn_dev's source experiments, no accepted production settlement policy.

[Authored comparison receipt](../evidence/receipts/RESULT_SNAPSHOT_CONTRACT.json). Reproduce (Python 3; Unicorn 2.1.4 for original consumer replay):
```sh
python3 -B research-models/result_summary_consumer.py /path/to/exact-owner-libil2cpp.so
python3 -B research-models/result_snapshot_contract.py
python3 -B research-models/scan_result_pref_consumers.py /path/to/exact-owner-libil2cpp.so /path/to/exact-script.json
```

No Android or source integration, gameplay change, APK build, actual reward update, player testing action, or vendor data redistribution.
