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
- test_closed_loop.py: 32 unittest methods (16 initial scenarios, 13 independent red-team regressions, 3 retry-liveness and ownership regressions), including a closed loop and paired hidden-route control.
- trace.json: deterministic fixture output from actual host execution.
- HOST_TEST_RECEIPT.md: historical initial result and limitations at 32fa7e2.
- HOST_REDTEAM_RECEIPT.md: independent counterexamples and the 29-test result at 99bde8b.
- HOST_LIVENESS_RECEIPT.md: follow-up retry-liveness counterexample, repair and current 32-test result.

The initial reference is intentionally small. Its cue keys are synthetic known surface identities, its observed target and observer explicitly require distinct externally supplied lifetime-aware stamps, its executor grants only a single registered claimant per externally provided owner scope, its simplified route and receipt fields are trusted fixture inputs, and there is no concurrent engine implementation. It does not establish movement, performance, fun, realism, or deployability in the game.
