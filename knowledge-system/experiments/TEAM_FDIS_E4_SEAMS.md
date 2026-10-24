# E4 seam gate: original fdis completed-scan exits

Date: 2026-10-24. Branch: `work/hourly-native-development-2026-10-24`.
**Confirmed-static original ARM excerpt mapping, read-only host validation. No E4 hook, no changed game binary, no new APK, and no Android gameplay acceptance.** E3 remains unchanged.

## Scope, build identity and provenance

Original APK SHA-256: `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`.
Original ARM32 native SHA-256: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`.
Original metadata SHA-256: `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`.

Source: [pinned original ARM excerpt](../evidence/extracts/TEAM_PERCEPTION_LIFECYCLE_ARM.txt), [original ARM execution replay](../evidence/diagnostics/replay_team_perception_lifecycle.py), [32-case original-instruction result](TEAM_PERCEPTION_LIFECYCLE_REPLAY.json), and [sensor freshness finding](../findings/TEAM_PERCEPTION_AND_ASYNC_OWNERS.md). The excerpt covers `fdis.Updates` 0x9FD778–0x9FD8B4 (316 bytes; SHA-256 `41204384affbb96ec980dc95325fb61149db68e761e6f2eb3ab0178b0d0469f9`) and `fdis.cha` 0x9FD8D0–0x9FDA88 (440 bytes; SHA-256 `a731108e45e9ef20dac8f52bba134e020adb7a2a2f0635123ddaf7bccb087e92`). RVAs refer to the exact pinned original native only.

## New original-byte gate

[Read-only audit](../evidence/diagnostics/audit_fdis_e4_seams.py) verifies both contiguous ARM byte ranges and their SHA-256, the original native identity declaration, 22 exact instruction guards, six ARM branch targets (including a negative loop displacement), and exactly three `pop {...,pc}` exits from `cha`. It emits a machine-readable **candidate seam classification**, not a patch spec. [Six tests](../../implementation/tests/test_fdis_e4_seams.py) cover the successful map, tampered bytes, missing/duplicate instructions, branch decoding and wrong declared native identity.

Run from repository root:

```sh
python3 knowledge-system/evidence/diagnostics/audit_fdis_e4_seams.py knowledge-system/evidence/extracts/TEAM_PERCEPTION_LIFECYCLE_ARM.txt
python3 -m unittest discover -s implementation/tests -p 'test_fdis_e4_seams.py' -v
```

**Local verification performed:** six Python tests passed using a locally reconstructed text fixture containing the **exact 316+440 original instruction bytes**, independently checked against the two recorded SHA-256 digests. The fixture replaces disassembly mnemonics with a neutral placeholder; the validator uses instruction bytes, not the text mnemonics. A separate read of the actual repository excerpt verified all 189 contiguous instruction records and the annotated ARM branch targets. The repository-side full test invocation has not been independently executed by CI in this run. No complete original ELF, Unicorn/Unity, Android or APK was executed.

## Candidate completion events (original behavior)

| `cha` RVA, before original return | Branch meaning | Relevant original writes |
| --- | --- | --- |
| `0x9FDA34` | No acceptance, **including zero candidates** | There is **no guaranteed flag reset** for the zero-candidate case. The normal failed iteration clears `se/pl` at `0x9FDA10`; the empty path starts at `0x9FDA14` and can return without visiting it. |
| `0x9FDA70` | Bot accepted in current `cha` call | `0x9FDA68` stores `se=1,pl=0` as a halfword; `0x9FDA6C` stores selected bot GameObject to `fdis.sde +0xC`. |
| `0x9FDA84` | Player accepted in current `cha` call | `0x9FDA7C` stores `se=0,pl=1`; `0x9FDA80` stores player GameObject to `fdis.sde +0xC`. |

The original `fdis.Updates` writes the candidate array at `0x9FD8A4`, restores its frame and **tail-branches** from `0x9FD8B0` into `cha` at `0x9FD8D0`. Therefore a hypothetical observer attached *after* a normal `Updates` return is not supported by this call shape. A seam at the three `cha` exits could classify **which acceptance path executed**, independently of stale cached flags. This is not yet a safe executable hook: the original displaced `pop`, register/stack/VFP contract and module load bias must be preserved.

The result narrows E4's previous unknown `accepted_this_scan` signal to three **static** return-path candidates. It does **not** establish a durable per-scan event, sampling time, live target identity, valid copied target position, per-bot epoch or guaranteed invocation in Shanxi. `cha` may have other callers; this audit does not prove the exact runtime caller or scheduling. The original `CanSeePlayer1` raycast and Unity object APIs are not reproduced by this gate.

## Next falsifiable experiment and integration conditions

Extend the existing **read-only original-ELF Unicorn replay** to record the three return sites while exercising empty, miss, bot-accept and player-accept scenarios at load biases 0 and 0x40000000. Verify exactly one terminal event per completed `cha` invocation and verify the selected GameObject/flags **at that exit**. Also inspect callers to `cha`, the GRais-to-fdis ownership/lifecycle and a safe way to capture a position **at acceptance**, not from a later hidden target. If the replay contradicts this classification, stop and revise; do not inject E4.

Only after that: design an exact-build guarded native stub with preserved ARM32 ABI and rollback, per-instance epoch/sequence/time ownership and bounded overhead. Reproduce/host-test the actual compiled payload before building a separate full signed APK. Android install, matching build, live controller, visual behavior and data-preserving rollback still require user-device acceptance.

Rollback of this step: remove this audit, its tests and the report/route references. Original native, source-evidence/raw, E3 source/spec, APK and phone installation are untouched.
