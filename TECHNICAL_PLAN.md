# Phase 4 movement cooldown lifetime

Start from [main cc9f7fd](https://github.com/despairarc000/cfmobileoffline/tree/cc9f7fd1499ed913f4e1f97dc3f0875cec43ac16). Use the [existing authored policy and ownership tests](https://github.com/despairarc000/cfmobileoffline/tree/b45e61b8da790db3206b4b760e153f3a2fc5cc0f/implementation) as the before control. Its source file `phase4_policy.c` has SHA-256 `8bec38bb565814904af8bc476eb84649dbb9b2ecb17c68336ab4acb66af161be`. Keep those revisions unchanged.

## Reproduction and scope

A host probe of the public C entry supplied a different valid route each second, no sight updates, one acknowledged and quietly completed action per step. Steps 31 and 32 offered roaming. At steps 33 through 35 it offered observation despite valid new routes. Step 36 requested urgent recovery and got no offer. All 32 retry records were occupied with zero failures. This is a defect in our host component. No frequency or cause in a live game is known.

## Change and checks

After the existing owner and clock checks, reclaim movement cooldowns with no failures when the accepted policy time reaches their retry deadline. Preserve genuine failure history, active cooldowns, route and surface identity, the two-failure limit, and conservative behavior when no safe space exists. No new storage, allocation, ABI changes or edits to movement scoring. No ownership transfer on a timer.

Use the public entry to compare the same long route schedule, sight and recovery probes against the archived control. Cover the exact time boundary, mixed failure and success histories, actual saturation, both movement kinds, and in-flight work. Replay the existing ownership, post-rebind, C policy and observation suites. Record exact sources, results and untested contexts. Allow only authored host source, tests and a verification note. To discard the experiment use the pinned parent implementation above. There is no APK, device or engine action to roll back.
