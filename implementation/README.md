# Keep successful moves from blocking the next route

**Verified on a host with synthetic inputs.** The Phase 4 C policy stopped selecting new routes after 32 different successful moves. It also ignored a fresh sighting and could not offer urgent recovery in the same session. The revised policy offered all 256 requested moves in a run with one new destination per second. This test measures choices. It cannot show whether a bot actually moved or why an existing Android bot stalls.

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

## Verification and rollback

- The six authored C and header files come from [b45e61b](https://github.com/despairarc000/cfmobileoffline/tree/b45e61b8da790db3206b4b760e153f3a2fc5cc0f/implementation). Only `phase4_policy.c` changed. Its SHA-256 moved from `8bec38bb565814904af8bc476eb84649dbb9b2ecb17c68336ab4acb66af161be` to `4aa4c79019035617c11631826cc2da96056871d6b933488c7a84df55916c5681`. Use the previous revision to roll back this experiment.
- On x86-64 GCC 14.2, the comparison passed with optimization, UBSan, and ASan plus UBSan with leak checking disabled. Five temporary variants failed the new test as intended. They expired records too late, expired them early, erased real failures, or skipped either inspection or roaming.
- The previous policy's ownership fixture passed 553 assertions under optimization and UBSan. Removing each scope field broke 28 histories. The [post-rebind check](https://github.com/despairarc000/cfmobileoffline/blob/5bf56105630b6e6437a3a7e939da15ef2b4922b7/research-models/ownership_post_rebind.c) rejected 30 stale receipts and four stale end or stock requests, with two positive controls.
- The [portable tests](https://github.com/despairarc000/cfmobileoffline/tree/1f4e55a6f7cfa54cbb09e2377a1095c32b2c813d/implementation) passed 523 policy and 890 observation checks using the [authored scan adapter](https://github.com/despairarc000/cfmobileoffline/blob/85aa953556762cf33417d4913d96534dd9d6ff00/implementation/original_scan_adapter.js). Both paths matched the 21 reference offers and seven summary fields. The encoder rejected all 11 invalid cases.

No game assets, APK, original engine calls, phone measurements or new ARM32 execution were involved. Next, repeat this route test with the ARM32 caller and check that the issued commands and their acknowledgments belong to the same actor before drawing any live conclusion.
