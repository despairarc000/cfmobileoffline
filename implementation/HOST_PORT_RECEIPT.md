# Phase 4 portable C11 host reference receipt

Source basis: authored Python host reference and existing independent virtual trace, commit ad0c2739787edc590ba253e35f5e88003ee3a265. Scope: standalone original C11 policy for synthetic fictional cues only. No external game inputs, native game functions/SDK, APK or actual Android execution.

Reproduction (from this source directory):
```sh
cc -std=c11 -O2 -Wall -Wextra -Wpedantic -Werror phase4_policy.c test_phase4_policy.c -o phase4_fixture
./phase4_fixture
python3 -B compare_trace.py
./phase4_fixture --trace
```
Host: GCC Debian 14.2.0, x86_64, Python 3.12.16. Outputs:
```text
PASS 523 checks; sizeof policy=2728 port=168 snapshot=152 receipt=64
MATCH 21 offer events and 7 summary fields; synthetic fixture only
```
Two runs of the C trace produced the same SHA-256 `babaa6932a165c924edd5e505d06acbe59fd5ff863e4c4f517c7fd2b246b3300`. The comparison parses all 21 ordered offer events and all 7 agreed summary fields against the original Python trace; it is not an exhaustive parity proof. These include inspected-empty at 3000 ms, reveal at 3100 ms, first response at 3500 ms, 4 distinct episodes, 8 completed fixture actions, 45 samples of differing private truth and zero differences in paired observation-matched decision state.

Additional test groups exercise stale/malformed direct sight, observer and track identity, no-check expiry vs verified return, bounded failed destination and wrong floor completion, denied stock takeover, duplicate claimant, old target lifetime and retries, death with late quiet receipt and immutable slot, and route capacity. 523 counts assertions including individual fixture steps, not distinct independent situations.

A host sanitizer build with `-fsanitize=address,undefined -fno-sanitize-recover=all` passed the 523 checks with `ASAN_OPTIONS=detect_leaks=0`. Initial run could not complete LeakSanitizer because the environment uses tracing (LSan explicitly reported unsupported ptrace). The core contains no dynamic allocation; no leak-clean claim. The combined optimized executable with test fixture had 27,420 B text and 616 B data on this host. Fixed x86_64 policy+port storage is 2,896 B per actor (57,920 B for 20 independent pairs, excluding fixtures/adapter), not Android layout or memory/CPU performance. The arrays cap routes at 8, target-slot birth watermarks at 16, cue-memory/visits at 16, and per-goal retry records at 32; saturation conservatively declines unknown work. The recent-roam order is a deterministic rotor on supplied cues, not navigation.

Known differences from Python: source-only direct sight subset; omit coarse remote hints, personality, team and shared claim coordination. Tighter fixed capacities and one retry table; no exact equivalence outside the exercised fixtures. The caller must supply trusted stamps, route/surface grants, independent clock and receipts; no inference of pose, movement or actual ownership. Single serialized port per stable slot (no multithreading, no cross-slot native resource arbiter). No actual Unity, weapon operation, gameplay input, Android, APK, patching, actual game files or user device used. All cue labels and action effects are synthetic and symbolic. No claim of game realism, performance or deployability.

SHA-256 staged content:
- phase4_policy.c 74bd014b08a659003fcaf614032d15e0968a613d558f4b60c8117da57a89dcb2
- phase4_policy.h fba36d40f2d62401292bd31be33bf5683fdea3a8c23f730126776f5792e375ae
- test_phase4_policy.c 706c7b1071fb2daf86c5b607b37a48798cba57501997fb618dcd8fbc4563d50c
- compare_trace.py af767d9fa2a9a9ec39816d96c45d9d3acd2c0af9f40d77252087ba05fdc
- python_reference_trace.json caf75d20cab8a5b53d54170444fa2c4054eed247348dc2e26850f7a874481e96
