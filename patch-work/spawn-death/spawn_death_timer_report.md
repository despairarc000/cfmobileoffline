# Spawn, Death/Scope/Respawn & Timer Variable Audit Report

**Target Binary**: `lib/armeabi-v7a/libil2cpp.so` (SHA-256: `ED5B510562D576B4607790A5D8741920C3C08A256EFB223D95AC045C3455408E`)  
**Metadata**: `assets/bin/Data/Managed/Metadata/global-metadata.dat` (SHA-256: `CFC2B0DEBD688F23FF5731039808C17BCE6462F725314CAA823724136E4D6C36`)  
**ELF Layout**: `LOAD[1]` R-X `0x00000000..0x00F60030` (`va == file_offset`).

---

## 1. Bug 1 — Spawning Above the Floor

### Root Cause (ARM32 Native + Asset Evidence)
- Disassembly of all spawn and respawn routines (`fes.PlayerTransform` `0x009FE954`, `TD.fua` `0x00CFFE08`, `TD.chus` `0x004F9B68`, `TD.grup`/`blup` `0x004FB550`/`0x004FB774`, `GR.Start` `0x00D15BC0`, `grAI.oves` `0x00CEAD70`, `dz.chus`/`chusa` `0x009FA050`/`0x009FA248`, `ZJ.chus` `0x0080836C`, `ttl.chong`/`ove` `0x0058E688`/`0x0058E8AC`, `grhp.fuse` `0x00CEB5F4`, `tzhp.fuse` `0x00B6F49C`, `yhps.mnnh`/`mnnhd` `0x00B71A34`/`0x00B72330`) confirms **none** of them add a `+Y` offset in code.
- Instead, every spawn/reposition routine copies `spawnMarker.transform.position` directly to the player/bot `Transform.set_position` (`0x00432400`) without performing a downward `Physics.Raycast`.
- Because scene spawn markers in `assets/bin/Data/data.unity3d` (`gr_l`, `bl_l`, `出生点`, `root`) are placed elevated above the floor mesh, players and bots spawn mid-air.
- `FP_Controller.Start` (`0x00D0F404`) reads `CharacterController.get_height()` (`0x00CB3C84`) into `+0xDC` (default `2.0f`, `crouchHeight +0x24 = 1.0f`, `center.y = 0`). Thus the player's capsule bottom is at `transform.position.y - 1.0f`.

### Native Fix (`patches/bug1_spawn_floor.json`)
- **Unclaimed PIC Cave**: `0x00E35904` (204 bytes used out of 696 bytes).
- Calls `UnityEngine.Physics$$Raycast(Vector3 origin, Vector3 direction, out RaycastHit hitInfo, float maxDistance)` (`0x00CB4B54`) from `(x, y + 0.5f, z)` straight down `(0, -1.0f, 0)` up to `20.0f`.
- If hit, reads `RaycastHit.get_point` (`0x00CB70D0`) and sets `y = hit.point.y + 1.05f` (placing the `CharacterController` capsule bottom `0.05f` above the floor) before tail-calling `Transform.set_position` (`0x00432400`).
- **Hooked `BL 0x00432400` sites**:
  - `0x009FEA58` (`fes.PlayerTransform`)
  - `0x00CFFF1C`, `0x00D00054` (`TD.fua`)
  - `0x00B6F7C8` (`tzhp.fuse`)
  - `0x009FA154` (`dz.chus`)
  - `0x00B71F4C` (`yhps.<mnnh>d__30$$MoveNext`)
  - `0x00B72834` (`yhps.<mnnhd>d__29$$MoveNext`)
- **Asset Note**: Spawn marker GameObjects in `data.unity3d` remain elevated; the native raycast snaps player spawns/respawns to the floor at runtime without modifying `data.unity3d`.

---

## 2. Bug 2 — Clunky Death, Persistent Scope & Respawn Auto-Fire

### Root Cause
1. **Clunky death**: `yhps.<mnnh>d__30$$MoveNext` (`0x00B71A34`) and `yhps.<mnnhd>d__29$$MoveNext` (`0x00B72330`) disable `wuss` (`+0x44`, weapon rig) and the collider, spawn 3rd-person `ovepf` (`+0x18`), and wait — leaving the 1st-person camera static with no death tilt or cue.
2. **Scope stays on death**: `fps.fpss.jing` (`+0x5C`), `jinghf` (`+0x5D`), `suo` (`+0x60`), `suohf` (`+0x61`) are never cleared when `yhps` disables `wuss` on death, so `fps.Update` (`0x00A04D98`) keeps lerping `CameraT.fieldOfView` to `20.0f`. *(Note: `weapons` already hooks `as3.OnDisable` at `0x00A39828`; our patch does NOT touch `0x00A39828`.)*
3. **Respawn fires a shot**: `FP_Input.Shoot` (`0x00D0E6D8`) reads `FP_Input.FP_Inputs->mobileInputs (+0x14)->shootButton (+0x20)->isPressed (+0x1A)`. When `wuss`/`zhus` is disabled on death while firing, `FP_Button` (`isPressed +0x1A`, `clicked +0x1C`, `released +0x1D`) is never cleared (no `OnDisable` exists on `FP_Button`), so the moment `wuss` re-enables on respawn, `Shoot()` returns `true` and fires immediately.

### Native Fix (`patches/bug2_death_cue_scope_respawn.json`)
- **Unclaimed PIC Cave**: `0x00E2F1A8` (552 bytes used out of 688 bytes).
- **Death hooks**: `0x00B71B50` (`yhps.mnnh` `Collider.set_enabled`) and `0x00B72434` (`yhps.mnnhd` `wuss.SetActive(false)`):
  - Clears `fps.fpss` (`0x00FCEC20`) flags `jing`, `jinghf`, `suo`, `suohf` to `0`.
  - Clears `FP_Input.FP_Inputs` (`0x00FCD8BC`) `mobileInputs->shootButton` flags `isPressed (+0x1A)`, `clicked (+0x1C)`, `released (+0x1D)` to `0`.
  - Resets `Camera.main.fieldOfView = 60.0f` (`0x0056B800`) and applies a `25.0f` Z-roll death tilt (`Transform.set_localEulerAngles` `0x0043295C`) as a 1st-person death cue.
- **Respawn hooks**: `0x00B71E78` (`yhps.mnnh` `wudi = 100`) and `0x00B72760` (`yhps.mnnhd` `wudi = 100`):
  - Re-clears `fps.fpss` scope flags and `FP_Button` fire flags before weapon re-enable.
  - Restores `Camera.main.fieldOfView = 60.0f` and `localEulerAngles = (0, 0, 0)`.

---

## 3. Bug 3 — Timer Variable-by-Variable Audit (All 5 Timer Classes)

### Native Fix (`patches/bug3_timer_fixes.json`)
- **Unclaimed PIC Cave**: `0x00E2B6A0` (172 bytes used out of 676 bytes).
- **Hook**: `0x00591568` in `tztims.Update` (`0x005914F8`).
- **Root Cause Fixed**: `tztims.Update` decremented `m (+0x1C)` by `1` **every frame** (`SUB R5, R1, #1` at `0x00591578`) from `100` down to `0`, ignoring `Time.deltaTime` (`0x004314C0`) and `CountDownTime`/`GameTime`/`timer`. Thus `s (+0x20)` ticked at `FPS / 100` Hz (e.g. 0.6 Hz at 60 FPS). The cave accumulates `Time.deltaTime * 100.0f` into `GameTime (+0x14)` and decrements `m` / `s` in real wall-clock time.

### Complete Variable-by-Variable Audit Table

#### Class 1: `TestTimeBegin` (TDM Clock, `.ctor` `0x007F8734`, `Update` `0x007F85D0`, `CountDown` `0x00D07E14`)
| Field | Offset | Type | Initial Value | Readers | Writers | Status / Behavior |
|---|---|---|---|---|---|---|
| `timeLab` | `+0x0C` | `Text` | Scene-assigned | `CountDown.MoveNext` (`0x00D07E14`) | Scene / Inspector | **Works**: updated every 1s with `min:sec` string. |
| `initSeconds` | `+0x10` | `int` | `0` | **None** | **None** | **Dead/Unused**: never read or written in `TestTimeBegin` or anywhere in `libil2cpp.so`. |
| `nowSeconds` | `+0x14` | `int` | `0` | **None** | **None** | **Dead/Unused**: never read or written. |
| `saa` | `+0x18` | `bool` | `false` | `Update` (`0x007F85D0`) | `Update` (`0x007F85D0` clears to `0`) | **Works (trigger)**: if set `true`, resets `totalTime = 240.0f` and clears `saa = false`. |
| `visitBackTime` | `+0x1C` | `Text` | `null` | **None** | **None** | **Dead/Unused**: never read or written. |
| `totalTime` | `+0x20` | `float` | `100.0f` (`.ctor`), overwritten to `600.0f` by `TD.Awake` (`0x004F9644`) | `Update`, `CountDown.MoveNext` | `.ctor`, `TD.Awake`, `Update` (`240.0f` if `saa`), `CountDown` (`+= -1.0f`) | **Works**: counts down 1.0/sec via `WaitForSeconds(1.0f)` coroutine. |
| `sp` | `+0x24` | `bool` | `false` | `Update` (`0x007F85D0`) | `Update` (sets `1`), `CountDown` (clears `0`) | **Works**: coroutine re-entrancy guard. |

#### Class 2: `fenst` (Parkour / Run `sa=2` Timer, `.ctor` `0x009FE89C`, `Start` `0x009FE0B4`, `Update` `0x009FE6C8`)
| Field | Offset | Type | Initial Value | Readers | Writers | Status / Behavior |
|---|---|---|---|---|---|---|
| `url` | `+0x0C` | `string` | Scene/const | `Start` -> `sw(url)` | Scene | **Works (WWW)**: leaderboard URL. |
| `id` | `+0x10` | `string` | From `yinyong` | `hus` -> `sx`/`ssb` | `Start` (`0x009FE0B4`) | **Works**: player/level ID. |
| `sa` | `+0x14` | `Text` | Scene-assigned | `Update` (only when `zh==true`) | Scene | **Note**: not updated during run; `Update` only writes `saa` on finish. |
| `sa1` | `+0x18` | `Text` | Scene-assigned | **None** in `Update` | Scene | **Inactive** during active run. |
| `time` | `+0x1C` | `int` | `0` | `Update` (cast from `m_Timer`), `hus` | `Update` (`(int)m_Timer`) | **Works**: integer elapsed seconds. |
| `m_Timer` | `+0x20` | `float` | `0.0f` | `Update` (`0x009FE6C8`) | `Update` (`+= Time.deltaTime`) | **Works**: counts UP accurately with `Time.deltaTime`. |
| `zh` | `+0x24` | `bool` | `false` | `Update` | External finish trigger | **Works**: stops timer when `true`. |
| `kes` | `+0x25` | `bool` | `false` | `Update` | `Update` (sets `true` once `zh==true`) | **Works**: one-shot finish guard. |
| `sd`/`sd1`/`saa` | `+0x28..+0x30` | `Text` | Scene-assigned | `Update` (on finish) | Scene | **Works**: finish display. |

#### Class 3: `tztims` (Challenge / Wave `sa=5` Timer, `.ctor` `0x00591794`, `Update` `0x005914F8`)
| Field | Offset | Type | Initial Value | Readers | Writers | Status / Behavior |
|---|---|---|---|---|---|---|
| `CountDownTime` | `+0x10` | `float` | `0.0f` | **None** | **None** | **Dead/Unused**: never read or written. |
| `GameTime` | `+0x14` | `float` | `0.0f` | **None** (orig) -> **Cave** | **None** (orig) -> **Cave** | **Repurposed by Patch**: fractional centisecond accumulator (`+= dt * 100`). |
| `timer` | `+0x18` | `float` | `100.0f` (`.ctor`) | **None** | `.ctor` only | **Dead/Unused** in `Update`. |
| `m` | `+0x1C` | `int` | `100` (`.ctor`, `guan`) | `Update` | `.ctor`, `guan`, `Update` | **BUGGY (Fixed)**: orig decremented `-1/frame`; patched to `-dt*100`. |
| `s` | `+0x20` | `int` | `59` (`.ctor`, `guan`) | `Update` | `.ctor`, `guan`, `Update` | **BUGGY (Fixed)**: orig ticked at `FPS/100` Hz; patched to 1 Hz. |
| `se` | `+0x24` | `bool` | `false` | `Update` | `star` (`1`), `guan` (`0`), `Update` (`0` at `s<=0`) | **Works**: active flag. |
| `ob`/`aus`/`au` | `+0x28..+0x38` | `GameObject`/`AudioSource[]` | Scene-assigned | `star`, `guan`, `Update` | Scene | **Works**: `s==56` activates `aus`; `star`/`guan` play `au[0]`/`au[1]`. |

#### Class 4: `daojishi` (Escape/Infection Countdown, `.ctor` `0x009F3F58`, `Update` `0x009F322C`)
| Field | Offset | Type | Initial Value | Readers | Writers | Status / Behavior |
|---|---|---|---|---|---|---|
| `timer` | `+0x10` | `float` | `0.0f` | `Update` | `Update` (`+= Time.deltaTime`, reset `0` at `>=1.0f`) | **Works**: accurate 1s accumulator. |
| `sd` | `+0x14` | `int` | Scene (`>0`) | `Update` | `Update` (`-= 1` per 1s) | **Works**: countdown integer, updates `yinyong.text` & `mu[sd-1]`. |
| `ctsil` / `tsil` | `+0x24` / `+0x28` | `int` | Scene | `Update` | External | **Works**: synced to `tct (+0x60)` and `tt (+0x64)`. |
| `ctee` / `dc` / `see` | `+0x38` / `+0x44` / `+0x68` | `bool` | `true` (`.ctor`) | `Update` | `Update` | **Works**: state guards. |
| `wsd` | `+0x3C` | `float` | `0.0f` | `Update` | `Update` | **Works**: round/wave timer. |

#### Class 5: `jishiq` (Round Timer linked to `daojishi`, `Update` `0x00CD1F08`, `jie` `0x00CD20A0`, `kenss` `0x00CECA08`)
| Field | Offset | Type | Initial Value | Readers | Writers | Status / Behavior |
|---|---|---|---|---|---|---|
| `s1` | `+0x0C` | `float` | `0.0f` | `Update` | `Update` (`+= Time.deltaTime`, reset `0` at `s2>=60`) | **Works**: accurate seconds accumulator. |
| `s2` | `+0x10` | `int` | `0` | `Update` | `Update` (`(int)s1`, reset `0` at `>=60`) | **Works**: seconds `0..59`. |
| `s3` | `+0x14` | `int` | `0` | `Update` | `Update` (`+= 1` at `s2>=60`) | **Works**: minutes; calls `jie()` when `s3 == 3`. |
| `w2` | `+0x1C` | `Text` | Scene-assigned | `Update` | `Update` (`s3:s2`) | **Works**: UI clock text. |
| `ken` | `+0x20` | `bool` | `false` | `Update` | `jie()` (clears `0`) | **Works**: active flag. |
| `tte` | `+0x34` | `GameObject` | Scene-assigned | `jie()` | `jie()` (`SetActive(true)`) | **Works**: end-round object + `kenss` 5s coroutine. |
