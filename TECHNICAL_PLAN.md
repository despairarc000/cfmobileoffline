# Movement feedback experiment

The reference is the [authored route policy](https://github.com/despairarc000/cfmobileoffline/tree/f16418e7127385146c98646ecc495ee06f7d8017/implementation) and its public version 1 dispatcher. The recorded policy SHA-256 is `4aa4c79019035617c11631826cc2da96056871d6b933488c7a84df55916c5681`. Keep this original revision read-only. This branch starts at [main](https://github.com/despairarc000/cfmobileoffline/tree/8904f6fda68f2651044ae0222c2c90304c18b8d6). Its [motion evidence requirements](knowledge-system/vault/TEAM_MOTION_OBSERVATION_RECEIPT_2026-12-31.md) separate issued requests, actual displacement, schedule ownership and confirmed release.

## Missing evidence and hypothesis

The previous route test acknowledged and completed good moves immediately. Its 600 ms cooldown check cannot show whether a character traverses a real path. A review of `pc_policy_tick` shows both a 1,800 ms limit without reported progress and a separate 4,000 ms deadline measured from the original offer. Check whether a collision-free longer trip stops despite measured forward motion.

## Procedure

1. Use an original headless Godot test course for a single actor. Feed the C policy fresh destinations selected by path availability. Maintain the actor and command identity from issue through the actual movement attempt. Do not infer arrival from a navigation request. Record post-collision body motion, completion, stop and release separately.
2. Compare a short route, a detour, a longer route, an obstructed route and a delayed old event. Run a succession of distinct successful trips beyond the previous 32-entry limit. Compare multiple physics rates. Distinguish delay from a missing release.
3. Only after reproducing a defect, test a small bounded policy change. Preserve the ABI, safety limits on stalls and retries, old-command rejection and existing short behavior. Re-run the earlier public tests and CPU comparison, then record source hashes, failure cases and rollback.
4. Publish only original authored test sources, the bounded candidate and compact receipts. To roll back, use the linked unmodified C policy. No original game data, hook, package or device action. Godot supplies independent path and physical position evidence for this test environment alone. It cannot verify that Unity assigns the same commands, supports these paths or has the same behavior.
