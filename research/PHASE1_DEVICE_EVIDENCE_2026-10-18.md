# Phase 1 local-game evidence — October 18, 2026

Source: **private GitHub Issue #11**, `CFBRIDGE_RESULT_V1` created by the user's authenticated local Termux worker, action `phase1_static`, UTC `2026-10-18T00:12:36+00:00`. Result: https://github.com/despairarc000/cfmobileoffline/issues/11. The same issue was closed by the worker. The exact local APK/native ELF **was not uploaded**.

## Confirmed input build

- Reported `native_sha256`: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`.
- This matches the historical original `cf.apk` native SHA in `knowledge/CURRENT_STATE.md`; the locally installed analyzer **refuses all saved method RVAs for any other SHA**.
- Source class-method RVAs cross-check against `analysis/grAI_definition.txt` and `analysis/bot_classes.txt`.
- `status=static_analysis_only`, `live_game_traced=false`. Do not mislabel it as on-device live movement instrumentation.

## New concrete static call candidates

| Scanned routine | ARM immediate BL site | Destination RVA | Destination class/method |
|---|---|---|---|
| `BP.AddAI` @ `0x780D20` | `0x780F44` | `0x781154` | `BP.grss` |
| `grAI.Update` @ `0xCC90F0` | `0xCC955C` | `0xCC9E00` | `grAI.checkTargetDirForMe` |
| `grAI.Update` @ `0xCC90F0` | `0xCC9664` | `0xCC9CEC` | `grAI.NewDestination` |
| `grAI.Update` @ `0xCC90F0` | `0xCC96A0` | `0xCCA030` | `grAI.raw` |

All four listed immediate branch sites lie within the *known following-method* boundaries in the class metadata: `BP.AddAI` starts at `0x780D20` and the next `BP.grss` starts at `0x781154`; `grAI.Update` starts at `0xCC90F0` and `grAI.add` starts at `0xCC9848`. This improves the static plausibility of the decoded calls, but **does not prove active match control, particular branch predicates or which concrete game object owns the call**.

The bounded-window scanner also returned approximate BL candidate counts: `BP.AddAI` 37, `BP.grss` 33, `grAI.Start` 47, `grAI.Update` 64, `grAI.NewDestination` 8, `grAI.checkTargetDirForMe` 11, `grAI.raw` 24, `grAI.kd` 3. These are **heuristic scanner totals**, not confirmed unique application calls or measures of complexity. Data pools/false positives, indirect calls and mode switching are not modeled. The windows cannot be used to assert function length.

## Implications for the bot project

1. **Most promising high-level control boundary:** `grAI.Update` for determining *when and why* bots choose a new destination or reorient/check targets, since it has immediate call candidates to those known methods. Still must inspect conditional ARM assembly and coroutine entries to learn path selection/aim ownership.
2. **Most promising spawn boundary:** `BP.AddAI → BP.grss`. The static edge makes `BP.grss` a stronger candidate for per-instance spawn identity and initialization than the earlier metadata-only hypothesis. Still no proof the actual offline match routes through this code.
3. **Do not assume all targeting, firing, path-status checks or turning happen in `Update`**. Other coroutines and `jiaodu` likely need study; actual runtime ownership remains unknown.
4. **Do not port the Python high-level personality controller yet.** First verify ADB/Frida feasibility with approved read-only `runtime_precheck` Issue #12 and then collect a minimal authorized live proof (or continue static disassembly locally if no instrumentation access).
5. **Keep APK local.** Neither analysis nor bridge sends the original APK, extracted native library or exact device identifiers to GitHub.

## Evidence quality

- **Verified:** successful authenticated bridge end-to-end (Issue #10), original ELF build hash on phone, exact scan outputs of Issue #11, metadata RVAs and relative windows.
- **Inferred from static candidate call sites:** `grAI.Update` to `checkTargetDirForMe`, `NewDestination`, `raw`; `BP.AddAI` to `BP.grss`.
- **Not established:** live execution in an offline match; complete call graph; full ARM CFG; bot collision and LOS correctness; aim/fire owner; native policy bridge; runtime diagnostics permissions; compatible APK test signing/installation.
