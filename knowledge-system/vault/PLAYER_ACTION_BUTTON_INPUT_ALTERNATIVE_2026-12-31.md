# Alternative player multitouch mechanism: action widgets, not just look

**Original bounded evidence; no repair, APK, device or main change.** The user's movement/multiple-touch report does not identify a specific second control. This follow-up distinguishes independently received movement/action events from a possible dynamic HUD overlap or misleading control state. It does not rerun the prior look pressed-state or pointer policy tests.

## New findings

1. **Interactable is not an input-permission gate in these scoped original paths.** The native FP_Button generated Down callback (`D0D7B8–D0D8D0`) sets isPressed +1A, flips toggle +1B and captures event position without consulting Interactable +18. Drag (`D0D8D0–D0D9A0`) writes the positional input; Up (`D0D9A0–D0DA24`) clears touchInput +28/+2C and held +1A, irrespective of Interactable. Update computes delta first; its pressed visual-alpha branch checks Interactable at `D0D45C–D0D464`, while the subsequent Dynamic branch is independent. This is a scoped observation, not proof that the property was intended as a disabled-input contract or that external EventSystem/canvas admission never inhibits delivery.

   Live-widget `FP_Input.Run D10B48`, `Jump D10D48` and `Crouch D10C7C` tails consume held or toggle byte and do not read +18. So an already-delivered event on a widget with this field false can still report movement-action intent.

2. **The action widget's hit geometry need not be static.** The original `FP_Button.Update` at `D0D494–D0D5E8` checks Dynamic +19 and held +1A, converts dragInput +38/+3C in its canvas and writes the actual rect transform +50 position. When no longer held, `D0D5FC–D0D634` returns its rect to default anchored position +40/+44. Interactable=false does not skip this Dynamic check. If this same actual rect or its descendant is a raycast target, its second-touch hit area can move as a first finger drags an action button. This is a **specific conditional order-dependent overlap mechanism**, not proof that any installed scene enables Dynamic, has overlapping hit geometry, or that the user's failure is caused by it.

3. **Some action drags contribute view input separately.** FP_Input's ShotInput (`D0E474–D0E494`), TkiInput (`D0E57C–D0E59C`) and JumpInput (`D0E684–D0E6A4`) sample respective shotButton +20, tbutton +28, jumpButton +18 from Inputs, each reading the button's touchInput +28/+2C times deltaTime. As the prior [avatar mechanics audit](PLAYER_AVATAR_MECHANICS_2026-12-31.md) documents, the main camera consumer adds these with ordinary look input. Moving an action-button finger therefore need not mean the same thing as only pressing it; camera displacement can include more than the dedicated look pad. These are static input math observations, not measured output angles or proof of lost movement.

Original declaration source: [FP_Input / Inputs](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L180046-L180123), [FP_Button](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L180205-L180276). Native identity and bounded slice hashes in the [receipt](../evidence/manifests/PLAYER_ACTION_BUTTON_INPUT_ALTERNATIVE_2026-12-31.json).

## One original-code comparison

Six paired histories (three movement-action roles × two code biases; twelve individual histories; 60 admitted facade samples), compared Interactable=false versus true with **a separate joystick contact already held**. The actual FP_Button Down/Up admitted slices were executed; button held/toggle state then sampled by original FP_Input live-widget tails, for each role separately. No actual scene binding or pointer dispatcher was used. The initial joystick drag geometry is the prior host identity substitute.

| Role | Before first press → Down → Up → second Down → second Up | Difference false vs true |
|---|---|---|
| Run | 0, 1, 0, 1, 0 | None |
| Jump | 0, 1, 0, 1, 0 | None |
| Crouch toggle | 0, 1, 1, 0, 0 | None |

All six pairs matched; button events did **not** clear the independently held joystick or its stick offset in this constructed routing. This is a negative control against a global lock or mandatory mutual exclusion of movement/action flags. The crouch latch is intentionally a toggle in this original path; remaining true after Up is not labeled a defect. The FP_Controller, physics, cast/dispatch, dynamic rect geometry, camera and actual user gesture are not executed. [Reproduce comparison](../evidence/diagnostics/PLAYER_ACTION_BUTTON_INPUT_ALTERNATIVE_2026-12-31.md).

## Most useful next owner observation

On the existing installed variant, distinguish the second control involved:

- Hold the joystick and **tap** jump/crouch/run (whichever is normally available), keeping the joystick displaced. Reverse the order where practical; note whether movement stops on the additional touch, action release, or only while dragging. Separate this from look-area-only testing.
- If an action button visibly follows the thumb during a natural drag, note whether the movement/control symptom occurs when its position moves toward another input region, versus when the second touch is stationary. If the layout is unclear, say unknown. Do not modify the layout or install anything for this first observation.

No need to test visually disabled controls deliberately. A report that independent joystick and action appear to work separately but not together would narrow which boundary to observe next. If the failure happens specifically when the visible action control relocates, actual runtime receiver/hit testing and Dynamic/rectangle/raycast authority become the first source to check. If movement intent remains present while player position fails, check the real controller/physics consumer (including existing documented run/crouch/gating issues) instead of guessing an input widget fix.

**Gate remains HOLD.** The original code demonstrates a conditional input-admission/visual mismatch and possible moving-hit-region mechanism, but actual scene values, recipient routing, user gesture, or consumer outcome are not established. No repair is justified from these source observations alone. Stop here rather than repeatedly testing already-understood synthetic widget states.
