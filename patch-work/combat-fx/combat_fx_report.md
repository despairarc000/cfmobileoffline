# Combat & FX Investigation and Guarded Patch Report

**Target:** `lib/armeabi-v7a/libil2cpp.so` (`16,776,768` bytes, SHA-256 `ED5B510562D576B4607790A5D8741920C3C08A256EFB223D95AC045C3455408E`), `global-metadata.dat` v27 (SHA-256 `CFC2B0DEBD688F23FF5731039808C17BCE6462F725314CAA823724136E4D6C36`).
**Deliverables:**
- [patch_combat_fx.py](file:///d:/AI%20WORKSPACE/cfstuff/cfapk/patch-work/combat-fx/patch_combat_fx.py) (`--dry-run`, `--bug <id>`, `--apply --out <path>`)
- [arm32_disasm.py](file:///d:/AI%20WORKSPACE/cfstuff/cfapk/patch-work/combat-fx/arm32_disasm.py)
- [verify_combat_fx.py](file:///d:/AI%20WORKSPACE/cfstuff/cfapk/patch-work/combat-fx/verify_combat_fx.py)
- Isolated guarded JSON specs:
  - [bug1_hit_fx_tags.json](file:///d:/AI%20WORKSPACE/cfstuff/cfapk/patch-work/combat-fx/patches/bug1_hit_fx_tags.json) (4 entries, `424` bytes, RX cave `0x00D868AC`)
  - [bug2_wallbang.json](file:///d:/AI%20WORKSPACE/cfstuff/cfapk/patch-work/combat-fx/patches/bug2_wallbang.json) (2 entries, `488` bytes, RX cave `0x00D8E58C`)
  - [bug3_bullet_tracer.json](file:///d:/AI%20WORKSPACE/cfstuff/cfapk/patch-work/combat-fx/patches/bug3_bullet_tracer.json) (2 entries, `308` bytes, RX cave `0x00D93AAC`)

All RX caves are disjoint from `input-touch` (`0x00D87A6C`, `0x00E2A780`) and `weapons` (`0x00D8C1F0`, `0x00D929A8`, `0x00E2A2F0`, `0x00E2B13C`, `0x00E346EC`).

---

## Bug 1: Ally/Enemy Hit Shows Obstacle FX, Sound & Obstacle Damage

### Root Cause (ARM32 Disassembly)
1. **`fire.tus` (`0x00A02A3C`, rifle/SMG/sniper hitscan):**
   - `0x00A041F4` calls `Physics.Raycast` and extracts `hitObj = hit.collider.gameObject` (`r6`) and `tag = hitObj.tag` (`r7`).
   - `0x00A042AC` skips `"Player"`, then `0x00A042CC` immediately checks `tag == "t"` (obstacle) **before** checking character health components (`aiges`, `AIHP`, `grsethp`, `dhp`, `shead`, `thps`).
   - When a bot/ally collider is tagged `"t"`, `fire.tus` enters `0x00A042D8..0x00A044C4`: triggers `Animator.SetTrigger("ges")`, instantiates obstacle impact decal/sparks (`pens[...]`), and calls `hitObj.GetComponent<cien>()` (`0x00A044AC`) to apply obstacle damage (`cien.hp`, `cien.hit = true`, `cien.pl = true`).
   - Conversely, team bot tags assigned by `TD.grss`/`TD.blss` (`"GR"`, `"BL"`, `"GRF"`, `"BLF"`) or `dai.Start` (`"GRd"`, `"BLd"`) are not matched by the `fire.tus` tag chain (`"ct"`, `"Tbot"`, `"Asdn"`, `"chicken"`, `"ji"`, `"jj"`, `"cxk"`, `"gui"`, `"tis"`, `"tzai"`, `"grai"`, `"player"`, `"gz"`, `"bots"`).
2. **`fire.kus` (`0x00A00C10`, melee/shotgun hitscan):**
   - `0x00A01E58` similarly checks `tag == "t"` before `aiges`/`grsethp`/`dhp`/`AIHP` and routes into `GetComponent<cien>()` (`0x00A01EC8`).
3. **`knif4.ttt` (`0x00CD8AC4`, melee knife hitscan):**
   - `0x00CD8CB4` checks ONLY `tag == "t"`. If `tag != "t"`, it branches to `0x00CD8CFC` which instantiates `hens1/hens2/hens3` (obstacle spark FX) and deals **zero** damage.

### Verified Patch (`bug1_hit_fx_tags.json`)
- **Cave 1 (`0x00D868AC`, `412` bytes):**
  - Hooks `fire.tus` (`0x00A042C0`), `fire.kus` (`0x00A01E54`), and `knif4.ttt` (`0x00CD8CB4`).
  - Probes `GameObject.GetComponent<T>()` (`0x006A9728`) using `ScriptMetadataMethod` descriptors:
    - `aiges` (`0x00FD50FC`) -> routes to `fire.tus` enemy-hit path (`0x00A03C5C`) / `fire.kus` (`0x00A0253C`) / `knif4.ttt` (`0x00CD8CC0`).
    - `grsethp` (`0x00FD5164`) -> routes to FFA hit path (`0x00A03B50` / `0x00A00F04`).
    - `AIHP` (`0x00FD5028`), `dhp` (`0x00FD5138`), `shead` (`0x00FD51DC`), `thps` (`0x00FD5208`) -> skips obstacle `"t"` FX/decal/`cien` branch (`0x00A047EC` / `0x00A028F0`) in `fire.tus`/`fire.kus`, or routes `AIHP` to melee damage (`0x00CD8CC0`) in `knif4.ttt`.

---

## Bug 2: Wallbang / Penetration Bugged

### Root Cause (ARM32 Disassembly)
- **`fire.tus` (`0x00A041F4`):** Calls `Physics.Raycast(Ray, out RaycastHit, float)` (`0x00CB51D0`), which stops at the **first** collider along the ray.
- `Physics.RaycastAll` (`0x00CB5784`) is **never** called by any combat script (`fire`, `as1`, `as3`, `knif4`, `twe`) — only by Unity UI/EventSystem raycasters.
- Even though `fire.tus` and `fire.kus` accept a `pen` integer parameter, it is unused for ray continuation.

### Verified Patch (`bug2_wallbang.json`)
- **Cave 2 (`0x00D8E58C`, `484` bytes), Hook at `0x00A041F4` (`bl cave2_wallbang`):**
  - Calls `Physics.Raycast` (`0x00CB51D0`). If it misses, returns `0`.
  - If it hits a character (`aiges`, `grsethp`, `AIHP`), returns `1` immediately.
  - If it hits a wall/obstacle, performs up to **2 penetration steps** using a stack-allocated 28-byte `temp_hit` (preserving the original wall `RaycastHit` if nothing is behind the wall):
    - Advances `origin = hit.point + 0.35f * ray.direction` and re-casts `Physics.Raycast`.
    - If a step hits a character (`aiges`, `grsethp`, `AIHP`), copies `temp_hit` into the caller's `hitInfo` (`[sp+0x68]`), attenuates damage (`s16 *= 0.5f`), and returns `1`.
  - Zero managed heap allocations (`RaycastHit[]` not needed).

---

## Bug 3: Bullet Tracer / Projectile Line

### Investigation Findings
- `as3.qiangxian` (`qiangxian.gs1` `0x009649AC`) is only a bolt-pull `Animator.SetTrigger` controller, not a tracer.
- `huohua` (`0x00CCD5F0`) and `huoguang` (`0x00CCD018`) are muzzle-flash `SetActive(false)` coroutines.
- `trail_test` (`0x0058AF8C`) and `LightningBoltScript` (`0x00A1E89C`) use `UnityEngine.LineRenderer` (`set_positionCount` `0x0057A0D0`, `SetPosition` `0x0057A128`).
- `UnityEngine.Shader.Find` and `Material.SetColor` are stripped from `libil2cpp.so`.

### Verified Patch (`bug3_bullet_tracer.json`) & Asset Caveat
- **Cave 3 (`0x00D93AAC`, `304` bytes), Hook at `0x00A04238` (`bl cave3_tracer`):**
  - Executes the displaced `RaycastHit.get_point` (`0x00CB70D0`) to populate `endPos`.
  - Reads `_camera.transform.position` (`[r10, #0xc]` -> `0x00570184` -> `0x00432328`) with `y -= 0.08f` as `startPos`.
  - Allocates `new GameObject()` (`0x00574DE0`), attaches `LineRenderer` via `GameObject.AddComponent(Type.GetTypeFromHandle(LineRenderer_var))` (`0x00574868`), sets `positionCount = 2` (`0x0057A0D0`), `SetPosition(0, startPos)`, `SetPosition(1, endPos)` (`0x0057A128`), and schedules `Object.Destroy(go, 0.06f)` (`0x00585410`).
- **Honest Asset Limitation (`data.unity3d`):** Because `Shader.Find` is stripped from `libil2cpp.so`, a dynamically created `LineRenderer` has `material == null` (renders magenta in Unity) unless a material or tracer prefab is assigned in `assets/bin/Data/data.unity3d` (or via a `UnityPy` asset pass).
