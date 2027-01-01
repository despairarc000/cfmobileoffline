# Weapons & Grenades Bug Investigation and Patch Report

**Target Binary:** `d:\AI WORKSPACE\cfstuff\cfapk\lib\armeabi-v7a\libil2cpp.so` (ARM32 / `armeabi-v7a`, ELF32)
**Pinned SHA-256 (`libil2cpp.so`):** `ED5B510562D576B4607790A5D8741920C3C08A256EFB223D95AC045C3455408E`
**Pinned SHA-256 (`global-metadata.dat`):** `CFC2B0DEBD688F23FF5731039808C17BCE6462F725314CAA823724136E4D6C36`
**Segment Mapping:** `LOAD[1]` (R-X) `off=0x0, va=0x0, filesz=0xF60030` (`va == file_offset`).
**Cave Allocation:** All 5 RX caves (`0x00E2B13C`, `0x00D929A8`, `0x00E346EC`, `0x00D8C1F0`, `0x00E2A2F0`) are non-overlapping and avoid `input-touch` caves (`0x00E2A780`, `0x00D87A6C`).

---

## Deliverable Files
- Patcher script: `d:\AI WORKSPACE\cfstuff\cfapk\patch-work\weapons\patch_weapons.py` (stdlib-only Python 3.13, supports `--dry-run`, `--bug <id>`, `--apply --out <path>`, fail-closed SHA-256, `orig_hex`, and overlap checks)
- Isolated guarded JSON patch manifests (`d:\AI WORKSPACE\cfstuff\cfapk\patch-work\weapons\patches\`):
  - `bug1_auto_reload.json` (5 entries, 248 bytes, RX cave `0x00E2B13C`)
  - `bug2_ammo_deduct_guard.json` (5 entries, 496 bytes, RX cave `0x00D929A8`)
  - `bug3_switch_cancel.json` (4 entries, 320 bytes, RX cave `0x00E346EC`)
  - `bug4_sniper_dual_scope.json` (5 entries, 184 bytes, RX cave `0x00D8C1F0`)
  - `bug5_grenade_infinite_ammo.json` (5 entries, 116 bytes, RX cave `0x00E2A2F0`)

---

## Bug-by-Bug Root Cause & Fix Summary

### Bug 1: "ammo reaching zero should auto reload until it has still remaining spare ammo"
- **Root Cause (ARM32):**
  - `as1.pcs` (`0x80A604`), `as1.tutusss` (`0x80B5AC`), `as1.<ki>d__108.MoveNext` (`0xD0B5A8`), and `as3.<ki>d__71.MoveNext` (`0xCE2200`) only check `wsil.fmms < 1` **before** firing (`0x80A834..0x80A83C`, `0x80B770..0x80B77C`, `0xA39E98..0xA39EA0`, `0xA3A164..0xA3A16C`).
  - When `as1.kis` (`0x80AE18`, at `0x80AFA4..0x80AFC0`), `as1.<ki>d__108.MoveNext` (`0xD0B744..0xD0B780`), or `as3.<ki>d__71.MoveNext` (`0xCE2350..0xCE236C`) decrements `wsil.fmms` (`+0x3C`) to `0`, none of them trigger a reload (`as1.tutu` `0x80AB44` / `as1.tutup` `0x80A934` / `as3.tutu` `0xA3A37C`). Reload only starts on the *next* trigger pull after the magazine is already empty.
- **Verified Native Fix (`bug1_auto_reload.json`):**
  - Hooks `as1.pcs` (`0x0080A894`), `as1.tutusss` (`0x0080B7D4`), `as1.<ki>d__108.MoveNext` (`0x00D0B780`), and `as3.<ki>d__71.MoveNext` (`0x00CE236C`) into RX cave `0x00E2B13C`.
  - Immediately after `fmms` is decremented, if `wsil.fmms <= 0`, `wsil.ammx > 0` (`+0x34` spare ammo), and `!rels`, the helper triggers `as1$$tutup` (for shotguns where `wsil.喷子` `+0x78 != 0`), `as1$$tutu` (for rifles/SMGs), or `as3$$tutu` (for snipers).

### Bug 2: "when using rifle or smg or any fast shooting, when i press shoot, it still deducts the ammo (including during death/reload/cooldown/invalid state!)"
- **Root Cause (ARM32):**
  - `as1.kis` (`0x80AE18`) unconditionally executes `wsil.fmms -= 1` (`0x80AFA4..0x80AFC0`) without checking `as1.se`, `as1.rels`, `wsil.huan` (`+0x61`), `wsil.fmms > 0`, or player alive state.
  - `as1.tutusss` (`0x80B5AC`) checks `as1.rels` (`+0x4C`) and `nextfire` cooldown (`+0x150`), but does **not** check `as1.se`, `wsil.huan`, or player death (`moskket.moskkets` -> `tdhps.hp`/`复活中`, `grhp.hp`, `tzhp.hp`).
  - `as1.<ki>d__108.MoveNext` (`0xD0B744`) and `as3.<ki>d__71.MoveNext` (`0xCE2350`) deduct `wsil.fmms` inside the coroutine resume without re-checking `se`, `rels`, `huan`, `fmms > 0`, or player alive state.
- **Verified Native Fix (`bug2_ammo_deduct_guard.json`):**
  - Adds `is_player_alive()` in RX cave `0x00D929A8` reading `moskket_TypeInfo` (`0x00FCEC50`) -> `moskket.moskkets` -> `tdhps` (`+0x28`: `hp > 0 && !复活中`), `grhp` (`+0x8C`: `hp > 0`), `tzhp` (`+0x7C`: `hp > 0`).
  - Guards `as1.kis` (`0x0080AE18`), `as1.tutusss` (`0x0080B638`), `as1.<ki>d__108.MoveNext` (`0x00D0B744`), and `as3.<ki>d__71.MoveNext` (`0x00CE2350`) so ammo is never deducted when `!se`, `rels != 0`, `wsil.huan != 0`, `fmms <= 0`, or player is dead.

### Bug 3: "i cant switch to cancel scope and cancel fire, grenades when get switched, will still shoot later"
- **Root Cause (ARM32):**
  - **Sniper (`as3`):** `as3.OnDisable` (`0xA39828`) only resets `playeram.ShootSensitivity = 1.8f` (`+0x30`) and returns. It leaves `as3.sma` (`+0xDC`), `as3.kens` (`+0xE4`), `as3.dowe` (`+0xCC`), `as3.rels` (`+0x48`), `as3.seed` (`+0xD8`), `as3.seea` (`+0xD9`), `as3.plen`/`plen1`, and `fps.i.jus` (`+0x5C`) dirty across weapon switches.
  - **Grenade (`as4`):** `as4` has **no `OnDisable` method**; switching away while `as4.se == 1` (`+0x18`) leaves `se=1` (and `Reload` coroutine stops when the GameObject disables, or `sp` clears), so switching back to `as4` immediately enters the release-throw branch (`0xA3AC44`) and throws the grenade.
  - **Rifle/SMG (`as1`):** `as1` has **no `OnDisable` method**, leaving `dowe` (`+0xB8`), `tutus` (`+0xCC`), `tks` (`+0x171`), `rels` (`+0x4C`), and `scontinuity` (`+0x169`) dirty across switches.
- **Verified Native Fix (`bug3_switch_cancel.json`):**
  - Hooks `as3.OnDisable` (`0x00A39828`) in RX cave `0x00E346EC` to reset `sma`, `kens`, `dowe`, `rels`, `seed`, `seea`, deactivate `plen`, activate `plen1`, and clear `fps.i.jus = 0`.
  - Hooks `as4.Update` (`0x00A3ABB0`) and `as1.Update` (`0x0080B8C4`) using 1-byte padding (`as4+0x39`, `as1+0x172`) to track `Time.get_frameCount() & 0xFF`; on a frame gap (weapon was disabled and re-enabled), clears `as4.se/sp/dwee` and `as1.dowe/tutus/tks/rels/scontinuity`.

### Bug 4: "most sniper should have two scope in them, find out why it isnt present"
- **Root Cause (ARM32 + Asset):**
  1. **Native ARM32 (`as3.pcs` & `as3.pes` & `fps.Update`):**
     - `as3.pcs` (`0xA39DFC..0xA39E24`) uses a binary `kens` (`+0xE4`) toggle (`0 -> 1 -> 0`) on right-click (`GetMouseButtonDown(1)`), entering `juss` (`sma = 1`) and immediately resetting `sma = 0` on the next click instead of stepping `sma: 0 -> 1 -> 2 -> 0`.
     - `as3.pes` (`0xA3A264..0xA3A2AC`) only checks `sma == 1` (`0xA3A288`) for fire-unscope (`jusssup`), and `as3.pcs` (`0xA39E44`) only checks `sma == 1`.
     - `fps.Update` (`0xA050BC..0xA05168`) checks `fps.jus != 0` (`+0x5C`) and always lerps FOV to `20.0f` (`0x41A00000`, `vmov.f32 s0, #imm(0x34)` at `0xA050E4` and `movt r1, #0x41A0` at `0xA05134`), with no second zoom stage (`10.0f`).
  2. **Asset/Prefab Finding (`assets/bin/Data/data.unity3d` — NOT byte-patched here):**
     - Whether a sniper weapon uses `as3` (scoped sniper script) vs `as1`, and its `plen` scope texture/UI prefab configuration, is serialized per-weapon prefab in `data.unity3d`. Any sniper prefab in `data.unity3d` configured with `as1` instead of `as3` (or missing `plen` / `plen1` references) requires a `data.unity3d` prefab/asset update.
- **Verified Native Fix (`bug4_sniper_dual_scope.json`):**
  - Hooks `as3.pcs` (`0x00A39DFC`) in RX cave `0x00D8C1F0` to cycle `as3.sma` (`0 -> 1 -> 2 -> 0`), set `playeram.ShootSensitivity = 0.25f` and `fps.i.jus = 2` on stage 2.
  - Patches `as3.pcs` (`0x00A39E44`) from `bne` to `blt` so firing while `sma >= 1` (both stage 1 and stage 2) unscopes.
  - Hooks `fps.Update` (`0x00A050E4`, `0x00A05134`) so `fps.jus == 2` zooms to `FOV = 10.0f` (`0x41200000`) while `fps.jus == 1` zooms to `FOV = 20.0f` (`0x41A00000`).

### Bug 5: "some grenades somehow have infinite ammo"
- **Root Cause (ARM32 + Asset):**
  1. **Native ARM32 (`as4.Update`, `as4.<Reload1>d__16.MoveNext`, `bens.Update`):**
     - `as4.Update` (`0xA3AB3C`) **never checks `bens.leis > 0`** (`[as4+0x10]+0x38`) before starting a throw (`0xA3AC28`) or releasing/instantiating the grenade (`0xA3AC44`).
     - `bens.Update` (`0xA431CC..0xA431D4`) checks `cmp r0, #0; beq 0xA43204` (`leis == 0` only!). If `as4` throws when `leis == 0` and `Reload1` (`0xCE25F0`) decrements `leis` to `-1`, `bens.Update` sees `leis != 0`, keeps `m4` (`+0x34`) active, and allows infinite negative-count throws!
  2. **Asset/Prefab Finding (`assets/bin/Data/data.unity3d`):**
     - Any grenade prefab in `data.unity3d` missing a valid `bens` component reference or having an abnormally high initial `bens.leis` value is an asset/prefab configuration in `data.unity3d`.
- **Verified Native Fix (`bug5_grenade_infinite_ammo.json`):**
  - Patches `bens.Update` (`0x00A431D4`) from `beq` to `ble` so `leis <= 0` deactivates grenade slot `m4`.
  - Hooks `as4.Update` (`0x00A3AC28`, `0x00A3AC44`) in RX cave `0x00E2A2F0` to require `bens != null && bens.leis > 0` before starting or releasing a throw (clearing `se/sp/dwee` if empty).
  - Hooks `as4.<Reload1>d__16.MoveNext` (`0x00CE25F0`) to clamp `bens.leis >= 0` (`subs r0, r7, #1; movlt r0, #0`).
