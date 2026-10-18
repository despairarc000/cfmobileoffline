# Combat, Damage, Health, and Death Review

## Scope and evidence posture

This report covers the recovered ARM32 Unity/IL2CPP build's firing/action selection, ammo and reload state, attack ownership, damage routes, health updates, death/respawn behavior, and animation/action coupling. It is a **static reverse-engineering review** of the checkout at `/tmp/cfmobileoffline-version3`, branch `version3/implementation3`; it does not claim a phone run, APK patch, or runtime success.

The repository's source identity is `CrossFire_Mobile_Offline_9.99_` (see `knowledge-system/evidence/manifests/MANIFEST.json`, especially the build label and artifact roles). The native evidence is `source-evidence/raw/libil2cpp.so`; the generated dump and curated declarations are metadata/extracts, not original C# source. The native addresses below are RVAs/virtual addresses as printed by the repository disassembly. `DAMAGE_DEATH_REVIEW.md` and the native audit correctly warn that static evidence does not establish serialized prefab wiring or live behavior.

## Sources used

- `knowledge-system/evidence/extracts/grAI_definition.txt:46-128`: generated `grAI` fields/method RVAs and compiler-generated iterator identities.
- `knowledge-system/evidence/extracts/grAI_key_methods_arm.txt:583-637`: native `grAI.kd()` at `0xCCA5C4`; `:607-631` contains the `se`/`ammee`/`amme` gates and coroutine starts. The same extract covers `kidd`, `grAI.shp`, and `grsethp.shp` at `:765-1239`.
- `source-evidence/raw/dump.cs:188583-188693`: generated `fire` declaration, including `kus(...)`, `tus(...)`, and `anims(...)`.
- `source-evidence/raw/dump.cs:188959-189043`: generated `hp` declaration, including `Update`, `ssa`, and `OnTriggerEnter`.
- `source-evidence/raw/dump.cs:193181-193208`: generated `shead` declaration, including `spphp` and `shp`.
- `source-evidence/raw/dump.cs:198205-198382`: generated `grAI`, `grhp`, and `grsethp` declarations.
- `source-evidence/raw/libil2cpp.so`, disassembled read-only for this review: `hp.Update` `0xCCC388-0xCCC864`, `hp.ssa` `0xCCC868` onward, `fire.kus` `0xA00C10`, `fire.tus` `0xA02A3C`, and compiler-generated `grAI` iterators `kii1.MoveNext 0xCEAACC`, `oves.MoveNext 0xCEAD70`, `rell.MoveNext 0xCEB364`.
- `knowledge-system/vault/DAMAGE_DEATH_REVIEW.md:3-95`: prior health/death synthesis and test recommendations.
- `knowledge-system/vault/GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:102-135`: direct-damage correction, field-offset interpretation, and missing coverage caveats.
- `knowledge-system/vault/BOT_PATCH_NOTES.md:1-44`: historical two-constant experiment only; no combat/death implementation and no live validation.
- `TECHNICAL_PLAN.md:18-31,34-46,48-79,94-116` and `knowledge-system/vault/PLAYER_LIKE_BOT_PLAN.md:39-67`: implementation gates and explicit combat ownership unknowns.

## Findings

### 1. `grAI` has explicit but semantically unresolved combat state fields

**CONFIDENCE: HIGH (field existence/layout); MEDIUM (semantic names).**

Generated declarations identify `grAI` as the likely live bot controller with `NavMeshAgent agent` at `+0x0C`, `Animator ss` at `+0x10`, action flags `act/se/over/tou` at `+0x24..+0x27`, ammo-like `amme` at `+0x2C`, `ammee` at `+0x3C`, bot health `hp` at `+0x44`, damage `dehp` at `+0x48`, `was` at `+0x55`, target references `sde` at `+0x40` and `enemy` at `+0x60`, and `jiaodu` at `+0x5C` (`grAI_definition.txt:46-80`; equivalent raw metadata at `dump.cs:198205-198282`). Methods include `Update` `0xCC90F0`, `kd` `0xCCA5C4`, `oves` `0xCCA6F4`, `rell` `0xCCA76C`, `kii1` `0xCCA7E4`, `kidd` `0xCCA85C`, and `shp` `0xCCAF44` (`grAI_definition.txt:82-128`).

The field offsets are mechanically supported by native loads/stores. The semantic labels are not independently proven by original C#; names such as `amme`/`ammee` are recovered identifiers and must be treated as metadata. Nevertheless, the later native writes make an ammo/reload interpretation plausible: one iterator decrements `grAI+0x2C`, while another restores `grAI+0x2C` from a value read through a weapon/component path.

**Implication for adaptive decisions:** policy code must not directly assume that `amme` is magazine ammo, `ammee` is “can reload,” or `se` is “alive.” Before adding fire/reload decisions, build a state-writer table from `Start`, `Update`, `add`, all iterator bodies, and prefab serialization. A parallel policy that writes these fields without ownership proof could interrupt the original action machine.

### 2. `kd()` is an action dispatcher with two coroutine start sites, but not a complete fire/reload map

**CONFIDENCE: HIGH (gates and two start sites); MEDIUM (action interpretation).**

At `grAI.kd()` `0xCCA5C4`, native code first reads `grAI+0x25` (`se`) and returns through the first gate when it is false; it then reads `grAI+0x3C` (`ammee`) and only starts the first coroutine when it is nonzero (`grAI_key_methods_arm.txt:607-618`, native `0xCCA604-0xCCA630`). It then reads `grAI+0x2C` (`amme`), compares it against `-1`, and returns if it is greater than `-1`; for `amme <= -1`, a second `ammee`-gated coroutine start can occur (`:619-631`, native `0xCCA634-0xCCA664`). The audit correctly notes that `amme` is not checked only for equality with `-1`; values less than `-1` also reach the second path (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:73-87`).

The two calls target the generic coroutine starter at `0x583EA0`, with string/static arguments resolved through literal metadata. The excerpt does not show the string values or the synchronous effects of `StartCoroutine(string)`; therefore the start sites prove dispatch structure, not which site is attack, reload, or death.

**Implication:** an adaptive fire decision should be injected only after the original dispatcher’s preconditions and ownership are known. Lowering the historical fire-timing constant (`BOT_PATCH_NOTES.md:7-20`) is not equivalent to proving that a bot is allowed to fire, has ammo, is not reloading, or has a valid target.

### 3. The iterator bodies provide stronger ammo/action evidence than the generated dump, but their complete behavior is still not decoded

**CONFIDENCE: HIGH (native state writes); MEDIUM (reload/attack labels); LOW (full action lifecycle).**

The authentic native ELF disassembly establishes three distinct compiler-generated state machines corresponding to the declaration RVAs:

- `kii1.MoveNext` `0xCEAACC` (constructor `0xCEAAA8`): on state zero it decrements the owner field at `+0x2C` and writes `1` to owner byte `+0x25`; it later calls `grAI.kidd()` at `0xCEAC24` before ending (`source-evidence/raw/libil2cpp.so`, native `0xCEAACC-0xCEACD4`). This is consistent with a per-shot/action coroutine that consumes one ammo unit, but the exact meaning of byte `+0x25` and the `kidd` effect are not proven.
- `oves.MoveNext` `0xCEAD70` (constructor `0xCEAD4C`): multiple states branch on the iterator state and inspect/write owner `+0x55`, `+0x27`, `+0x3C`, `+0x60`, and animator/component fields (`source-evidence/raw/libil2cpp.so`, native `0xCEAD70-0xCEB338`). This is an action/response routine with significant visual and target interaction, but its exact role cannot safely be named from the identifier alone.
- `rell.MoveNext` `0xCEB364` (constructor `0xCEB340`): state zero clears owner `+0x3C` and sets owner `+0x25`; a later path reads a component field and writes owner `+0x2C`, then sets owner `+0x3C` and clears owner `+0x25` (`source-evidence/raw/libil2cpp.so`, native `0xCEB364-0xCEB550`). Given the method metadata name `rell`, this is **consistent with reload**, but generated names are metadata and do not prove that interpretation.

These bodies also call animation/property helpers and `kidd`, showing that action execution and animation/effects are coupled rather than a clean “decide, then damage” API. The repository audit called these bodies “mapped, not behaviorally decoded” because the curated ARM excerpt omitted them (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:120-135`); the raw ELF permits this partial correction, but not a full transition map.

### 4. `fire` is a centralized-looking effect/damage router with separate `kus` and `tus` entry points

**CONFIDENCE: HIGH (declarations and native call sites); MEDIUM (which weapons/effects use each route).**

The generated `fire` declaration contains many effect/audio/animator references (`pens`, `tks`, `liudan`, `autos`, `player`, `ss`, `xues`, etc.) and two substantial public methods: `kus(float jus, float hp, int tk, int pen, int penk, int tkp, GameObject pensk, Animator sse)` at RVA `0xA00C10`, and `tus(float jus, float shp, int pen, int dan, int size, float a, float b, bool se)` at RVA `0xA02A3C` (`dump.cs:188623-188693`). It also owns `anims(Animator)` (`dump.cs:188584-188620`), which makes explicit animation-coupling possible.

In authentic `fire.kus` native code, the method computes projectile/effect state, branches on object/component conditions, and directly calls `grsethp.shp` at `0xCCADEC` with an object argument and damage-like values (notably the call sequence around native `0xA00F84-0xA00FA4` in `source-evidence/raw/libil2cpp.so`). This confirms that at least one firing/effect path can reach the bot damage receiver without requiring a separately invented collision model. The disassembly is large and includes serialized-object/component lookups; it does not by itself identify every caller or prove that every weapon hit uses `kus`.

`DAMAGE_DEATH_REVIEW.md:30-37` is directionally correct that `fire` owns effects and routes damage to `shead.shp` and `grsethp.shp`; it is not proof that all damage is centralized in `fire`. The presence of both `kus` and `tus`, plus separate head and bot receivers, is evidence for multiple damage paths.

**Implication:** adaptive firing must dispatch through verified original weapon/action code. It must not call `grsethp.shp` or subtract health as a substitute for shooting: that would bypass muzzle origin, projectile/effect ownership, ammo consumption, hit filtering, and animation/audio side effects.

### 5. Bot damage has two statically visible paths and includes attacker attribution plus hit animation

**CONFIDENCE: HIGH (native arithmetic/field writes); MEDIUM (retaliation semantics); LOW (death transition).**

`grsethp` declares `gen` `+0x0C`, `tou` `+0x0D`, `speed` `+0x10`, linked `grAI` `+0x14`, and `shp(GameObject obj, int shp, int type, bool d)` at `0xCCADEC` (`dump.cs:198360-198381`). In the native body called by `fire.kus`, the receiver writes `grsethp.was` at `+0x55` from the boolean argument and copies `grsethp.tou` (`+0x0D`) into linked `grAI.tou` (`+0x27`) (`grAI_key_methods_arm.txt:110-116`, native `0xCCAE5C-0xCCAE78`). It then multiplies `grsethp.speed` (`+0x10`) by the incoming integer damage, converts/rounds it, subtracts the result from linked `grAI.hp` (`+0x44`), and stores the attacker object into `grAI.enemy` (`+0x60`) (`grAI_key_methods_arm.txt:115-118`, native `0xCCAEAC-0xCCAEF0`). It also sends a string-named Animator trigger through the linked animator before/around the health update (`native 0xCCAF80-0xCCAFAC`).

`grAI.shp(int shp, int type, bool d)` at `0xCCAF44` is a second direct entry point: it writes `grAI.was` (`+0x55`), triggers the linked animator, and subtracts the integer argument from `grAI.hp` (`+0x44`) (curated ARM extract `grAI_key_methods_arm.txt:1207-1236`; exact native `0xCCAF44-0xCCAFB8`). The second method has no visible death check in this excerpt. The audit's distinction between `sde` (`+0x40`) and `enemy` (`+0x60`) is important: `sde` is read on a conditional direct-damage path in `kidd`, while `enemy` is assigned by `grsethp.shp`; they must not be merged as one target field (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:102-118`).

**Implication:** the adaptive policy can use “recently damaged” or attacker identity only after tracing how `was`, `tou`, `enemy`, and `hp` are consumed by `Update` and action coroutines. It should not infer that setting `enemy` alone guarantees retaliation, target lock, or a kill credit.

### 6. Player health (`hp`) is float-based, UI-driven, and has a one-shot death gate

**CONFIDENCE: HIGH.**

The generated `hp` declaration identifies `hps` float at `+0x0C`, `se` bool at `+0x30`, `tagss` string at `+0x34`, `upe` at `+0x38`, audio `hs2` at `+0x3C`, effect references `te/te1/tes/dann` at `+0x40..+0x4C`, health UI objects `plhp/tx1` at `+0x50/+0x54`, `mainSlider` at `+0x58`, and animator `ss` at `+0x5C` (`dump.cs:188999-189024`).

`hp.Update` at `0xCCC388` loads `hps` and writes it to `mainSlider` (native `0xCCC440-0xCCC4B4`), compares it to a literal `25.0`, and sets animator bools for health-state thresholds (`0xCCC4B8-0xCCC578`). It checks `upe` and performs additional UI/object work. It then compares `hps` with zero (`0xCCC5AC-0xCCC5B8`). If health is non-positive, it reads `se` at `+0x30` and exits when the gate is already clear (`0xCCC5BC-0xCCC5C4`). If still set, it activates/configures effect/UI references, creates an object using the player transform/position, clears `se` (`0xCCC6D0`), starts or uses the `ssa()` death coroutine path, and updates UI/state (`0xCCC5C8-0xCCC800`; declaration `dump.cs:189031-189039`). Thus death handling is an object/effect/coroutine sequence, not merely an animator trigger.

`DAMAGE_DEATH_REVIEW.md:7-11,47-70` accurately summarizes this path: health can cross zero in one update; no visible interpolation or guaranteed hit-reaction trigger is present in `hp.Update`; the one-shot gate suppresses repeated death handling. The exact visible clip remains dependent on serialized Animator parameters/controllers.

### 7. Hit collision filtering and feedback are separate from health reduction

**CONFIDENCE: HIGH (separate declarations and trigger entry); MEDIUM (feedback identity).**

`hp.OnTriggerEnter(Collider)` exists at `0xCCC8E0` (`dump.cs:189034-189039`) and the field `tagss` indicates tag-based filtering. The prior review identifies this as a likely immediate collision entry and warns that child-collider/root-object mismatch can make visual feedback inconsistent (`DAMAGE_DEATH_REVIEW.md:61-76`). The player health component has several candidate effect objects and audio, but no static proof that every hit activates one. Conversely, `fire`, `shead`, and `grsethp` have their own routes, so a hit can reduce health while bypassing the player component's candidate feedback.

The `shead` declaration is a distinct target/head component: `Animator ss` `+0x10`, flags `tou/zue/fuss/zhu`, health `hps` `+0x28`, and methods `spphp(float,int)` and `shp(float,int,bool)` (`dump.cs:193181-193208`). The existence of both `shead` and `grsethp` means head/body or player/bot damage may intentionally use different paths. Which one controls a given prefab is unresolved.

### 8. Death, respawn, and post-death action reset are not proven for bots

**CONFIDENCE: HIGH (unknown status); LOW/MEDIUM (candidate clues).**

No reviewed `grAI` native body establishes a complete bot death lifecycle. The visible bot health subtraction in `grsethp.shp` and `grAI.shp` does not itself branch on `hp <= 0`, disable the agent, destroy the object, play a death clip, award a kill, or respawn. `grAI` has `over`, `se`, `was`, `act`, and `hp` fields, but generated declarations alone cannot assign lifecycle meaning. The `BP` declaration has bot/player arrays and spawn-related fields (`dump.cs:179032-179063`), and a separate `fuhuo` class exists (`dump.cs:188721-188736`), but these are metadata clues, not proof that they respawn `grAI` instances in the match under review.

The native audit lists `grAI.Start`, `Update`, `add`, all three iterator bodies, and `grsethp.Start/Update` as required ownership coverage (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:120-135`). Even with iterator bytes now inspected, Update/add and prefab/scene relationships remain missing. Therefore adaptive state must be assumed stale across death/respawn until a test proves reset; any future implementation needs explicit reset on death, destruction, respawn, and map change, as required by `TECHNICAL_PLAN.md:67-79`.

## Animation/action coupling

**CONFIDENCE: HIGH that coupling exists; MEDIUM for exact parameter meanings.**

There are at least three native animation mechanisms:

1. `grAI.setAnim(float)` at `0xCCA680` tail-calls an Animator float setter (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:89-100`). `checkTargetDirForMe` at `0xCC9E00` computes coarse directional values and calls `setAnim`; this does not rotate the physical bot in that body.
2. Bot damage paths trigger a string-named Animator trigger (`grAI_key_methods_arm.txt:110-118`, `0xCCAF80-0xCCAFAC`). This is likely hit reaction, but the string and controller transition are not resolved.
3. `fire` owns multiple Animator references and an `anims(Animator)` coroutine (`dump.cs:188623-188693`), while `hp` and `shead` own their own Animators. `hp.Update` writes health-threshold bools; death also activates effects and starts `ssa` (`0xCCC4B8-0xCCC800`).

This establishes that firing, damage, health state, and animation are distributed across owners. It does **not** prove that an animation state gates firing, that a trigger stops movement, or that a visible body death clip is reached. A policy that drives Animator parameters independently may visually disagree with the physical muzzle/body direction or race with `grAI` coroutines.

## Contradictions and reconciliation

1. **“Iterator bodies are mapped, not behaviorally decoded” vs. raw disassembly.** The native audit and technical plan correctly describe the *curated excerpt* as missing the MoveNext bodies. The raw ELF is present in this checkout, so read-only disassembly provides partial field-write evidence. This does not invalidate the audit's larger point: the full action transition map still requires `Update`, `add`, string resolution, and prefab/Animator context.
2. **`DAMAGE_DEATH_REVIEW.md` says `fire` routes damage through `shead.shp` and `grsethp.shp`, while the bot audit warns not to assume one projectile route.** Both can be true: `fire` has confirmed call sites, but `grAI.kidd`, `grAI.shp`, head damage, trigger callbacks, and other systems provide additional routes.
3. **Historical patch notes imply faster re-engagement, while current plans say no adaptive implementation exists.** `BOT_PATCH_NOTES.md:1-4,42-44` explicitly labels the fire-timing/radius changes as an earlier unvalidated experiment. They are not evidence that firing, ammo, damage, death, or adaptive combat works.
4. **Generated names look like source semantics.** `rell`, `amme`, `shp`, `ssa`, and `hit` are useful navigation labels only. Native instructions and runtime/prefab tests must decide whether they mean reload, ammo, damage, death, or animation in this build.

## Explicit unknowns

- Which `grAI` method/coroutine owns the final fire permission and weapon dispatch for each weapon.
- Whether `amme` is magazine ammo, remaining shots, or a sentinel/cooldown; whether `ammee` means reload eligibility, active reload, or another state.
- Exact strings passed to `StartCoroutine(string)` in `kd`, and the synchronous state changes before each coroutine's first yield.
- Complete `grAI.Update`/`add` state transitions for `act`, `se`, `over`, `tou`, `was`, `hp`, `enemy`, `sde`, `agent.isStopped`, and Animator parameters.
- Whether `kii1` is attack/fire, whether `oves` is an effect/attack response, and whether `rell` is definitely reload; names and partial writes are not enough.
- Which `fire.kus`/`fire.tus` callers correspond to bullets, projectiles, melee/special attacks, or hit feedback, and whether every weapon decrements the same ammo field.
- Exact `grsethp.shp` argument semantics (`obj`, `shp`, `type`, `d`) and whether `speed` is damage scaling, projectile speed, or a serialized multiplier.
- Whether `grAI.hp <= 0` is consumed by missing `Update`, `grhp`, `BP`, a match manager, or another class; how kill credit and respawn are assigned.
- Whether death disables colliders/agent/coroutines, destroys the bot, or only changes animation/UI; whether action coroutines survive respawn.
- Serialized Animator parameter names, transition conditions, hit/death clips, root-motion settings, and collider hierarchy.
- Whether `shead` is attached to bots, the player, or another prefab in the target scene.
- Runtime timing: hit reaction latency, ammo decrement timing, reload completion, target loss, death transition, and respawn reset.

## Falsifiable next tests

1. **Static ownership test:** disassemble and annotate `grAI.Start` (`0xCC8B40-0xCC90F0`), `Update` (`0xCC90F0-0xCC9848`), `add` (`0xCC9848-0xCC9CEC`), and `grsethp.Start/Update` (`0xCCB3F0-0xCCB5A8`). Produce a state-writer table for every combat/lifecycle field. The hypothesis is falsified if a different controller, not `grAI`, owns the live bot actions.
2. **Coroutine semantic test:** resolve `kd`'s coroutine string literals and annotate every yield/state transition in `kii1`, `oves`, and `rell`. Run a controlled no-target/visible-target/empty-ammo sequence. Expected confirmation for the reload hypothesis: `rell` starts only when ammo sentinel/eligibility is met, sets the in-progress flag, delays, then restores ammo and clears the action gate.
3. **Ammo/firing test:** on the original unmodified build, record ammo before/after one shot, burst, empty-magazine attempt, and reload. Compare `grAI+0x2C`/`+0x3C` only through authorized read-only instrumentation or observable UI; do not write fields. A firing path is not considered identified until the same event explains muzzle/effect, ammo decrement, and target damage.
4. **Damage-route test:** use small nonlethal body and head hits from at least two weapon/effect types. Record health bar, hit animation/audio, attacker response, and target health independently. Expected result if routes are distinct: at least one condition changes feedback or receiver (`hp`, `shead`, `grsethp`) while damage still applies.
5. **Bot death test:** arrange repeated damage to a bot and observe health-to-zero, body/Animator state, collider/agent behavior, kill credit, object destruction, and respawn. Repeat after reload/attack is active. This falsifies the assumption that health subtraction alone owns death and reveals whether action coroutines leak across respawn.
6. **Animator coupling test:** for a visible target at front/side/behind, record physical body facing, weapon/muzzle facing, `setAnim` direction, fire event, and hit/death trigger together. The “animation-only aim” concern is falsified if physical transform/weapon rotation follows target independently of `setAnim`.
7. **Collider/LOS test:** compare root-target and child-hitbox references with the same shot. Verify whether `raw`'s exact ray-hit GameObject equality and `hp.tagss` filtering accept the intended hierarchy. Do not widen LOS or remove filtering until this test distinguishes a prefab mismatch from an intentional rule.
8. **Adaptive regression gate:** only after the above, test any policy change against original and candidate builds with identical map, bots, weapons, positions, and difficulty. Require normal fire, reload, damage, death, and respawn in addition to any movement/adaptation metric; faster firing alone is not success.

## Bottom line

The checkout proves a distributed combat pipeline: `grAI` owns action/ammo/health-like state, `fire` owns substantial effect and damage routing, `grsethp` and `grAI.shp` subtract bot health and trigger animation, `shead` provides a separate head/target damage path, and `hp.Update` owns a float health UI plus one-shot player death sequence. It does **not** yet prove the complete bot fire/reload/death state machine, prefab wiring, or respawn reset. The safest adaptive design is therefore to preserve the original weapon/damage/death owners, add no parallel damage or fire path, and gate any future decision logic on a verified action-owner/state transition map and falsifiable original-build tests.
