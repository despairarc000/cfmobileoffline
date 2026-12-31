# One-actor closed-loop reference, host only

Python 3.10+; tested using Python 3.12.16 on the Dot cloud CPU. No external dependencies, APK, engine data, Android, device, or network. No real-world tactical implementation; cue names, route grants, timings and output effects are invented symbols for a game-system fixture.

From the repo root:
```sh
python3 -B implementation/test_closed_loop.py
python3 -B implementation/test_closed_loop.py --trace
```

The test executable instantiates the original model and a virtual fixture owner. The policy never receives the fixture's hidden cue or position. Motion is simulated separately by the fixture, which sends acceptance, cumulative route-relative progress and completion/quiescence receipts. This is not Unity navigation or an Android test. `respond` is an abstract intent, not a gameplay or weapon operation.

## Files
- closed_loop_bot.py: immutable inputs, belief, one-intent selector, sole serialized executor and lifetime-qualified lease.
- test_closed_loop.py: 36 unittest methods (16 initial scenarios, 13 independent red-team regressions, 3 retry-liveness regressions, 4 death-lifecycle regressions), including a closed loop and paired hidden-route control.
- trace.json: deterministic fixture output from actual host execution.
- HOST_TEST_RECEIPT.md: historical initial result and limitations at 32fa7e2.
- HOST_REDTEAM_RECEIPT.md: independent counterexamples and the 29-test result at 99bde8b.
- HOST_LIVENESS_RECEIPT.md: follow-up retry-liveness counterexample and the 32-test result at 2bfe2f4.
- HOST_DEATH_RECEIPT.md: death-lifecycle counterexamples, clock and ownership repair, and the current 36-test result.

The initial reference is intentionally small. Its cue keys are synthetic known surface identities, its observed target and observer explicitly require distinct externally supplied lifetime-aware stamps, its executor grants only a single registered claimant per externally provided owner scope, its simplified route and receipt fields are trusted fixture inputs, and there is no concurrent engine implementation. It does not establish movement, performance, fun, realism, or deployability in the game.

## Host receipt routing after death
Keep one executor object for an immutable scene/round/actor-slot identity. Controllers may be replaced within that slot; the executor, its timestamp and outstanding lease survive. A trusted external fixture dispatcher advances `executor.advance(now_ms)` before submitting independently stamped `executor.receipt(receipt)`, including after the policy has died. The receipt cannot establish its own current time. A matching quiet receipt may release a drained lease without restoring the deceased policy or granting another owner control early. Cross-slot/match rebinds are refused. A real multi-slot resource registry has not been implemented; never infer shared physical resource reclamation from this model.
