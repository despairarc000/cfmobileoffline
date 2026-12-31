# Portable C11 host cue policy

This is an independent source-level Phase 4 prework branch, not a game build. It covers a narrow direct-observation single-actor subset of the earlier authored Python reference. No Unity, Android, actual game actions, assets or original code.

From a standard C11 host environment, run:
```sh
cd implementation
cc -std=c11 -O2 -Wall -Wextra -Wpedantic -Werror phase4_policy.c test_phase4_policy.c -o phase4_fixture
./phase4_fixture
python3 -B compare_trace.py
```

Read HOST_PORT_RECEIPT.md for results, exact provenance, fixture comparison, sanitizer caveat, fixed memory sizes and known limitations. Source only; do not commit executables.

API: externally stamped scope and observation; bounded route list with floor/surface identity; one independent serialized port per actor slot; input snapshot and symbolic offered intent; independent timestamped receipts for acceptance, progress, completion, and verified quiet. Adapter must be authoritative and keep the port's clock alive through controller death. No sharing one physical resource via independently created ports without external proof of release. Remote reports/hints, team, personality, real motion and actual adapter are not implemented.
