# E1: bounded recovery before arrival

Status: exact-build experimental native candidate. Host ARM checks and complete APK signing passed; **not tested on the phone**. This is one movement-recovery experiment, not the full adaptive bot architecture.

The original grAI.Update checks hasPath/velocity only when remainingDistance <= stoppingDistance. E1 adds a two-second retry scheduler for an exactly stationary, non-arrived bot. It excludes act=true, se=true, ammee=false, off-mesh links, and the original pathPending branch. Motion clears the watch. Arrival keeps the original code path. A retry calls the original NewDestination; it does not teleport, alter damage, turn sideways, or invent hidden target information.

The existing per-instance dao (+0x15) and nextfire (+0x18) fields become the same wander scheduler's timer while stalled before arrival. They are not fire cooldown fields. No new heap/global state is allocated. NewDestination still samples once; E1 does not guarantee that the new route is complete. Failed attempts are limited to at most one per two seconds after arming.

Files:
- `grai_recovery_e1.s`: reviewed ARM source.
- `grai_recovery_e1.json`: exact original/replacement bytes, source/payload/output hashes.
- `patch_grai_recovery.py`: standard-library patch/inspect/rollback tool; refuses unknown builds and existing outputs.

Original native SHA-256: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`.
Candidate SHA-256: `446fca226cae97c1edd3303209bfcdbacbbb0bab6b8df21cc02b4c874d371bdc`.

Only three ranges change: hook at 0xCC9528, 240 bytes of verified zero padding at 0xF60040, and the first executable LOAD's file/memory sizes at ELF header offsets 0x64/0x68. The executable segment ends at 0xF60130 without overlapping the next LOAD. Calls and return branches remain relative to the same library, so ASLR load bias does not become a hard-coded runtime address.

The hook preserves r0-r9, r12, lr and VFP d0-d7, replays the displaced `ldr r5,[sl,#0xC]`, and resumes at 0xCC952C. Tests cover register/stack restoration, including clobbering mocked callees. No ARM unwind-table entry is added for the padding code; exception/unwind behavior and actual Unity calls remain device-validation limits.

Local native checks, with separate output paths:

```sh
python implementation/native/patch_grai_recovery.py inspect /path/to/libil2cpp.so
python implementation/native/patch_grai_recovery.py apply /path/to/libil2cpp.so /path/to/libil2cpp_e1.so
python implementation/native/patch_grai_recovery.py rollback /path/to/libil2cpp_e1.so /path/to/restored_original.so
```

A loose library is not installable. Use the [complete APK builder](../termux/README.md). Read [decision](../../knowledge-system/decisions/GRAI_RECOVERY_E1.md) and [test record](../../knowledge-system/experiments/GRAI_RECOVERY_E1_RESULTS.md) before interpreting results.

## E1D: visible activation and retry counter

Optional diagnostic variant: add `--diagnostic` to the APK builder. It retains E1 movement logic and appends green `E1 ON` / `RETRY 000000` to the existing GR score label, preserving its numeric value. The counter increments only after E1 calls the original NewDestination; it does not count normal wander calls or prove path acceptance/recovery. Zero means E1's retry has not occurred. Counts last until the game process exits. No target-mode label is promised if GR.i/rls is absent; report your map/mode and a screenshot if nothing appears. Layout/visibility is unverified on Android.

E1D uses a second hook at grAI.add (0xCC9848), payload through 0xF605E7, and 16 owned zero-initialized bytes after the original writable LOAD's BSS end (0x107F900), via p_memsz extension. There are five guarded changed ranges. No game object/managed reference is retained in that storage. GOT/type/static/manager/label null checks, unresolved metadata token check and Unity destroyed-object checks gate HUD calls. Display refresh is at most twice per scaled game second; score text enables rich text plus horizontal/vertical overflow in this diagnostic variant. Two temporary strings plus concatenation per refresh add unprofiled cost; E1 remains available for comparisons without instrumentation.

E1D native SHA-256: `d36b55e46a429504846411f5946007082f5ab4ac4e9e1612e2b75fb09f104594`. Add `--diagnostic` for native inspect/apply/rollback too. Source is `grai_recovery_e1d.s` plus `grai_recovery_e1d_hud.s`; exact combined bytes/guards are in `grai_recovery_e1d.json`. Tests execute original and relocated ARM bytes with mocked Unity calls; see [E1D record](../../knowledge-system/experiments/GRAI_RECOVERY_E1D_RESULTS.md).

## E2: independent two-shot / cover-seeking reposition candidate

Use --shoot-reposition with the APK builder, or with native inspect/apply/rollback. This selects grai_shoot_reposition_e2.json instead of E1/E1D; these variants cannot be combined by the builder. C policy and ARM stubs are reproducible with build_grai_e2_spec.py and Zig 0.13.0. The six guarded ranges, owned 64-entry scalar state table, original movement/action APIs, cover fallback and host evidence are recorded in [E2 results](../../knowledge-system/experiments/GRAI_SHOOT_REPOSITION_E2_RESULTS.md). No melee switch/stab is implemented; no Android behavior is verified.


## E3: TD/GRais GR-only knife/chase/hop diagnostic

The separate `patch_team_melee_e3.py` + `team_melee_chase_e3.json` candidate targets the team family, selects verified GR 樱-GR, equips the authentic knife/controller and chases current visible enemies with height-offset hops. No melee damage. Appended mapped RX/PHDR and owned BSS; exact hash guards and truncating rollback. C/stubs/linker/compiler builder are reproducible; 17 host cases and complete APK signing passed. **Android untested**. See [E3 results](../../knowledge-system/experiments/TEAM_MELEE_CHASE_E3_RESULTS.md) and [phone workflow](../termux/README.md). E1/E1D/E2 and E3 are separate original-input experiments.

## E4: native sensor freshness host component (not patched)

`team_sensor_freshness_e4.{h,c}` is an allocation-free C contract for completed TD/`fdis` sensor observations, copied last-seen coordinates, freshness expiry and per-bot generation reset. `implementation/tests/test_team_sensor_freshness_e4.{c,py}` exercise the host C policy and ARM32 freestanding compilation. **No original ARM hook, E3 payload/spec change, APK or Android gameplay result.** A read-only original ARM byte audit now identifies three **candidate** `fdis.cha` completion exits (no acceptance `0x9FDA34`, bot acceptance `0x9FDA70`, player acceptance `0x9FDA84`), independent of stale cached flags. This is a static hook-seam map, **not** an executable hook, a proven target snapshot, or live controller evidence. See [E4 original ARM seam gate](../../knowledge-system/experiments/TEAM_FDIS_E4_SEAMS.md) and [E4 host policy evidence](../../knowledge-system/experiments/TEAM_SENSOR_FRESHNESS_E4_HOST.md).
