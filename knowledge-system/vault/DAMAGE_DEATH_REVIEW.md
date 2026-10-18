# Damage, hit feedback, and death behavior review

## Scope

Static review of the recovered ARM32 IL2CPP binary and metadata for the `hp`, `fire`, `shead`, `grsethp`, `AIHP`, and related components. This is not runtime-confirmed until the patched APK is tested on the phone.

## Main finding

The player-facing `hp` component stores health as a float at field offset `0x0C` (`hps`). Its `Update()` routine continuously updates the health UI and checks thresholds. When health is no longer positive, it enters a one-shot death path only if the `se` flag at offset `0x30` is still enabled.

There is no obvious per-hit delay, damage interpolation, camera response, or guaranteed hit-reaction call in `hp.Update()`. This makes the reported experience—damage feels instantaneous, with little or no hit indicator—consistent with the current implementation.

## Relevant recovered classes

### `hp` — likely player health component

Recovered fields include:

- `hps` (`float`, `0x0C`): current health.
- `plhp` (`GameObject`, `0x50`): player-health UI/object.
- `tx1` (`GameObject`, `0x54`): another UI/effect object.
- `mainSlider` (`Slider`, `0x58`): health bar.
- `ss` (`Animator`, `0x5C`): animator used by health-state/death logic.
- `hs2` (`AudioSource`, `0x3C`): damage/death-related audio candidate.
- `te`, `te1`, `tes`, `dann`: effect/object references.
- `se` (`bool`, `0x30`): one-shot death gate.
- `OnTriggerEnter(Collider)` at RVA `0xCCC8E0`.
- death coroutine `ssa()` at RVA `0xCCC868`.

### `fire` — damage/effect router

`fire` exposes methods `kus(...)` and `tus(...)`. The recovered call graph shows damage being routed through gameplay components including:

- `shead.shp(float hp, int syy, bool zue)` at RVA `0x96859C`.
- `grsethp.shp(GameObject obj, int shp, int type, bool d)` at RVA `0xCCADEC`.

The same class also owns multiple animators, audio sources, projectile/effect objects, and the player reference. This suggests the damage event and its visual/audio effects are split across `fire` and the target health component rather than handled centrally by `hp`.

### `shead` — target/head damage component

`shead` has an `Animator`, health field `hps`, invulnerability/state flags, and separate `spphp`/`shp` damage methods. This is a likely hitbox/head-health path for characters and is distinct from the player `hp` component.

### `grsethp` — bot damage receiver

`grsethp.shp(...)` is the recovered bot-side damage entry point. It is associated with `grAI`, so bot damage/death behavior is separate from the player-health path.

## What the `hp.Update()` path indicates

The ARM code at `0xCCC388` first reads `hps` and writes a value to the health UI. It then compares health against fixed thresholds, including a low-health threshold around `25`. It calls `Animator.SetBool` with recovered string references and boolean values based on those thresholds.

When health is at or below zero, the code checks the `se` byte. If `se` is false, it exits without repeating death handling. If `se` is true, it performs a one-shot sequence that:

1. Looks up components/objects from the configured effect references.
2. Activates or updates referenced GameObjects.
3. Gets the player transform and instantiates a configured GameObject at the player position.
4. Clears `se` so the death sequence does not repeat.
5. Starts/uses the `ssa()` coroutine and updates the death/UI state.

The death path is therefore not simply “play a death animation.” It is a combination of state flags, animator bools, object activation, effect instantiation, and coroutine/UI work. Whether a visible body death animation actually plays depends on the serialized animator controller and the exact string parameters in the Unity assets.

## Why death can look instant

Several implementation characteristics can produce the observed feel:

- Damage is held in a float and can cross zero in a single update.
- The `hp` component has no visible damage accumulation or interpolation before the zero check.
- `OnTriggerEnter` provides an immediate collision-driven entry point.
- Hit feedback is distributed among effect objects/audio/animators; if a reference is missing, inactive, badly positioned, or the animator parameter is not connected, health still changes but the feedback disappears.
- The death routine is guarded by `se`, so after the first death transition there is no repeated fallback feedback.
- The recovered `hp` routine shows health-state animator bools, but no clearly identifiable `Animator.SetTrigger` for a hit reaction in that component.

## Why there may be no hit indicator

The likely player health component contains references that could represent hit effects (`te`, `te1`, `tes`, `dann`) and an audio source (`hs2`), but the static path does not prove that one of them is activated for every incoming bullet hit. The stronger evidence is that `hp.Update()` mainly handles the health bar, threshold states, and death. Bullet damage appears to be routed through `fire` and other target components, so a missing or miswired effect in that route can leave only the health reduction visible.

`OnTriggerEnter` also performs tag/component-based filtering. The serialized `tagss` value must match the incoming collider's tag. This can make feedback inconsistent when projectile colliders, child colliders, or damage objects use different tags, even if another part of the game still applies damage through a separate path.

## Confidence levels

- **High confidence:** `hp.hps` is directly checked every frame; non-positive health enters a one-shot death path gated by `se`.
- **High confidence:** the player health UI is updated from this component; `mainSlider`, `plhp`, and `tx1` are directly referenced.
- **High confidence:** `fire` routes damage to `shead.shp` and `grsethp.shp` in recovered native code.
- **Medium confidence:** the `ss` animator bools represent low-health/damage/death transitions; the exact parameter names require asset/runtime confirmation.
- **Low confidence until testing:** which of `te`, `te1`, `tes`, `dann`, and `hs2` is intended as the hit indicator, and whether the configured death animation clip is actually reachable.

## Safest next phone test

Use the unmodified APK first, then the current bot-patch APK only if needed. Record four observations separately:

1. A small non-lethal hit: does the health bar move immediately, and is there any flash/audio/animation?
2. Two small hits in quick succession: is there a reaction between hits, or only a health change?
3. A lethal hit: does the body animate, disappear, freeze, or transition immediately to the death/round UI?
4. A hit from a different collider/weapon type: does feedback change while damage still applies?

Do not patch death behavior yet. First confirm which visual/audio object is actually missing. The lowest-risk later edit would be to improve feedback timing or enable a known existing effect, while leaving the health calculation and one-shot death gate untouched.
