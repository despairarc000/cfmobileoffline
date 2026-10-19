# Step 2: original third-person knife/animation candidates for TD/GRais

**Date:** 2026-10-20. **Task:** Identify a *potentially compatible* knife and animation for an existing team bot before any gun/knife switch. **Status:** candidate identities mapped; skeletal/Animator compatibility and phone validation **NOT established**. Research only.

**Scope/parent:** Codex active `version3/implementation3` @ `356753ca81ea906440c7d71154873cb9c69b823f`. Distinct helper branch `helper/version3-implementation3/knife-animation-candidates`. No changes to Codex's branch. APK SHA-256 `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`; bundle SHA-256 `3b6c075214542e7f7b2cd80beaf6f044bccd13d97f749ea30265bbec2a079530`; metadata SHA-256 `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`.

## Claims and evidence boundaries

| Claim | Evidence / confidence | Reasoning | Not proven / next falsifier |
|---|---|---|---|
| Team and melee each have 37 intact decoded scene-registry references. | High / confirmed-static; `OFFLINE_AI_MODE_WIRING.json` manager entries `TD`/`dz` | Same manager family attached to a range of scenes. | Does not establish live Shanxi mode; damaged UnityFS ranges exist. |
| 14 **exact named characters** are present in both TD `GRais` and melee `dai` registries. | High / confirmed-static; [joined manifest](../evidence/manifests/TEAM_MELEE_PREFAB_CANDIDATES.json) | 20 TD entries, 27 melee entries, 14 exact text/name matches in `sharedassets3.assets`; all paired entries have enabled controller components of expected families. | Names are **not** identical prefab IDs, skeleton, Avatar, or mesh bindings. All 14 pairs have different `m_PathID` values. |
| All 14 name-matched TD characters use Animator controller `(FileID 0, PathID 7434)`. | High / confirmed-static; TD `team_agent_and_animator_settings` | Can choose a uniform TD-animation baseline for later investigation; TD root motion is false. | Corresponding `dai` Animator and Avatar asset references were **not captured** in the curated wiring; no same-rig claim is justified. |
| The melee manager exposes **16 third-person weapon model entries** in four arrays. | High / confirmed-static; `dz.knif1/2/3/4` | Counts 6/5/3/2. Asset identities below. | `ite3p` components on models are *sound* helpers, not stabbing or clip evidence. Parent Transform, scale and skin compatibility unknown. |
| `dz.anis` contains strings `k3`, `k2`, `k4`, `k6`. | High for serialized strings; **low** for interpreting them as working TD animation triggers. | Four strings stored alongside knife families; `dai.Start` 0x9F165C contains a recovered four-entry switch. | Do not equate string order with knife-group order or assume these strings resolve on TD controller 7434. A string is not an animation clip. |
| `GRais` can equip the identified knife while roaming and restore gun. | **Unknown / proposed** | Next experiment only. No native GRais code path or existing `qanimayor` call was found to perform this transition. | Must prove hand attachment, Avatar/clip compatibility, gun clone ownership and original firing/reload/death correctness. |

## First bounded candidate

Choose an **asset-inspection** pair, *not an approved runtime equip*:

| Object | Proven identity |
|---|---|
| TD team character `樱-GR` | `sharedassets3.assets`, GameObject `m_PathID 10463`, GRais enabled, Animator controller `0:7434` |
| Melee character `樱-GR` | `sharedassets3.assets`, GameObject `m_PathID 24789`, dai enabled; Animator/Avatar references not yet recovered |
| Third-person knife `屠龙` | `sharedassets3.assets`, GameObject `m_PathID 25852`; member of `dz.knif2` |
| Knife sound helper | `ite3p` component `m_PathID 54504` on that knife; **not** an attack function |
| Animation evidence | `dz.anis = ["k3","k2","k4","k6"]`; no proven group→trigger mapping or suitable TD clip |

**Why this pair?** The same character label on both sides removes an obvious skin/character-name variable, the TD side is one of the 14 with controller 7434, and the knife model is a directly referenced original third-person item. It does **not** mean the visual mesh, rig or Animator matches.

## Remaining source-level checks before Step 3

1. **Inspect two original GameObject identities** (`sharedassets3.assets:10463`, `:24789`) and their Animator components; record each Animator `m_Avatar`, `m_Controller`, renderer/bone and root Transform references. Do not manufacture assets from missing/decompression-failed ranges.
2. **Traverse parent/child Transform hierarchies**, compare rig bone names, binding paths, parent spaces and shared/nonshared Avatars. Confirm the exact original GRais hand/weapon mount behind `GRais.shou` (+0x60 GameObject) and the melee `dai.shou` (+0x48 Transform). Matching object names alone cannot substitute for this.
3. **Inspect the original `dz.knif2` GameObject 25852**, identifying its Transform pivot/scale, renderer dependencies and expected `dai` parent/mount. Do not treat `ite3p` sound functions as stab/damage APIs.
4. **Inspect Animator controller 7434 and the melee character's controller/Avatar**, discover actual knife idle/run, equip and attack clips plus parameters; verify whether an override controller is necessary. Match `k3/k2/k4/k6` to the real Animator states through serialized controller + native method references, **not by array ordering**.
5. **Only once the above are proven**, build a bounded test for one original GRais instance: spawn an attached *visual-only* knife on its verified hand; preserve its original gun clone, firing/reload state, input/combat ownership and animation; revert on enemy detection/reload/death/respawn. Device testing is then still required. This is Step 3/4, not implemented by this research.

Original wider controller/ownership audit: [TEAM_BOT_BEHAVIOR.md](TEAM_BOT_BEHAVIOR.md), [GRAI_WEAPON_SWITCHING_BOUNDARY.md](GRAI_WEAPON_SWITCHING_BOUNDARY.md), and [mode wiring](../vault/OFFLINE_AI_MODE_WIRING.json). `dz.dai` knife AI is a different controller and must not be called with a GRais object pointer. Both original-mode verification on the phone (Step 1) and actual rig/clip compatibility (this Step 2) are still acceptance gates.

## Reproduction and validation

Run from repo root with Node.js (read-only; writes output only if shell redirects it):

```sh
node knowledge-system/evidence/diagnostics/audit_team_melee_candidates.cjs knowledge-system/vault/OFFLINE_AI_MODE_WIRING.json > /tmp/team-melee-recomputed.json
node --test implementation/tests/test_team_melee_candidates.cjs
```

The committed generated manifest at `knowledge-system/evidence/manifests/TEAM_MELEE_PREFAB_CANDIDATES.json` preserves all 14 pairs and each of the sixteen knife identities, with build hashes. The host research pass verified 37/37 scene refs, 20/27 registry members, fourteen paired prefabs, the 7434 controller, and four group sizes; no emulator, Android phone, Unity asset runtime or actual visual compatibility test is claimed. Original decompression failures mean this is intentionally a **partial**, not a universal, asset map. A full rig/animation verdict needs intact authentic relevant serialized object data or a read-only runtime observation. This PR does not include an APK, binary, generated synthetic Unity asset, patch or keystore.
