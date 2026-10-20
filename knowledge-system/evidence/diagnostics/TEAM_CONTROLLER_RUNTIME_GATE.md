# Stage 1 — prove the live team bot controller before melee switching

Scope: diagnosis of an existing offline match, not a bot behavior patch or completed phone test.

Parent: Codex branch `version3/implementation3`, base SHA `356753ca81ea906440c7d71154873cb9c69b823f`.
Original analyzed ARM32 native SHA-256: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`.
Original APK SHA-256: `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`.

## Existing evidence versus the missing step

Codex's original-byte mode-prefix replay established that `stt.sa=1` enables TD with `TD.jm=false`, `stt.sa=7` enables TD with `TD.jm=true`, and `stt.sa=8` enables GR. Intact TD scene registries reference twenty GRais/AIHP/fdis/cess/pnst characters; GRais.Start at RVA 0xD17F88 and Updates at 0xD187B0 belong to the separate team controller. This **does not yet prove** what executes in the installed Shanxi match.

The [guarded Frida 17+ observer](observe_team_controller.js) is a *conditional* way to collect that missing evidence. It uses a module observer to catch libil2cpp.so loading, checks ARM32, **streams SHA-256 of the loaded module's backing .so file before placing any hooks**, verifies the RVAs are executable, and then counts method entries. It does not modify bot fields or replace methods. Like any Frida Interceptor, it temporarily instruments machine code in memory and thus is not zero risk/performance cost. It emits aggregate counts only, not instance pointer addresses or device IDs.

It deliberately refuses to attach if the loaded native hash is different (including E1/E2 patched versions), if the native library is mapped from an unreadable APK-backed path, if the architecture differs, or if RVAs are not in executable mappings. A matching .so hash does not itself verify the installed APK's Unity assets or metadata.

## How to use if compatible instrumentation is already available

Download the single text script from this Helper branch; no APK should be pushed/downloaded:

`knowledge-system/evidence/diagnostics/observe_team_controller.js`

For a separately authorized, Frida-compatible phone test host, launch *before* opening the selected offline match:

`frida -U -f com.gz.cfm -l observe_team_controller.js`

Do **not** root, uninstall an existing signed application, bypass Android protections or modify saved data simply to run this experiment. Stock unrooted Android may not permit Frida injection without a repackaged Gadget build, and this PR does not provide one. A command's existence does not mean it can be run in the user's current setup. If unavailable, the phone gate remains blocked pending a separately validated signed diagnostic APK or supported observation setup.

The probe logs status every five seconds and exposes `rpc.exports.status()`. Start the known **two-team, score/respawn** match, wait for bots to spawn, record current map/mode, and preserve the textual aggregate result.

- `TD_AND_GRAIS_RUNTIME_CONFIRMED`: matching native, a sampled mode of 1/7, TD.Start call(s), and GRais.Updates call(s) occurred in the instrumented process. Only call it Shanxi evidence if the user simultaneously verifies that is the displayed match.
- `GRAIS_EXECUTED_MODE_NOT_YET_CONFIRMED`: GRais.Updates ran, but TD/mode combination was not captured. Spawn/late attach can miss initialization; do not reinterpret it as a different mode.
- `UNCONFIRMED`: no positive controller proof. A zero count or refused hash is not evidence that this class is unused.
- `wrong-native-hash`, `module-file-unavailable`, `wrong-ABI`, `hash-read-failed`, `hook-error`: refusal/unsupported attachment. No game-engine hook is established in these cases.

Counts for TD team spawns, grAI free-for-all updates and dai melee updates are negative/control context, not distinct active bot population. The capped distinct-team-bot number is pointer identity in one process and does not survive object recycling/scene loading reliably. Update counts are callbacks, not frame frequency or successful bot decisions. This observer does **not** verify the user’s map's exact internal scene label, weapon mode, or an actual knife switch.

## Validation and continuation gate

Host: `node --check knowledge-system/evidence/diagnostics/observe_team_controller.js` and
`node --test implementation/tests/test_team_controller_probe.cjs`.
The six Node mock tests exercise streaming SHA-256, fail-closed unmatched native/path/ABI/non-executable cases and positive mode/callback aggregation. Tests mock Frida and use generated synthetic file bytes; they do **not** establish Frida execution on Android. No original native/APK or Unity assets were read on-device during this Helper contribution.

Step 1 is **not complete** until a matched phone test logs live controller execution, with its mode and installation/build constraints stated. Step 2, compatible third-person knife+Animator mapping, may proceed as independent static research but cannot justify steps 3–5 by itself. Steps 3 (visual switch), 4 (restore firearm), 5 (stabs/damage) require independently validated original-state lifecycle and real gameplay testing.

Related primary evidence: [controller routing](../../findings/OFFLINE_AI_CONTROLLER_ROUTING.md), [team behavior](../../findings/TEAM_BOT_BEHAVIOR.md), [melee ownership](../../findings/GRAI_WEAPON_SWITCHING_BOUNDARY.md), and [original-mode ARM replay](../diagnostics/replay_team_bot_gates.py).


## Integration review correction (2026-10-20)

The observer clears counts, modes and pointer identities when the native module unloads; a positive verdict requires a currently enabled, hash-verified observer. Re-loading cannot combine old proof with new callbacks. The six Node tests include unload/reload revocation. Counts still aggregate over a single module lifetime, not a unique match: restart the process for each recorded scenario and record only that match. No Android execution is established by host tests.
