# Phase 2.3 real on-phone byte-field writer inventory — 2026-10-18

**Source:** private [GitHub Issue #16](https://github.com/despairarc000/cfmobileoffline/issues/16), returned by the user's authorized Termux worker as `CFBRIDGE_RESULT_V1` at **2026-10-18T01:10:28Z**; issue closed at 01:10:31Z. Analyzer revision `field-access-v4`. Original native library SHA `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e` matched. No native bytes, APK, device IDs, or credentials sent to GitHub.

## Verified result

The bounded A32 method scanner examined **15 method windows** and returned **11 candidate byte field accesses**, **8 write candidates** and **3 read candidates**, distributed across `grAI.add`, `grAI.Update`, and `grAI.kidd`.

| Method | Read count | Write count | Representative write | Identity caveat |
|---|---:|---:|---|---|
| `grAI.add` | 0 | 4 | `0xCC9C68`, conditional NE `strb` to `[r4,#0x54]` (`grAI.zhu` offset) | Base `r4` not yet proven to be current grAI instance |
| `grAI.Update` | 2 | 3 | `0xCC97E0`, unconditional `strb` to `[r10,#0x54]` (`grAI.zhu` offset) | Earlier `mov r10,r0` strongly suggests instance; prove no later overwrite through site |
| `grAI.kidd` | 1 | 1 | `0xCCAD8C`, unconditional `strb` to `[r6,#0x24]` (`grAI.act` offset) | **Original ARM disassembly independently links method-entry r0 → r6** |

**Extra independent, source-backed finding:** `analysis/grAI_key_methods_arm.txt` contains `0xCCA86C: mov r6,r0` in `grAI.kidd`; it also shows `0xCCAD88: mov r0,#0` directly followed by `0xCCAD8C: strb r0,[r6,#36]`. Thus **one control-flow path in `grAI.kidd` explicitly clears `grAI.act` to `false`** under the standard ARM32 instance-method convention. Actual branch predicates for reaching this path remain unproven; the code is not a runtime behavior trace. The 15 A32 windows do not include all generated coroutine body implementations, indirect methods or other classes, so the inventory is deliberately incomplete.

**Related independent read:** `0xCCAB3C: ldrb r4,[r6,#84]` inside `kidd`; `r6` is reloaded from the stack near `0xCCAB2C` after being saved earlier. This strongly supports `kidd` reading the same instance's `grAI.zhu` flag.

## What this does and does not establish

1. We now have concrete candidate **writers**, not merely field checks: `kidd` clears `act`; `Update` and `add` contain writes to `zhu` and potentially other same-offset fields.
2. The exact purpose of `act` and `zhu` is **not** defined by these symbolic names. Do not assume `act` means shooting or `zhu` means alive/moving.
3. Never patch either field or change its branches solely based on the matching offset. Before a native behavior edit, establish writer value sources, base-register ownership and the predicates controlling their writes.
4. The project has **no integrated native advanced AI** and no in-match proof that the candidate `grAI` controller handles all bots.

## Next bounded check

Collect a compact summary of the **eight** candidate write sites, their field offset, method, base/value registers and nearby immediate-register assignments. Confirm `Update`'s instance register survives past `0xCC97E0`, confirm `add`'s `r4` owner, and independently guard the `kidd` `mov r0,#0; strb` sequence. Work only on the user's already present APK through the existing restricted read-only GitHub issue action; no ADB/Frida or large downloads.
