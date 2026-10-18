# Native patch guard audit — E1 grAI recovery

**Subject:** Native patch guard audit only  
**Branch/worktree:** `version3/implementation3`, `/tmp/cfmobileoffline-version3`  
**Audit date:** 2026-10-18  
**Confidence convention:** **HIGH** = directly measured from the specified text/metadata or exact byte arithmetic; **MEDIUM** = coherent static conclusion dependent on a documented interpretation or an unverified runtime/ABI assumption; **LOW** = unresolved or requiring new evidence.

## Scope and handling limits

Reviewed:

- `implementation/native/patch_grai_recovery.py` (lines 1–67)
- `implementation/native/grai_recovery_e1.s` (lines 1–67)
- `implementation/native/grai_recovery_e1.json` (lines 1–25)
- `implementation/native/README.md` (lines 1–29)
- `knowledge-system/evidence/manifests/MANIFEST.json` (lines 1–73), the raw-ELF manifest
- Directly relevant context: `knowledge-system/decisions/GRAI_RECOVERY_E1.md` (lines 12–24), `knowledge-system/experiments/GRAI_RECOVERY_E1_RESULTS.md` (lines 5–22), and the scoped `AGENTS.md` files.

I did **not** access or modify anything under `source-evidence/raw/`, did not invoke `apply` or `rollback`, did not patch/build/install an APK, and did not modify an implementation file. Byte lengths, offsets, range arithmetic, assembly hash, and ARM branch arithmetic below were recomputed from the implementation specification/source text and manifest metadata only. Therefore, the current raw ELF bytes and candidate whole-file hash were not independently re-read in this audit.

## Executive assessment

**Overall guard posture: MEDIUM-HIGH for exact-build, file-output transformation; MEDIUM for binary/loader safety; LOW for runtime safety.** The Python tool has a strong whole-file SHA-256 gate, exact per-range expected-byte checks, equal-length and bounds checks, overlap detection, separate-output refusal, exclusive-create output, and a reverse operation that requires the complete candidate hash. The declared byte ranges are internally consistent and fit inside the manifest's 16,776,768-byte original library.

The principal safety gap is that the tool trusts the adjacent JSON specification and does not itself validate the ELF identity/architecture/program-header mapping, branch destinations, declared payload size, or assembly-to-payload correspondence. Exact whole-file hashes make accidental application to an unknown build unlikely **when the JSON is trusted and unchanged**, but they do not provide an independent semantic check or protect against a tampered/mismatched specification. A second, operational gap is non-atomic output creation: a write/fsync failure can leave a partial output file, and the script does not remove it. Rollback is a separate output-file transformation, not an APK/device rollback.

## Evidence and derived byte/range inventory

### Manifest and whole-file identity

- `MANIFEST.json:22–28` identifies the original native library as `source-evidence/raw/libil2cpp.so`, with SHA-256 `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e` and **16,776,768 bytes**.
- `grai_recovery_e1.json:4` records the same original hash. `implementation/native/README.md:14` repeats it. This is a direct metadata consistency check (**HIGH**).
- `grai_recovery_e1.json:24`, README:15, and the host results record candidate hash `446fca226cae97c1edd3303209bfcdbacbbb0bab6b8df21cc02b4c874d371bdc`; this audit treats it as a declared/host-recorded value, not as a fresh raw-file recomputation.

### Three declared changed ranges

The following lengths and endpoints were recomputed with `bytes.fromhex()` from `grai_recovery_e1.json:5–20`:

| Label | File offset (decimal / hex) | Expected length | Replacement length | Half-open changed range | Notes |
|---|---:|---:|---:|---|---|
| `rx_sizes` | 100 / `0x64` | 8 | 8 | `0x64–0x6c` | `3000f6003000f600` → `3001f6003001f600`; little-endian words `0x00f60030` → `0x00f60130` twice |
| `hook` | 13,407,528 / `0xcc9528` | 4 | 4 | `0xcc9528–0xcc952c` | `0c509ae5` → `c45a0aea`; all 4 bytes differ |
| `payload` | 16,121,920 / `0xf60040` | 240 | 240 | `0xf60040–0xf60130` | expected bytes are 240 zero bytes; 191 of 240 byte positions differ in the replacement |

The payload's declared `size: 240` equals both decoded byte-string lengths (**HIGH**). Its end, `0xf60130`, is below the manifest file size `0xfffe40` (16,776,768), so the raw-file-size bounds implied by the manifest are satisfied (**HIGH**). The three intervals are pairwise disjoint: `rx_sizes` is at the ELF-header area, the hook ends at `0xcc952c`, and the payload starts at `0xf60040` (**HIGH**). The README's “only three ranges” statement (`README.md:17`) is consistent with the three keys processed by the script (`patch_grai_recovery.py:20`).

The README/decision record additionally state that the payload is in existing file padding and that the following LOAD begins at file offset `0xf60ed0` (`GRAI_RECOVERY_E1.md:17–18`), leaving a documented `0xda0`-byte gap after the new end. That segment-placement conclusion is **MEDIUM** in this audit: it is supported by repository documentation, but I intentionally did not inspect the raw ELF or recompute its program headers under the no-raw-access constraint.

### Payload control-flow bytes

- The hook replacement bytes are little-endian ARM word `0xea0a5ac4`. Decoding the ARM `BL` immediate at address `0xcc9528` gives target `0xf60040`, exactly the payload start (**HIGH**, arithmetic from the declared bytes; assumes ARM state as stated by the assembly comments).
- The last payload word is bytes `fea4f5ea`, little-endian `0xeaf5a4fe`. Decoding it as an ARM unconditional `B` at `0xf6012c` gives `0xcc952c`, the address immediately after the displaced 4-byte hook (**HIGH**).
- `grai_recovery_e1.s:4–8` saves registers/VFP and loads the existing field; lines 62–67 restore stack/register state, replay `ldr r5, [sl, #0x0c]`, and branch back. The exact assembly SHA-256 recomputed from the file is `0e7971fb75a0ff0e0d76776433d6796dd20f48ae08deeeea4b3cec95f1496b7c`, matching JSON:23 (**HIGH**).
- `grai_recovery_e1.s:4–5,62–64` saves/restores `r0–r9`, `r12`, `lr`, and `d0–d7`; `sub sp,#16` / `add sp,#16` bracket scratch storage (lines 6 and 62). The documented preservation claim is therefore statically plausible and host-tested, but actual Unity callees, exception behavior, and unwind behavior remain runtime/ABI questions; the decision record explicitly says no unwind entry was added (`GRAI_RECOVERY_E1.md:20–22`) (**MEDIUM**, not confirmed-runtime).

## Guard implementation audit

### Positive protections

1. **Exact input identity gate — HIGH.** `patch_grai_recovery.py:15–17` selects the original hash for apply and candidate hash for rollback, then refuses before transformation if the complete input digest differs. This rejects unknown builds and repeated/wrong-direction inputs under an unchanged trusted spec.
2. **Per-range expected-byte gate — HIGH.** Lines 20–32 decode the direction-specific expected bytes, derive the range length from those bytes, check the current bytes exactly, and refuse on any mismatch. This catches a locally altered or partially applied range even if the surrounding file hash somehow matched a different declared artifact.
3. **Equal-length and upper/lower bounds — HIGH.** Lines 26–27 require equal before/after lengths, reject negative starts, and reject an end past `len(data)`. The currently declared ranges pass; no file-size read beyond the input occurs.
4. **Overlap detection — HIGH.** Lines 28–30 compare each new interval against prior intervals using half-open interval logic. The three declared ranges are disjoint as shown above.
5. **Output non-overwrite — HIGH.** Lines 51–55 require an output argument, reject an output path resolving to the input path, and transform only in memory before writing. Line 56 uses `open('xb')`, refusing an existing output path; this prevents ordinary overwrite and repeated-output replacement.
6. **Output digest gate — HIGH.** Lines 34–37 hash the transformed in-memory result and require the direction-specific complete output hash before any file is opened for writing. This is a strong integrity check against a bad spec or code change, subject to the hashes/spec being trusted.
7. **Rollback directionality — HIGH.** For rollback, line 15 requires the candidate whole-file hash, line 22 treats replacement bytes as the required current bytes, line 23 writes expected/original bytes, and lines 34–36 require the original output hash. It is a separate native output, not an in-place mutation. The repository’s device rollback protocol separately requires a preserved original/known-good signed APK (`GRAI_RECOVERY_E1.md:24`).
8. **Durability attempt — MEDIUM.** Lines 58–59 flush and `fsync()` the output file. This improves durability but does not make creation atomic or fsync the parent directory.
9. **Input preservation — HIGH.** The script reads `args.input` and never opens it for writing; the stated output path must be different. This is also consistent with the repository rules and host-result report.

### Safety gaps and limitations

1. **No independent ELF/ABI/program-header validation — MEDIUM/HIGH concern.** The script never checks ELF magic/class/data/ARM machine type, the first executable LOAD's actual `p_filesz`/`p_memsz`, section/segment permissions, file-padding ownership, or that `0xf60040–0xf60130` is executable and non-overlapping at runtime. It relies on the whole-file hash and the JSON's precomputed assumptions. The manifest supplies only identity/size metadata in the audited scope; the documented segment assertions need a raw-ELF parser check in a disposable validation job.
2. **No branch-target or assembly/payload consistency check — MEDIUM.** The declared bytes and assembly agree under the static arithmetic above, but `patch_grai_recovery.py` does not derive or verify that the hook reaches the payload, the payload returns to `0xcc952c`, or the payload bytes match an assembler output. `assembly_sha256` is metadata only (`grai_recovery_e1.json:23`) and is not read by the script.
3. **`payload.size` is not enforced — HIGH as a guard omission, LOW practical impact for the current spec.** The script uses `len(bytes.fromhex(expected))` (`patch_grai_recovery.py:22–26`), not `patch['size']`. The current value is consistent, but a future edit could make the declared size disagree without refusal. Add an explicit schema/size assertion.
4. **The JSON is an unsigned trust root — MEDIUM.** The script loads `SPEC` adjacent to itself (`patch_grai_recovery.py:9,45`) and trusts its expected/replacement bytes and both whole-file hashes. A changed spec can redirect the transformation if its hashes are also changed to a self-consistent set; there is no signed specification, repository commit pin, or independent manifest binding inside the tool. This is mostly a supply-chain/process gap, not an accidental-build gap.
5. **Non-atomic/partial output behavior — MEDIUM.** `open('xb')`, write, flush, and fsync occur directly on the final output path (`patch_grai_recovery.py:56–59`). An interrupted or failing write can leave a partial file; the exception handler catches `ValueError` and `FileExistsError` only (`lines 64–67`), and no cleanup or temporary-file/atomic-rename protocol exists. The input remains protected, but a downstream consumer could mistake a partial output for a candidate.
6. **Path/race hardening is limited — LOW/MEDIUM.** The same-path check is resolved once (`line 53`), then the output is opened later. `xb` blocks an ordinary existing target, but there is no directory/file-descriptor pinning, no parent-directory fsync, and no protection against a hostile directory rename/race. This matters only in an adversarial filesystem scenario not established by the repository.
7. **Malformed-spec errors are not uniformly refusal errors — LOW/MEDIUM.** Missing keys, non-integer offsets, malformed hex, or wrong JSON types can raise `KeyError`, `TypeError`, or `binascii.Error`, which are not covered by the `except` clause. They fail closed before normal output in most cases, but without a controlled refusal message and without a dedicated schema check.
8. **Whole-file hash is not a runtime safety proof — HIGH.** The hash proves exact bytes for the declared artifact, not correct method ownership, ARM interworking mode, stack/unwind behavior, loader acceptance, Unity API ABI behavior, or gameplay effect. The native README (`README.md:3,19`) and host results (`GRAI_RECOVERY_E1_RESULTS.md:20–22`) correctly label phone/runtime testing as outstanding.

## Contradictions, reconciliation, and explicit unknowns

- **No material contradiction found** between the specified implementation files: the three JSON ranges, README description, assembly size (67 lines, 240-byte payload), and declared hashes are mutually consistent.
- README:17 describes three changed ranges, while the JSON has three patch objects. The 8-byte `rx_sizes` edit is one range even though it contains two 4-byte words; this is consistent, not a contradiction.
- The README says host ARM checks and complete signing passed (`README.md:3`), while the results report says the signed APK used a local verification-only key (`GRAI_RECOVERY_E1_RESULTS.md:14–16`). This is a qualification, not a guard failure: signing/ZIP smoke validation is not user-device acceptance.
- The source assembly comment says entry is from `grAI.Update+0x438` (`grai_recovery_e1.s:2`), but the audited guard does not independently prove that semantic ownership; the exact hook bytes/hash prove build identity and a byte location, not the intended caller. **Unknown, LOW/MEDIUM:** independently confirm the call-site/method mapping from a non-raw curated disassembly or a dedicated ELF disassembly check.
- **Unknown, MEDIUM:** actual runtime mapping/permissions and loader acceptance of the enlarged first LOAD; repository docs support it, but this audit did not read raw ELF.
- **Unknown, LOW:** exception/unwind behavior for a payload without a new unwind entry; no phone/device crash or stack-unwind test is recorded.
- **Unknown, LOW:** whether the recovery call produces useful movement in the live Unity game; host replay is explicitly host evidence, not confirmed-runtime evidence.

## Falsifiable next tests (do not run against source evidence)

1. **Disposable ELF structural validator (HIGH priority):** on a copied, hash-pinned native candidate, parse ELF32 headers and program headers; assert ARM machine/class, exact original and candidate sizes, both LOAD `p_filesz/p_memsz` values, executable permissions, payload inclusion, and non-overlap with the next LOAD. Fail closed if any assertion differs.
2. **Spec-schema test (HIGH priority):** assert `payload.size == len(expected) == len(replacement)`, all offsets are integers/non-negative, all ranges are within the manifest-pinned original length, ranges are unique/non-overlapping, all hex strings have even length, and `assembly_sha256` matches the reviewed assembly. Also verify decoded hook/return branches target the declared payload and resume addresses.
3. **Round-trip guard test (HIGH priority):** using disposable copies only, verify apply output equals the declared candidate hash and rollback output equals the original hash and byte-for-byte original; verify wrong-direction, altered-range, truncated-file, and existing-output cases leave no input modification and no accepted output.
4. **Failure-injection output test (MEDIUM priority):** force a write/fsync error and assert the tool either leaves no final output or emits an unmistakably quarantined temporary artifact. Prefer same-directory temporary creation plus an atomic, no-overwrite publication strategy and parent-directory fsync.
5. **Independent disassembly/ABI test (MEDIUM priority):** disassemble the candidate in ARM mode, verify every BL/B target and the displaced instruction, then run the existing clobbering-callee tests plus an exception/unwind/crash harness where available. This remains host evidence until Android execution.
6. **Matched device acceptance test (LOW runtime confidence until completed):** install only a complete, correctly signed APK through the documented compatible path; compare original/candidate stationary-far, arrival, pending-path, off-mesh, combat, death/respawn, and unaffected-bot controls. Record candidate/native/APK hashes, loader/crash outcome, and rollback using the preserved original APK. A successful host transform alone must not be promoted to confirmed-runtime.

## Bottom line

The current implementation is a **well-guarded exact-byte laboratory transformer**, with strong whole-file identity and rollback checks and internally consistent declared ranges. It is not yet a self-validating ELF patcher and does not eliminate partial-output, spec-trust, loader/ABI, unwind, or device-runtime risks. The most actionable guard fixes are schema/size enforcement, independent ELF/branch validation, and atomic/no-partial output publication; the most important acceptance gap remains matched phone testing with rollback evidence.
