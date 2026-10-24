# Phase 2 — static bot decision gates (no runtime instrumentation)

**Checkpoint:** 2026-10-18. Source: reviewed `analysis/grAI_key_methods_arm.txt` (native A32 disassembly of the SHA-matched original CrossFire Offline ARM32 IL2CPP library), `analysis/grAI_definition.txt`, private GitHub Issue #11, and the new SHA-gated `termux/phase2_flow.py` analyzer. The original Phase 2 tool passed the **real original-APK phone check** in Issue #13. Its four branch-site hints and the 90° gate are recorded in `research/PHASE2_DEVICE_EVIDENCE_2026-10-18.md`. A new bounded lexical operand-hint revision is synthetically tested but **not yet run on the phone**.

## Stronger source finding: `grAI.raw(GameObject obj) : bool`

The existing ARM extract contains an identifiable mathematical acceptance gate near the end of `grAI.raw` (method begins `0xCCA030`):

1. At `0xCCA56C`, a direct call targets `acosf@plt` (inverse cosine). The code then multiplies the result by an embedded IEEE-754 single-precision literal.
2. The literal at `0xCCA5A8` is `0x42652EE1` = **57.295780181884766**, matching radians-to-degrees.
3. The literal at `0xCCA5AC` is `0x42B40000` = **90.0**.
4. Instructions around `0xCCA584` perform `vcmpe.f32` of the converted angle against the threshold, followed by flags transfer. At `0xCCA58C`, `movhi r0,#0` forces false for the floating-point comparison's greater-than case.
5. There are additional branch-to-false candidates from earlier validation stages: `0xCCA344`, `0xCCA390` and `0xCCA3F4` branch to the false return at `0xCCA594`. Their exact semantic predicates and called helper identities still require method/API mapping.

**Conclusion (high-confidence static):** `grAI.raw` includes a candidate angular gate with a **90-degree threshold**, and earlier possible rejection/eligibility gates. The 90 degrees is the angle between vectors being compared, **not necessarily the camera's vertical/horizontal FOV, a guaranteed 90° cone width, or a line-of-sight result**. In particular, if it is a half-angle from a forward vector, the corresponding full angular span differs. We have not proved actual target selection or firing paths.

The source also contains a VFP `5.0` scale near `0xCCA464` applied to a vector expression. This may be part of a geometric test; do not call it a ray length, maximum attack distance, or visibility distance without identifying the helper APIs at `0x41EF14` and the surrounding calls.

## Known call relationships from the real local APK

The user's Issue #11 has already verified SHA `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`:

| Caller | Direct BL address | Destination | Source interpretation |
|---|---|---|---|
| `BP.AddAI` | `0x780F44` | `BP.grss` | Potential spawn/instance helper |
| `grAI.Update` | `0xCC955C` | `grAI.checkTargetDirForMe` | Candidate visual or target facing call |
| `grAI.Update` | `0xCC9664` | `grAI.NewDestination` | Candidate movement destination chooser |
| `grAI.Update` | `0xCC96A0` | `grAI.raw` | Candidate angular-target gate call |

`Update` and `AddAI` **method bodies were not available in the older checked-in disassembly**. The earlier Phase 1 tool measured only bounded raw BL instructions and known target names, not incoming branches and condition gates.

## New Phase 2 local-only tool

`termux/phase2_flow.py` opens the existing `cf.apk` from a local Termux path, verifies **exact native SHA-256**, maps ELF32 PT_LOAD to virtual offsets, and uses class-metadata method boundaries. It only does a **minimal A32 branch model**:

- Decode 32-bit ARM immediate `B`/`BL` with signed PC+8 displacement and condition bits; reject BLX/condition 15 in this decoder.
- Follow simple fallthrough, in-method branches and common returns from each method entry to estimate *syntactic* reachability. It does **not** model indirect branch targets, dataflow, all exception edges, Thumb switches, and compiler nonreturn calls.
- Cross-check all four previously observed known direct call sites and list up to three immediately preceding forward conditional branches that can bypass each call, without claiming exact dominance or semantic meaning.
- Verify exact angle-gate instruction words and decode radians-to-degrees/90-degree literals before reporting the candidate angular acceptance check.
- Emit concise names, addresses, conditional branch hints and counts. **Never upload native code bytes, local account/device identifiers, APK, or proprietary dumps.** The source remains local and unmodified.

The bridge adds the explicitly allowlisted `phase2_flow` action; a user must *deliberately* download updated worker and companion scripts before the new action works. It cannot pass arbitrary paths or shell commands through a task. This is not a method to bypass Android permission checks and does not depend on ADB or Frida.

### Required validity gates before native personality integration

1. Receive one real Phase 2 result from the original SHA-matched `cf.apk` and inspect near-call branch candidates. If the known instruction sites differ, **do not use the saved RVAs**.
2. Separate paths that branch away from `NewDestination` versus paths that first establish navigation/firing state; don't patch a branch until its semantics and object ownership are corroborated.
3. Build a trustworthy mapping for the target detection/physics helper calls in `raw`; vector-based angle check alone is not a credible complete visibility model.
4. Plan personalities as tactical destination/priority choices fed into existing NavMeshAgent and firing systems, preserving one authoritative movement owner.
5. If actual on-device runtime traces remain unavailable, keep changes labeled as static hypotheses or portable Python simulation, not proven improved bot gameplay.

## Phase 2 verified on-device and targeted follow-up

The original native SHA matched and confirmed these candidate skip branches in `grAI.Update`:
`0xCC9524 LS → 0xCC9564`, `0xCC9658 LE → 0xCC9668`, `0xCC9670 EQ → 0xCC97F4`, `0xCC967C EQ → 0xCC96CC`. The tool confirmed the `grAI.raw` 90° angle gate. **These are not dataflow, runtime execution or proof of why the bot changes actions.**

The newer analyzer revision `flag-sources-v2` introduces bounded read-only decoding of nearby A32 flag-setting operations and immediate loads, with exact prior branch-target guards. `tests/test_phase2_flow.py` covers synthetic CMP and load cases, VFP VMRS flags, negative target tests and bounded outputs. The existing `phase2_flow` bridge action suffices after a deliberate user download of the updated analyzer; on-phone result still pending.

## Phase 2.1 on-device findings and Phase 2.2 scoped follow-up

Real on-phone Issue #14 returned `flag-sources-v2` with `VMRS` flags near the direction and movement guard branches, plus `ldrb r0,[r10,#36]` / `cmp r0,#0` and `ldrb r0,[r10,#84]` / `cmp r0,#0` before the `grAI.raw` call. The two offsets match `grAI.act` at `0x24` and `grAI.zhu` at `0x54` **if r10 points to the current grAI instance**. This still needs verification. See `research/PHASE21_DEVICE_OPERAND_EVIDENCE_2026-10-18.md`.

The latest `termux/phase2_flow.py` `instance-register-v3` synthetically tests A32 prologue register-origin detection and later overwrite checks. It does not upload any native bytes, prove ABI, or claim that a specific bot action is caused by these flags. A deliberate one-file update and next real phone diagnostic are required.

## Phase 2.2 on-device pointer check and Phase 2.3 pending field writes

Private Issue #15 verified the A32 `mov r10,r0` at `0xCC9108` in `grAI.Update`, with no other recognized `r10` writes before the two `ldrb` zero tests at offsets `0x24` and `0x54`. This strongly corroborates `grAI.act` and `grAI.zhu` class-field identity, **not their runtime semantics**. Details: `research/PHASE22_DEVICE_INSTANCE_EVIDENCE_2026-10-18.md`.

The latest synthetic-test-validated `field-access-v4` analyzer adds a small read-only A32 `LDRB`/`STRB` scan around both metadata field offsets across known grAI methods and one known coroutine MoveNext. It only reports candidate method access sites, with unverified base-pointer provenance outside the already examined `grAI.Update`; its real-phone result is pending.

## Phase 2.3 native read/write sites and Phase 2.4 writer values

Issue #16 completed the `field-access-v4` real-device scan, identifying 11 syntactic A32 accesses to the `act`/`zhu` offsets: `grAI.add` 4 candidate writes, `Update` 3 writes/2 reads, `kidd` 1 write/1 read. The existing checked-in ARM disassembly independently confirms that `kidd` copies the grAI instance pointer from `r0` to `r6` at `0xCCA86C` and writes **zero** to `[r6,#0x24]` at `0xCCAD8C`. See `research/PHASE23_DEVICE_FIELD_WRITES_2026-10-18.md`. This is a code path; its gameplay timing and semantic meaning still need proof.

The newer SHA-guarded `write-context-v5` tool enumerates candidate writes and the immediately preceding A32 MOV immediate when present and reports conservative base-register provenance hints. It runs through the same explicitly invoked read-only `phase2_flow` bridge action. All provenance remains a bounded syntactic approximation; no APK write or native improvement is implemented.

## Phase 2.4 original-APK paired state transitions

Private Issue #17 returned `write-context-v5` confirming the original game's `grAI.add` can set both `act=1` and `zhu=1` in conditional instructions and `grAI.Update` can clear both to zero in a reachable code block. The exact meaning of these booleans remains unmapped. The `kidd` zero write cannot securely be attributed to the same grAI instance due to prior overwrites of its base register. See `research/PHASE24_DEVICE_FLAG_TRANSITIONS_2026-10-18.md`.

Stop adding uncontrolled flag patches. Next prioritize first original-versus-existing-experimental-APK offline gameplay observation and a narrow, reversible NavMesh reliability intervention only if a reproducible failure is observed.

### Not done

No live `grAI.Update` trace, no Frida, no game installation, no APK binary changes, no confirmed runtime LOS/aim ownership, no native advanced-bot behavior yet.
