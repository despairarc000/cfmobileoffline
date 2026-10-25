# E4 TD/AIHP death and replacement owner — static catalog gate

Date: 2026-10-25. Branch: `work/hourly-native-development-2026-10-24`. **Read-only recovered-catalog analysis and host synthetic tests, not original ARM execution, an IL2CPP hook, a new APK, or Android acceptance.**

## Source identity and confidence

Original APK SHA-256: `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`.
Original native SHA-256: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`.
Original metadata SHA-256: `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`.

Provenance: `knowledge-system/vault/OFFLINE_AI_FUNCTION_CATALOG.json` (Git blob `067514266643ce88bd1957ca2c3a7a871f59f6b7`, generated from the pinned native and metadata), `knowledge-system/findings/TEAM_BOT_BEHAVIOR.md`, and `knowledge-system/findings/TEAM_PERCEPTION_AND_ASYNC_OWNERS.md`. The catalog is a recovered **static call graph**, not original C# source or an independently executed native instruction trace. Confidence: **high for catalogued method names, fields and recorded direct edges**, **unverified for callback timing, stable target identity and actual runtime owner**.

## Six exact catalogue edges guarded

| Source / callsite RVA | Direct target RVA | Relevance |
| --- | --- | --- |
| AIHP.Update / `0x77DF94` | AIHP.zes `0x77E004` | Death-side processing candidate |
| AIHP.Update / `0x77DFD0` | AIHP.tus `0x77E108` | Death-side processing candidate |
| AIHP.s1.MoveNext / `0x59E6C8` | TD.grup `0x4FB550` | GR replacement entry candidate |
| AIHP.s1.MoveNext / `0x59E764` | TD.blup `0x4FB774` | BL replacement entry candidate |
| TD.grup / `0x4FB754` | TD.grss `0x4FAFE0` | GR binder candidate |
| TD.blup / `0x4FB978` | TD.blss `0x4FB298` | BL binder candidate |

The guard also checks the recovered `AIHP.s1` factory, coroutine iterator identity, `AIHP.id/ids/td`, iterator `<>4__this/<ids>5__2`, `TD.jm`, and `GRais.AIHP/fdis/id` field declarations. This is a candidate **death/replacement ownership chain**. The catalog does **not** prove that `AIHP.Update` always starts `s1`, the precise `TD.jm` branch, a Unity Destroy event, callback order relative to `fdis`, or that an `id` is globally stable across replacement objects.

## Concrete tooling and verification

- Added `knowledge-system/evidence/diagnostics/audit_team_respawn_owner_e4.py`: Python stdlib-only, exact native/metadata identity gates on the catalog, exact source/callsite/target checks, method and field checks, duplicate rejection, explicit negative proof flags, optional exclusive-create JSON report. **It never patches any native or APK bytes.**
- Added `implementation/tests/test_team_respawn_owner_e4.py`: nine synthetic cases covering a valid fixture, altered source hashes, missing respawn edge/identity field, duplicate classes/methods, altered coroutine signature and malformed catalog.
- Wired both to the existing `.github/workflows/e4-readonly-replay.yml` **before** optional Unicorn/Capstone dependencies. Workflow execution is not yet verified.
- **Executed locally:** 9/9 synthetic Python tests PASS and Python compilation PASS against locally authored source; exact Git blob hashes of both committed source files match the locally tested files (`46106f2adad34a8bb554aa9c64918514939f2ece`, `51eb87f1e72718f65bdf7365ddd8a494f66e6188`). A separate connector-side check of the **actual** 176-class catalog found all six direct edges and required fields, with matching recorded native/metadata SHA strings. **The Python CLI has not been executed against the complete original catalog or the original ELF in this local container.** No Android or full CI result is claimed.

## Integration blocker and next falsifier

The catalog identifies likely original death and replacement owners, but does **not** identify an authoritative event for *another bot's accepted target*, a stable per-spawn identity or acceptance token, or the relative timing of `AIHP.Update`, `AIHP.s1.MoveNext`, Unity Destroy, `TD.grup/blup`, `GRais.Start` and `fdis.cha`.

**Next bounded original-native task:** obtain the exact original ARM32 `AIHP.Update` and `AIHP.<s1>d__19.MoveNext` instructions and build a hash-pinned read-only Unicorn replay of the `jm=false` GR/BL respawn paths at two load biases, with mocked Unity/TD boundaries. Record when IDs are copied, when the old object is destroyed and when TD receives them; inspect `AIHP/GRais/fdis` identity wiring before deciding how to deliver `cf_team_sensor_invalidate` events. Reject a hook if no authoritative per-target identity and generation can be established.

Rollback: revert the audit/test/workflow and knowledge-only additions. Immutable `source-evidence/raw/`, original APK/native/metadata, E3 payload and signing artifacts were not changed. E3 remains host-verified and packaged, **not phone-accepted**. E4 remains unintegrated.

## 2026-10-25 follow-up: exact recovered death/respawn method signatures

**Scope:** read-only recovered-catalog audit, not original ARM execution. Previously the owner gate accepted short declaration substrings such as `void grup(`, so an altered TD respawn argument contract could pass. The revised audit requires exact declarations for nine recovered AIHP/iterator/TD methods, including the three-argument `TD.grup/blup(int id, int sd, int sid)` and five-argument `TD.grss/blss` binders.

**Provenance and confidence:** high for exact agreement with the pinned recovered catalog blob `067514266643ce88bd1957ca2c3a7a871f59f6b7` (nine of nine inspected through the connected repository); high for the old prefix-check weakness. Four new negative regression tests cover changed grup/blss arguments, AIHP.Update return type and appended declaration suffix. **These new Python tests and the full original catalog CLI have not executed locally or in CI in this run.** Recovered declarations do not independently establish native ABI, actual runtime arguments, per-spawn identity or callback ordering.

**Next falsifier:** run `python -m unittest discover -s implementation/tests -p test_team_respawn_owner_e4.py -v` (13 cases) and the catalog CLI, then the six original A32 callsite audit with exact native SHA `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`. Follow with ID/sd/sid capture, TD.jm=false and destruction/replacement ordering replay at two load biases. Never weaken hash/byte guards to force a pass. No E4 hook, new APK, changed originals or E3 phone acceptance.

**Post-commit exact-source host verification (2026-10-25):** The two changed Python files were reconstructed locally and independently checked with `git hash-object` against the actual pushed Git blobs: audit `b1dee4221dd1895f2ec291fdcbbd8440b6a2933a`; test `a62fbb142f4af14a5f84307358de94b531afc484`. **13/13 actual committed-source Python unittest cases PASS**, including all four new negative cases; `py_compile` for the auditor PASS. This supersedes the earlier “tests not executed” statement for the *synthetic owner suite only*. The complete original catalog CLI, original ARM32 callsite auditor and Android game have not executed locally. New-head Actions push run [40165721383](https://github.com/despairarc000/cfmobileoffline/actions/runs/40165721383) and PR run [40165724394](https://github.com/despairarc000/cfmobileoffline/actions/runs/40165724394) both failed with `steps=null` before any executed test steps; runner cause remains unconfirmed. No original binary or APK modification.
