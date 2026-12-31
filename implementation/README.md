# Original synthetic ARM32 observer fixture

This is **not** a game-native patch, game device tool, or APK builder. All addresses are synthetic. The program assembles its own isolated stack-preserving procedure in memory and executes it in Unicorn. Nothing is applied to a game. The continuation is an authored synthetic return after the decoded entry-frame semantics.

Reproduce on a supported Python 3 environment:

```sh
python -m pip install -r implementation/requirements.txt
python -B implementation/observer_host.py
```

The full factorial has 6,144 pairs, each including a baseline and an observer execution. Case labels distinguish no error, logger-return error, reentrant synthetic call, and forced exclusive reservation failure. A return error is a mocked result rather than Android logger execution. The one-shot marker is set before attempting the mock log; a failed log still forwards, and a forced failed reservation leaves no marker or log. Nonzero marker states suppress logging. The synthetic observer restores represented registers/flags and original stack-frame semantics, including the external mock clobbers. The architecture does not establish an actual runtime one-shot output or thread safety on Android.

The preceding 2,844 original-method ideal observer pairs were a different experiment: original method interpretation with an ideal restoration transform, not the compiled wrapper. These two experiments must not be combined into a fictional end-to-end game run.

Read VERIFICATION.md and TECHNICAL_PLAN.md for evidence limits and stop gates.
