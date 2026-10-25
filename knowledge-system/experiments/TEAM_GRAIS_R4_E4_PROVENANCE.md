# E4 — original GRais.Start r4 provenance and entry replay

Date: 2026-10-24. Working branch: `work/hourly-native-development-2026-10-24`; existing draft PR #21 targets `version3/implementation3`. **Read-only native research/test implementation, not an E4 gameplay patch or device acceptance.**

## Original build and precise claim

- Immutable original APK SHA-256: `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`.
- Immutable original ARM32 native SHA-256: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`.
- Immutable metadata SHA-256: `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`.
- Exact original `GRais.Start` entry: `0xD17F88`; original `MOV r4,r0` at **`0xD17F98`** (A32 `e1a04000`); first immediate `BL` at `0xD17FB4`. This is directly observed in the exact-original ELF by the new read-only audit.
- Original method prefix `0xD17F88..0xD18500` SHA-256: `8fd3a59cfde3aa7c594eb42616b25c7ce2e803473a7170dc3618efcc8adf5fbf`. The conservative *linear* A32 scan found **zero possible r4 writers after the entry seed** before the `fdis +0x4C` store. This is **not** a full reachability/alias proof, especially across branches, callbacks and external calls.

## New executable tooling

1. `knowledge-system/evidence/diagnostics/audit_grais_r4_provenance_e4.py`: hash-pinned read-only original-ELF linear A32 register-write audit, entry-seed detection, exact original BL/STR pair checks, per-call argument context, and shared `0x6A3B5C` target prefix. Unknown A32 categories veto a positive linear candidate; reports distinguish linear dataflow from runtime ownership. Existing JSON outputs are refused.
2. `knowledge-system/evidence/diagnostics/replay_grais_entry_r4_e4.py`: execute **the first five original ARM32 instructions** (`0xD17F88..0xD17F9C`) under Unicorn with two ELF load biases and three distinct synthetic entry `r0` pointers. Verify original sequential instruction trace, `r4 == entry r0`, unchanged fixture memory, bounded prologue stack writes, and correct PC. No Unity/IL2CPP method or component lookup is executed.
3. `implementation/tests/test_grais_r4_provenance_e4.py`: fourteen synthetic fail-closed/static tests. `implementation/tests/test_grais_entry_r4_e4.py`: five synthetic refusal tests. The existing E4 read-only workflow runs both and the original-ELF audit/replay; it never produces a modified native or APK.

## Original call-site context

The original three component-cache call sites are adjacent and share target `0x6A3B5C`. The immediately preceding argument preparation in the original bytes is:

| Field | Original argument setup | Call | Store |
| --- | --- | --- | --- |
| `AIHP +0x50` | `0xD184C0: LDR r1,[r0]`; `0xD184C4: MOV r0,r4` | `0xD184C8` | `0xD184CC: STR r0,[r4,#0x50]` |
| `cess +0x48` | `0xD184D8: LDR r1,[r0]`; `0xD184DC: MOV r0,r4` | `0xD184E0` | `0xD184E4: STR r0,[r4,#0x48]` |
| `fdis +0x4C` | `0xD184F0: LDR r1,[r0]`; `0xD184F4: MOV r0,r4` | `0xD184F8` | `0xD184FC: STR r0,[r4,#0x4C]` |

The `r1` values originate in distinct original literal/GOT dereferences, but their **resolved managed types have not been established** by this test. The shared target begins with its own prologue and copies entry `r0` to `r4`, entry `r1` to `r5`; the selected function catalog has **no named symbol** for `0x6A3B5C`. Its precise method identity and behavior are **unresolved**, even though the call pattern is consistent with a typed component lookup. Do not label it `GetComponent<T>` as a proven fact.

## Verification

- Original-ELF GitHub Actions [run 40078355630](https://github.com/despairarc000/cfmobileoffline/actions/runs/40078355630), job 120826484955: **success**. Exact original hash and all original call/store pair guards passed; 14/14 new synthetic provenance tests and the read-only audit passed. Previous original ARM pair and sensor replay checks also passed.
- Follow-up original-ELF GitHub Actions [run 40078476337](https://github.com/despairarc000/cfmobileoffline/actions/runs/40078476337), job 120826839162: original five-instruction entry replay step **passed**, including six scenarios (two load biases × three entry values); five synthetic entry-refusal tests also passed. The complete workflow subsequently finished **successfully**; its original fdis replay and preceding E4 gates also passed.
- These are host ARM instruction executions with controlled entry pointers and synthetic memory, not Android, Unity/IL2CPP live objects, or a complete `GRais.Start` replay. The earlier 18 pair-level mocked lookup cases remain separate evidence.

## Confidence, boundary, falsifier

**High / confirmed-static and host-original-ARM:** in the hash-matched original entry, `r4` receives the incoming `r0` at `0xD17F98`; bounded Unicorn replay demonstrates that transfer with controlled entry values. The direct original field stores use `r4` as their base and store returned `r0` from the common target. The conservative linear scan sees no intervening r4 writers.

**Not established:** real installed Shanxi mode, live `GRais.this` identity, full function CFG/reachability, runtime IL2CPP argument ABI across all paths, actual return types/null handling from `0x6A3B5C`, whether `fdis` stays valid across death/replacement, sensor freshness, or Android gameplay. The native E3 payload and original package were not modified; E4 remains outside the game.

**Next smallest falsifiable test:** execute the original argument-setup/call/store sequence at `0xD184B8..0xD18500` with exact original ELF and relocation-aware metadata fixtures; verify three distinct `r1` type tokens and the `r4` receiver, then independently resolve `0x6A3B5C` against metadata/native control flow. Reject any unexpected writer, type-token alias, ABI or null/lifetime mismatch. Only afterward design a per-spawn epoch and reversible E4 hook.

**Rollback:** revert the new diagnostic scripts/tests, workflow steps and this report/routing. Original recovered files, E3 native spec, signed APK and phone remain unchanged.
