# CF Mobile (`libil2cpp.so` ARMv7) Input & Multi-Touch Root Cause & Patch Report

## 1. Executive Summary & Deliverables

All deliverables reside in `d:\AI WORKSPACE\cfstuff\cfapk\patch-work\input-touch\`:

| Deliverable | Path | Purpose |
| :--- | :--- | :--- |
| **Bug 1 Guarded Manifest** | [patch_bug1_multitouch.json](file:///d:/AI%20WORKSPACE/cfstuff/cfapk/patch-work/input-touch/patch_bug1_multitouch.json) | 12 entries (1,176 B code cave `@ 0x00E2A780` + 11 hooks) fixing `FP_Joystick`, `FP_Button`, and `Fpss` `pointerId` interference & delta jumps. |
| **Bug 2 Guarded Manifest** | [patch_bug2_look_jump.json](file:///d:/AI%20WORKSPACE/cfstuff/cfapk/patch-work/input-touch/patch_bug2_look_jump.json) | 5 entries (704 B code cave `@ 0x00D87A6C` + 4 hooks) fixing `FP_Lookpad` shared-baseline look-down jump, `pointerId` isolation, split-receiver drag adoption, and spike clamp. |
| **Standalone Guarded Patcher** | [patch_input_touch.py](file:///d:/AI%20WORKSPACE/cfstuff/cfapk/patch-work/input-touch/patch_input_touch.py) | Stdlib-only Python 3.13 CLI supporting `--dry-run`, `--apply`, `--rollback`, `--bug {bug1,bug2,all}`, fail-closed SHA-256 / `PF_X` / `orig_hex` / non-overlap checks, and write refusal on immutable originals. |
| **Analysis & Verification Report** | [input_touch_report.md](file:///d:/AI%20WORKSPACE/cfstuff/cfapk/patch-work/input-touch/input_touch_report.md) | This document. |

Immutable originals verified untouched (`SHA-256` matches pinned values):
- `lib\armeabi-v7a\libil2cpp.so`: `ED5B510562D576B4607790A5D8741920C3C08A256EFB223D95AC045C3455408E`
- `assets\bin\Data\Managed\Metadata\global-metadata.dat`: `CFC2B0DEBD688F23FF5731039808C17BCE6462F725314CAA823724136E4D6C36`

---

## 2. Root Causes

### 2.1 Bug 2 — "Touch anything that isn't a button while holding joystick & panning view → instant look down"
- **Affected methods:** `FP_Lookpad.<SetupListeners>b__8_0` (`0x00D12D74`, PointerDown `2`), `b__8_1` (`0x00D12E54`, Drag `5`), `b__8_2` (`0x00D12F24`, EndDrag `14`), `FP_Lookpad.Update` (`0x00D12D08`), consumed by `FP_CameraLook.Update` (`0x00D0DCCC..0x00D0E29C`).
- **Mechanism:**
  1. `FP_Lookpad` acts as the background non-button touch catcher. Neither `b__8_0` nor `b__8_1` checks `PointerEventData.pointerId` (`+0xB0`).
  2. When Finger A is panning the camera and Finger B taps any non-button screen region hit by `FP_Lookpad`, `b__8_0` runs `prevDelta = dragInput = eventData.position` (`+0x14/+0x18`, `+0x1C/+0x20` from `eventData+0xB4/+0xB8`), overwriting Finger A's baseline with Finger B's coordinates.
  3. On the next `OnDrag` from Finger A (`b__8_1`), `dragInput` is set to Finger A's position while `prevDelta` holds Finger B's position (or lower/higher screen coordinates). `FP_Lookpad.Update` computes `touchInput = (dragInput - prevDelta) / Time.deltaTime` without clamping or syncing `prevDelta = dragInput` until `EndDrag`, producing a massive single-frame delta fed into `FP_CameraLook.Update` (`rotationY`, written to `localEulerAngles.x = -rotationY`), snapping the player's view straight down.
  4. `b__8_2` (`EndDrag`, event `14`) also zeroes `touchInput` and `isPressed` (`+0x24`) without checking `pointerId` and without syncing `prevDelta = dragInput`. Additionally, taps without drag never trigger `EventTriggerType.EndDrag (14)`.
- **Secondary button contribution:** `FP_Button` (`b__19_0/1/2` @ `0x00D0D7B8/D0D8D0/D0D9A0`, `Update` @ `0x00D0D3C0`) and `Fpss` (`b__19_0/1/2` @ `0x00D15650/D15768/D15838`, `Update` @ `0x00D15258`) exhibit the same missing `pointerId` filter and unclamped `dragInput - prevDelta` division in `Update`, which `FP_Input.ShotInput`/`TkiInput`/`JumpInput` add directly to camera look rotation.

### 2.2 Bug 1 — "Not multi-touch sometimes / can't walk while scoping in some cases"
Three interacting causes were identified:
1. **Native Cause 1A (`FP_Joystick` lacks `pointerId` ownership):**
   `FP_Joystick.OnPointerDown` (`0x00D11D54`), `OnDrag` (`0x00D11FFC`), and `OnPointerUp` (`0x00D120CC`) never inspect `eventData.pointerId` (`+0xB0`). Any second touch hitting or lifting off `FP_Joystick` hijacks `stickOffset` or calls `OnPointerUp` (`0x00D12108: strh r1, [r4, #40]` setting `_returnHandle=1, pressed=0`), cancelling walking mid-touch.
2. **Native Cause 1B (`FP_Button` and `Fpss` lack `pointerId` ownership):**
   `FP_Input.Miao()` (`0x00D11698`) reads `runButtom.released` (`+0x1D`) and `FP_Input.Tki()` (`0x00D11764`) reads `tbutton.isPressed` (`+0x1A`). Neither `FP_Button` nor `Fpss` filters `pointerId`, so a second finger hitting/leaving the scope/fire/run button flips `toggle` (`+0x1B`) or clears `isPressed` (`+0x1A`) while the first finger is still held. (`FP_Controller.canControl` `+0x0D` and `FP_Joystick.isEnabled` `+0x2A` are NOT disabled by scoping itself—only by death/menu/spawn scripts such as `tdhps`/`moskket`/`medical`.)
3. **Scene/Asset Finding 1C (`data.unity3d` — HUD Scope Overlay Raycast Blocking, Outside `libil2cpp.so` Scope):**
   `as3.<jusss>` (`0x00CE1E94..0x00CE1FC4`) activates the scope UI GameObject `[as3+0x40]` (`SetActive(true)` at `0x00CE1F68`) and hides `[as3+0x44]`; `as3.<juss>` (`0x00CE2058..0x00CE216C`) reverses them on unscope. Because Unity scenes (`level0..level50`) route touch via `EventSystem` + `GraphicRaycaster`, if the scope overlay UI `Image`/`RawImage` in `assets\bin\Data\data.unity3d` has `m_RaycastTarget = 1` covering the left/joystick or right/lookpad region, **new** `PointerDown` touches initiated after scoping are intercepted by the overlay before reaching `FP_Joystick`/`FP_Lookpad` (whereas an already-held joystick drag persists until lift).
   - **Action for Asset/Scene Pipeline (`data.unity3d`, immutable to `@input-touch`):** Ensure the full-screen scope vignette/crosshair `Image`/`RawImage` objects toggled by `as3.<jusss>` have `m_RaycastTarget = 0` across gameplay levels (`level*` in `data.unity3d`), and avoid `Input.GetTouch(0)`-only legacy helpers (`CameraRotate.Update` @ `0x00783690`, `viewzn.Update`, `TestInput.Update`).

---

## 3. ARM32 Native Design & Patch Architecture

All native patches live inside the executable RX `PT_LOAD[1]` segment (`file_offset == rva`, delta `0x0`) with 100% PIC/ASLR-safe relative addressing (`ldr reg, [pc, #imm]` + `ldr reg, [pc, reg]` for `GOT_POINTER_EVENT_DATA @ 0x00FFA288`), zero-filled padding caves verified before insertion, and non-overlapping ranges:

- **Bug 2 Code Cave:** `0x00D87A6C` (used **704 / 1,584 bytes** available zero-run `0x00D87A6C..0x00D8809C`).
- **Bug 1 Code Cave:** `0x00E2A780` (used **1,176 / 1,568 bytes** available zero-run `0x00E2A780..0x00E2ADA0`).
- **Reserved Instance Padding Fields (4-byte/2-byte aligned, zero-initialized by IL2CPP `Object::New`):**
  - `FP_Lookpad`: `+0x25` (`uint8 has_owner`), `+0x26..+0x27` (`int16 owner_id`).
  - `FP_Joystick`: `+0x2B` (`uint8 owner_tok`: `0` = unowned, `((pointerId + 16) & 0xFF) or 0xFF`).
  - `FP_Button` & `Fpss`: `+0x1E` (`uint8 has_owner`), `+0x1F` (`int8 owner_id`).

### 3.1 Minimal-Repair & Split-Receiver Compliance (`PLAYER_TOUCH_MINIMAL_REPAIR_ADMISSION_2026-12-31.md`)
1. **Retains `EventTriggerType.EndDrag (14)` on `FP_Lookpad`:** Does not alter `SetupListeners` or substitute `PointerUp (3)`.
2. **Stale No-Drag Tap Recovery:** Because a tap without drag never fires `EndDrag (14)`, `is_touch_alive(owner_id)` scans `Input.get_touchCount` (`0x00CBE2BC`) and `Input.GetTouch` (`0x00CBDCE8`, checking `m_FingerId` at `+0x00` and `m_Phase < 3` at `+0x24`, treating mouse `pointerId < 0` as alive) in `Down`/`Drag`/`Update` so lifted pointers never lock out subsequent touches.
3. **Split-Receiver Drag Adoption:** If `OnDrag` arrives while `has_owner == 0` (pointer pressed on another object then dragged into receiver, or cleared by focus/deactivation), the handler adopts ownership and sets `prevDelta = dragInput = eventData.position` (`0` jump on takeover frame).
4. **Always-Sync `prevDelta` + Spike Clamp:** `Update` unconditionally syncs `prevDelta = dragInput` every frame and zeroes `(touchInput.x, touchInput.y)` if `dt <= 1e-6f`, `|dx| > 300.0f`, `|dy| > 300.0f`, or `NaN` (using `vcmpe.f32` + `vmrs apsr_nzcv, fpscr` + `ble`/`bhi`).

---

## 4. Hook Disassembly (Original vs. Patched)

### 4.1 Bug 2 (`FP_Lookpad`) Hooks
| Patch ID | Offset / RVA | Original Word & Disassembly | Patched Word & Disassembly | Cave Entry |
| :--- | :--- | :--- | :--- | :--- |
| `bug2_lookpad_down_hook` | `0x00D12E10` | `0100A0E3` (`mov r0, #1`) | `32D301EA` (`b 0x00d87ae0`) | `lookpad_down` |
| `bug2_lookpad_drag_hook` | `0x00D12EFC` | `B40096E5` (`ldr r0, [r6, #180]`) | `10D301EA` (`b 0x00d87b44`) | `lookpad_drag` |
| `bug2_lookpad_enddrag_hook` | `0x00D12F30` | `0040A0E1` (`mov r4, r0`) | `1FD301EA` (`b 0x00d87bb4`) | `lookpad_enddrag` |
| `bug2_lookpad_update_hook` | `0x00D12D14` | `050A90ED` (`vldr s0, [r0, #20]`) | `D3D301EA` (`b 0x00d87c5c`) | `lookpad_update` |

### 4.2 Bug 1 (`FP_Joystick`, `FP_Button`, `Fpss`) Hooks
| Patch ID | Offset / RVA | Original Word & Disassembly | Patched Word & Disassembly | Cave Entry |
| :--- | :--- | :--- | :--- | :--- |
| `bug1_joystick_down_hook` | `0x00D11D90` | `010CA0E3` (`mov r0, #0x100`) | `9C6204EA` (`b 0x00e2a808`) | `joy_down` |
| `bug1_joystick_drag_hook` | `0x00D12038` | `08008DE2` (`add r0, sp, #8`) | `0A6204EA` (`b 0x00e2a868`) | `joy_drag` |
| `bug1_joystick_up_hook` | `0x00D120CC` | `30482DE9` (`push {r4, r5, r11, lr}`) | `FC6104EA` (`b 0x00e2a8c4`) | `joy_up` |
| `bug1_button_down_hook` | `0x00D0D860` | `1B00D4E5` (`ldrb r0, [r4, #27]`) | `2D7404EA` (`b 0x00e2a91c`) | `btn_down_fp` |
| `bug1_button_drag_hook` | `0x00D0D978` | `B40096E5` (`ldr r0, [r6, #180]`) | `157404EA` (`b 0x00e2a9cc`) | `btn_drag_common` |
| `bug1_button_up_hook` | `0x00D0D9A0` | `30482DE9` (`push {r4, r5, r11, lr}`) | `2F7404EA` (`b 0x00e2aa5c`) | `btn_up_fp` |
| `bug1_button_update_hook` | `0x00D0D40C` | `0C0A94ED` (`vldr s0, [r4, #48]`) | `C67504EA` (`b 0x00e2ab10`) | `btn_upd_fp` |
| `bug1_fpss_down_hook` | `0x00D156F8` | `1B00D4E5` (`ldrb r0, [r4, #27]`) | `895404EA` (`b 0x00e2a924`) | `btn_down_fpss` |
| `bug1_fpss_drag_hook` | `0x00D15810` | `B40096E5` (`ldr r0, [r6, #180]`) | `6F5404EA` (`b 0x00e2a9cc`) | `btn_drag_common` |
| `bug1_fpss_up_hook` | `0x00D15838` | `30482DE9` (`push {r4, r5, r11, lr}`) | `8B5404EA` (`b 0x00e2aa64`) | `btn_up_fpss` |
| `bug1_fpss_update_hook` | `0x00D152A4` | `0C0A94ED` (`vldr s0, [r4, #48]`) | `225604EA` (`b 0x00e2ab18`) | `btn_upd_fpss` |

---

## 5. Edge Cases Handled

1. **Foreign `PointerDown` / `PointerUp` / `EndDrag` while active finger is held:** Ignored without resetting `isPressed`, `toggle`, `pressed`, `_returnHandle`, or `prevDelta`.
2. **Stale/Orphan Touch Recovery:** If the owning finger ends outside `EndDrag`/`PointerUp` (e.g., no-drag tap on `FP_Lookpad`, OS/Unity touch cancel), `alive_b1`/`alive_b2` detects `m_Phase >= 3` or absence from `Input.touches` and unlocks ownership so the next touch works immediately.
3. **Mouse / Editor Synthetic `pointerId < 0`:** `FP_Lookpad` stores full `int16` (`strh`/`ldrsh`); `FP_Button`/`Fpss` store `int8` (`[-128..127]`, falling back to unowned if out of range); `is_touch_alive` returns `1` for negative `pointerId`.
4. **Zero `Time.deltaTime`, `>300 px/frame` jump, or `NaN`:** `vcmpe.f32` + `vmrs` rejects `dt <= 1e-6f`, `|dx| > 300.0f`, `|dy| > 300.0f`, and `NaN`, emitting `(0, 0)` look velocity while syncing `prevDelta = dragInput`.

---

## 6. Host Verification Results

All checks ran against the final generated JSON manifests (`17` patches, `1,940` total patched bytes) with the unmodified original `libil2cpp.so` (`SHA-256 = ED5B510562D576B4607790A5D8741920C3C08A256EFB223D95AC045C3455408E`):

1. **ARMv7 + VFPv3 Instruction-Level Host Emulation (`scratch/verify_input_touch.py`):**
   - `[PASS] Bug 2 FP_Lookpad ARMv7 simulation (all 7 sub-cases)`: normal pan (`1200, 600`), simultaneous second-finger non-button tap without jump (`900, 300`), foreign `EndDrag` ignored while panning, owner `EndDrag` cleanup & baseline sync, no-drag tap orphan recovery in `Update`, split-receiver `OnDrag` adoption with `0` delta, and `>300 px` spike clamp to `(0, 0)`.
   - `[PASS] Bug 1 FP_Joystick + FP_Button + Fpss ARMv7 simulation (all cases)`: simultaneous walk + foreign Down/Up isolation, split-receiver joystick drag adoption, `FP_Button` and `Fpss` `toggle` & `isPressed` isolation under multi-touch, `Update` smooth delta + `>300 px` spike clamp + orphan release, and clean owner `Up`. (Unity UI layout/coroutine calls outside the patched touch paths were stubbed at `BL` boundaries.)
2. **CLI Guard, Apply, Rollback & Builder Schema Dry-Run:**
   - `patch_input_touch.py --apply` -> `--rollback` on temp copy restored exact original `SHA-256` (`ED5B510562D576B4607790A5D8741920C3C08A256EFB223D95AC045C3455408E`); fail-closed negative tests rejected byte corruption and refused overwriting immutable originals.
   - `patch_input_touch.py --dry-run`: `[dry-run] PASS (all): 17 patches validated (1940 bytes total)`.
   - `builder/apply_patches.py --patches patch_bug1_multitouch.json patch_bug2_look_jump.json --dry-run`: `[DRY-RUN] Validation PASSED. No files written.` (all 17 entries validated).
