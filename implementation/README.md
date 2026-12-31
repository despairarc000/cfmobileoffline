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


## Observation consumer bridge (host-only extension)
Read HOST_BRIDGE_RECEIPT.md for contract and fixture evidence. The version-1 112-byte wire supplies only scoped identity/time/result, exact observed target lifetime, and a verified cue/surface plus bounded quantized sample for an accepted direct observation. All nonpositive records have zero coordinates; the C bridge discards the positive sample after validation and passes only symbolic cue and life to the original policy. No raw pointers. The 85aa953 passive Adapter remains a separate authored dependency; no game/native files are needed. Place the authorized **source file** `original_scan_adapter.js` from that exact commit at a local path, then from `implementation/`:
```sh
cc -std=c11 -O2 -Wall -Wextra -Wpedantic -Werror phase4_policy.c phase4_observation_bridge.c test_phase4_observation_bridge.c -o bridge_fixture
node producer_fixture.js /authorized/local/original_scan_adapter.js --trace >shown.bin
node producer_fixture.js /authorized/local/original_scan_adapter.js --hidden >hidden.bin
node producer_fixture.js /authorized/local/original_scan_adapter.js --mixed >mixed.bin
node producer_fixture.js /authorized/local/original_scan_adapter.js --encoder-tests
./bridge_fixture --tests shown.bin hidden.bin mixed.bin
python3 -B compare_bridge.py
```
The original adapter's synthetic trace classifier is exercised, not vendor instructions. Node uses fake fixture identities/coordinates; the actual passive native producer, source authenticity, route connectivity, engine actuator ownership and device execution are **unverified**. Keep generated fixture streams and executables out of Git.


## ARM32 freestanding reference validation
See [ARM32 fixture](arm32_fixture/README.md) and [CPU-emulated evidence](arm32_fixture/HOST_ARM32_RECEIPT.md). The same host-source policy and bridge compiled to actual standalone A32 objects; the original synthetic observation trace reproduced under Unicorn ARM32. This is **not actual Unity linkage or Android runtime**. No original game file or compiled ARM binary is included.
