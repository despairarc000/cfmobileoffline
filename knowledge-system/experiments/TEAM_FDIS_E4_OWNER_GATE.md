# E4 — original TD/GRais/fdis owner candidate gate

Date: 2026-10-24. Branch: `work/hourly-native-development-2026-10-24`; draft PR #21 targeting `version3/implementation3`.

**Status: original serialized prefab/metadata audit and CI passed; static owner *candidate* only. No live `fdis`→`GRais` pointer equality, per-spawn epoch, accepted target position or Android runtime confirmed. No new ARM hook, changed ELF, or APK.**

## Exact original evidence

- Original APK SHA-256: `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`.
- Original native SHA-256: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`.
- Original metadata SHA-256: `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`.
- Original Unity bundle SHA-256: `3b6c075214542e7f7b2cd80beaf6f044bccd13d97f749ea30265bbec2a079530`.
- Provenance: `knowledge-system/vault/OFFLINE_AI_FUNCTION_CATALOG.json` (native method/field metadata, recovered not original C#) and `OFFLINE_AI_MODE_WIRING.json` (decoded intact original serialized prefabs). Relevant independent source analysis: `knowledge-system/findings/TEAM_BOT_BEHAVIOR.md` and `OFFLINE_AI_CONTROLLER_ROUTING.md`.

## Static relationships checked

The decoded TD manager has 37 scene registry records, with ten GR and ten BL character prefab references. Each of the twenty referenced GameObjects has exactly one **enabled** `GRais`, `fdis`, `AIHP`, `cess`, and `pnst` component in the same serialized prefab. Two additionally have a **disabled** `sbot`. Each GameObject and application component identity must be unique. The audit cross-checks twenty GRais defaults and twenty team NavMesh/Animator records against those same GRais component IDs.

The recovered class layout identifies `GRais.fdis +0x4C`, `GRais.cess +0x48`, `GRais.AIHP +0x50`, and `AIHP.fdis +0x30`. `fdis.sde +0xC`, `fdis.se +0x1C`, `fdis.pl +0x1D`, and `fdis.bls +0x14` remain the original cached sensor fields. The catalog also pins `GRais.Start 0xD17F88`, `GRais.Updates 0xD187B0`, `fdis.Start 0x9FD704`, `fdis.Updates 0x9FD778`, and `fdis.cha 0x9FD8D0`, with the original Updates tail edge to cha.

**What this means:** a native E4 adapter can propose looking up the fdis component owned by a particular GRais object, but must still prove actual runtime assignment, lifecycle and object identity. The 20 prefab references are **not** twenty simultaneously active bots. A shared GameObject does **not** establish that managed field pointers are initialized or equal, or that callbacks cannot outlive the spawned object.

## Executable guard

- `knowledge-system/evidence/diagnostics/audit_team_fdis_owner_e4.py` checks source hashes, exact recovered fields/methods, tail-call edge, TD registries, enabled component multiplicity, component identity uniqueness, and alignment of GRais defaults/settings.
- `implementation/tests/test_team_fdis_owner_e4.py` contains fifteen tests: one positive exact-source case and fourteen refusal cases for hash, field, edge, registry and component tampering.
- `.github/workflows/e4-readonly-replay.yml` runs the new audit/tests before the unchanged full original-ELF replay, on this branch and PR #21.
- GitHub Actions [run 40066745733](https://github.com/despairarc000/cfmobileoffline/actions/runs/40066745733), job 120791501638, completed successfully on 2026-10-24: **15/15 owner-audit tests PASS**, standalone exact-evidence audit PASS, **16/16 E4 seam/recorder tests PASS**, exact original native SHA verified, and **32/32 original-ELF Unicorn cases PASS** (28 scans, four coroutine resumes, two load biases). This confirms host/static execution only.
- The audit returns explicit `false` for runtime pointer equality, Shanxi controller execution, per-spawn epoch/position capture, and binary modification. It neither reads memory from a phone nor modifies any game binary.

## Confirmed preceding original-ARM replay (not this new owner test)

GitHub Actions run **40062733423**, job **120779508426**, completed successfully on 2026-10-24. Its logs show the exact original ELF SHA verified, **16/16** E4 seam/recorder tests passing, and **32/32** original-ELF Unicorn scenarios passing (28 completed fdis scan cases + four coroutine cases across two load biases). This supersedes the earlier *pending* CI status in `TEAM_FDIS_E4_REPLAY_TRACE.md`. Original Unity visibility, physics, runtime objects, actual Shanxi mode and Android execution remain mocked/unverified. See the [workflow run](https://github.com/despairarc000/cfmobileoffline/actions/runs/40062733423).

## Next falsifiable native integration gate

1. Replay original `GRais.Start` component lookup/caching with a known test object and inspect exactly which `fdis` pointer is stored at +0x4C, checking ABI, method/field offsets and null/failure branches. Use the original hash-pinned ELF and mocked Unity component calls; do not claim this proves a live Shanxi instance.
2. Trace `fdis.Start/Updates` owner identity, callbacks and the AIHP destroy/recreate boundary. Specify an epoch/replacement reset that prevents a stale `fdis` callback from writing a new GRais slot.
3. Capture the **accepted target's position at acceptance** and a monotonic scan timestamp without consulting a later hidden target. Test missing/duplicate completion, callback reorder, target loss, death, mode exit, scene restart and pointer reuse.
4. Only then design a separate exact-build ARM32 E4 stub/payload with displaced-instruction replay, register/VFP/stack preservation, hash guards, deterministic rollback and complete signed APK device gate.

**Falsifier:** an original-byte replay or phone trace showing that GRais caches a different fdis component, or that callbacks can be attributed to a different replacement generation, invalidates a simple per-GRais state-table design. Stop instead of guessing offsets or trusting stale flags.

Rollback of this step: remove the audit, its test, CI invocation and report/index/route references. E3 native specification, source-evidence/raw, original APK and phone installation are untouched.
