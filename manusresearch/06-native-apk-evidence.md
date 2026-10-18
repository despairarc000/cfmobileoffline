# Native IL2CPP and APK patch constraints

**Review ID:** `06-native-apk-evidence`  
**Checkout:** `/tmp/cfmobileoffline-version3`  
**Branch:** `version3/implementation3`  
**Scope status:** evidence audit only; no APK was built, patched, signed, installed, or runtime-tested.

## Scope

This review audits the repository's raw artifact manifests, hashes, build identity, native RVAs/file offsets, ARM32/Thumb/ABI constraints, and the documented APK rebuild/sign/install workflow. It also records the evidence gaps that block an implementation claim. It treats `dump.cs` and `script.json` as generated recovery metadata, not original C# source, and treats `source-evidence/raw/` as immutable. No raw evidence, implementation file, APK, keystore, or external store was accessed or modified.

The governing instructions are `AGENTS.md:26-48`, `source-evidence/AGENTS.md:1-4`, `knowledge-system/evidence/AGENTS.md:1-3`, and `knowledge-system/NATIVE_IL2CPP_PROJECT_CONTRACT.md:1-13`.

## Executive assessment

**CONFIDENCE: HIGH.** The checkout contains four hash-pinned raw artifacts, and the local SHA-256 values of all four raw blobs match `knowledge-system/evidence/manifests/MANIFEST.json:15-49`. The native file is an ELF32 little-endian ARM shared object with a first load segment whose virtual address and file offset are both zero; therefore the audited executable RVAs in the `0xCC....` and `0xCE....` ranges map to the same numeric file offsets in this exact raw library. This is an evidence mapping, not permission to patch.

**CONFIDENCE: HIGH.** The raw library is ARMv7/ARM32 and contains ARM-mode words at the recorded method starts and historical constant sites. It also advertises Thumb-2 capability in `.ARM.attributes`; that does not prove that every method or future trampoline is ARM mode. A patch must establish the state of the exact site and every branch target. The ELF header reports EABI5 and soft-float ABI, while the file uses VFP/NEON instructions internally. Generated managed signatures do not establish a callable native ABI, hidden `MethodInfo` parameters, VFP argument convention, or register/stack preservation.

**CONFIDENCE: HIGH.** The repository documents a complete APK workflow: copy the original, extract only `lib/armeabi-v7a/libil2cpp.so`, verify hashes/bytes, make a guarded change, replace only that ZIP entry, handle any demonstrated CRC metadata issue without changing asset bytes, remove obsolete signature files as appropriate, sign the complete APK, verify Android compatibility, and manually install/test the complete signed APK (`TERMUX_APK_UPDATE_WORKFLOW.md:15-31`). None of the APK, signing key, APK builder, target device record, or install result is present in this checkout.

**CONFIDENCE: HIGH.** No actionable implementation patch is supported. The historical policy record names two old constant experiments but explicitly says the injector/tool is absent and the edits were not adaptive AI (`NATIVE_POLICY_SLICE.md:1-16`, `:18-42`). The current evidence lacks a reviewable patch specification containing the exact supported APK hash, native hash, site bytes, replacement bytes, state/ABI proof, and rollback. In particular, the documented `30.0 -> 12.0` site has exact original bytes below, but the repository does not publish exact replacement instruction bytes or an approved patch specification.

## 1. Artifact and build identity

### 1.1 Manifest claims and locally verified raw blobs

`knowledge-system/evidence/manifests/MANIFEST.json` identifies the analyzed build as `CrossFire_Mobile_Offline_9.99_` (`:1-4`). It records:

| Artifact | Manifest identity | Repository/current status |
|---|---|---|
| Original APK | SHA-256 `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`, `1,063,256,064` bytes (`:7-12`) | Local-only claim; the APK is not in the checkout and the listed `/home/ubuntu/apk_work/...` path was absent in this environment. |
| Native library | SHA-256 `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`, `16,776,768` bytes (`:15-21`) | Present as `source-evidence/raw/libil2cpp.so`; local hash and size match. |
| IL2CPP metadata | SHA-256 `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`, `3,550,160` bytes (`:24-30`) | Present as `source-evidence/raw/global-metadata.dat`; local hash and size match. |
| Generated dump | SHA-256 `8c51f2d02ad6502646ee6e461c51bda3823cf54c354b2bb199eee7eff490a172`, `7,160,449` bytes (`:33-39`) | Present as `source-evidence/raw/dump.cs`; local hash and size match. It is generated output, not source. |
| Generated method map | SHA-256 `003a9328531c129813b71313bd5de49e1cf34d4fb4649a4f97b19e7b1f38dccf`, `17,723,232` bytes (`:42-49`) | Present as `source-evidence/raw/script.json`; local hash and size match. It is a generated address map, not source. |
| Curated definition/excerpt | SHA-256 values in `MANIFEST.json:51-64` | Local `grAI_definition.txt` and `grAI_key_methods_arm.txt` hashes also match those claims. |

**Reasoning:** Direct SHA-256 verification of the repository files establishes content identity for those local blobs. It does **not** establish that the missing APK exists, that the APK's extracted native entry equals this native blob, or that the APK's package/version/signature is the named build. The evidence README explicitly says the original approximately 1 GB APK is not tracked (`knowledge-system/evidence/README.md:14`), and the manifest's APK path is a local-only path (`MANIFEST.json:7-12`).

### 1.2 Metadata/source separation

`NATIVE_IL2CPP_PROJECT_CONTRACT.md:3-11` and `TERMUX_APK_UPDATE_WORKFLOW.md:1-13` say that no original Unity/C# project exists, gameplay code is compiled into `lib/armeabi-v7a/libil2cpp.so`, and `dump.cs`/`script.json` are generated evidence. `grAI_definition.txt:46-128` supplies names, field offsets, method RVAs, and iterator metadata; it does not supply original C# bodies. The static call audit itself declares scope as “Text-only ARM BL displacement and generated-metadata cross-reference audit; not raw ELF or runtime verification” (`GRAI_STATIC_CALL_AUDIT.json:5-20`).

**Consequence:** A declaration such as `grAI.Update()` or a recovered field name identifies a metadata label and address candidate. It does not prove the live prefab uses that class, prove semantic ownership, or make the RVA callable as a C function.

## 2. Native ELF, RVA, and file-offset constraints

### 2.1 Raw ELF identity and load mapping

The locally inspected `source-evidence/raw/libil2cpp.so` is `ELF32`, little-endian, `DYN`, machine `ARM`, entry point `0x0`. Its first executable `LOAD` has `Offset 0x000000`, `VirtAddr 0x000000`, `FileSiz 0xf60030`, flags `R E`; the second load is writable at `Offset/VirtAddr 0xf60ed0` (`readelf -lW`, corresponding section/segment data in the raw file). The `il2cpp` executable section is `Addr 0x002a1970`, `Off 0x002a1970`, size `0xa84df4`; `.text` is `Addr/Off 0x00109010`, and `.ARM.exidx` is at `0x00d26764`.

**CONFIDENCE: HIGH.** Every candidate address audited below is below the first executable `LOAD` end `0xf60030`, and this build's `p_vaddr == p_offset == 0` for that segment. Thus, for this exact unmodified raw library, `file_offset = RVA` for these executable sites. This mapping must still be recomputed and checked from the APK-extracted library before any future output; it must not be generalized to a different build or repacked binary.

### 2.2 Native method starts and raw byte anchors

The generated definition names the relevant methods (`grAI` methods at `grAI_definition.txt:82-127`; iterator constructors/`MoveNext` at `:7-42`). The following first words were read from the raw ELF at the indicated offsets. These are byte anchors, not patch specifications:

| Metadata/native role | RVA and raw file offset | First 16 bytes (little-endian file order) | Evidence interpretation |
|---|---:|---|---|
| `grAI.Start` | `0xCC8B40` / `0xCC8B40` | `f0 4f 2d e9 1c b0 8d e2 2c d0 4d e2 58 45 9f e5` | ARM prologue present; semantic body still requires review. |
| `grAI.Update` | `0xCC90F0` / `0xCC90F0` | `f0 4f 2d e9 1c b0 8d e2 04 d0 4d e2 02 8b 2d ed` | ARM prologue present; state ownership unresolved. |
| `grAI.add` | `0xCC9848` / `0xCC9848` | `f0 4f 2d e9 1c b0 8d e2 1c d0 4d e2 64 54 9f e5` | ARM prologue present; caller/lifecycle semantics unresolved. |
| `grAI.NewDestination` | `0xCC9CEC` / `0xCC9CEC` | `f0 4d 2d e9 18 b0 8d e2 06 8b 2d ed 40 d0 4d e2` | Matches excerpt start (`grAI_key_methods_arm.txt:8-12`). |
| `grAI.raw` | `0xCCA030` / `0xCCA030` | `f0 4f 2d e9 1c b0 8d e2 04 d0 4d e2 0c 8b 2d ed` | Matches excerpt start (`grAI_key_methods_arm.txt:225-230`). |
| `grAI.kd` | `0xCCA5C4` / `0xCCA5C4` | `30 48 2d e9 08 b0 8d e2 98 50 9f e5 00 40 a0 e1` | Candidate body; coroutine gate semantics are only partly documented. |
| `grAI.setAnim` | `0xCCA680` / `0xCCA680` | `70 4c 2d e9 10 b0 8d e2 58 60 9f e5 00 50 a0 e1` | Candidate body; Animator call does not prove physical turning. |
| `grAI.kidd` | `0xCCA85C` / `0xCCA85C` | `f0 4f 2d e9 1c b0 8d e2 34 d0 4d e2 24 45 9f e5` | Candidate body; direct damage path needs full ABI tracing. |
| `grAI.shp` | `0xCCAF44` / `0xCCAF44` | `f0 48 2d e9 10 b0 8d e2 68 70 9f e5 00 40 a0 e1` | Candidate body; health/death ownership unresolved. |
| `grAI` constructor | `0xCCAFC8` / `0xCCAFC8` | `f0 48 2d e9 10 b0 8d e2 90 50 9f e5 00 40 a0 e1` | Candidate body; field initialization must not be inferred from layout alone. |
| `kii1.MoveNext` | `0xCEAACC` / `0xCEAACC` | `f0 48 2d e9 10 b0 8d e2 fc 51 9f e5 00 40 a0 e1` | ARM prologue; body not covered by the curated excerpt. |
| `oves.MoveNext` | `0xCEAD70` / `0xCEAD70` | `f0 4f 2d e9 1c b0 8d e2 1c d0 4d e2 14 45 9f e5` | ARM prologue; body not semantically decoded in the records. |
| `rell.MoveNext` | `0xCEB364` / `0xCEB364` | `70 4c 2d e9 10 b0 8d e2 e0 51 9f e5 00 40 a0 e1` | ARM prologue; body not semantically decoded in the records. |
| `jiaodu` body start window | `0xCD16F8` / `0xCD16F8` | `30 48 2d e9 08 b0 8d e2 40 50 9f e5 00 40 a0 e1` | Candidate body; method split/forwarding status remains unresolved. |

**CONFIDENCE: HIGH for bytes; MEDIUM for method ownership.** The bytes are directly from the hash-pinned raw library. The roles are joined from generated metadata and adjacent method records; full control flow, indirect calls, and Unity object ownership are not proven by prologue bytes.

### 2.3 Historical constant sites: exact original bytes, no patch authorization

`NATIVE_POLICY_SLICE.md:7-16` records two historical experiments: a fire-decision constant at file offset `0xCC961C` (`0.35 -> 0.15`) and the `NewDestination` radius at `0xCC9D64` (`30.0 -> 12.0`). Exact current raw bytes are:

| Historical site | Raw offset/RVA | Exact original bytes | Decoded context | What remains missing |
|---|---:|---|---|---|
| Fire increment | `0xCC961C` | `33 33 b3 3e` (`u32 0x3EB33333`, IEEE-754 `0.349999994`) | A literal/data word in the ARM executable stream immediately before `0xCC9620`'s `vldr`; the disassembler prints the word as an instruction because it is not a normal ARM opcode at that position. | The approved patch manifest, exact supported APK hash, and proof that this word is the intended live constant in the APK-extracted file. The IEEE-754 `0.15` little-endian representation would be `9a 99 19 3e`, but this computed value is not an authorization or a repository patch spec. |
| Wander radius | `0xCC9D64` | `0e 0a b3 ee` (`u32 0xEEB30A0E`) | ARM instruction `vmov.f32 s0, #30.0`, matching `grAI_key_methods_arm.txt:38-40`. | Exact replacement ARM instruction bytes for `12.0`, state/encoding proof, and a guarded implementation record. Do not replace this instruction with raw IEEE-754 data merely because the semantic value is a float. |

**CONFIDENCE: HIGH.** The original bytes and locations are directly verified in the raw library, and `0xCC9D64` is corroborated by the curated disassembly. **CONFIDENCE: LOW for historical runtime meaning.** The old record says these were experiments, but no APK/device run is present and the old tool is intentionally absent. No patch is proposed here.

The current native control audit also lists research windows (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:120-135`): Start `0xCC8B40..0xCC90F0`, Update `0xCC90F0..0xCC9848`, add `0xCC9848..0xCC9CEC`, the three `MoveNext` bodies, `jiaodu`, and `grsethp` initialization/update. Those ranges are explicitly described as research ranges, not patch specifications (`:127-135`).

## 3. ARM32, Thumb, floating-point, and ABI constraints

### 3.1 ISA mode and interworking

**CONFIDENCE: HIGH.** The ELF header says ARM machine/ELF32; `.ARM.attributes` says `Tag_CPU_name: "ARM v7"`, `Tag_CPU_arch: v7`, `Tag_ARM_ISA_use: Yes`, `Tag_THUMB_ISA_use: Thumb-2`, `Tag_FP_arch: VFPv3`, and `Tag_Advanced_SIMD_arch: NEONv1`. The audited method starts and excerpt instructions are four-byte ARM encodings (`push` prologues, ARM `BL`, VFP instructions) at even/word-aligned addresses.

**CONFIDENCE: MEDIUM.** This proves the examined starts are consistent with ARM mode, but it does not prove the whole library or every indirect target is ARM mode. `Tag_THUMB_ISA_use: Thumb-2` means a future branch/trampoline must preserve the exact interworking state. The static call audit's formula—`target = instruction_address + 8 + sign_extend_24(word & 0xffffff) * 4` (`GRAI_STATIC_CALL_AUDIT.json:18`)—is specifically an ARM `BL` displacement calculation. It must not be applied to a Thumb call site without first proving the instruction set and decoding rules.

Required checks before any branch-site edit: decode the exact bytes in the APK-extracted library, identify ARM versus Thumb state from surrounding control flow/function pointers, preserve the low-bit interworking convention when applicable, verify branch range, and account for displaced literal-pool references and unwind metadata. No such complete site proof exists in the repository.

### 3.2 ABI and floating point

**CONFIDENCE: HIGH.** `readelf -hW` reports flags `0x5000200`, “Version5 EABI, soft-float ABI”. `.ARM.attributes` reports VFPv3/NEONv1 instruction capability and IEEE-754 floating-point model, but it does not turn generated managed declarations into a native ABI contract. The executable visibly uses VFP/NEON registers (`grAI_key_methods_arm.txt:11-20`, `:35-55`, and `:306-325`).

Implications:

* Do not assume a hard-float argument ABI just because VFP instructions exist. Establish how each existing IL2CPP wrapper receives/returns `Vector3`, `float`, and `bool` values from the actual code.
* Preserve the complete prologue/epilogue, callee-saved ARM registers, VFP state, stack alignment, and any flags used by conditional branches. The raw method prologues save different register/VFP sets; there is no universal trampoline template.
* Generated signatures omit or abstract IL2CPP details. The repository explicitly warns not to call RVAs as C functions based solely on generated signatures (`NATIVE_IL2CPP_PROJECT_CONTRACT.md:11`; `TECHNICAL_PLAN.md:77`). Hidden `MethodInfo*`/invocation context, object layout, static initialization, and managed allocation/GC rules remain unverified.
* `Tag_ABI_PCS_GOT_use: GOT-indirect` and the writable relocation/GOT segments mean that literal/data and code references must be distinguished. A code-site edit must not accidentally change a relocation-bearing word or assume a fixed process load address.
* Any inserted native storage must have a proven per-bot lifetime and initialization/destruction path. Writing padding or an unrelated field is prohibited by the plan (`TECHNICAL_PLAN.md:67-79`).

### 3.3 Native control evidence versus implementation evidence

The curated audit establishes useful static facts: `NewDestination` samples one nearby random point, calls `NavMesh.SamplePosition`, and calls `SetDestination` without testing its return (`GRAI_NATIVE_CONTROL_AUDIT_2026-10-18.md:44-54`); `raw(GameObject)` includes raycast, hit collider/GameObject equality, and a facing/angle gate (`:25-42`); and a conditional `kidd` path calls `grsethp.shp` (`:102-118`). It does **not** establish Update/iterator ownership, prefab wiring, or runtime causality. The audit states that its 165 decoded direct BLs with zero printed-target mismatches validate text consistency, not raw ELF bytes or runtime execution (`:21-23`; JSON summary `GRAI_STATIC_CALL_AUDIT.json:5-20`).

## 4. APK rebuild, signing, and installation constraints

The authoritative procedure is `knowledge-system/vault/TERMUX_APK_UPDATE_WORKFLOW.md:15-31`:

1. Preserve `cf_original.apk`; record and verify APK/native SHA-256.
2. Confirm exact APK/ARM32 library/metadata pairing.
3. Record method/RVA/file offset, expected original bytes, replacement bytes, rationale, and predicted behavior.
4. Use a guard that refuses unexpected hashes/bytes and fails closed.
5. Copy the APK to a new output name; extract only `lib/armeabi-v7a/libil2cpp.so`.
6. Verify the temporary native copy, modify only according to the approved specification, and replace only that ZIP entry.
7. Preserve Unity assets and all unrelated archive data.
8. If an actual `jarsigner` run reports stale `invalid entry crc-32`, inspect and cautiously repair ZIP CRC metadata without changing uncompressed asset bytes; document and verify it.
9. Remove old `META-INF` signature files as appropriate; sign the **complete rebuilt APK** with the local keystore/alias, keeping password material out of Git/logs.
10. Verify signing and Android compatibility. The workflow warns that v1-only `jarsigner` signing may be rejected on Android 11+ for `targetSdkVersion >= 30` (`:28-30`).
11. Manually install the complete signed APK, never a standalone `.so`; handle certificate mismatch and saved-data risk only with explicit approval. Record APK/native hashes, device/build identity, scenario, expected/observed behavior, failures, and rollback (`:30-31`).

**CONFIDENCE: HIGH.** This is a documented constraint, not a completed execution. The checkout has no original APK, no rebuilt APK, no keystore, no package/signature report, no ZIP integrity report, no device record, and no install/runtime result. `README.md:5-17` and `README_VERSION3.md:11-23` explicitly describe the archive as research-only and say APK/keystore/credentials are not included.

The collection helper (`knowledge-system/evidence/tools/collect_static_evidence.sh`) only creates evidence copies and hashes; it is not an APK patcher or signer. `NATIVE_POLICY_SLICE.md:18-30` confirms the historical injector and builder are not on this branch. Therefore there is no reproducible repository workflow that can produce an installable artifact from the current checkout alone.

## 5. Contradictions and provenance caveats

1. **APK identity is a manifest claim, not a currently verifiable pair.** `MANIFEST.json:7-12` names a local APK and hash, while `evidence/manifests/README.md:1-3` and repository README files state the APK is local-only. The listed external APK and extraction paths were absent in this environment. The raw native hash is verified, but its relationship to the missing APK is not.
2. **Audit reviewed-commit mismatch.** `GRAI_STATIC_CALL_AUDIT.json:5` records reviewed commit `aa6da2e119216ef7dc820d46614fd1919c036ab5`, but the checkout HEAD is `c1c4f9c603c4024a45ad983de652a8087076fe13`; the recorded commit object is unavailable in this shallow checkout. The audit's recorded Git blob IDs for the ARM excerpt and dump do match the current files, so content provenance is stronger than commit provenance, but the mismatch must be resolved before using the audit as a fully pinned implementation input.
3. **Contract versus plan status wording.** `NATIVE_IL2CPP_PROJECT_CONTRACT.md:9` says the current branches are evidence-only and that `TECHNICAL_PLAN.md` is deliberately empty. The actual `TECHNICAL_PLAN.md:1-4` is a non-empty, explicitly research-draft plan, and `:112-117` records unfinished work. The operational conclusion remains “no implementation authorized,” but the repository should reconcile this wording rather than relying on the contract's stale description.
4. **Historical patch record versus current evidence.** `NATIVE_POLICY_SLICE.md:9-14` refers to an earlier guarded tool, but `:1` and `:18-30` say the tool and builder are not present. Thus the historical statement that guards existed cannot be independently replayed from this branch; it is not an implementation artifact.
5. **RVA/file-offset language is conditional.** In this raw ELF, the first `LOAD` makes the numeric mapping valid for the listed executable RVAs. It is not a universal “RVA equals file offset” rule for APKs, other builds, writable segments, or a repacked/compressed ZIP entry. The mapping must be rechecked after extracting the exact APK entry.
6. **Thumb capability versus ARM excerpt.** `.ARM.attributes` advertises Thumb-2 support, while the reviewed excerpt and raw starts decode as ARM words. Treating the entire library as one mode would be an unsafe inference.

## 6. Explicit unknowns blocking implementation

* Exact original APK bytes and current APK SHA-256; package name, versionCode/versionName, manifest SDK levels, signing certificate, ZIP entry compression/CRC, and whether the APK contains the hash-pinned native/metadata pair.
* Whether the recorded build label `CrossFire_Mobile_Offline_9.99_` is the same artifact as the workflow alias `cf_original.apk`.
* Complete native disassembly and control-flow ownership for `Start`, `Update`, `add`, `kii1.MoveNext`, `oves.MoveNext`, `rell.MoveNext`, `jiaodu`, and `grsethp` windows. The current raw file makes this research possible, but the existing curated records do not supply the semantic transition map.
* Exact ARM/Thumb state and branch/interworking constraints at any candidate insertion site; literal pools, relocations, `.ARM.exidx`/unwind impact, and instruction-cache/synchronization requirements for a native rewrite.
* IL2CPP calling ABI at candidate wrappers, including hidden parameters, object/static initialization, `Vector3`/float return and argument convention, exception paths, GC/managed allocation, and register/VFP preservation.
* Safe per-bot state storage and lifecycle across spawn, destruction, death, respawn, scene/map changes, and managed object movement; no evidence supports writing a new state field or global list.
* Actual prefab/controller ownership: whether live bots use `grAI`, an alternative controller, or a serialized override; Animator/root-motion/agent configuration; collider hierarchy and target GameObject identity.
* Exact replacement bytes for any historical or new experiment. The current bytes at `0xCC961C` and `0xCC9D64` are known; the old `12.0` ARM instruction encoding and an approved byte guard are not recorded here. A computed IEEE float is not a substitute for an ARM instruction specification.
* Complete APK rebuild/sign/install and phone baseline evidence. Static analysis, a parameter edit, a Python simulation, or a successful `jarsigner` invocation would not establish in-game behavior.

## 7. Falsifiable next tests

These are evidence-gated tests, not a patch proposal:

1. **Exact pairing test.** Obtain the authorized local original APK without modifying it. Verify its SHA-256 against `MANIFEST.json:7-12`; list the ZIP entry `lib/armeabi-v7a/libil2cpp.so`; extract to a temporary file; require the native SHA-256 `ed5b...5408e`, the expected size, and the expected `global-metadata.dat` pairing. Fail if any check differs.
2. **ELF mapping test.** On that extracted entry, verify ELF class/machine/ABI, program headers, and section offsets. For each candidate RVA, require that the raw bytes match the anchors in this report; fail closed on a different segment mapping, function-start word, or site word.
3. **Bounded native ownership test.** Produce read-only ARM/Thumb disassembly for the missing method windows from the exact paired library. Record every write to `agent`, `run`, `dao`, `act`, `over`, `amme`, `ammee`, `hp`, `sde`, `enemy`, `was`, Animator, and NavMesh state; resolve indirect calls and coroutine string targets. The test passes only if a transition table explains intended movement, deliberate stop, attack/reload, target loss, death, and reset paths.
4. **ABI/site proof test.** For one measured defect only, document the exact site bytes, ARM/Thumb state, displaced instructions, replacement bytes/assembly, branch range, stack/register/VFP behavior, hidden arguments, literal/relocation effects, storage lifetime, and rollback. A missing item rejects the experiment; no bytes should be written before this record exists.
5. **Static patch guard test on a copy.** Apply only the approved specification to a copied native file. Require the original native hash and exact site bytes, reject repeated/unknown builds, verify the output hash, and produce a byte-level diff proving no unrelated range changed. Do not touch `source-evidence/raw/`.
6. **Archive/signing test.** Replace only the native ZIP entry in a copy of the exact original APK; verify all unrelated uncompressed asset bytes, ZIP integrity/CRC, removed signature entries, and complete-A​​PK signing. Confirm the certificate/signature scheme is accepted by the target Android version; do not infer installability from `jarsigner` alone.
7. **Phone baseline and rollback test.** Before/after matched scenarios must use recorded APK/native hashes, device/Android identity, map, bot count, weapon, difficulty, and positions. Include blocked-path and no-block controls, another unaffected bot, combat/reload, death/respawn, and rollback. A runtime claim is valid only for observed behavior actually measured on the phone.

## Bottom line

The raw native artifact is locally hash-verifiable and sufficient to establish exact original bytes and conditional RVA-to-file-offset mapping for this build. It is **not** sufficient to justify a patch. The missing exact APK pairing, semantic native ownership, ARM/Thumb and IL2CPP ABI proof, exact replacement specification, guarded rebuild, signing compatibility, install record, and phone baseline are implementation blockers. Until those gates pass, retain this branch as evidence-only and do not claim an adaptive bot, a patched APK, or runtime success.
