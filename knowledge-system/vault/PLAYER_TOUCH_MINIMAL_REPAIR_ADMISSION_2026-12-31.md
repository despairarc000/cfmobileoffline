# Minimal original touch repair admission — decision HOLD

**User goal: make move/look genuinely simultaneous and fix input bugs.** A reversible local correction was considered, not an arbitrary new architecture. Source baseline `5e3756d572c3679337734c5bbffd4affbe9dc336`; original archived native `2401fc1c29241fdfddc91938141e3197adf004a2` (archive manifest SHA-256 `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`). No patch is published: the minimum safe control/lifetime authority is not established.

## What is new, and why clearing pressed is not enough

- `FP_Lookpad.Start D12868` calls SetupListeners at `D128A0`. The registration body acquires the widget's GameObject (`D12990–D12998`), obtains a component and stores the declared EventTrigger reference at `D129C0`; it appends listener entries Down=2, Drag=5, EndDrag=14. This confines the intended trigger component to its own object, but does not prove the active HUD hierarchy, existing serialized listeners, actual split press/drag receivers, or whether another compatible component receives the same event.
- The original **FP_Input.LookInput live-widget branch** `D0E36C–D0E38C`, after its instance lookup/liveness checks, directly reads the look widget's touchInput +C/+10 and multiplies by Time.deltaTime. It does not read isPressed +24 or call its getter. Original look Update samples previous/drag coordinates whether pressed is false or true. The separately declared IsPressed getter `D12D64` does read the bool; alternate callers/scene consumers remain unresolved.

A new narrowly scoped original ARM32 host test executed the actual look Update and admitted **FP_Input** facade tail, changing only pressed. Eight paired histories (two code biases × four coordinate fixtures) gave identical output for false and true, across two consecutive frames per state (32 paired Update+facade samples). No new model or modified game code.

| Identical inputs except pressed | First facade sample, pressed=false | First facade sample, pressed=true | Following sample |
|---|---:|---:|---:|
| Stationary | (0,0) | (0,0) | (0,0) |
| Ordinary delta | (+3,+1) | (+3,+1) | (0,0) |
| Shared look baseline counterexample | (−97,−59) | (−97,−59) | (0,0) |
| Unconsumed release-before-update fixture | (+10,−5) | (+10,−5) | (0,0) |

[Machine receipt and original slice hashes](../evidence/manifests/PLAYER_TOUCH_MINIMAL_REPAIR_ADMISSION_2026-12-31.json) • [reproduction](../evidence/diagnostics/PLAYER_TOUCH_MINIMAL_REPAIR_ADMISSION_2026-12-31.md). The native facade tail is admitted after component/liveness decisions; deltaTime is supplied in host and no camera or Android controller executes. Thus resetting pressed alone cannot be claimed to correct the observed raw-look delta path. An unqualified pressed check could conversely suppress a previously accepted drag. This is **new original-code evidence**, not a repeat of the 64 callback histories or 2,391 authored-model histories.

## Why the tempting very small changes fail admission

| Candidate | Decision and concrete regression risk |
|---|---|
| Replace Lookpad EndDrag registration (14) with PointerUp (3) | **NO-GO as a standalone immediate change.** A real stock drag receiver can differ from press receiver. The original dispatcher sends early Up to the old press receiver, then Drag to the other receiver, and only delivers end-of-drag to the drag target. Replacement removes the existing proper drag-end path. |
| Add unqualified PointerUp alongside EndDrag | **HOLD.** Could resolve the possible no-drag latch, but two contacts can target the same widget and the shared flag/terminal callback has no current-owner identity. Up from another contact can clear current state; multiple terminal notifications must be idempotent. Also need proof actual trigger binding and any existing serialized Up listeners. |
| Gate look Update/GetInput on pressed | **NO-GO standalone.** Original admitted non-pressed drag/last-delta results are nonzero, including ordinary-sized motion. Changing that alone can suppress valid continued drag or residual behavior without repairing ownership. |
| Reset all input at each release or after a quiet period | **NO-GO.** Existing original and model studies show two separate controls can be valid simultaneously. Motion inactivity is not contact absence. |
| Scope a qualified PointerUp to the exact live look owner and retain EndDrag | **Smallest plausible future candidate**, subject to actual source evidence. At the widget level an early Up can release a press receiver, not globally end the physical finger. Need active receiver routing, a valid typed event and verified contact lifetime (or proven upstream ordering), matching local capture, no-drag/recognized-drag terminal rules and disable/reset authority. No safe existing owner storage exists in the reviewed widget fields. No native placement/ABI/write authorization is inferred. |

Independent correction QA agreed these standalone variants do not satisfy ordinary, split-receiver and overlap compatibility. Original [native admission](PLAYER_POINTER_NATIVE_ADMISSION_2026-12-31.md) shows both UI module deactivation paths clear pointer metadata and hover without explicit terminal callback fanout. Original joystick Enable only sets its enabled bool, not ownership/pressed. No additional patch candidate became eligible by assuming this library will always deliver a final pointer event.

## Smallest next decision boundary (not another research loop)

Use the already-installed variant and the [existing touch observation card](PLAYER_TOUCH_OBSERVATION_RECEIPT_2026-12-31.md) if convenient. No install, patch or extra tooling required:

1. Tap empty look space without deliberately swiping; release. Then immediately attempt normal swipe. Is there a lasting problem?
2. Hold joystick and drag look. Lift just look, keep moving. Reverse the order, lift just joystick and keep swiping. Which action stops, and on second contact/down, movement, or lift?

These observations narrow the reported issue without pretending to prove internal callbacks. The smallest actual implementation prerequisite is an independently established active look EventTrigger and distinct/matching press and drag **receiver instances**, followed by a trustworthy same-contact terminal/reset observation for tap vs recognized drag and pair. An owner visual response alone cannot establish object bindings. If correct independent input values are observed but the controller/camera suppresses motion, investigate that demonstrated consumer instead of changing widget listeners.

**Current output: research-only HOLD; no patch, APK, new game asset, install, device operation or production gameplay change.** Preserve the prior original evidence and avoid repeating generic scenarios. The next new action should be collecting the discriminating observation or obtaining authorized already-available active pattern evidence, not rerunning these original traces.
