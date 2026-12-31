# Independent ARM host check of two gameplay candidate recipes

Pinned inputs: [health debit guard c342c3e](https://github.com/despairarc000/cfmobileoffline/tree/c342c3e10d576f370d0757e0d8d750069b3e9f3e), [timed-result respawn guard f3e94fe](https://github.com/despairarc000/cfmobileoffline/tree/f3e94fe119c63a3f72dfd44dc4bb66cc9f342f49), original native archive b2a9ec0 + exact native SHA, normal Phase 2 ecebf47 and stationary diagnostic 72b7b40. Nothing in the game was built, installed, changed or run here. The owner separately reports stationary bots on Android; that's not a test of either new guard.

**Mechanics:** the timed TD result method stores **1 at +0x9C (`kes`)**. The elimination latch at +0xB9 (`jiess`) is different. The retired bot's original coroutine requests destruction before invoking a side-specific individual respawn method. These two controls need independent tests: accepting the result screen is not the same as seeing the next bot.

Independent Unicorn 2.1.4 ARM/A32 runs at two load biases; separate oracle and field fixtures. Original full health receiver through its real return, exact original side-specific retirement argument/BL sites, and actual timed result-latch store. Game and Unity object state supplied, no real callbacks or frame timing. Register/flags/FPU/stack boundaries checked. Candidate rows validated against the exact original opcode digests and independent git-source hashes. Base and temporary diagnostic are different.

| Check | Observed |
|---|---|
| Spawn candidate | 1,008 ordinary/unsupported/latch-unknown control pairs kept the original branch and args; 16 exact ended-match pairs skipped the individual spawn call. 16 checks retained the old manager call when current manager differed. Four additional tests executed the original timed-end latch store then modeled a late retirement. |
| Health hit candidate in otherwise active, reviewed scope | 96 admitted duplicate-positive cases preserved health/attribution; 224 other cases matched the entire original receiver. 50 extra fallback cases (including malformed flags, unsupported modes, wrong handles/indices) and 12 stats-sentinel cases matched expectations. First lethal hit preserved; following hit cannot reassign its original fields in admitted fixtures. No actual score or reward handler ran here. |
| Composition | 16 two-hit → original-latch-supplied → respawn scenarios confirmed distinct decisions across both sides, before/after the modeled death latch and match end. Same-life data from first hit was carried into second; actor memory was modeled, not Unity runtime. |
| **Scope discrepancy in health candidate** | 12/12 supplied cases with `TD.kes` 1 (confirmed timed-end latch) or 2/255 (unrecognized encoding) still suppressed an otherwise eligible duplicate hit on health ≤0. The candidate's check of the separate elimination/cleanup flags does **not** establish an active timed match. This is a measured behavior of c342c3e; no effect on actual score, post-result presentation, or phone gameplay established. Don't claim that revision excludes ending matches. |
| Layout | Slot **capacities**, not just emitted lengths, are disjoint with normal Phase 2. Both new respawn rows overlap the declared stationary-specific capacity though actual stationary bytes end earlier. No portable drop-in composition with the unchanged stationary manifest. |

CLI, in a repo with the four historical commit objects and Python 3 + Unicorn 2.x:

```sh
python3 -B implementation/qa_candidates.py --elf /path/to/authorized/exact/libil2cpp.so
```

No network requests, no outputs except JSON, and no device/ADB access. Our independent run used the equivalent narrow, SHA-checked archive-window and exact-manifest input mode (`--input-stdin`). The full library CLI can read the original locally; the source repository does not ship it here. Counts in [candidates_receipt.json](candidates_receipt.json) are scenarios, not distinct bugs or instances encountered on the phone. Copied pointers are only evidence within the fixture; arbitrary stale native pointers, actual concurrency and exception/unwind safety are not established. Scopes and mechanics documented for later use; no further patching on this branch.
