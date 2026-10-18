# ARM payload and ABI audit — E1

**Subject:** ARM payload and ABI audit only  
**Repository:** `/tmp/cfmobileoffline-version3`  
**Branch named by the evidence:** `version3/implementation3`  
**Audit date:** 2026-10-18  
**Scope status:** static/forensic review plus existing host tests; no Android installation or in-game runtime acceptance

## Executive verdict

- **HIGH — ARM state and relative branch geometry are internally coherent.** The audited Update bytes and payload are ARM-state 32-bit instructions, not Thumb, and the hook, four payload `BL`s, internal branches, and resume branch all fit the ARM ±32 MiB branch range. The same-ELF relative addressing is not tied to a hard-coded ASLR load base.
- **HIGH within the tested path — the displaced instruction is replayed and the original continuation is reached.** The hook overwrites the original `ldr r5, [sl, #0x0c]`; the payload restores its saved registers, executes that load again, and branches to `0xCC952C`, immediately after the displaced instruction.
- **MEDIUM — stack alignment is correct by ARM AAPCS arithmetic.** The original Update frame and the payload's 128-byte nested frame preserve 8-byte alignment at every shown `BL`. The host test checks stack restoration, but not asynchronous interruption or unwinding.
- **MEDIUM — register/VFP preservation is narrower than the plan's wording.** The payload explicitly saves `r0-r9`, `r12`, `lr`, and `d0-d7`. It does not push `r10/sl` or `r11/fp`, does not restore APSR/FPSCR, and relies on `sl` remaining unchanged and on called code respecting callee-saved ARM ABI registers. The current host test clobbers caller-saved GPRs and `d0-d7`, but does not deliberately clobber `r10/r11`, `d8-d15`, APSR, or FPSCR.
- **HIGH for observed call shapes, MEDIUM for hidden-argument interpretation.** The payload reproduces the original soft-float/value-return patterns for `get_velocity` and `Time.time`, and its `NewDestination` call matches the observed instance-call shape. Generated method names and signatures remain metadata joins, not recovered C# source; no device call trace proves the actual Unity wrapper ABI.
- **HIGH within the repository evidence — executable padding coverage is mathematically consistent.** The first RX `PT_LOAD` grows from `0xF60030` to `0xF60130`, exactly covering the `0xF60040..0xF60130` payload plus the preceding 16-byte gap. The next RW load begins at file offset `0xF60ED0`, leaving `0xDA0` bytes of file separation. This is an ELF-parser/host result, not Android loader execution.
- **HIGH — unwind/exception coverage is not supplied.** The plan and README explicitly say no unwind entry was added. Whether an exception, signal, crash unwinder, or Unity/IL2CPP fault can walk through the out-of-line payload is **LOW/UNKNOWN** until checked on the exact candidate and device.
- **LOW/UNKNOWN — all device facts.** No phone has loaded this candidate, called the real Unity wrappers through this payload, exercised the real mode, or demonstrated that no crash/performance/regression occurs.

## Scope and evidence handling

This audit covers exactly one subject: the E1 ARM payload and its ABI/ELF integration. It does not audit gameplay quality, NavMesh correctness, targeting, damage, or the wider adaptive architecture except where those facts constrain an ABI conclusion.

I did not access or modify `source-evidence/raw/`, did not patch/build/install an APK, and did not modify implementation files. The report is the only requested output. Existing host evidence is treated as **host evidence**; static disassembly and ELF records are treated as **static/forensic evidence**, not runtime proof. Generated names are treated as metadata, not original source.

### Evidence register

| Evidence path | Relevant lines/ranges | Evidence type and use |
|---|---:|---|
| `TECHNICAL_PLAN.md` | 31–40, 42–58 | Current native contract, exact changed ranges, stated ABI assumptions, host/device boundary |
| `knowledge-system/NATIVE_IL2CPP_PROJECT_CONTRACT.md` | 1–13 | ARM32 IL2CPP context, hash/offset guard requirements, runtime-claim boundary |
| `implementation/native/grai_recovery_e1.s` | 1–68 | Audited payload source and explicit save/restore, calls, replay, resume |
| `implementation/native/grai_recovery_e1.json` | 3–24 | Exact hook/payload/header bytes, offsets, hashes, status `not phone-tested` |
| `manusresearch/09-grai-control-disassembly.txt` | 372–380, 642–656, 657–721 | ARM Update prologue, displaced instruction, continuation, original call-site shapes |
| `knowledge-system/evidence/extracts/grAI_key_methods_arm.txt` | 8–77 | Original `NewDestination`/`SetDestination` ARM body and value-return call shapes |
| `knowledge-system/experiments/GRAI_RECOVERY_E1_EVIDENCE.json` | 20–40, 56–91, 1268–1300 | Recorded ELF program headers, critical native sites, host/signed-archive scope |
| `implementation/tests/test_grai_recovery.py` | 38–55, 96–125 | Reassembly, RX coverage, Unicorn register/stack test, exact limits of mock testing |
| `knowledge-system/experiments/GRAI_RECOVERY_E1_RESULTS.md` | 5–22 | Eleven host tests and explicit absence of Android/device acceptance |
| `knowledge-system/vault/GRAI_STATIC_CALL_AUDIT.json` | 7, 18–20, 82–88 | Text-only ARM `BL` decoder and metadata call joins; explicitly not raw ELF/runtime verification |
| `knowledge-system/decisions/GRAI_RECOVERY_E1.md` | 12–24 | Decision-level ELF/padding/unwind claims and rollback contract |

Confidence labels below mean: **HIGH** = directly shown by bytes/source or a narrowly matching host assertion; **MEDIUM** = strong derivation with an ABI or artifact assumption; **LOW/UNKNOWN** = not established by current evidence.

## 1. ARM versus Thumb state

### Finding 1.1 — the hook and payload are ARM state (HIGH, static)

The disassembly artifact identifies an `elf32-littlearm` input and prints 32-bit ARM words at 4-byte-aligned addresses (`09-grai-control-disassembly.txt:2`, and the Update body at `:372–380`). The Update prologue is ordinary ARM code: `push {r4, r5, r6, r7, r8, r9, sl, fp, lr}`, then `mov sl, r0` (`:372–379`). The original hook word at `0xCC9528` is `e59a500c`, the ARM encoding of `ldr r5, [sl, #0x0c]` (`:642` and `grai_recovery_e1.json:5–9`).

The candidate replacement is the ARM `B` encoding `c45a0aea` in little-endian bytes (`grai_recovery_e1.json:7–8`). The source is assembled by the host test with Keystone `KS_ARCH_ARM`, `KS_MODE_ARM`, and the resulting bytes must equal the guarded replacement (`test_grai_recovery.py:38–44`). The payload source itself states ARM entry and uses ARM-only instructions (`grai_recovery_e1.s:1–6`).

No audited target address has a Thumb `+1` bit: the hook target, payload calls, and resume target are all word-aligned ARM addresses. This is consistent with direct ARM `BL`/`B`, not an interworking `BX`/`BLX` sequence.

### Finding 1.2 — branch ranges are safe for the recorded RVAs (HIGH, static arithmetic)

ARM branch targets use `PC = instruction address + 8` and a signed 24-bit word displacement. Independent decoding of the guarded bytes gives:

| Branch site | Guarded/assembled operation | Target | PC-relative delta |
|---:|---|---:|---:|
| `0xCC9528` | hook `B` | `0xF60040` | `+0x296B10` |
| `0xF60080` | payload `BL` (`get_isOnOffMeshLink`) | `0xCC5804` | `-0x29A884` |
| `0xF60098` | payload `BL` (`get_velocity`) | `0xCC56DC` | `-0x29A9C4` |
| `0xF600C4` | payload `BL` (`Time.time`) | `0x431430` | `-0xB2EC9C` |
| `0xF600F4` | payload `BL` (`NewDestination`) | `0xCC9CEC` | `-0x296410` |
| `0xF6012C` | payload `B` resume | `0xCC952C` | `-0x296C08` |

All are well inside the ARM `B/BL` range of approximately ±`0x2000000`. Internal conditional branches are within the 240-byte payload and are shorter still. The payload therefore does not require veneers, literal absolute addresses, or an ASLR base constant. This conclusion is conditional on the candidate retaining the recorded RVAs inside the same ELF; it is not a proof that an Android loader has executed them.

## 2. Entry frame, register preservation, and VFP state

### Finding 2.1 — the explicit save/restore set is coherent (HIGH for the explicit set)

The payload enters with the original frame intact, saves `r0-r9`, `r12`, and `lr` (`grai_recovery_e1.s:4`), saves `d0-d7` (`:5`), allocates 16 bytes (`:6`), and restores them in reverse order (`:61–64`). It uses `r4` as the saved `sl/this` copy, `r5` for the agent pointer and displaced-load value, and `r6` for the raw soft-float time result. The final `ldr r5, [sl, #0x0c]` intentionally occurs **after** the GPR pop, so the original post-hook value of `r5` is replaced with the value the original instruction would have loaded (`:65–67`).

The host test exercises two timer states, gives every tested GPR a sentinel, gives all `d0-d15` sentinels, makes mock callees overwrite `r1-r3`, `r12`, and `d0-d7`, then asserts the expected registers and original `sp` (`test_grai_recovery.py:96–125`). This is useful ARM-byte evidence for the explicit save/restore path.

### Finding 2.2 — “preserves general/VFP registers” is overbroad unless qualified (MEDIUM)

The source and plan use broad wording (`grai_recovery_e1.s:3`; `TECHNICAL_PLAN.md:38`), but the payload does not push `r10/sl` or `r11/fp`. It also does not save APSR condition flags, FPSCR, or other architectural state. The payload itself leaves `sl` and `fp` untouched, and ARM AAPCS makes `r4-r11` callee-saved, so the practical argument is:

1. the payload does not intentionally modify `sl`/`fp`; and
2. each direct callee must preserve the ABI-mandated nonvolatile registers.

That is a reasonable native-code assumption, but it is not the same as an explicit save/restore guarantee. The host mock deliberately clobbers only caller-saved GPRs and `d0-d7` (`test_grai_recovery.py:112–120`); it does **not** ask a mock callee to clobber `r10`, `r11`, `d8-d15`, or FPSCR. The test therefore cannot falsify a non-conforming wrapper or an unexpected VFP-status dependency.

`d0-d7` are explicitly protected even though the payload uses only `s0`, `s2`, and `s4` within that range. `d8-d15` are not touched by the payload and are expected to be preserved by callees under the ARM VFP procedure-call convention; that expectation is not independently checked against every real target body. The payload uses `vcmp`/`vcmpe` and `vmrs`, so FPSCR and APSR are changed during the path. The immediate resumed instruction is an unconditional `mov r0, #1` (`09-grai-control-disassembly.txt:643`), so the hook's final flags are not needed for that immediate branch decision. Preservation of flags/status for later code or asynchronous observation is nevertheless unproven.

**Recommended wording correction:** “explicitly saves `r0-r9,r12,lr` and `d0-d7`; leaves `r10/r11` untouched under the callee-saved ABI; does not promise APSR/FPSCR preservation.”

## 3. Stack alignment and local storage

### Finding 3.1 — the shown call boundaries remain 8-byte aligned (HIGH by derivation)

At Update entry, the normal ARM AAPCS entry assumption is `sp % 8 == 0`. The original prologue shown at `09-grai-control-disassembly.txt:372–376` consumes:

- 9 GPRs in the push: 36 bytes;
- a 4-byte subtraction;
- `vpush {d8}`: 8 bytes;
- a 64-byte local allocation.

The total is 112 bytes, a multiple of 8, so the hook sees the same alignment. The payload then consumes 48 bytes for 12 saved GPRs, 64 bytes for `d0-d7`, and 16 bytes of locals: 128 bytes total, again a multiple of 8 (`grai_recovery_e1.s:4–6`). Each `BL` is therefore issued with `sp % 8 == 0`, assuming the caller entered aligned.

The 16-byte local area is sufficient for the three-float `get_velocity` out buffer at `[sp]`, `[sp,#4]`, and `[sp,#8]` (`:23–27`), and no payload call places additional stack arguments. The host test checks that the original stack value is restored on the resume path (`test_grai_recovery.py:121–125`).

### Finding 3.2 — alignment is not the same as unwind safety (HIGH/MEDIUM)

The arithmetic does not prove that Android's unwinder recognizes this frame. It also does not test a signal, exception, stack walk while stopped inside a `BL`, stack overflow, or a callee that uses an unexpected unwind path. Those are separate risks covered in Section 7.

## 4. Displaced instruction replay and continuation

### Finding 4.1 — the original instruction is identified and replayed (HIGH, static plus host execution)

The original disassembly at `09-grai-control-disassembly.txt:642–656` shows:

```asm
cc9528: e59a500c   ldr r5, [sl, #12]
cc952c: e3a00001   mov r0, #1
cc9530: e5ca0014   strb r0, [sl, #20]
```

The JSON hook guard expects `0c509ae5`, which is the little-endian byte form of `e59a500c` (`grai_recovery_e1.json:5–9`). The payload ends with the same load and then `b 0xcc952c` (`grai_recovery_e1.s:65–67`). Thus both the reset-watch and retry paths return to the same original continuation, and the code following the hook is not duplicated or skipped.

The Unicorn test stops at `0xCC952C`, asserts that the program counter is there, and expects `r5` to contain the agent pointer loaded from `[sl,#0x0c]` (`test_grai_recovery.py:112–125`). This is a host execution result with mocked calls, not execution of the real Unity implementation.

### Finding 4.2 — condition-code interaction at the hook is safe for the immediate continuation (MEDIUM/HIGH)

The original `bls` at `0xCC9524` either bypasses the hook or enters it. The payload performs its own comparisons and restores registers, but it does not need to preserve the incoming flags because it ends in an unconditional branch to `0xCC952C`; the first resumed instruction is an unconditional `mov`. This is a control-flow argument, not a guarantee that FPSCR/flags are irrelevant to all later code.

## 5. Call-site conventions and hidden IL2CPP arguments

### Finding 5.1 — the payload matches the observed soft-float call shapes (HIGH for byte-level shape)

The call setup is:

| Payload source | Target | Registers at call | Derivation |
|---|---|---|---|
| `grai_recovery_e1.s:18–20` | `0xCC5804` (`get_isOnOffMeshLink` by metadata join) | `r0 = r5` agent, `r1 = 0` | Instance object plus zero auxiliary slot, consistent with nearby generated Unity property calls |
| `:23–26` | `0xCC56DC` (`get_velocity`) | `r0 = sp` output buffer, `r1 = r5` agent, `r2 = 0` | Exact pattern also appears in original Update at `09-grai-control-disassembly.txt:671–674` |
| `:36–38` | `0x431430` (`Time.time` by metadata/call-site evidence) | `r0 = 0`, result copied from `r0` to `r6` | Original Update calls the same target with `r0=0` at `:705–708`, then moves the raw result into VFP |
| `:47–49` | `0xCC9CEC` (`NewDestination` by current plan/evidence) | `r0 = r4` `grAI` object, `r1 = 0` | Original call enters with `r0 = sl` at `:719–721`; original body stores `r0` as `this` (`grAI_key_methods_arm.txt:8–14`) |

The original value-return path strongly supports a **soft-float** interpretation: `Time.time` arrives in `r0` and is moved into `s0`, rather than arriving in a VFP return register (`09-grai-control-disassembly.txt:705–709`). The velocity property uses a caller-provided three-float buffer, matching the payload's 16-byte stack reservation and the original call-site setup.

### Finding 5.2 — hidden `MethodInfo*`/auxiliary-register semantics remain inferred (MEDIUM/LOW)

IL2CPP-generated direct calls commonly carry hidden metadata/context arguments, but this audit does not have a recovered C# body or a device trace that proves the semantic identity of each zero register. `GRAI_STATIC_CALL_AUDIT.json:7` explicitly defines its scope as text-only ARM `BL` displacement and metadata cross-reference, **not raw ELF or runtime verification**; its decoder and 165 matching calls are useful consistency evidence (`:18–20`), not ABI execution evidence.

The zero values in `r1`/`r2` are therefore best described as “the observed generated-call convention,” not as an independently proven `MethodInfo*` contract. The `get_velocity` setup is the strongest case because it is copied from an original Update site. The `NewDestination` body visibly consumes `r0` as the instance object and does not visibly consume `r1` in its opening instructions (`grAI_key_methods_arm.txt:8–24`), but the hidden-argument meaning still comes from generated-code convention rather than source recovery.

No hidden argument is needed to enter the payload itself: this is an in-function branch after `sl` has already been set to the instance (`09-grai-control-disassembly.txt:372–379`). The payload inherits the live frame and does not reconstruct the method entry signature. This substantially reduces hidden-entry-argument risk, while leaving the called-wrapper argument risk above.

## 6. ELF program headers and executable padding

### Finding 6.1 — the recorded PT_LOAD expansion covers the payload without reaching the next load (HIGH within recorded ELF/host evidence)

The evidence receipt records two loads (`GRAI_RECOVERY_E1_EVIDENCE.json:20–40`):

- first RX load: `p_offset=0`, `p_vaddr=0`, `p_filesz=p_memsz=0xF60030`, `p_flags=5`, `p_align=0x1000`;
- second RW load: `p_offset=0xF60ED0`, `p_vaddr=0xF61ED0`, `p_filesz=649244`, `p_memsz=1169968`, `p_flags=6`, `p_align=0x1000`.

The guarded header replacement changes both first-load sizes from `0xF60030` to `0xF60130` (`grai_recovery_e1.json:17–21`). The payload is 240 bytes at `0xF60040`, so its end is exactly `0xF60130` (`grai_recovery_e1.json:11–15`). The payload begins 16 bytes after the old RX file end and ends `0xDA0` bytes before the next load's file offset `0xF60ED0`. The intended interpretation is therefore: previously zero inter-segment padding becomes part of the RX file/memory image, with no overlap into RW content.

The host test parses the candidate with `pyelftools`, requires RX flags `5`, requires the payload end to be within `rx.p_filesz`, and checks both virtual and file separation from RW (`test_grai_recovery.py:46–55`). The decision record gives the same layout and says the payload occupies previously zero padding (`GRAI_RECOVERY_E1.md:12–23`).

### Finding 6.2 — coverage checks are necessary but not a complete loader proof (MEDIUM)

The current test assumes exactly two `PT_LOAD`s (`rx, rw = segments`) and checks only the principal size/ordering inequalities. It does not establish all of the following:

- that every relevant section header and section-to-segment mapping remains coherent;
- that `.ARM.exidx`/exception metadata covers the out-of-line address;
- that dynamic relocations, GNU properties/RELRO, page permissions, and Android linker policy accept the candidate;
- that the APK extraction/alignment path maps the newly executable bytes as expected on the target Android build;
- that instruction fetch and real direct calls succeed after library load.

The header edit is exact and hash-guarded, but the result remains forensic until a real Android loader has opened the complete signed APK.

## 7. Unwind and exception risk

### Finding 7.1 — no unwind entry was added (HIGH, explicit repository fact)

The native README states that no ARM unwind-table entry is added for the padding code (`implementation/native/README.md:17–19`), and the decision record repeats that limitation (`knowledge-system/decisions/GRAI_RECOVERY_E1.md:20–24`). The payload has a custom out-of-line prologue (`push`, `vpush`, `sub`) and may be the PC when a called Unity/IL2CPP routine faults or raises an exception. ARM EHABI/libunwind would need a usable unwind description for that PC range to reliably recover through the frame.

This is not automatically a crash: ordinary non-exceptional return flow does not require an unwind row. It is, however, a concrete risk for native faults, managed-to-native exception propagation, signal handlers, crash reporting, and any stack walk taken while `pc` is in `0xF60040..0xF60130`.

### Finding 7.2 — actual exception behavior is UNKNOWN/LOW

No current host test throws through the payload, interrupts it, runs `readelf --unwind` against the exact candidate, or compares a device tombstone/backtrace. The absence of a new unwind row is proven; its practical impact in this Unity/IL2CPP build is not. This must remain a release-blocking device risk until falsified by exact-candidate unwind inspection plus a controlled runtime fault/stack-walk test or an accepted risk decision.

## 8. What the host evidence proves — and does not prove

### Proven within host scope (HIGH)

1. The source reassembles to the exact 240 replacement bytes (`test_grai_recovery.py:38–44`).
2. The guarded transform changes only the hook, payload, and eight header-size bytes (`:25–36`).
3. The payload branch/replay path reaches `0xCC952C`, returns the tested stack value, and preserves the tested register/VFP sentinels under mocked callees (`:96–125`).
4. The candidate's parsed RX load covers the payload and remains separated from RW (`:46–55`).
5. In the mocked six-second stationary/far scenario, the candidate requests two retries at approximately 2.0167 and 4.0167 seconds, while original replay requests none (`GRAI_RECOVERY_E1_EVIDENCE.json:1247–1266`).
6. Eleven host tests passed, but their declared scope is “Host tooling and original/patched ARM with mocked Unity calls; not Android gameplay” (`:1268–1271`).

### Not proven by those tests (LOW/UNKNOWN)

- the real Android linker maps and executes the new RX bytes;
- the real Unity wrappers accept exactly these hidden arguments and preserve the required registers;
- the selected phone mode actually runs this `grAI.Update` path;
- `r10/r11`, `d8-d15`, APSR, or FPSCR behavior under real callees;
- exception propagation, EHABI unwinding, crash backtraces, or signal safety;
- cache, timing, frame-time, battery, or memory effects on device;
- movement improvement, normal movement preservation, combat/reload/death behavior, or absence of wrong-mode effects.

The signed-APK smoke test is also not runtime evidence: the receipt marks `phone_tested: false` and `install_action: none` (`GRAI_RECOVERY_E1_EVIDENCE.json:1286–1300`), while the results record explicitly says no Android install or in-game trace occurred (`GRAI_RECOVERY_E1_RESULTS.md:20–22`).

## 9. Contradictions and wording that should be narrowed

1. **Register preservation wording:** `TECHNICAL_PLAN.md:38` and `grai_recovery_e1.s:3` say the payload preserves general/VFP registers. The bytes explicitly save only `r0-r9,r12,lr` and `d0-d7`; `r10/sl` and `r11/fp` are untouched/reliant on ABI, and flags/FPSCR are not restored. This is a wording contradiction, not necessarily a code defect.
2. **Host “register preservation” scope:** `test_grai_recovery.py:96–125` is strong for mocked caller-saved clobbering, but the mocks do not violate the callee-saved contract or alter status registers. The result must not be generalized to every architectural register.
3. **Static call audit scope:** `GRAI_STATIC_CALL_AUDIT.json:7` expressly limits the audit to text-only BL decoding and generated-metadata joins. Any generated method name in that file or in the plan is an address label/metadata hypothesis, not original C# source or a runtime ABI trace.
4. **“Verified zero padding” versus “executable”:** the original bytes may be zero and the candidate header may cover them, but their executable mapping is only inferred from the modified program-header sizes until the Android linker loads the candidate.
5. **Unwind status:** exact control-flow and alignment success do not remove the explicit no-unwind-entry caveat in `GRAI_RECOVERY_E1.md:20–23`.

## 10. Explicit unknowns

- Whether all four real direct callees preserve `r10/sl`, `r11/fp`, and `d8-d15` exactly as required at this call boundary.
- Whether the zero auxiliary registers are the correct hidden `MethodInfo`/context values for this exact generated build in every call path.
- Whether the real `get_velocity` wrapper writes exactly 12 bytes at the supplied pointer and does not require a different alignment or lifetime.
- Whether FPSCR exception/status bits or APSR state are observed by any code reached after `0xCC952C`.
- Whether Android's ELF loader and page permissions accept the enlarged RX `PT_LOAD` and map the former inter-segment padding executable.
- Whether an existing `.ARM.exidx` range covers any PC in the payload; no new entry was added and this was not verified here.
- Whether Unity/IL2CPP can propagate an exception or native fault through the payload without a bad unwind.
- Whether the running APK's selected scene/mode creates grAI instances that reach the hook.
- Whether reusing `+0x15/+0x18` has a transition/respawn interaction that changes the ABI-visible object state or causes a call at an unexpected lifecycle point.
- Whether the candidate causes crashes, wrong-mode behavior, performance regressions, or no useful movement on a real device.

## 11. Falsifiable next tests

| Priority | Test | Falsifier / expected observation |
|---|---|---|
| P0 static | On the exact candidate native (outside the forbidden raw evidence), run `readelf -h -l -S --unwind` and `objdump -dr`/an ARM-aware decoder. Confirm ARM flags, first-load sizes, payload mapping, section boundaries, and unwind coverage for `0xF60040..0xF60130`. | Any Thumb interpretation, missing RX coverage, overlap, malformed program headers, unexpected relocation, or absent/insufficient unwind coverage is a release blocker or requires a revised design. |
| P0 ABI | Extend the host ARM harness with stubs that intentionally clobber `r10`, `r11`, `d8-d15`, APSR, and FPSCR one at a time. Keep the test as a contract probe, not a claim that real callees are allowed to violate AAPCS. | If real target disassembly or instrumentation shows any callee clobbers a supposedly nonvolatile register, the payload must save it explicitly or stop. If post-return status is consumed, save/restore or redesign. |
| P0 call shape | Compare the exact native bytes/prologues of `0xCC5804`, `0xCC56DC`, `0x431430`, and `0xCC9CEC` with the call setup, including sret and hidden metadata slots. | A target requiring a different `this`, sret, VFP-return, or hidden-argument arrangement falsifies the current payload contract. |
| P1 loader | Load the complete candidate APK on a signing-compatible device without installing a loose `.so`; record linker/load errors, crash logs, and native/APK hashes before any gameplay observation. | Any linker rejection, execute fault at the payload, or immediate crash falsifies the ELF-placement acceptance claim. |
| P1 unwind | With an exact candidate, force or observe a controlled native/managed fault while `pc` is in the payload, then inspect Android tombstone/backtrace and exception propagation. | A truncated/bad stack or unhandled exception attributable to the payload confirms the unwind risk; successful controlled walks are evidence only for the tested device/build. |
| P1 matched behavior | Run original and candidate in the same mode/map/spawn with a stationary, non-arrived bot, then repeat with an unobstructed bot and a second bot. | No candidate retry, no useful movement after retry, wrong-mode retry, or a regression falsifies E1's behavioral hypothesis; a retry alone is not success. |
| P1 transition safety | Test combat, reload, target loss, off-mesh traversal, death/respawn, scene transition, and return to roaming while collecting crash/performance observations. | Any call into the payload with invalid lifecycle state, flooding, crash, stale state, or material frame-time regression rejects or revises E1. |

## Final audit position

The E1 byte patch is a credible **ARM-state, same-ELF, host-verified control-flow experiment**. Its stack arithmetic, explicit saved set, call-site register setup, replay, and RX-load expansion are technically coherent at the recorded addresses. The strongest remaining technical caveats are not branch range or basic replay; they are the unqualified register-preservation wording, unverified real wrapper/hidden-argument behavior, and the absence of unwind metadata for an out-of-line frame. Until the exact signed APK is loaded and exercised on the target device, all gameplay, loader, exception, performance, and real-callee conclusions remain unproven.
