# Isolated ordinary TDM timed-respawn native-image adapter

**Implemented and host-verified adapter source; no package or installable output.** Builds only an *in-memory* candidate for the existing f3e94fe authored late-respawn guard, validates all bytes against the exact input and returns the candidate/metadata to a future caller. The host CLI discards the candidate, printing its validation receipt. It does not write an ELF, APK, signer or other output file. No separate runtime integration or device test has been performed.

## Scope

This is the existing two-site, ordinary-team result-latch candidate, not a new repair. It uses both linked GR/BL retirement calls, leaves the original side-specific tail targets and shared-body return intact, and refuses any different manifest or native fingerprint. It includes no observer/marker, stationary speed change, death movement, stale target, lethal-credit, FFA, or other patch. The original [full iterator receipt](https://github.com/despairarc000/cfmobileoffline/blob/e99c99b951c5e6604801d8547e553e1cd7a38796/research/TEAM_FULL_RETIREMENT_RESULT_REPLAY.md) is the behavioral evidence. The adapter addresses placement and readback, not which calls occur during a match. 

This guard is not a final-score freeze and does not correct repeated result admission. Current separate original host research found late scoring after the result flag and a repeated result path under injected ordering. It is intentionally not changed here. Old manager/lifetime and actual Unity destruction behavior remain separate evidence gaps.

## Original/load contract

Uses exact original archive from `b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f` and pins its full SHA-256, plus the Phase2 layout-only manifest at `d165d9feaf0d9743f11b041daa14769e87eeaba8` and spawn manifest at `f3e94fe119c63a3f72dfd44dc4bb66cc9f342f49`. No unsigned-byte wildcarding or repacking of modified inputs.

Original ELF header and all eight program headers must match, with file/virtual page congruence, original LOAD bounds and no original page overlap. EXIDX original extent, ordering, repeat starts and final boundary match the pinned original contract. New table contains nine descriptors: same original descriptors except PHDR relocation and **one new executable/readable LOAD**. A new writable page was necessary for the old logger flag, but not for this isolated pair.

| Image field | Exact owner-native in-memory host check |
|---|---:|
| Original native length | 16776768 |
| Candidate length | 16781312 |
| New RX file offset | 16777216 (0x1000000) |
| New RX virtual start | 0x1081000 |
| Descriptor count | 9 |
| GR reserved slot | RX+0xA40..0xA60 |
| BL reserved slot | RX+0xA60..0xC00 |
| Changed original byte ranges | ELF PHDR offset [28,32), count [44,46), 0x59E6C8..0x59E6CC, 0x59E764..0x59E768 |
| Output candidate SHA-256 (not a download) | `0f9a061f34d35e82873fce4e3a47c6d64137488c8864f964edce35fa8588f130` |

All other original bytes, including original program-header table bytes, original LOAD declarations, RELRO and EXIDX remain identical. Only exact candidate payloads and new descriptor table fill the new RX page; alignment, gap and trailing bytes are independently verified zero. Both original displaced BL words and proposed BL transfer hashes are verified. GR branches to shared BL body +8; BL has exactly one reviewed BX LR return and the original side-specific stock targets. No new writable mapping, runtime logger or import modifications.

## Validation

- **Actual owner-native fingerprint host run:** fully read exact authorized archived 16,776,768-byte input into memory, checked all expected original ELF/EXIDX, linked call site and authored recipe identities, built and verified candidate entirely in memory. Passed exact whole-image original-byte allowlist, cache-independent file/virtual geometry, descriptor and payload checks. The candidate was discarded, not written to disk or transferred. No original native instructions from this test were executed as a loaded Android image.
- **Synthetic fixture:** reproducible deterministic output from a tiny ELF-shaped fixture and fabricated branch bodies; not a game or actual loader test. All **27** negative controls rejected partial or stacked guard selection, wrong link/word/source digest, geometry, unauthorized original edits, bad/new descriptor flags, unexpected cross-transfer, omitted BX LR, nonzero unused bytes, altered payload and output size; exact public gate also refuses the fixture as owner-native input.
- [Receipt](../evidence/receipts/ISOLATED_RESPAWN_NATIVE_ADAPTER_HOST.json), [adapter](../implementation/transform_isolated_respawn.py), [fixture tests](../implementation/test_transform_isolated_respawn.py).

## Developer-only test entry point

Python 3 standard library. The adapter uses read-only paths for exact native and exact prior authored manifests. Host CLI prints the receipt, not a transformed image.

```sh
python3 -B implementation/transform_isolated_respawn.py "$NATIVE" "$PHASE2_LAYOUT_MANIFEST" "$SPAWN_MANIFEST"
python3 -B implementation/test_transform_isolated_respawn.py
```

For later independently admitted owner-local wrapping, the **source** API `host_candidate_image(raw, phase_blob, spawn_blob)` returns a process-local verified image and receipt. This is not an APK builder or signed deployment contract. Existing Phase2 packaging cannot be repurposed by replacing manifest names; its fixed payload set, direct B links and extra RW state are different. A future dedicated source-only packaging adapter must preserve original package verification, ordinary user-controlled signing and rollback and must independently gate deployment.

**HOLD device delivery.** This new mapped page still lacks proved unwind coverage, and the original EXIDX terminal sentinel is not proof that asynchronous unwind from a new wrapper's saved-register stack is safe. Original EXIDX bytes match; no new unwind record is added. No actual Android loader, native exceptions, lifetime/manager binding, real result/retirement ordering or signing/alignment/rollback were tested. The successful static and process-local byte verification does not certify a phone install. No APK produced, no native output or owner command delivered.
