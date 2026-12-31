# Original input-module entry can distinguish real multi-touch from a mouse fallback

**Bounded original ARM32 CPU execution; not a live Android observation or input patch.** Prior analysis established that both original real-touch iterators can enumerate independent contacts, and the separate widget tests proved qualified move/look can coexist. This new test examines the upstream question: does every entry into the UI module necessarily take that real-touch path?

## New original-source result

The complete authorized owner native library was read into memory from the existing private historical Git ref `b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f:source-evidence/raw/libil2cpp.so`; 16,776,768 bytes and SHA-256 `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e` were verified. No game library, bytes, APK, or Unity asset were added to this branch. The [original declaration map](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/source-evidence/raw/dump.cs#L173970-L174102) distinguishes `BaseInput.touchSupported` slot 28, `mousePresent` slot22, `touchCount` slot29 and `GetTouch` slot30.

| Original route | Evidence and implication |
|---|---|
| Legacy `TouchInputModule.UseFakeInput B61880`, `Process B618BC` | Virtual `touchSupported` return is inverted; false selects `FakeTouches B618EC` and true selects `ProcessTouchEvents B61A30`. The fake routine statically retrieves one mouse-button event datum and passes it once to `ProcessTouchPress B61C0C`; it has no per-touch loop in its reviewed range. A device or input provider reporting no touch support could lose independent UI contacts in this route. |
| Standalone `Process B5A588` | Focus is tested (`EventSystem+24`); focused invokes selected-object update then `ProcessTouchEvents B5A7FC`. Only when the returned boolean is false **and** supplied `mousePresent` is true does `ProcessMouseEvent(int) B5BA84` run. False touch-process return is **not** the same as measured OS contact count zero; an inactive/unreceived/filtered contact list is a separate possibility. |
| Input-provider scope | Default `BaseInput.get_touchSupported 525A04` tail-calls original Unity input getter at CBE304. `BaseInputModule` declares inputOverride +1C and defaultInput +20; original `get/set_inputOverride 525D28/525D30` directly read/write +1C. Exact case-insensitive dump search found no concrete declaration derived directly from `BaseInput`; this does not prove the actual module/provider or its configured instance. |

Neither branch identifies which widget actually receives a callback. The historical raw source tree contains four native/metadata/declaration/method-map blobs; its curated `OFFLINE_AI_MODE_WIRING.json` describes managers and AI controller wiring/defaults, not active HUD EventSystem, Canvas raycast, EventTrigger or selected input provider bindings. No relevant present bind/active receiver evidence was found in that reviewed archive. This result is not proof those assets are absent in the owner's existing APK.

## Original-entry fixture

[Reproducer](../../implementation/touch_lifecycle/input_route_entry.py) is independently runnable with the authorized exact owner native input. Use Python + Unicorn 2.1.4; test does not download the library or manufacture an APK.

```sh
python3 -B implementation/touch_lifecycle/input_route_entry.py /path/to/authorized/libil2cpp.so
```

Original entry code executes at two nonzero biases 0x200000 and 0x1400000. Called Unity getters, focus and navigation fields, update/real-touch handled status, and terminal body destinations are supplied explicitly. Conditional control-transfer order and stock return/SP are evaluated; all branch destination bodies are substituted, including mouse, fake and real touch routes. No actual event interaction, physical touch count or lifecycle origin is validated by this fixture.

- 4/4 legacy entries: two `touchSupported` values at each bias.
- 64/64 Standalone entries: all 32 combinations per bias of focus, touch processed, mouse present, selected update handled, navigation allowed; all stock destinations and return stack matched.
- Reviewed range SHA-256 for legacy entry B61880..B618EC: `a58865e2ed2771b74e57747b0548578c558892b79c9d368c166a3b62a9550b0b`; Standalone B5A588..B5A64C: `658c6abde9fdb456c122c57a334fd98c68e8cfd9e39e30351520ec019ca8fa32`; static FakeTouches B618EC..B61A30: `3d31e5cc6d44772e61b2c59e9b1d8f10bf2de26127cac0fe71b671051df86978`.

## Next discriminator, if authorized live evidence becomes available

Before changing widget code, establish **(1)** active EventSystem, exact concrete input module and provider identity; **(2)** real-vs-fake/mouse entry path with per-contact count, IDs and touch phase at that provider (not whole-device events); **(3)** selected press/drag receiver and actual widget binding/original callback origin for two independent touches in one failing gameplay window. A real-touch path seeing two properly routed distinct controls moves investigation down to widget/consumer; a confirmed fake/mouse path first explains why separate contacts were not dispatched. A replay- or source-only result alone opens no live gate, does not prove Android touch limitations, and does not justify forcing a getter true (a provider can still produce no touches). No phone action, release or game modification authorized by this report.
