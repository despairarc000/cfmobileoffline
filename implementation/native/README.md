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
