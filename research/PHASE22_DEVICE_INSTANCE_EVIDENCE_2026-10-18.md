# Phase 2.2 real-phone native bot instance provenance — 2026-10-18

**Source:** Private [GitHub Issue #15](https://github.com/despairarc000/cfmobileoffline/issues/15). Termux bridge posted `CFBRIDGE_RESULT_V1` and closed the task at 2026-10-18T01:00:55Z. Analyzer revision `instance-register-v3`. Original native SHA confirmed again: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`. **Static ARM32 instruction analysis, not live bot execution.**

## Concrete native evidence

| Site / metadata | Verified observation | Confidence |
|---|---|---|
| `grAI.Update` at `0xCC90F0` | Method entry RVA from IL2CPP dump | Metadata mapping |
| `0xCC9108` | `mov r10,r0` candidate recognized by A32 register writer | Static instruction |
| Through `0xCC9674` | The bounded analyzer found no other **recognized** reachable `r10` writers after the early move | Partial static decoder only |
| `0xCC9668` | `ldrb r0,[r10,#36]` | Static instruction |
| `0xCC966C` | `cmp r0,#0`, followed by EQ branch `0xCC9670` to `0xCC97F4` | Static instruction |
| `0xCC9674` | `ldrb r0,[r10,#84]` | Static instruction |
| `0xCC9678` | `cmp r0,#0`, followed by EQ branch `0xCC967C` to `0xCC96CC` | Static instruction |
| `grAI.act` / `grAI.zhu` | Metadata offsets `0x24` (36) / `0x54` (84), both `bool` | Metadata mapping |

The standard AAPCS/IL2CPP instance-method entry uses `r0` as the object pointer. The early `mov r10,r0` and exact byte offsets make **`grAI.act` and `grAI.zhu` the strongest currently supported interpretation of the two `grAI.Update` flag tests**. However, the scanner does not implement all ARM/Thumb/indirect control flow, all register writes or ABI variants, so record as *high confidence static field identity*, not full proof of all runtime paths.

**Do not infer what `act` or `zhu` means in human terms simply from its name**. We have not mapped their writers/coroutine owners, so changing those bytes or flipping their predicates could suppress desired game behavior.

Other Phase 2.1 evidence remains: `0xCC9520` and `0xCC9654` have VFP-to-APSR flag transfers immediately before LS/LE branches, so the trigger for bot direction/movement choices likely involves floating-point comparisons whose operands are not yet identified. `grAI.raw`'s `acosf` and 90-degree gate remain confirmed as a *candidate angular acceptance test*, not guaranteed LOS or camera field of view.

## Development implications

1. The immediate next priority is **read and write sites** for offset `0x24`/`0x54` within `grAI`, especially `Start`, `Update` and coroutine state machines. A byte-load and field match alone cannot tell who turns a mode on/off.
2. Retain the game's navigation and firing ownership while planning the first incremental native bot behavior fix. Avoid toggling unknown booleans until their writers, readers and effects have been mapped.
3. The Python personality/navigation prototypes remain **not connected to Android native game code**. No advanced native bot is implemented or gameplay-tested yet.
4. User opted to skip ADB/Frida and no APK re-download; continue exact-SHA, local-only native analysis via the restricted GitHub Issue bridge.

## Evidence and limitations

Source evidence: `analysis/grAI_definition.txt`, `termux/phase2_flow.py`, `research/PHASE21_DEVICE_OPERAND_EVIDENCE_2026-10-18.md`, Issue #15. No APK, raw ELF, code bytes, device identifiers or credentials uploaded to GitHub. Future readers should not treat synthetic Python test passes as live game validation.
