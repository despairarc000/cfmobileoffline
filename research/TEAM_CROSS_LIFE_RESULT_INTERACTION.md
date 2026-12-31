# Two lifetimes, one result admission: cross-actor interaction regression

**Host-only evidence.** No game build, deployment or source patch. The existing timed-credit guard and narrow timed replacement guard operate on different callbacks. This experiment tests whether their decisions remain independent when two actors share the same TD and ledger objects, and what the original game code still does after the result-admission flag. We deliberately do not alter the original score, movement controller, result method, destruction ordering or engine lifecycle.

Sources: [credit replay ce7f5e5](https://github.com/despairarc000/cfmobileoffline/tree/ce7f5e52fa24a672ea4ba8d337bdc959c380f8c9), [guard/harness a9d7a33](https://github.com/despairarc000/cfmobileoffline/tree/a9d7a338c69d4471f87d43f19c52a60f889b08f2/implementation), [retirement replay e99c99b](https://github.com/despairarc000/cfmobileoffline/blob/e99c99b951c5e6604801d8547e553e1cd7a38796/implementation/replay_full_retirement.py), [replacement manifest f3e94fe](https://github.com/despairarc000/cfmobileoffline/blob/f3e94fe119c63a3f72dfd44dc4bb66cc9f342f49/implementation/spawn_manifest.json). Read bounded exact archival native windows from owner's project tree `b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f` (matching blob `2401fc1c29241fdfddc91938141e3197adf004a2`). Seven individual window digests and the original hit site/manifest entry digests validated; this run did not fetch or rehash the whole stored binary. Standalone CLI requires correct complete owner native hash. No original bytes embedded or output.

## Shared emulator and chronology

One emulator, one TD, two distinct HP/hitbox/controller/iterator/presentation object sets, one shared credit array and one shared deaths array. Both actors receive original lethal hit (body), then late head hit, an original odd/even-frame death-update sequence, complete original retirement initial and resume entries, and duplicate terminal/update deliveries. Distinct supplied attacker IDs select the original statistic slots. Delayed retirement and result admission are deliberately ordered; exact original two-instruction result latch store is executed, not the complete result method. Both model sides are assigned in turn to actor A. Engine lookups, waits, animation/presentation requests, Destroy and replacement are mocked; no actual new actor is instantiated. All memory for the other actor's HP, box, iterator, controller and presentation page prefix is checked after each hit/death/iterator callback. The movement guard itself is not evaluated here.

48 histories: 3 chronologies × 2 bases × 2 actor-side assignments × 4 arrangements (neither guard, credit only, replacement only, both present **in the emulator only**). Across 24 paired comparisons, enabling the replacement guard changed only late individual replacement requests. Exactly two pre-yield deaths/valid ledger entries and two original Destroy requests occur in each tested history, without repeats or changes to the other actor in the monitored component ranges. The separate combined host experiment is not a deployable composition/layout proof.

| Sequence | Running actor A retirement | Actor B timing | Replacement guard request count | Credit guard outcome |
|---|---|---|---|---|
| Split resumes | Before latch | Death publication before latch, resume after | 1 (A), stock 2 | Original first attribution for A and B |
| Result before later repeat | After latch | Repeat and death publication after latch | 0, stock 2 | A first attribution; B stock last attribution |
| Delayed death publication | Before latch | Repeat before latch, death publication and resume after | 1 (A), stock 2 | Both first attributions; B still posts after latch |

**Important residual behavior:** in the two latter scenarios all 32 histories awarded actor B's death after the exact result-admission flag was set, regardless of guard combination. Original `AIHP.Update` and the pre-yield retirement continue score/credit without testing this latch. In the explicit delayed-publication scenario, total team points went from 1 at the latch to 2 afterward. This is conditional original-code evidence under delivered callbacks, **not evidence that the rendered final score really changes late on Android**. A result UI could be a snapshot; actual scheduling and presentation remain unknown. Our guards are scoped and preserve this behavior intentionally. Do not infer that blocking replacement freezes final scoring or resolves the entire death/spawn issue.

The death credit alone changes the head/body award and selected attacker row as expected from the moment of the late hit: pre-latch qualifying repeats preserve first credit; post-latch uses stock. The replacement guard alone changes only the late replacement request, without changing score, ledger, Destroy or terminal iterator behavior. No actor is called dead/removed based on a mock Destroy completion; there is no actual engine removal.

[Machine-readable test receipt](../evidence/receipts/TEAM_CROSS_LIFE_RESULT_INTERACTION.json) and [host replay](../research-models/team_cross_life_result.py).
Reproduction (Python with assertions enabled, original prior fixtures, Unicorn 2.1.4, Keystone 0.9.2, Capstone 5.0.6; no phone test):
```sh
python3 -B research-models/team_cross_life_result.py /path/to/exact-native /path/to/pinned/spawn_manifest.json /path/to/a9d7a338/implementation /path/to/e99c99b/implementation/replay_full_retirement.py
```

## Separate authored adaptive callable check

The public C fixture [ownership_post_rebind.c](../research-models/ownership_post_rebind.c) reuses the exact [b45e61b8](https://github.com/despairarc000/cfmobileoffline/tree/b45e61b8da790db3206b4b760e153f3a2fc5cc0f/implementation) host ownership matrix helpers, but exercises an additional sequence: drain an old running lease (with and without explicit end), bind new life/epoch, release old lease, issue and acknowledge a fresh lease, then deliver all five old receipt kinds through each applicable public endpoint with the old or new owner. Also deliver stale End/Stock. This is distinct from delivering the old completion while the port is still draining.

Both optimized C11 and UBSan runs rejected all 30 old receipt operations and 4 stale End/Stock requests, preserved both supplied owner states byte-for-byte and passed both valid current completion controls. Exact remote source matched the local compiled input. No original or production actor-registration code involved. To repeat using a checkout of that pinned source:
```sh
P=/path/to/b45e61b/implementation
cc -std=c11 -O2 -Wall -Wextra -Werror -pedantic -I "$P" "$P/phase4_policy.c" "$P/phase4_observation_bridge.c" "$P/phase4_callable_abi.c" research-models/ownership_post_rebind.c -o /tmp/rebind-check
/tmp/rebind-check
```
For UBSan add `-fsanitize=undefined -fno-sanitize-recover=undefined`. No change to adaptive source or eligibility. Local test and source pinned separately for future regression.
