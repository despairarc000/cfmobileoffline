# Native implementation feasibility and integration sequence

**Feasibility judgment (2026-10-18):** A sophisticated player-like AI is technically possible **in principle** in an existing Unity IL2CPP game, but **our current evidence is insufficient to assert a safe native hook or produce a working APK**. The 16.8 MB 32-bit ARM `libil2cpp.so` already exists inside the user's local original `cf.apk`. The previous `cf_botpatch.apk` correctly contains the two known byte changes; neither is a personality AI port. All changes should remain reversible and local to an offline test installation.

## Five implementation routes: compare before choosing

| Option | What actually changes | Scope | Advantages | Risks / unknowns | Recommendation |
|---|---|---|---|---|---|
| A. Verified constants | Substitute known ARM immediates or float values; exact old bytes+SHA | Small timing/radius changes | Existing local Termux workflow works at binary level | Does not produce autonomous tactics/aim corrections; may alter pacing negatively | **No further blind constants** |
| B. Serialized component/prefab tuning | Modify bot spawn prefabs or serialized settings if available in local Unity assets | Agent speed, acceleration, avoidance, awareness ranges, weapon cooldown, actor flags if serialized | Often avoids inline assembly; can calibrate physical tuning | Need identify Unity asset format, game version, prefab ownership, resource integrity and redistribution rules | **Investigate locally**, not assume possible |
| C. Isolated native branch/microfix | Patch a verified failure branch in a known game routine | Wrong FOV gate, retry gate, early return, state transition | Small reversible change, easiest to A/B test | Wrong ABI or coupling can crash; patching native may violate game integrity; no known fix branch yet | **Only after traced bug** |
| D. Instrumented native controller/host bridge | Authorized local instrumentation/loader intercepts specific grAI or movement/weapon code, reads host state, applies one policy result | Per-bot personality, nav recovery, aim, squad logic | Can actually realize sophisticated bots using old Unity systems | Hardest: Android loading, ARM32 ABI, IL2CPP method pointers, Unity main-thread access, object lifetime, ASLR, existing coroutines, signature conflicts | **Long-term target**, start read-only |
| E. Full Unity game rebuild | Recreate source/assets/control from original binary | Arbitrary feature changes | Clean architecture if original project available | Original Unity sources/prefabs unavailable; high IP and development risk; duplicates engine | **Do not pursue** |

**Key distinction:** replacing a 4-byte constant is categorically different from injecting stateful per-instance navigation/LOS/personality logic. Do not market a time/radius edit as "smart bots".

## What we have on disk vs what is still missing

**Repository:**
- Arm32 partial disassembly for `grAI.NewDestination` 0xCC9CEC, `raw` 0xCCA030, `kd` 0xCCA5C4, `setAnim` 0xCCA680 and subsequent methods.
- Small `grAI`/bot class extracts, `BOT_BEHAVIOR_REVIEW.md`, Python policy/navigation controller, tests, and read-only Frida trace source.
- The disassembly windows begin at 0xCC9CEC and therefore **do not include the entire `grAI.Start` (0xCC8B40) or `grAI.Update` (0xCC90F0)**. `jiaodu` methods and compiler-generated coroutine MoveNext implementations are also not present as complete disassemblies. The existence of a method in class metadata is not proof of its runtime execution or full semantics.
- Possible spawn assembly: `BP.AddAI` 0x780D20, `BP.grss` 0x781154 recovered in `analysis/bot_classes.txt`; **not yet confirmed to execute in this mode**.

**User's phone (reported and hash verified):**
- `~/storage/shared/cfmobileoffline/cf.apk`, native SHA-256 `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`.
- `cf_botpatch.apk`, native SHA-256 `fc459343673783a836536b1f03400d0f62a0bc2a16e3379407c7b2cb7b5eabcd`.
- Access to native Termux `gh`, Python, local APK inspection; the user's current root/debug/Frida and package-install state **has not been confirmed**.

**Unknown:** exact original Unity engine version, Process ABI during runtime, AArch32 method ABI, ELF load-bias mapping, external physics/weapon callers, working offline match package/process, active prefab `grAI` instance count, current APK signing compatibility and device Frida attachment.

## Decision gate 0 — inspect local native build, no network download

User-facing workflow must be command-only in native Termux; **no new game APK download**. These commands are read-only apart from a temporary local 16 MB extraction:

```sh
cd ~/storage/shared/cfmobileoffline
python local_apk_patch.py inspect cf.apk
python local_apk_patch.py inspect cf_botpatch.apk
unzip -Z1 cf.apk | grep -E '(^lib/|global-metadata.dat$|^assets/bin/Data/)' | head -n 35
pkg install -y binutils
mkdir -p "$HOME/cfbot_local"
unzip -p cf.apk lib/armeabi-v7a/libil2cpp.so > "$HOME/cfbot_local/libil2cpp.so"
sha256sum "$HOME/cfbot_local/libil2cpp.so"
readelf -h "$HOME/cfbot_local/libil2cpp.so" | head -n 30
readelf -l "$HOME/cfbot_local/libil2cpp.so" | head -n 35
```

Do not commit or upload the native ELF. The local file hash must match the known original SHA exactly. The `unzip -Z1` listing does **not** demonstrate that all referenced assets are present/usable. `readelf` reveals ELF architecture/load segments but not Unity version automatically.

**Before any RVA patch:** distinguish file offset vs ELF relative virtual address vs runtime address with ASLR/load bias. Two known patch offsets being identical in a specific build does not establish the relationship for arbitrary other functions.

## Decision gate 1 — observational telemetry

Use the existing `tools/frida_trace_grai_movement.js` as a baseline reference, but **audit it before loading**: method address mode (ARM versus Thumb), the module base/RVA relationship, argument decoding, return value representation, correct `grAI` instance pointer, over-logging overhead, and if methods are actually hit.

Frida's own Android docs state normal injected mode typically uses a rooted device; non-rooted instrumentation may require modifying/repacking the tested app to load Frida Gadget, with a separate signing certificate and installation consequences. ADB wireless debugging **does not grant arbitrary process injection**. Sources:
- https://frida.re/docs/android/
- https://frida.re/docs/gadget/
- https://frida.re/docs/modes/

An offline app package loaded with Gadget must be locally rebuilt, Android manifest/native-load path verified, signature aligned/checked, and tested without harming original saves. There is **no currently implemented Frida Gadget APK builder** in our repository. On a rooted test device, a controlled read-only Frida server trace may avoid repacking the APK.

Suggested first trace (conceptual, not a promise of working attachment):
- `grAI.Start` and `Update` hit counts and instance IDs;
- `NewDestination` calls, NavMesh sample success, `SetDestination` requested bool and destination coordinates;
- NavMeshAgent `pathPending`, `hasPath`, `remainingDistance`, `pathStatus` if method exists, `velocity`, `isStopped`, `updateRotation` and transform yaw;
- `checkTargetDirForMe`, `raw`, `jiaodu` method activity, current enemy and weapon fire/hit events;
- `kd`/coroutine starts and action/animation flags;
- `BP.AddAI` at spawn only if a live hit confirms it.

**Never dereference guessed pointers or log entire game memory;** crash risk and potentially private data. Rate-limit logs and redact package paths/device identifiers.

## Decision gate 2 — isolate observed fault before patches

Only after game observations, build a narrow candidate fix with its own on/off switch:

| Symptom confirmed | Likely minimal intervention | Needed proof |
|---|---|---|
| NavMesh sampling projects onto disconnected floor | local, small-radius sample + pathStatus=PathComplete gate | consistent failed/partial paths, NavMesh layout |
| `SetDestination` returns false with no later retry | guarded retry with new validated candidate after cooldown | exact native caller/ABI and lack of existing alternative retry |
| `pathPending` remains forever | bounded timeout respecting intentional stop | measured pending timeout and valid fallback |
| Valid path but bot is frozen | identify Animator/root motion/isStopped/agent sync owner before changing anything | logs of actual position/velocity/time and action state |
| Animator points at target but physical/muzzle yaw diverges | one verified rotation/aim owner; synchronize instead of competing writes | body, eye, muzzle and projectile angle traces |
| `raw` rejects visible side-on targets | inspect full call chain before adjusting angular gate | actually observed valid target rejection, current FOV intent |
| Repeated animation/fire coroutine overlap | repair state ownership at existing coroutine dispatch | actual repeated competing coroutine starts and bad effect |
| All bots make identical choices | add per-instance trait assignment only after bot-spawn owner confirmed | separate live bot identities, same stimulus comparison |

Avoid changing several systems simultaneously. Record native hash / byte diffs and test A/B.

## Decision gate 3 — build a minimal native per-bot policy bridge

After runtime evidence, choose a **single** authoritative interception point, ideally the real bot's decision method or a verified spawn/event callback—not unrelated gameplay physics, and not a global all-bot patch where per-bot state cannot be addressed.

The future bridge contract:

```text
native original bot+NavMesh+weapon observations
  -> stable per-bot memory (instance pointer + respawn epoch; verify lifetime)
  -> low-frequency perception and tactical decision
  -> candidate NavMesh complete-path checks with budget
  -> NavigationGuard: only fresh, valid SetDestination command
  -> existing game movement/aim/fire owner
  -> observed result, fed back into policy next tick
```

Challenges:
- Native IL2CPP is ahead-of-time C++ (not a Python VM). Python prototypes must be **ported** to ARM32-compatible code or an approved host binding.
- Confirm Unity/IL2CPP runtime method signature, any implicit `MethodInfo*` parameter and ARM32 ABI for `Vector3` and `bool`; never guess r0..r3 and write first.
- Unity API and gameplay mutation often require **main Unity thread**; avoid invoking directly from detached background callbacks.
- Bind profile lifespan to verified game object identity. `grAI.id` might refer to a weapon/player id, not unique instance.
- Preserve existing bot death/despawn, scene unload, match reset and original coroutine state.
- If original `grAI.Update` still issues its own movement/weapon calls, establish a safe ownership handoff; without it, two controllers will fight.
- Avoid JNI/DEX-only solutions being presented as if Java can call into IL2CPP bot methods without a native bridge.

## Minimal progressive prototype-to-native milestones

**Stage N0 — evidence:** real grAI hit counts, correct ABI, navigation and aim traces. Read-only.
**Stage N1 — baseline correction:** *one* verified collision/path/aim issue corrected in a reversible patch; gameplay metrics before/after.
**Stage N2 — per-bot state:** assign five distinct personality vectors at verified spawn, prove they persist across decisions and reset on despawn.
**Stage N3 — one tactical destination:** for one bot, validate two real map locations and issue only one safe alternative; no continuous force-movement.
**Stage N4 — decision categories:** allow HOLD vs PUSH from current context, then FLANK/RETREAT/INVESTIGATE one at a time; correct LOS/weapon gates.
**Stage N5 — team intent:** share confirmed allied intentions with expiry, prevent cover crowds, stagger planner.
**Stage N6 — optimize and ship:** compare 2/5/8 bots, verify no new crashes and mobile performance; profile difficulty and individual action variety.

**Recommended immediate work:** finalize a deterministic read-only trace that records `grAI` and NavMesh agent state safely, then run on user's existing local install/authorized test build. A working native behavior modification is **not** yet technically proven. See `research/EXPERIMENT_AND_ACCEPTANCE.md` and `integration/NAVIGATION_BRIDGE_CONTRACT.md`.

## Compatibility and rights

Keep the repository private, continue keeping 1 GB APK and 16 MB native ELF local, and avoid redistributing game assets, metadata dumps, copyrighted scripts or third-party keys. Removing old generated files from current branch tips did not scrub historical Git objects. The user's own test environment and applicable software licenses still determine permitted modification and distribution; privacy alone does not grant redistribution rights.
