# Native Start/root and cache acknowledgement — provisional, host-only

The prior source [b68ef9b](https://github.com/despairarc000/cfmobileoffline/blob/b68ef9bb0fa217b5998d98cd37614356c5fe6f9f/implementation/README.md) establishes a provisional selected actor birth after the initial roster or ordered replacement manager terminal. This wave adds a second, narrower acknowledgement of both original Start callbacks *after* that committed birth. It does not prove actual Unity registry membership or actuate an advanced bot.

## Original exact source anchors

Rechecked all 13 pinned original narrow ranges against their source archive SHA-256. Six additional original displaced sites are included:

| Seam | GRais controller | AIHP health |
|---|---|---|
| Start entry/self in r0 | 0xd17f88 | 0x77dcf0 |
| Exact GameObject return, self r4, root r0 | 0xd18050 | 0x77de78 |
| Normal original terminal, self r4 | 0xd18590 | 0x77ded4 |

The controller Start writes independent health/cache references at +0x50 (original 0xd184cc), +0x48 (0xd184e4), +0x4c (sensor, 0xd184fc), and nav +0xc (0xd18564). AIHP Start writes TD +0x20 (0x77de34) and fdis +0x30 (0x77de9c). Controller +0x88 roster ID and health +0x18 slot originate from the earlier binder. The original controller frame allocates 36 saved-register bytes plus 44 local bytes; health frame pushes 16 bytes, no additional local allocation in this reviewed path. Both establish fp = entrySP - 8. Actual engine Start timing relative to the binder was not established.

## New provisional contract

1. No credit for callbacks before the selected birth is published. Check its current manager, ordinary mode and unended round, stored birth identity and provisional class. A callback for an unrelated component is ignored.
2. For each selected component separately, require observed entry, then correct GameObject return and normal terminal. Root and terminal must match the original saved caller return, expected frame and original SP, and selected self. Duplicated entry or malformed selected sequence poisons the scope; incomplete Start supplies no acknowledgement.
3. Only after both component sequences complete, verify contemporaneous controller links to the selected health/sensor, roster index and nonnull originally initialized nav/animation/cache fields; health links to exact selected manager and sensor, exact spawn slot, positive signed HP and clear death latch.
4. Mark **START_ACK=1 for this provisional birth only**. Controller first, health first and supplied interleaving are supported. Death, new binder, fresh round and poison clear both acknowledgements. No callback during uncommitted replacement is retroactively inferred.

This is a source-backed historical readback, not a durable proof that these caches remain true. No real engine registration, callback completeness, actual Start timing, or guarantee against exception unwinding/address/frame reuse is established. Even complete provisional evidence is *not* permission to authorize the policy. The same raw frame address could repeat after an unobserved unwind; a production consumer must require authenticated origin-completion/epoch and live registry membership, not this provisional stamp. **LIVE_READY=0**, removal confirmed=0, origin time valid=0 permanently, no live armer or policy feed.

## Bounded host results

320 ordered histories (80 per side/address), 128 flag families; **3,868/3,868** original displaced-instruction vs authored-wrapper ABI comparisons and 3,868 write-boundary matches. Tests include two Start orders and supplied interleaving; unbound early Start; unrelated actors; wrong roots, frames and saved returns; missing root; duplicated entry; nine malformed final-cache histories per side/address; death invalidation; fresh replacement Start with stale old component callbacks; ended-match invalidation. Prior initial/replacement and old death/Destroy-request cases also passed. Synthetic readback values are fixture inputs, not observations of game-engine cache initialization. Repeat existing cases are not new independent game experiments.

Authored encoded span 8668 bytes, SHA-256 95b8b5c7088185cbcc947a87481e17003db74a45e2c7ad9fc58adb000d11f155, 24 sites including the six Start hooks. This larger branch-specific *hypothetical* span needs three pages rather than the prior two; no actual file layout, mapped placement, interoperability with other hooks or unwind compatibility has been approved or tested. Legacy manifest instruction_bytes counts the span including branch-skipped inline literal data. No binaries or original bytes published.

```sh
node generate_lifetime.js
node test_lifetime_host.js /path/to/owner-authorized/exact/libil2cpp.so
```

The full-input CLI validates exact original ELF hash and executable windows; this run used separately hashed archived narrow windows and the authored bounded interpreter with deliberately supplied native register/stack contexts. No full original rehash, actual device, engine, APK, or gameplay test.
