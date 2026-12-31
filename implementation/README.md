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
- test_closed_loop.py: 16 independent unittest methods, including a closed loop and paired hidden-route control.
- trace.json: deterministic fixture output from actual host execution.
- HOST_TEST_RECEIPT.md: exact scope, result, previous mistakes and known gaps.

The initial reference is intentionally small. Its cue keys are synthetic known surface identities, its single observed target identifier must be an opaque lifetime-aware identity in any eventual adapter, its owner scopes must be provided by an external authority, its simplified route and receipt fields are trusted fixture inputs, and there is no concurrent engine implementation. It does not establish movement, performance, fun, realism, or deployability in the game.
