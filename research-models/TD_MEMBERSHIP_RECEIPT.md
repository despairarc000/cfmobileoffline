# TD membership and asynchronous removal: distinguish original mechanisms

**Source-backed original ARM host replay, not a runtime observer or gameplay patch.** Exact historical archive b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f (native SHA-256 ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e). The companion Python harness requires that full ELF fingerprint when run from a user-owned file; this run verified ten original narrow range digests without retrieving the entire ELF. Generated metadata declarations independently checked at the same revision. No original bytes published.

## Four original sources of apparently similar information

| Source | Original mechanism | Meaning, not an extrapolation |
|---|---|---|
| TD initial/replacement prefab selection | Initial GR/BL array lookup 0x4f9cb4 / 0x4f9f60; replacement GR/BL lookup 0x4fb5ec / 0x4fb810; generated TD.grs/bls and grf/blf | Selected roster prefab/storage and spawn-point array. This lookup is not registration of its clone into a runtime manager-owned actor table. |
| TD scoreboard row | lists.add 0xcd951c/520 writes reference into original managed array of **slisse** UI components (generated lists.slisse at +0x24); initial chus calls this, individual replacers do not directly call lists.add | Historical score/row identity, not fresh root, live membership, or terminal disposition. |
| Actual tag query and refresh | fdis.Updates 0x9fd898 reads fdis.tag (+0x18); 0x9fd8a0 calls original GameObject.FindGameObjectsWithTag 0x574ba8; 0x9fd8a4 writes returned array into fdis.bls (+0x14); tail then invokes cha | One newly returned tag snapshot, distinct from a previous cache and from ray/eligibility. It is the strongest new narrow **membership receipt seam** located here. Does not itself establish a manager's living roster or complete world coverage. |
| Original retirement request / live wrapper | AIHP.s1 0x59e610..0x59e61c requests Object.Destroy(oldRoot); original 0x585468 wrapper reaches external native function with delay zero at 0x5854f4/4fc. Object.IsNativeObjectAlive 0x584b84 non-null path reads cached native ptr +8 and tails IntPtr.op_Inequality at 0x65fef4. | Returned Destroy request and the sampled native-pointer predicate are independent. Neither supplies observed actual old-root destruction, old operation cancellation or scope uniqueness. |

TD also has an `aced` GameObject array declaration at +0x6c. This bounded assignment does not establish that field as the complete live registry, nor establish absence of other registration mechanisms. Do not invent a join from its name or from Start cache fields.

## Executable counterexamples

128 assertions, 18 histories at two independent emulated load biases. The harness executes actual original ARM slices for all four prefab lookups, original UI row assignment, retirement caller and both warmed native wrappers (tag lookup and Destroy), original IsNativeObjectAlive and original IntPtr inequality. Actual external engine callbacks are supplied deliberately; a returned Destroy request alone does not mutate a mock object. No actual engine teardown, scene, game or Android runs were performed.

The same original request, same preserved UI row and same valid tag-query wrapper permit distinct supplied observations:

| Scenario | Old entries in returned tag snapshot | Old cached-native predicate | New entries |
|---|---:|---:|---:|
| Both roots present | 1 | true | 1 |
| Old absent but native predicate alive | 0 | true | 1 |
| Old absent and native predicate false | 0 | false | 1 |
| Old present but native predicate false (deliberate inconsistent mock) | 1 | false | 1 |
| Both absent but live predicates true | 0 | true | 0 |
| Duplicate old raw references | 2 | true | 1 |
| Null helper result (invalid/unknown) | unknown | true | unknown |

These are supplied engine outcomes replaying the original caller and accessor, not observed estimates of actual engine frequency or asynchronous timing. All reported manager membership / actual removal fields remain false. An inactive, re-tagged or omitted object can change tag membership without proving destruction; a raw duplicate cannot distinguish lives. Never dereference a freed managed object merely to sample a stale address. The cached-pointer test is appropriate only on an independently held valid identity.

## Minimum useful future receipt

Capture the original query input, independently authenticated opposing-team observer identity and its TD, scene/round, and actual queried tag; pair exact return at 0x9fd8a4 with a bounded completed array snapshot. For a positive root entry, independently join that **current root identity** to the selected birth and original controller/health/sensor owners and current mode/round. Require source identity and complete/valid readback; report duplicate/unsupported/missing as unknown. Do not supply location or claim visibility from tag membership. A positive in a new snapshot only certifies membership in that specific query result.

For actual *removal*, a **separate** authenticated engine lifetime event or closure observation for the exact old root, covering relevant pending operations, is required. Neither this helper, the scoreboard, a timer, non-return, Destroy call return, nor an absent tag snapshot can establish that. New and old lifetimes may coexist before real removal. Keep the provisional birth/Start source at [559ac48](https://github.com/despairarc000/cfmobileoffline/commit/559ac48482f8e66e74a9a6966603c0dafebc2156) unarmed. This receipt recommends a minimal evidence seam, not another native wrapper.

```sh
python3 -B research-models/replay_td_membership_boundary.py /path/to/owner-authorized/exact/libil2cpp.so
```

Requires Unicorn. Output only synthetic results (no raw addresses or vendor bytes). Original user-local full hash and executable range ownership must match for CLI use.
