# E4: team sensor freshness — standalone native C contract

Date: 2026-10-24. Branch: `work/hourly-native-development-2026-10-24`. **Implemented and host-tested as a standalone C module; NOT linked into the game, NOT an IL2CPP hook, NOT an APK patch, and NOT Android-accepted.** E3 binary/spec/native SHA are unchanged. The module is a candidate building block for a later, separately guarded native experiment.

## Source evidence and problem

Original APK SHA-256: `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`.
Original ARM32 native SHA-256: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`.
Original metadata SHA-256: `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`.

Provenance: [team perception/async audit](../findings/TEAM_PERCEPTION_AND_ASYNC_OWNERS.md), [original ARM excerpts](../evidence/extracts/TEAM_PERCEPTION_LIFECYCLE_ARM.txt), [32 original-instruction replay cases](TEAM_PERCEPTION_LIFECYCLE_REPLAY.json), and [team controller routing](../findings/OFFLINE_AI_CONTROLLER_ROUTING.md). The recovered `fdis` fields are `sde +0xC`, `bls +0x14`, `se +0x1C`, `pl +0x1D`; the GRais reference to `fdis` is `+0x4C`. `fdis.Updates` is at `0x9FD778` and `fdis.cha` at `0x9FD8D0` in the pinned original native. **Confirmed-static + original ARM host replay:** an empty enemy array can leave prior `se/pl/sde` untouched; E3 currently treats those cached flags as visibility. This is a known E3 correctness risk, not confirmed gameplay exploitation.

## Implemented native contract (proposed future integration)

- `implementation/native/team_sensor_freshness_e4.h` and `.c` implement an allocation-free C state machine with no Unity, IL2CPP, libc, heap, managed pointers, or global bot table dependencies.
- The caller must supply a **completed sensor-scan event**, monotonically ordered scan sequence, explicit per-spawn/match generation, current scan count, current-scan acceptance, valid target identity, eligibility, sample timestamp and **captured position at acceptance**. Cached `fdis.se/pl` or a nonnull `sde` are **not sufficient** to set `accepted_this_scan`.
- A consumed empty/failed scan clears `visible_at_sample` even if cached original flags remain set. Replayed/out-of-order scans, mismatched generations, reversed time, nonfinite/out-of-range coordinates, dead targets, zero target IDs and contradictory `se/pl` fail closed. Sequence ordering supports unsigned rollover within a half-range.
- Queries distinguish `CF_TEAM_VISIBLE_SNAPSHOT`, `CF_TEAM_LAST_KNOWN`, and `CF_TEAM_NO_TARGET`. Both positive modes return **copied sampled coordinates**, never a live transform. The caller must not use last-known memory to aim/fire at a hidden target. Memory expires; visible freshness expires sooner. The 0.45s visible and 2.0s memory values used in the host harness are **test parameters, not tuned mobile gameplay values**.
- Explicit `cf_team_sensor_reset` is required for each bot spawn/replacement, new match, or mode exit. A new epoch prevents stale callbacks from prior instances from reviving memory. Independent instances have independent state; this component does not allocate or manage the eventual native per-bot table.

## Host verification executed on 2026-10-24

1. `python3 -m unittest discover -s implementation/tests -p 'test_team_sensor_freshness_e4.py' -v`: **2/2 PASS**. The wrapper compiles and executes the native C harness with `cc -std=c11 -O2 -Wall -Wextra -Werror -pedantic`; it also compiles the policy to an **ARM32 little-endian ELF relocatable object** with `clang --target=armv7-none-eabi -march=armv7-a -marm -mfloat-abi=softfp -ffreestanding -fno-builtin -O2 -Wall -Wextra -Werror`.
2. Native C harness covers empty arrays with stale flags, stale acceptance despite nonempty arrays, no live-target reuse, memory expiry, acquisition/reacquisition, target death, bad positions, duplicate/out-of-order sequences, clock reversal, wrong epoch, respawn reset, independent bot states, rollover, and invalid inputs.
3. Additional local `cc -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer` build/run: **PASS**, no sanitizer findings observed.

Source file SHA-256 for reproduction:
- `team_sensor_freshness_e4.c`: `8828d89f35e925d06a86660adbb4e5d9083f930cfd7c9bc9f652f0886111b81a`
- `team_sensor_freshness_e4.h`: `a256e694c153db1406ac788d4d8e8c2b66af65ac9f04f750b35d3df68ae0efcf`
- `test_team_sensor_freshness_e4.c`: `7168ab45a3bc6bdd1e54dad236b127946e948c861ff9535ae821cf274f934679`
- `test_team_sensor_freshness_e4.py`: `1740ff3a563c46c91e1c5a744955b0a7629f7a5cba6c25471a7cfae51d9b87f0`

**Verification boundary:** These tests exercise C logic and ARM compilation only. They do not execute this component as ARM instructions, exercise IL2CPP/Unity, verify hook ABI or Android loader behavior, establish runtime fdis scan events, or validate any new signed APK. Existing E3's exact-byte patch spec remains unchanged and reproducible.

## Critical integration gate / falsifier

The original `fdis` stores cached results but does **not** expose a proven monotonically numbered completed scan or a durable accepted-this-scan event. A future E4 hook must be mapped at the **actual original acceptance and completion paths**, not synthesized by reading `se/pl` after `cha`. It must distinguish empty-array exits, normal misses, player acceptance inside the enemy loop, and repeated callbacks. Confirm whether an event can be captured without additional managed allocations or unsafe cross-thread assumptions. The mapped integration must preserve the original fdis/GRais/cess owners, per-bot lifecycle and all displaced ARM instructions.

Before any APK-writing change: identify exact RVA/expected bytes and AAPCS/VFP/stack contract; prove event capture with original-byte ARM replay and mocked Unity boundaries; implement build-pinned guarded patch/rollback and deterministic source reproduction; test multiple bots, respawn, match exit and sensor delay. If no safe acceptance seam exists, reject the approach or choose a read-only diagnostic. Do not alter E3's existing pinned spec by editing its C source without regenerating the exact compiled payload, guards and expected SHA. Then request **separate complete signed APK phone testing** to establish gameplay behavior. Do not auto-merge to `main`.

Rollback of this host-only change: remove the four new E4 code/test files and this documentation/route; no original APK or E3 binary was touched.

## 2026-10-24 original ARM seam refinement

A separate [read-only hash-pinned audit](TEAM_FDIS_E4_SEAMS.md) now maps three original `fdis.cha` return-path candidates: `0x9FDA34` no acceptance (including empty), `0x9FDA70` accepted bot, and `0x9FDA84` accepted player. It also verifies `fdis.Updates` tail-calls `cha`. This narrows the `accepted_this_scan` event problem **statically**, without relying on cached flags. It does **not** supply the sampled target position, per-instance epoch, sequence, monotonic timestamp, hook ABI, installed-build/controller identity or phone acceptance. The next gate is original-ELF ARM replay of these exits with mock Unity calls; do not patch E3 or present this as an E4 game integration.

## E4 explicit target invalidation host contract — 2026-10-25

**Change / confidence:** Implemented native C policy and host-verified; **no runtime owner callback or native game integration**. `cf_team_sensor_invalidate(state, epoch, expected_sequence, target_id)` now clears copied last-known target memory only when a separate **owner-confirmed** death/despawn/cancellation event matches the current nonzero bot generation, most recent completed-scan sequence, and currently memorized target identity. It preserves `last_sequence` and `last_sample_at` so an old completed scan cannot revive memory. An empty/missed scan or `target_alive=0` in a failed scan is **not** sufficient to infer target death: last-known memory still follows its original expiry policy. Caller must not pass raw managed pointers as target IDs; a stable per-generation identity and a mapped authoritative event are still unresolved.

**Evidence / provenance:** The original `fdis.cha` empty-array path can retain stale `se/pl/sde` (original ARM replay described above). TD/`GRais` respawn and death callback ownership remain **unverified**. This new API is an isolated host policy; it does not establish those events. Exact immutable original build identities remain APK `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`, native `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`, metadata `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`.

**Actual local verification:** New C harness `implementation/tests/test_team_sensor_invalidation_e4.c` executed via `test_team_sensor_invalidation_e4.py`: **1/1 PASS** with strict C11 compiler warnings. Separate AddressSanitizer+UBSan host build/run **PASS**. Freestanding `clang --target=armv7-none-eabi -march=armv7-a -marm -mfloat-abi=softfp` compilation **PASS**, producing a little-endian ARM32 ELF relocatable object. Local files were verified to have the exact Git blob SHA-1 values published on the branch: header `9fc58f9839a0577e2bdd8e01ba6e71bf60cc5372`, C source `ab8861c1cc3be18e90464c2479f74a57e7491093`, C harness `2265f9827c6ea3e1218f730d5091e6d1fe547dd7`, Python wrapper `d6f978709939a7299de8d8a827fbbcb07729393b`. This validates the exact pushed source for this bounded harness, **not** original-ELF execution or Android gameplay. Existing E4 Capstone/original-init-root checks remain blocked by GitHub Actions pre-runner failure and missing local Capstone/original native.

**Falsifiers and next task:** Prove from exact original TD/`GRais` and `fdis` ARM/metadata which owner can signal confirmed target death/despawn, what identity is stable through respawn, and whether its callback can carry a completed-scan generation/sequence without stale cross-owner delivery. Until that proof, never wire this API into a hook or treat it as a live game fix. Host acceptance requires wrong-epoch, stale-sequence, wrong-target, repeat, reset, two-bot isolation and valid invalidation tests (covered synthetically); runtime acceptance requires separately signed full APK and explicit on-phone Shanxi testing. Rollback: revert the C/header/test/CI and this documentation; original evidence and E3 patch bytes unchanged.

**Full host-wrapper follow-up (2026-10-25):** Reconstructed the unchanged original C harness and Python wrapper from the exact GitHub blobs (SHA-1 `e75d5a1237dca90af06c60bf7bb8c3e255274c96` and `9ac7df15f6bd6ac56fc2d655a4ef3a10a7088b0a`), alongside the new branch-pushed native source/tests (blob hashes above). Ran the same CI command locally: `python -m unittest discover -s implementation/tests -p 'test_team_sensor_*e4.py' -v` — **3/3 PASS**, comprising the existing C policy harness, freestanding ARM32 compilation, and new invalidation C harness. This is exact-source local host verification only, not a GitHub Actions run, original-ELF replay, signed APK or phone test.
