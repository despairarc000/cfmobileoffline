# Phase 2 combined candidate verification

**Source-only; no actual native game binary transformed in cloud, APK built, installed or executed.** The owner-local candidate whole digest is still unknown until a permitted build. Owner original native SHA ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e; exact APK SHA 96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209, original native bytes 16,776,768. The previously reported owner 4 KiB page receipt and prior static layout evidence were verified separately. Main docs-only baseline d92326463cba8ea5de4882aaff5e0a1907dc014f.

## Fixed combined recipe

Expected candidate native size 16,785,408 (+8,640). Original prefix approved spans (file offset,length): (28,4), (44,2), (13731760,4), (13731864,4), (13734192,4). Every other original byte must match; old PT_LOAD/BSS/RELRO/GOT/EXIDX metadata preserved, no new import, no RWX, no protection changes. The relocated ten-entry PHDR table sits in the new RX page. New RX row (1,16777216,17305600,17305600,4096,4096,5,4096); new RW row (1,16781312,17321984,17321984,4096,4096,6,4096). Each component occupies an independent 512-byte slot; all unused append bytes and RW private state zero.

|Component|RX relative slot|Original authored bytes|SHA-256|
|---|---:|---:|---|
|Observer|512|144|093c147348ca24ff47dec4a8e671d4f410fbff4f7d805f5888117fbd2aff9405|
|Death gate|1024|412|cb3608f57b601b00e2192a5bf6e102e065b7399f2f691cd785bdbd15e6387f78|
|Stale guard|1536|380|ca58dafba70a4011753997a49b5efc805612026e7bae45639f2a36d9dc797593|

Expected original word and authored replacement branch hashes, external target order and instruction extents are fixed in manifest. Independent Capstone decode of the actual authored components within instruction extent: 29 observer instructions, 103 death gate instructions, 91 stale guard instructions (16 trailing authored PIC literals excluded). Exact ordered external A32 branch edges 2/3/2 verified; no unapproved direct or indirect branch. Guard store-like instructions were stack pushes only, observer only stack plus its private one-shot flag. This is a static check, not live memory safety evidence.

Death source [9978617](https://github.com/despairarc000/cfmobileoffline/tree/9978617d247a5912459c4d8c60d1eb2b6ca8187e), exact author manifest `implementation/death_gate_manifest.json`. Strict `stt.sa=1`, non-elimination matching ownership only; no earlier immature 216-byte component included. **30,960 encoded comparisons**: 15,480 already admitted identical; 216 eligible skipped-dead redirects; 15,264 skipped unchanged. Original movement stop, scoring, retirement, animation unchanged except the eligible callback can reach its existing death-stop block. No claimed live object lifetime proof.

Stale source [6819fd7](https://github.com/despairarc000/cfmobileoffline/tree/6819fd7618b504d13d5f65855fed5f51176594e7), exact author manifest `implementation/stale-guard-manifest.json`. Narrow sa1, non-elimination, state1, both sight flags clear, verified living bot and matching ownership/current TD, no cleanup flags. **9,888 encoded pairs**: 24 intended new missing-contact declines; 9,864 preserved; all 8 independently due reloads retained; 4 phantom-triggered zero-ammo reloads not newly manufactured; 1,824 exact ABI comparisons. Existing pending actions, retained aim, broader perception and state recovery not solved. Neither guard writes new game fields directly or calls a new native gameplay routine; both forward into original behavior paths.

## Integrated test receipt

- Prior diagnostic transformer regression: **22/22 passed** unchanged.
- Combined synthetic regular/refusal suite: **16/16 passed**, including all three entry hashes, exact five-prefix allowlist, all three component slots and zero padding, malformed/overlapping slots, missing component, altered guard branches/condition/link/indirect branch, altered old/prefix/append/EXIDX/RELRO/import, patched output tampering, exact manifest, wrong input and no overwrite.
- Unique diagnostic marker rebuilt and rerun in actual ARM host placement fixture: **1,024/1,024 passed**, both ARM/Thumb mock targets, errors, recursion and failed atomic reservation; two deliberate unresolved mock GOT faults (not a forwarding fallback).
- Separate integrated all-three-slots placement fixture: **1,024/1,024 passed**, actual assembled marker and synthetic continuation unchanged, other authored guard bytes mapped and remained unchanged, same two unresolved GOT fault controls. This does not execute both guards simultaneously in a real Unity game. Separate authored guard host tests above are the behavioral evidence.
- Previous 2,844 original-body ideal observer pairs and 6,144 original synthetic ABI pairs remain distinct evidence, not integrated device results.

Sources tested/staged exactly:
- transform_phase2_elf.py SHA256 7327a1f545118ee981faa53fdd054747e3463a88cf21d9367b4f23fe53285773
- manifest.json SHA256 258166d57ae5f35f4dd4bfc3dbdf9d33885720730b6ee4675268fafc72090eeb
- test_transform_phase2_elf.py SHA256 6373d9a4b18729e4167835c0c03c566bc4f981ed648c43b4796ebb7afba9e95d
- placement_host_fixture.py SHA256 bbb6796f5bc10efe8c6444bc2a36bc8bd1dc81d2d191369c0169dd7db501c747
- combined_slots_host_fixture.py SHA256 b1dff2b4d2ec8d93d24c2d456ccfb75dd50df3e072ea1ff5d612e832c3e176f8
- observer_phase2.s SHA256 d1fa1c346dadb0860e59c1ff01bc14f043db4a88e985823c843277fc20b49a03

Pending owner-local exact input/output receipt, APK normal signing/alignment/entry readback, resolved real Android logger and permitted local observation, runtime/gameplay and rollback. Original EXIDX (48,929 nondecreasing starts with nine equal starts, terminal CANTUNWIND) unchanged; new unwind coverage absent, so possible truncated backtraces or failed unwind through new frames. Experimental-only controlled validation; no production or actual Android claim.
