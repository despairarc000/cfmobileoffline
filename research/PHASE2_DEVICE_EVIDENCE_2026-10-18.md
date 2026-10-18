# Phase 2 real phone report — 2026-10-18

## Provenance and status

- Source: private GitHub [Issue #13](https://github.com/despairarc000/cfmobileoffline/issues/13), completed and closed by the authenticated Termux `phase2_flow` worker, UTC `2026-10-18T00:32:31Z`.
- Native SHA: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`, matching the exact known `cf.apk` ARM32 IL2CPP library.
- Status: `read_only_static_A32_control_flow_v1`; `live_game_traced=false`.
- Code analysis: synthetic, bounded static A32 branch modeling. No Frida, root, wireless debugging, gameplay execution, APK modifications or original native code uploaded.

## Direct calls with nearby branch hints

| Call site | Instruction | Candidate nearby branch that jumps past call | Branch decoding |
|---|---|---|---|
| `BP.AddAI → BP.grss` at `0x780F44` | unconditional `BL` | none within 0x80 bytes returned by the heuristic | **Not** proof call always executes |
| `grAI.Update → checkTargetDirForMe` at `0xCC955C` | unconditional `BL` | `0xCC9524` → `0xCC9564` | `LS`, unsigned lower-or-same if prior flags came from unsigned-compatible compare |
| `grAI.Update → NewDestination` at `0xCC9664` | unconditional `BL` | `0xCC9658` → `0xCC9668` | `LE`, signed less-or-equal if prior flags came from signed integer compare |
| `grAI.Update → raw` at `0xCC96A0` | unconditional `BL` | `0xCC9670` → `0xCC97F4`; `0xCC967C` → `0xCC96CC` | two `EQ` branch candidates |

These are syntactic nearby forward branches, **not** verified controlling predicates, dominators, or reliable runtime behavior. A condition code identifies a flag test, *not* automatically the state, timer or comparison operands. An immediate unconditional `BL` can still be skipped by earlier branches.

## Additional static evidence

The `grAI.raw` terminal angle gate word guards on the original phone library passed:
- `acosf` site `0xCCA56C`
- Radians-to-degrees scalar `57.29578`
- Numeric angle threshold **90.0 degrees**
- `vcmpe.f32` then conditional `movhi r0, #0`.

**Interpretation:** likely angle-based target eligibility/acceptance. Do not equate 90° with a total camera field of view, guaranteed LOS, accurate aim or the whole targeting algorithm.

## Syntactically modeled method summary

| Method | Reachable A32 words (simplified) | Conditional branch sites counted |
|---|---:|---:|
| `BP.AddAI` | 262 | 31 |
| `grAI.Start` | 364 | 37 |
| `grAI.Update` | 452 | 47 |
| `grAI.NewDestination` | 69 | 3 |
| `grAI.checkTargetDirForMe` | 140 | 9 |
| `grAI.raw` | 350 | 23 |

These **are not live coverage, executed instruction counts, exact cyclomatic complexity, precise method sizes or gameplay frequencies**. The model deliberately omits Thumb switches, indirect branches, full exception behavior and dataflow. The result constrains our *next static research question*: **Which compare operands set the flags used by the four nearby branch sites?**

## Forward development

Implement small bounded immediate A32 compare/load summaries around branch sites, with strict original SHA guard. Avoid uploading disassembly/binary bytes; report only compact decoded abstract operands. Use `phase2_flow` existing approved read-only bridge action to deliver these new data. Do not modify the APK or suggest ADB/Frida after user skipped that setup.
