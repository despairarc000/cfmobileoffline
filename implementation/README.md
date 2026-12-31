# Phase 2 combined native experimental source

A single exact owner-local candidate combines an observable one-shot marker with two **limited** bot fixes. It is not a complete AI overhaul, nor an Android-proven build. The fixed manifest contains only original authored code; no game binary or APK is present.

- Marker: `CFTeamPhase2` / `entry-p2-v1`, one ordinary process-local logging attempt, then stock forwarding.
- Death gate: a confirmed defeated bot in the verified team-respawn ownership/context can enter the game's already-existing movement-stop path even on an originally skipped decision callback. All originally admitted callbacks continue unchanged. This is not a new death, animation, scoring, or retirement implementation.
- Stale guard: in the narrow verified living team-respawn state with both cached sight flags clear and matching ownership, decline a newly requested action based on the missing contact. Preserve positive-contact logic and independently due reloads. This is not complete perception/lifetime mastery, aim reset, patrol recovery, or memory AI.

`transform_phase2_elf.py` uses only Python's standard library and the immutable sibling manifest. Its fixed `build_native(original_bytes)` / `verify_native(original_bytes,candidate_bytes)` API is for the separate reviewed owner-local packaging tool. Original and candidate file contents remain owner-local. No ad hoc offset/manifest overrides or other game versions. Never stack this on another patched binary. Never alter authentication or protection systems. Main remains documentation-only.

Reproduce fabricated structural/refusal tests without a game input:

```sh
cd implementation
python3 -B -m unittest -v test_transform_phase2_elf.py
```

For the optional synthetic ARM host fixtures, install the pinned public development-only dependencies into an isolated environment, then run `placement_host_fixture.py` and `combined_slots_host_fixture.py`. Neither uses a game file. The latter maps all three authored component slots, exercises only the marker/entry continuation, and confirms guard bytes remain unchanged. The separate author branches verify actual encoded death and stale guard paths under modeled boundaries.

Do not package, install, or describe this as verified Android gameplay until separate owner approval and independent packaging review. **New unwind coverage is absent:** backtraces or exception unwinding through added frames may fail or truncate. This is a reversible experimental diagnostic-risk gate, not a demonstrated Android loader failure.
