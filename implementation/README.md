# Passive team-respawn perception adapter (host reference)

This source is a **consumer** of original game observations, not a game hook or a policy. It makes the next integration step explicit: collect exactly witnessed sensor/lifetime/time events in the game's existing flow, validate them, and only then give the tested host bot policy a safe observation. No new game query or actual Android readback is implemented.

Run the pure lifecycle/ownership fixtures without any original files:

```sh
node test_original_scan_adapter.js --contracts
```

For a developer who already holds the matching original ARM32 native:

```sh
node test_original_scan_adapter.js /path/to/original/libil2cpp.so
```

The second run verifies the complete archived original native SHA-256 and unique executable ELF mappings before replaying the two original method windows. It accepts no unverified file, reads no live process, modifies no original, and exports no vendor bytes. The host verification here used authorized narrow original archive windows rather than re-downloading the entire game. Node requires no extra package. See [receipt](VERIFICATION.md).

## Observation stream contract

The [older E4 record](https://github.com/despairarc000/cfmobileoffline/blob/15e30795/knowledge-system/experiments/TEAM_FDIS_E4_REPLAY_TRACE.md) distinguished normal-return *kind*, not identity or scan completeness. We now distinguish:

| Native/owner event | Adapter result |
|---|---|
| Empty list; original flags may remain positive | Unknown; no contact timestamp or position; not a checked negative |
| Valid normal nonempty scan, exact tracked target lifetime queried and original ray predicate returned false | `native-no-match` (not geometric absence) with original observation time/key, no new position |
| Completed nonempty but target absent, visible yet rejected, no actual ray attempt/unknown eligibility | Unknown; previous knowledge not renewed |
| Positively queried and exactly accepted same candidate, finite captured point, lifetime/time valid | Accepted bot observation with opaque lifetime key and its original timestamp |
| Accepted player, but player-revival lifetime not mapped | Ephemeral positive, no persistent player identity |
| Aborted, reentrant, late, contradictory, mismatched or incomplete source | No accepted update |

### Future readback seams (original A32, not installed hooks)

1. Start a unique scan token on verified `fdis.Updates → cha` invocation, after the original list refresh (store/tail edge at 0x9fd8a4/0x9fd8b0). On the native loop range, inspect first and subsequent index/array/length checks at 0x9fda28..30; use stable bounded entry roster order and actual query order. The first loop index is zero. Reentrant or incomplete invocation invalidates the token. Private roster identities are not positions; cap 32 candidates and reject ambiguity. Record both actual visibility callsites 0x9fd948 (bot) and 0x9fd9c8 (player), their input candidate, exact token and observed outcome.
2. Within original `CanSeePlayer1`, timestamp the original candidate-position load after the existing getter returns (0x9fdbc4), **without reading XYZ at that point**. Original A32 loads target X/Y/Z into s20/s16/s18 at 0x9fdbc8/cc/d4. These are in AAPCS callee-saved d8–d10 and are retained after the original ray-vector subtraction. Log whether the existing ray API call at 0x9fdc80 completed (do not call it again). At the exact common function return seam 0x9fdd4c, **before** 0x9fdd50 restores d8–d10, read XYZ only if the original returned Boolean r0 is 1 and r9 identifies the same queried GameObject as the invocation token. Clock-only correlation at the getter is preferable; if unavailable use an independently sampled conservative query-entry time, never later delivery time. If neither time nor register capture can be verified, emit no usable position. Keep the transient successful sample private; discard it on a later query/ineligibility/mismatch. The visibility function can return false before casting; a simple false value is not proof of observed negative. A later return with a child collider or mismatched object is not a proven obstacle/absence. No hidden position is retrieved by the consumer.
3. Scan terminal sites: 0x9fda34 normal no acceptance (r7=n and r5=array; 0 vs >0 distinguishes empty if coverage is stable); 0x9fda70 accepted bot; 0x9fda84 accepted player. Bot acceptance must retain actual accepted `sde` identity consistent with its positively queried candidate. At the player terminal **r5 is not the candidate array**; verify the prior loop and actual sensor list field instead. No callback from a reused actor can become a new life observation. The complete consumer also refuses hidden coordinate payloads or a record claiming a positive sample without the matching original positive query.
4. Bind current observer only after an actual fresh original TD spawn/binder witness (GR/BL assignments), successful both GRais.Start and AIHP.Start for the same GameObject, stable matching GRais.AIHP/fdis and AIHP.fdis/td caches, initialized current TD singleton identity, verified sa1 and nonelimination, current HP>=1 and over/cleanup/end clear. Use the original [Phase2 guard evidence](https://github.com/despairarc000/cfmobileoffline/blob/6819fd7618b504d13d5f65855fed5f51176594e7/implementation/VERIFICATION.md) as static field provenance, **not** a live lifetime guarantee. Register round/mode/process epochs from observed original boundaries; the prior 0.5s cleanup pulse or a pointer/slot value alone cannot prove no transition. Observe authoritative death/retirement and fresh spawns, retain full lifecycle-stream coverage and match old/new tokens. A dropped/unsupported event stream, unsupported mode, missing component/root identity or unknown initialized state fences control until a valid new binding. Current player respawn life and actual runtime VFP/timestamp readback are unresolved.

The host `Adapter.completeTrace` requires a trace carrying the original entry token, then runs the classifier and lifetime validation before publishing. A stored target is keyed by boot/round/epoch/monotonic witnessed target-generation serial, not by a raw address. Per-target death/end receipts must match that exact generation; the registry has a bounded 64 live entries; stale generation serials never revive after eviction. Unknown or empty scans have `origin:null`; negative/positive use the original query time within the invocation, not receipt time.

## Rollout boundary

The passive **native producer is still missing**. These exact supported source anchors and tests define what it must expose. Actual Unity ownership, scheduling, original scene identity (including the Shanxi menu alias), engine object lifetime/cancellation, supported VFP readback and monotonic timestamp availability must be established on the validated debug setup separately. Do not enable the policy, add native instrumentation or build another APK from this source alone. Existing controller decision ownership, original death/retirement, score, equipment, paths and callbacks remain untouched.
