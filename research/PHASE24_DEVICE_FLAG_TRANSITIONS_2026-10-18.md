# Phase 2.4 — verified original-APK bot state transitions (2026-10-18)

**Primary source:** the completed sanitized on-phone [Issue #17](https://github.com/despairarc000/cfmobileoffline/issues/17) using `termux/phase2_flow.py` revision `write-context-v5`, with original native SHA `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`. **Scope:** static ARM32 code neighborhoods only. The game was not traced or changed.

The class metadata `analysis/grAI_definition.txt` maps `grAI.act:bool` to `0x24` and `grAI.zhu:bool` to `0x54`.

## Grouped instructions, not merely field access counts

| Control-flow location | Paired instruction evidence | Likely state changes if base points to this grAI | Confidence / caveat |
|---|---|---|---|
| `grAI.add`, `0xCC9C64–0xCC9C6C` | conditional `movne r0,#1`; `strbne r0,[r4,#0x54]`; `strbne r0,[r4,#0x24]` | On a particular NE path, **zhu=1 and act=1** together | Strong static: source register and same NE condition; method begins `0xCC9848` and early `mov r4,r0` at `0xCC9858`, with no additional *recognized* r4 writers up to site. Full CFG/ABI not proven. |
| `grAI.Update`, `0xCC97DC–0xCC97E4` | unconditional `mov r0,#0`; `strb r0,[r10,#0x54]`; `strb r0,[r10,#0x24]` | On a particular reached path, **zhu=0 and act=0** together | Strong static: early `mov r10,r0` at `0xCC9108`, only one recognized r10 writer through these sites. Trigger and frequency unknown. |
| `grAI.add`, `0xCC9CB0–0xCC9CB4` | `mov r0,#0`; `strb r0,[r4,#0x54]` | On a reached path, **zhu=0** | Strong candidate current instance; companion `act` may be set from a value held in `r1` at `0xCC9CA8`, not yet traced. |
| `grAI.kidd`, `0xCCAD88–0xCCAD8C` | `mov r0,#0`; `strb r0,[r6,#0x24]` | A zero byte is stored at offset `0x24` **of whichever object r6 references** | **UNVERIFIED grAI field identity:** although the method copies entry r0→r6 at `0xCCA86C`, v5 found **seven recognized writes to r6** before this store. It is not valid to claim `kidd` definitely clears `this.act`. |

### Useful separation of evidence from meaning

We now know that the original binary has two **paired mode/state flag transitions** in code and a path that clears `zhu`. We **do not know** whether `act` means attack, active locomotion, interaction, or another obfuscated state. No direct line-of-sight, aim, weapon firing or NavMesh success can be inferred from these flag names.

The VFP conditions near `grAI.Update → NewDestination` and the `grAI.raw` 90° angle gate remain relevant but do not establish why these state transitions are taken. A hypothetical fix that simply pins these bytes to 1 or 0 could block a legitimate death/reload/animation action. **Do not patch flags or branch predicates based only on this state map.**

## Concrete first playable-bot improvement: movement reliability

**Decision:** target existing `NavMeshAgent` destination handling first rather than changing `act`/`zhu` or aiming/firing simultaneously. The original `grAI.NewDestination` samples a random candidate and calls `NavMeshAgent.SetDestination` only after a successful NavMesh sample. The reviewed bounded native extract does not show repeated retries/path-status feedback in that method. This is a candidate movement-recovery weakness, **not a verified in-match bug**.

**Minimum experiment:** use the already-existing separately signed `cf_botpatch.apk` (the conservative 0.35→0.15 fire-timing and 30→12 radius changes) versus the original `cf.apk` to obtain one reproducible before/after observation of bot movement and aim in the same offline arena. Those edits are **parameter changes**, not a navigation recovery implementation or intelligent bots.

**Next actual integration gate:** once the user has observed which failure persists in a match, implement one reversible native change with a full original SHA + expected-byte guard, preserving original bot instance/state ownership and existing NavMeshAgent. In particular, do **not** add another SetDestination writer without proving the original one is the authoritative owner. Record patch SHA, whether APK launches, stuck incidents and rotation/fire synchronization. If no observed failure can be reproduced, don't invent a fix. In parallel, retain Python `DynamicNavigationController` as a **host-independent test prototype only**.

## Status

- ✅ Original APK native hash and state writes verified by local device scan; evidence retained in private GitHub issue and this small authored summary.
- ✅ 154 Python unit tests at initial Phase 2.4 analysis checkpoint.
- ❌ Bot personality controller integrated into native ARM/IL2CPP: **not done**.
- ❌ Measured improvement in a running CrossFire offline match: **not done**.
- ❌ Frida/ADB: explicitly skipped at user's request.
