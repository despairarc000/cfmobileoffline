# E1D: visible activation diagnostic

Date: 2026-10-18. Branch: version3/implementation3. Status: implemented and host-verified; Android installation, visibility/layout, performance and recovery remain pending.

## What the user can observe

Green E1 ON plus RETRY 000000 is appended to the existing GR score label when a live grAI.add path runs and GR.i/rls are available. The original score number remains first. RETRY increases only after E1's new stationary-before-arrival branch calls original NewDestination. It counts requests across all grAI bots, over the process lifetime; it does not prove a new point was accepted, a complete path exists, or useful movement occurred. A zero count is a valid result; no failure or artificial retry is forced to demonstrate a marker. The user watches movement after an increase and records a short video.

## Provenance and native contract

Exact original APK SHA-256: 96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209.
Original native SHA-256: ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e.
E1D native SHA-256: d36b55e46a429504846411f5946007082f5ab4ac4e9e1612e2b75fb09f104594.

Source/spec: implementation/native/grai_recovery_e1d.s, grai_recovery_e1d_hud.s and grai_recovery_e1d.json. E1 plain source/spec remains unchanged. The original-native input is copied, never written.

Five guarded ranges: E1 branch at 0xCC9528; 1,447 bytes of original zero padding 0xF60040..0xF605E7 (exclusive end); RX file/memory sizes at 0x64/0x68; second branch replacing the original push at grAI.add 0xCC9848; writable LOAD p_memsz at 0x88 increased by 16. The added state starts at original BSS end 0x107F900 and contains only a saturating request counter and refresh deadline, with spare zero bytes. No game object pointer is retained there. Relative branches and PC-relative data accesses are ASLR independent.

The helper follows original GR.Awake's TypeInfo access: GOT slot RVA 0xFFB104 -> TypeInfo slot -> class -> static_fields +0x5C -> GR.i. Its score Text is GR+0x20 and current numeric score GR+0x24, matching native Awake/setRls and generated layout. It checks null slots, encoded unresolved TypeInfo and Unity Object.op_Implicit before invoking manager/label objects. The display calls existing Text rich-text/overflow setters and Text.set_text on that score label. Refresh is limited to twice per scaled game second. It uses original Int32.ToString for the score and an allocated diagnostic suffix via exported il2cpp_string_new plus String.Concat; managed references remain local across those calls. Original add prologue, general/VFP registers and stack are restored. No unwind entry is added for the injected code, as with E1.

## Completed host evidence

Confidence high within the stated host/static boundary; evidence label confirmed-static plus host execution, never confirmed-runtime gameplay.

17 host tests pass in total, including E1 original tests and six new E1D tests. New tests verify exact rollback/refusal, the five allowed ranges and source reassembly; E1/E1D movement-control parity over blocked, moving, action, reload, pending, link and arrived cases; counter update only on retry and saturation at 999999; original/relocated ARM execution; score preservation, exact HUD strings and refresh throttling; null/unresolved/destroyed objects; restored registers/VFP/stack with caller-scratch-clobbering mocked Unity callees. Source: implementation/tests/test_grai_recovery_diagnostic.py. Unity engine, GC and Android are not emulated.

Full unsigned diagnostic APK rebuilding and CRC/readback checks passed. A complete APK was then signed with a fresh temporary host-only verification key; jarsigner verification, full ZIP integrity, and independent native/metadata/bundle SHA checks passed. That temporary key was deleted and is not distributed. The user must sign locally using their persistent phone key. Host signed APK SHA-256: 58ed35efe831aaed45a6080e0ceb353a98159e976e5b1ee709adb237c91538f0 (1,063,002,783 bytes). Original metadata and bundle SHA-256 remained cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36 and 3b6c075214542e7f7b2cd80beaf6f044bccd13d97f749ea30265bbec2a079530. Host-only APK is not the phone deliverable.

## Phone protocol and falsifiers

Use the small E1D Termux package and --diagnostic with original cf.apk, a new output cf_recovery_e1d.apk and existing signing key. Manually install the complete signed APK. Preserve originals and saves; stop on signature conflict without uninstalling.

1. In a GR/grAI match, record whether green E1 ON is visible near the score. Missing display is not an AI failure result: record map/mode and screenshot to investigate controller/GR availability and layout.
2. Record counter before/after observing a stationary roaming bot for several seconds. If it increases, activation is observed; if movement still fails, record activation without recovery. Counter zero means no instrumented retry was observed, not proof of a broken patch.
3. Compare original, plain E1 and E1D in matched conditions. Check normal movement, another bot, shooting/reload, death/respawn and score updates. Reject/revise on crash, UI obstruction, altered score/gameplay, extra retries in excluded states or unacceptable frame cost.

Display text uses existing score-label bounds with rich-text/overflow enabled; on-device readability/overlap and extra string allocation cost are unknown. Counts are aggregate, not bot identity or recovery-success telemetry. Restarting the process resets them; changing maps alone need not. No ADB/root/Frida/emulator is required.

Rollback: preserve original/known-good signed complete APK and signing-compatible data-preserving reinstall path. Native diagnostic rollback uses patch_grai_recovery.py rollback --diagnostic and restores the exact original native hash into a separate file. Never install a loose library.
