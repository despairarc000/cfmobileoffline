# Keep successful moves from blocking the next route

**Verified on x86-64 and emulated ARM32 with synthetic inputs.** The Phase 4 C policy stopped selecting new routes after 32 different successful moves. It also ignored a fresh sighting and could not offer urgent recovery in the same session. The revised policy offered all 256 requested moves in a run with one new destination per second. This test measures choices. It cannot show whether a bot actually moved or why an existing Android bot stalls.

## What changed

Both roaming and inspecting a remembered location use a 600 ms cooldown after a successful completion. The fixed table also tracks real failures. Before this change, a successful move kept its record indefinitely. Once all 32 records were occupied, the policy could still choose a previously recorded destination but declined unfamiliar ones.

[The policy](phase4_policy.c) now checks the 32 records after validating the owner and clock, before ranking goals. It frees expired movement records only when they carry zero failures. A success after a failure keeps the failure history. The two-failure limit, the 400 ms retry delay and the requirement for an explicit quiet release remain in force. When all entries still represent live cooldowns or actual failures, the policy continues to decline unfamiliar goals. The policy has the same fixed storage and interface.

## Compared through the public C entry

[The test](test_route_cooldowns.c) supplies a fresh route and synthetic observation per step. The long run immediately acknowledges each offered action and reports quiet completion. Two positive observations of the same target follow, 220 ms apart, then one urgent request.

| Event | [Previous policy](https://github.com/despairarc000/cfmobileoffline/tree/b45e61b8da790db3206b4b760e153f3a2fc5cc0f/implementation) | This branch |
|---|---|---|
| Roam offers on 256 distinct routes | 32, followed by 224 observations | 256 |
| First positive sighting, then the second | Observe, observe | Notice, respond |
| Urgent recovery | No offer | Recover |
| New route with 32 active cooldowns at 599 ms | Observe | Observe |
| Same request at the first expiry, 600 ms | Observe | Roam |
| Unknown route with 32 real failure records | Observe | Observe |

The suite also checks a completed inspection alongside 31 failures, different surfaces sharing one destination ID, and a completed command that still awaits quiet release. Nine request intervals from 1 to 601 ms exercise 2,048 distinct destinations each. These 18,432 steps per version include bursts where every slot is legitimately busy. The expected result for a full table is a wait until a slot actually expires. These intervals are synthetic stress inputs.

## Reproduce

From this directory with a C11 compiler, run the following in a temporary build directory created by the shell.

```sh
set -eu
out=$(mktemp -d)
cc -std=c11 -O2 -Wall -Wextra -Werror -pedantic phase4_*.c test_route_cooldowns.c -o "$out/routes"
"$out/routes"
```

For comparison, set `OLD` to the implementation directory of the linked previous policy. The headers match. The baseline flag asserts the old failure pattern and is only for the old source.

```sh
cc -std=c11 -O2 -Wall -Wextra -Werror -pedantic "$OLD"/phase4_*.c test_route_cooldowns.c -o "$out/before"
"$out/before" --baseline
```

## ARM32 route replay

The [replay tool](verify_route_arm.py) builds an independent ARMv7 A32 caller and a position-independent C policy. It runs the same synthetic route tests as the host, twice per version at load addresses `0x900000` and `0x1400000`. Each run compares every decision with that version's x86-64 result. The control and the fix are expected to differ from each other on route 33.

| Source | Calls per ARM run | Steps per ARM run | SHA-256 of the host and matching ARM traces |
|---|---:|---:|---|
| Previous ownership policy | 56,593 | 18,824 | `1c8cce239519e4a54d544ee9fe281486c35673ba614893208bc7079f75c208a7` |
| [Route fix](https://github.com/despairarc000/cfmobileoffline/tree/098e592e8e4ab6664f81871a4005eaf21cd8c837/implementation) | 56,595 | 18,824 | `40524d2750f022c7d884944e931146c88e850d70d92f00fe1bb0eafed3023186` |

Each trace contains a 16-byte header followed by 40 bytes per step. Fields cover time, action or no offer, destination and surface, command serial, evidence time and encounter. The caller checks the actor and issue time directly. The runner checks the entry point, A32 dispatcher count, stack alignment at entry, final stack and saved registers, output guards and byte equality. It rejects unresolved relocations and loads the policy read-only and executable. It builds all outputs in temporary storage.

### Late callbacks on the same bot

The last ten steps add two histories. An old command finishes without confirming release. At 600 ms, expiry alone cannot start another command. After explicit release the bot requests the same destination in one history and a different one in the other. The actor, lifetime and control epoch stay fixed.

We replayed five old events through both the port and policy, while the next command was pending, running and awaiting release. Both versions ignored all 60 stale events per run. The new command still accepted its own acknowledgment, progress, completion and release. Removing the serial comparison in a temporary C copy made the test fail. A separate negative control altered the expected action at step 33 and the verifier located that exact mismatch.

These checks require an accurately stamped command serial. They cannot establish whether a Unity callback carries the right identity, whether a waypoint wait actually ended, or whether the character moved.

### Reproduce on Linux

Use a C11 compiler and Python 3.12. In a virtual environment install the tested dependencies once. An existing Zig 0.14.1 executable can be supplied with `--zig` instead of installing its Python wheel.

```sh
python3 -m pip install ziglang==0.14.1 unicorn==2.1.4 pyelftools==0.32
python3 -B verify_route_arm.py
```

To repeat both versions, run `python3 -B verify_route_arm.py --baseline "$OLD"` using the previous implementation directory described above. The runner checks the control's policy hash and requires identical headers, observation bridge and dispatcher. The [previous ARM fixture](https://github.com/despairarc000/cfmobileoffline/tree/db49695aae299bf1b010af906fdc54944b93953d/implementation) supplied the freestanding byte helpers, header and export list under `arm/`. The caller link script names the route entry explicitly.

### Separate archived checks

The [ownership and single-bot runner](https://github.com/despairarc000/cfmobileoffline/blob/b45e61b8da790db3206b4b760e153f3a2fc5cc0f/implementation/verify_scope_arm.py) also passed with the six C source and header files from this branch. At each address, all 553 ownership assertions passed. The separate legacy scenario preserved 820 calls, 21 offers, seven summary values and identical output at both addresses. Its observed stack depth was 808 bytes. That workload does not establish a maximum or predict phone frame time.

## Verification and rollback

- The six authored C and header files come from [b45e61b](https://github.com/despairarc000/cfmobileoffline/tree/b45e61b8da790db3206b4b760e153f3a2fc5cc0f/implementation). Only `phase4_policy.c` changed. Its SHA-256 moved from `8bec38bb565814904af8bc476eb84649dbb9b2ecb17c68336ab4acb66af161be` to `4aa4c79019035617c11631826cc2da96056871d6b933488c7a84df55916c5681`. Use the previous revision to roll back this experiment.
- On x86-64 GCC 14.2, the comparison passed with optimization, UBSan, and ASan plus UBSan with leak checking disabled. Five temporary variants failed the new test as intended. They expired records too late, expired them early, erased real failures, or skipped either inspection or roaming.
- The previous policy's ownership fixture passed 553 assertions under optimization and UBSan. Removing each scope field broke 28 histories. The [post-rebind check](https://github.com/despairarc000/cfmobileoffline/blob/5bf56105630b6e6437a3a7e939da15ef2b4922b7/research-models/ownership_post_rebind.c) rejected 30 stale receipts and four stale end or stock requests, with two positive controls.
- The [portable tests](https://github.com/despairarc000/cfmobileoffline/tree/1f4e55a6f7cfa54cbb09e2377a1095c32b2c813d/implementation) passed 523 policy and 890 observation checks using the [authored scan adapter](https://github.com/despairarc000/cfmobileoffline/blob/85aa953556762cf33417d4913d96534dd9d6ff00/implementation/original_scan_adapter.js). Both paths matched the 21 reference offers and seven summary fields. The encoder rejected all 11 invalid cases.

The target tests execute the repository’s C policy under CPU emulation. They use no game or APK files. A live check still requires an identified actor in a normal-speed match, an observed command and independent evidence of its effect. No phone or Android runtime test took place.
