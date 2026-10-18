# Animation, prefab wiring, and asset evidence

## Animation/runtime ownership

| Claim | Confidence | Evidence label | Derivation | Boundary / next falsifier |
|---|---|---|---|---|
| `checkTargetDirForMe` writes coarse Animator values through `setAnim`. | High | confirmed-static | Direction/vector operations in the native body and Animator.SetFloat tail path. | Parameter name and blend-tree semantics are not fully recovered. |
| `Update` physically calls `LookAt` after accepted target validation. | High | confirmed-static | Native call at `0xCC97CC`; current y is preserved while target x/z are used. | Muzzle/projectile alignment and live firing behavior remain unobserved. |
| `jiaodu.ove` forwards to `jiaodu.checkTargetDirForMe`; it is not evidence of a missing body-turn owner. | High | confirmed-static | ARM branch at `0xCD1754` and native string/animation effects. | Full jiaodu semantics and death-animation behavior still need device correlation. |
| Root motion, Animator controller transitions and runtime agent configuration can affect visible movement. | High unknown status | inferred | No complete serialized Animator/scene wiring was available for all relevant objects. | Exact prefab/Animator inspection or runtime telemetry. |

## Serialized APK evidence

- The original Drive APK is exactly paired with the raw native and metadata hashes: APK SHA-256 `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`; native `ed5b5105…5408e`; metadata `cfc2b0d…d6c36`.
- Static asset decoding found 25 `grAI` components in `sharedassets3.assets`, 37 GR-manager records referencing those character objects, and serialized agent settings: `stoppingDistance=0`, `autoRepath=true`, area mask `AllAreas`, approximate height `1.85`, radius `0.4`; speed/angular-speed values vary and `Update` later overrides speed to `6.5/0`.
- The UnityFS payload has a stale ZIP CRC and 2,238 failing LZ4 blocks in the original bundle. The affected ranges intersect `level32`; synthetic filler output was not used as evidence. Therefore the successful serialized records are useful static evidence, but the damaged payload cannot support a complete scene graph or universal wiring claim.

## Consequence

Static prefab reachability is stronger than class presence, but it is not a live match instance trace. Do not promote asset evidence to confirmed-runtime behavior, and never repair or package synthetic bundle data.
