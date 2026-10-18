# Phase 2.1 on-phone register comparison result — 2026-10-18

Source: private GitHub [Issue #14](https://github.com/despairarc000/cfmobileoffline/issues/14), closed after the user's Termux worker returned `CFBRIDGE_RESULT_V1` at `2026-10-18T00:47:04Z`. Analyzer revision `flag-sources-v2`. Original native SHA `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e` checked again. **Static analysis only; not execution-time trace.**

## Four verified conditional-branch/operand neighborhoods inside `grAI.Update`

| Branch site | Condition and target | Nearest preceding flag producer | Candidate semantics |
|---|---|---|---|
| `0xCC9524` | LS → `0xCC9564` | `0xCC9520` VMRS (VFP flags → APSR) | Floating-point-comparison gate near `checkTargetDirForMe`; VFP comparison operands unresolved |
| `0xCC9658` | LE → `0xCC9668` | `0xCC9654` VMRS | Floating-point-comparison gate that skips `grAI.NewDestination`; operands unresolved |
| `0xCC9670` | EQ → `0xCC97F4` | `0xCC966C`: `cmp r0,#0` preceded by `0xCC9668`: `ldrb r0,[r10,#36]` | Zero flag checks byte at `r10 + 0x24`; early branch skips `grAI.raw` call at `0xCC96A0` |
| `0xCC967C` | EQ → `0xCC96CC` | `0xCC9678`: `cmp r0,#0` preceded by `0xCC9674`: `ldrb r0,[r10,#84]` | Zero flag checks byte at `r10 + 0x54`; skip target is after `grAI.raw` call |

**Important potential class-field match:** recovered `analysis/grAI_definition.txt` lists `grAI.act : bool` at **0x24** and `grAI.zhu : bool` at **0x54**. Both field offsets match the load offsets *exactly*. This is strong evidence for candidate checks of the two fields **if `r10` is the current `grAI` object**. The v2 tool did **not** determine `r10` register origin, so do not claim a confirmed `this.act`/`this.zhu` access until that connection is verified. Nor do the field names by themselves define actual action/attack semantics.

**Branch nuance:** conditional call sites `0xCC955C`, `0xCC9664`, `0xCC96A0` contain unconditional `BL`, but may be bypassed by branches earlier in the method. Static code presence is not runtime occurrence. The v2 summaries provide only a 32-byte *linear* local view, not a complete CFG or proof of control dominance and therefore do not prove a branch is triggered in any actual match.

## What this narrows down

- The movement trigger at `0xCC9658` depends on VFP comparison flags (probably float values), not directly on `act`/`zhu`. The comparison's actual operands and their origins remain unknown.
- The target-check call at `0xCC96A0` is located *after* two zero tests on `r10` byte offsets 0x24 and 0x54. If `r10 = this`, these map to `grAI.act` and `grAI.zhu`.
- The existing `grAI.raw` 90-degree angular return-false gate was independently verified again by v2.
- Next static task: inspect `r10` initial provenance and any later writes inside `grAI.Update` to confirm or refute the `this` pointer hypothesis before design work involving these flags.

## Unchanged boundaries

No ADB pairing, Frida, rooted process access, game installation, APK modifications, original code/binary upload, or native bot-policy integration. No claim that better bot AI exists in the game yet. Portable Python prototype testing remains distinct.
