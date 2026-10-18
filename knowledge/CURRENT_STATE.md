# CURRENT_STATE — cfmobileoffline

Checkpoint: **2026-10-18, bridge Phase 2 validated on real APK (Issue #13); narrow comparator operand analyzer implemented, awaiting on-phone refresh**. Phase 1 diagnostics and prior bot research remain available. Active branch: `feat/termux-github-bridge`. This file takes precedence over older research status paragraphs.

## Verified repository condition
- The repository is private; the current six original branch tips were cleaned of `analysis/il2cpp.h` (~11.8 MB) and `analysis/script.json` (~17.7 MB); `.gitignore` blocks reintroduction. **Older commits may still contain these objects**; no history rewrite was performed.
- The small `grAI` class extract, ARM method disassembly, bot behavior review and patch notes remain available. These are source extracts, not proof of device behavior.
- The user ran the local `local_apk_patch.py inspect`: the original `cf.apk` contains native SHA-256 `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`; `cf_botpatch.apk` contains `fc459343673783a836536b1f03400d0f62a0bc2a16e3379407c7b2cb7b5eabcd`. Both APKs are **already on the user's phone**. Hash confirmation does not imply actual gameplay validation.
- Native patch v0.1 changes only a fire-timer literal and a random wander-radius constant; no mixed-personality integration.
- Python `PlayerLikeBot` and `DynamicBot`/squad models exist, with prior reported local unit testing. These are offline policies, not native Unity controllers.

## Development board

| Stage | State | Gate / evidence |
|---|---|---|
| Root-first knowledge routing, graph, evidence rules | **Implemented and CI tested (portable)** | AGENTS.md, topic router, graph, evidence ledger, validation |
| Map `grAI.NewDestination` / NavMesh calls | Static evidence present | `NAVIGATION.md` and ARM extract |
| Navigation recovery guard in portable prototype | **Implemented and CI tested (portable only)** | 25 navigation tests: rejection, pending, stuck, cooldown, arrival, infinity, intentional stop, bot fallback |
| Personality-to-navigation one-writer controller contract | **Implemented and CI tested (portable only)** | 7 adapter tests; real NavMesh adapter and runtime control not implemented |
| Actual `grAI` navigation failure trace on Android | **Not done** | Verified game process + authorized Frida/device trace |
| Phase 1 local-only APK/ELF evidence collection | **Verified on user's phone, static only** | Exact original native SHA and ARM BL call candidates in Issue #11; runtime precheck Issue #12 completed: ADB present but unauthorized, Frida absent |
| Phase 2 bounded ARM32 branch conditions and `raw` angular gate | **Implemented/tested synthetically; pending on-phone task** | `termux/phase2_flow.py`, `tests/test_phase2_flow.py`; exact SHA required. No live trace. |
| NavMesh path-complete + cover candidate production in Unity | **Not done** | Verified Unity/IL2CPP hook and API behavior |
| Native per-bot dynamic camper/rusher/mixed personalities | **Not done** | New native integration patch plus device gameplay |
| APK native old two-value patch | Hash verified locally by user | Android gameplay and signing confirmation still required |

## Automated verification

- GitHub Actions workflow `.github/workflows/python-research.yml` runs route-graph validation, all Python unit tests, and Termux shell syntax checks. **Latest navigation change before checkpoint documentation passed** in the GitHub Actions run for commit `d2c72b2` (77 Python unit tests at that commit; later controller added 7 tests for a total of **84**; no game binary used). After each subsequent commit check the newest run, because a prior green run does not validate later changes.
- The knowledge system is **versioned Git files and an executable CLI router**, not an always-running ICM daemon, Obsidian index, or Graphify service. It requires agents to follow `AGENTS.md` and maintain the graph/ledger as evidence changes.

## Technical handoff

- `experimental/bot_controller.py`: makes a *new* native movement request only through the external guard, not each tactical tick.
- `integration/NAVIGATION_BRIDGE_CONTRACT.md`: source function addresses, host telemetry/ownership obligations, next device trace and native gate. No actual native hook or device run yet.

## Critical unknowns
1. Whether `grAI.Update` or a coroutine already checks `NavMeshAgent.pathStatus` / `hasPath` and recovers failed movement. **Do not claim it never does.**
2. Correct live ABI, agent pointer ownership and real navigation telemetry on the exact APK build.
3. True target-facing Transform/muzzle behavior vs Animator-only direction; combat coroutine overlap.
4. Tactically meaningful cover/flank positions extracted from live map geometry; separate agents need valid, map-based candidate lists.
5. Compatible device/test environment for Frida and successful APK signing/installation.

## Research update — source-constrained findings (2026-10-18)

- New comprehensive synthesis: `research/BOT_RESEARCH_2026-10-18.md`, `research/BEHAVIOR_ARCHITECTURE.md`, `research/NATIVE_IMPLEMENTATION_OPTIONS.md`, `research/EXPERIMENT_AND_ACCEPTANCE.md`. They distinguish real grAI static evidence, cross-game ideas, unverified hypotheses and planned native work.
- `tools/research_evidence_audit.py` checks metadata/partial ARM disassembly coverage and highlights missing `grAI.Start`/`Update` native bodies. A method's class metadata alone does NOT prove it executes during an offline match. `BP.AddAI` is a potential spawn-profile boundary, **not verified active**.
- The old read-only trace used Frida's removed `Module.findBaseAddress`. New `tools/frida_trace_grai_movement_v2.js` uses Frida 17's module observer and bounded logging, but it **has not been executed on Android and does not decode float/Vector3 return ABI**.
- Highest native-risk unknowns: existing movement command owner, real aim/muzzle ownership, coroutine interactions, native ABI and gameplay observation. No new bot personalities, no actual native integration, no APK rebuilt.
- Source-based finding: random wander sampling uses a max NavMesh search distance of 100, which Unity warns can be expensive/skip obstruction checks; this is a **design risk**, not proven cause of bad bot movement.
- The Python decision/navigation models remain synthetic. Additional audit tests and CI report only static/code correctness, never real bot gameplay.

## Phase 1 handoff (command-only)

- `research/PHASE1_COMMAND_ONLY.md` is the authoritative on-phone procedure. Download one small private GitHub script `termux/phase1_start.sh`; it fetches two additional small scripts, verifies the existing `cf.apk` SHA-256 and ELF layout, samples possible native call edges, checks ADB/Frida capability, and prepares a guarded Frida script. **No game download, native binary commit, APK modification, installation or runtime attachment.**
- `termux/phase1_probe.py` is a standard-library Python local inspector. It restricts all known RVAs to the user's prior verified original/patched native library hashes. The ARM BL scan is heuristic, not a full CFG or proof of which functions execute in the game.
- `termux/phase1_activity_template.js` attaches at most 4 small observation-only hooks and only if a generated 16-byte per-entry guard matches. **It has NOT been run on-device.** These guards do not equal a full runtime ELF hash; actual installed APK and permitted attachment must be verified before use.
- Unit tests and CI cover synthetic ARM ELF address remapping, BL target arithmetic, unknown-hash refusal, APK immutability, and script generation. This is **not a gameplay result**.
- Await the user's `inspect` and `doctor` command outputs to choose a feasible live instrumentation strategy, or continue static analysis locally when Frida is unavailable.

## Low-mobile-data bridge checkpoint

- A **restricted task worker**, not direct SSH, now exists in `bridge/termux_worker.py` with command-only setup in `bridge/README.md`.
- It uses the user's already authenticated `gh` CLI and an owner-filtered GitHub issue queue; task title/body/author/action are validated (no issue-label creation permission required). Allowed actions are `health`, `apk_status`, `phase1_static`, `phase2_flow`, `runtime_precheck`. **No arbitrary shell, APK patching, software installation, secrets, file upload, game dump or process instrumentation.**
- `once` fetches tasks only when invoked, while `watch --minutes 30` polls slowly **only while Termux runs**. The worker has **successfully executed and returned four real tasks on the user's phone** (Issues #10–#13). Android may stop a background process. No ChatGPT autonomous execution is implied.
- Security tests `tests/test_termux_bridge.py` mock GitHub and use a tiny synthetic ZIP; passing CI doesn't guarantee GitHub auth on the phone or task-roundtrip operation.
- Avoid another game download: `cf.apk` and `cf_botpatch.apk` already exist in `~/storage/shared/cfmobileoffline`; `phase1_static` uses the locally installed analyzer and streams only the native library into memory.
- Local observation/diagnostic results may be shared in small **private GitHub issue comments**, still readable to collaborators and retained in issue history. No exact device identifier should be returned.

## Confirmed bridge/device findings (2026-10-18)

- **Bridge verified end-to-end:** Termux ran `health` (private GitHub Issue #10), posted read-only result, and closed the issue. The user granted an Issues write-capable fine-grained GitHub token restricted to this private repo. A separate permission failure was corrected before the successful run. This is a task queue, **not direct SSH**.
- **Real original native library analyzed:** Termux ran `phase1_static` (Issue #11), reported native SHA `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`, and closed the issue. The result is permanently summarized in `research/PHASE1_DEVICE_EVIDENCE_2026-10-18.md`.
- **New confirmed static candidates in a matching build:** `grAI.Update` contains ARM BL candidates to `grAI.checkTargetDirForMe` at site `0xCC955C`, `grAI.NewDestination` at `0xCC9664`, and `grAI.raw` at `0xCC96A0`; `BP.AddAI` has a candidate call to `BP.grss` at site `0x780F44`. The functions are within the class-metadata method entry boundaries, strengthening their *static* plausibility. **This does not demonstrate live bot execution or decoded behavior.**
- **Runtime diagnostics check verified:** read-only `runtime_precheck` Issue #12 completed and closed by the Termux worker (UTC 2026-10-18T00:17:50+00:00): `adb_installed=true`, `adb_authorized=false`, `frida_installed=false`, `game_instrumented=false`. The user's phone currently cannot provide the planned Frida runtime activity evidence. Wireless ADB pairing would provide ordinary Android debugging, not root or guaranteed injection. Prefer safe static method/branch research while preparing an authorized runtime testing path; no APK modification or file upload.

## Phase 2 static handoff (without ADB or Frida)

- The original reviewed ARM extract of `grAI.raw` includes `acosf` at `0xCCA56C`, the literal radians-to-degrees scalar **57.295780** at `0xCCA5A8`, **90.0** at `0xCCA5AC`, and `movhi r0,#0` after the VFP comparison near `0xCCA58C`. These support an **angle-based rejection threshold**, *not* guaranteed LOS, aim direction or gameplay FOV. See `research/PHASE2_STATIC_TARGET_GATES.md`.
- `termux/phase2_flow.py` is a **new synthetic-test-verified** exact-SHA read-only ARM B/BL conditional graph helper. The bridge offers the new explicit `phase2_flow` action; updated `worker.py` and companion must be downloaded to the existing local `~/cfbridge` directory before any new task can use it.
- **Real Phase 2 result verified:** private Issue #13 completed at 2026-10-18T00:32:31Z with the original SHA, four known call-site checks, and conditional branches at `0xCC9524` (LS), `0xCC9658` (LE), `0xCC9670` (EQ) and `0xCC967C` (EQ). See `research/PHASE2_DEVICE_EVIDENCE_2026-10-18.md`. The 90° `raw` angle comparison literal/instruction guard was also confirmed directly from the original APK. No live bot behavior confirmed.
- **Next implementation:** the installed phone `phase2_flow.py` is the older source. The GitHub version now includes `flag-sources-v2`, a 32-byte lexical compare/load hint for four branch sites, with exact target/condition instruction guards. It is tested on synthetic instructions and is **not yet run on the user's device**. The existing worker supports the same `phase2_flow` action; only `phase2_flow.py` needs deliberate refresh. Any comparison/field-load interpretation remains a local lexical candidate, not proven dataflow.
- Neither version installs debugging tools, modifies the APK or uploads native code.
- User explicitly skipped wireless debugging; do **not** repeat ADB setup suggestions absent renewed interest.

## Immediate next action

The four Phase 2 branch-guard sites are established *statically* by Issue #13. Have the user download only the updated small `termux/phase2_flow.py` into `~/cfbridge/phase2_flow.py`, check Python syntax, then explicitly execute a new `phase2_flow` issue (#14) with the already installed worker. Inspect v2 comparator/load hints. Do not attribute register or condition codes to gameplay state without confirming control/dataflow; do not claim native bot improvements before actual integration.
