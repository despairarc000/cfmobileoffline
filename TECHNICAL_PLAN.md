# Version 3 technical plan

Owner: Codex. Branch: version3/implementation3. Updated: 2026-10-18.

**E1 is an implemented, host-verified laboratory recovery candidate. The wider adaptive architecture remains proposed; Android installation and in-game acceptance are pending.** No host result is presented as confirmed runtime gameplay.

## Goal and current evidence

Improve decisions in the original offline game while preserving its movement, navigation, aiming, weapons, animation, damage and death. The first meaningful milestone remains one live bot executing a new context-dependent action through those original systems, with reproducible before/after evidence and no major regression.

The original APK has now been downloaded from the user's Drive. APK/native/metadata SHA-256 identities match the recorded build. The APK size is 1,062,994,494 bytes; the earlier manifest count was wrong. The package is com.gz.cfm, target SDK 29; bundle header identifies Unity 2020.3.12f1c1 and metadata version 27.

Read [original-APK control ownership](knowledge-system/findings/GRAI_ORIGINAL_APK_CONTROL_FLOW.md), [E1 decision](knowledge-system/decisions/GRAI_RECOVERY_E1.md), and [completed host results plus phone protocol](knowledge-system/experiments/GRAI_RECOVERY_E1_RESULTS.md). They supersede earlier gaps and hypotheses where the new native coverage resolves them.

Established static findings:
- Update already checks path state and physically turns using LookAt after accepting a target.
- Its hasPath/velocity recovery checks are gated behind remainingDistance <= stoppingDistance. Before arrival, even a stationary agent can bypass them.
- All 25 examined grAI prefab agents serialize stoppingDistance=0, autoRepath=true and no Animator root motion. GR manager records reference these prefabs; live use in the selected phone mode still needs observation.
- kii1 owns shot/cooldown, rell owns reload, and oves owns death/respawn. Their string dispatch and native state writes are mapped.
- raw performs raycast/hit-object equality and a facing test; it is not angle-only.
- The old 0.35 constant belongs to the running-effect branch. It is not the weapon firing interval.

## E1: first bounded experiment

The matched native branch replay supplies evidence for a concrete laboratory change; a proposal alone is not the basis for the patch. E1 extends the existing per-bot wander scheduler to a non-arrived bot with exactly zero velocity. It is deliberately limited to roaming outside the original action gates. It does not implement full path recovery, cover, memory, tactical choice, personalities or teamwork.

Predicate: existing pathPending=false, remainingDistance>stoppingDistance, act=false, se=false, ammee=true and not traversing an off-mesh link. Exactly zero velocity arms a two-second deadline; continued zero velocity beyond it calls the original NewDestination and sets a new deadline. Movement clears the watch. Arrival follows the original code. The existing dao/nextfire fields retain their role as the per-bot wander scheduler; no side table, managed allocation or new persistent field is added.

Two seconds is a provisional experiment parameter. The destination routine still samples once and does not prove path completeness. E1 bounds retry frequency, not the total number of attempts over a match. Pending timeouts, slow drift and deliberate combat positioning are outside this experiment.

## Native integration contract

Original native SHA-256: ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e.
E1 native SHA-256: 446fca226cae97c1edd3303209bfcdbacbbb0bab6b8df21cc02b4c874d371bdc.

Only three ranges change: a four-byte branch at RVA/file offset 0xCC9528, a 240-byte ARM payload in verified zero padding at 0xF60040, and eight ELF-header bytes for executable LOAD sizes at 0x64/0x68. The executable range ends at 0xF60130 before the following LOAD. Source, expected/replacement bytes and hashes are in implementation/native/.

The payload uses existing wrappers and the observed soft-float ARM calling convention. It preserves general/VFP registers and stack alignment, replays the displaced load and resumes the original Update at 0xCC952C. Branches are relative within the same ELF; no runtime ASLR base is hard-coded. No unwind entry is added for the padding payload; exception/unwind and actual Unity runtime behavior remain unverified phone risks.

Apply/rollback refuse unknown hashes, wrong bytes, repeated application, overlapping/out-of-bounds edits and existing outputs. Original evidence is never modified. Exact rollback restores the original native hash in a separate output.

## Completed host gate

Eleven tests passed, including original-versus-candidate ARM control flow, action/path/link controls, timer spacing/reset, source reassembly, register/stack preservation with clobbered mocked callees, exact changed ranges, ELF coverage, refusal and rollback. The eight original branch scenarios remain reproducible through the read-only diagnostic. These are real ARM-byte tests with mocked Unity calls, not a game simulation.

A complete APK was rebuilt and signed/verified with a local verification-only key. Full ZIP integrity and independent signed-APK native, metadata and bundle-payload hashes passed. That key is not committed or in the phone package; use the user's existing persistent phone key for iteration.

The original bundle has demonstrated stale ZIP CRC metadata and some blocks that standard Unity LZ4 decoding rejects. The builder repairs only the exact known ZIP CRC metadata, preserving the original uncompressed bundle bytes. It does not claim to repair Unity data or infer facts from failed decode ranges.

## Phone acceptance gate — pending

Use the [small Termux workflow](implementation/termux/README.md) to reuse cf_original.apk locally, apply the guarded native change, sign the entire new APK and verify it. Do not install a loose .so, silently uninstall an existing app, or overwrite the original. If signature compatibility blocks installation, stop and preserve app data.

Record the original baseline before testing the candidate: same mode/map, weapon, difficulty, bot count, comparable spawn/obstruction and observation duration. Focus first on one bot trying to roam while stationary short of its goal, outside active attack/reload/link traversal. Compare repeated runs and controls; a retry request without useful movement is not success.

Acceptance requires observable recovery through original movement plus normal unobstructed movement, another independent bot, combat, reload, target loss and death/respawn, without a major performance regression. Record device/Android, APK/native hashes, scenario, observed results, failures and rollback. Ordinary video/notes are user-observation; internal timing/state claims require actual telemetry. ADB/Frida/root/emulator setup is not presumed or required.

Reject or revise E1 on crash, wrong-mode effects, no improvement, deliberate-stop interference, repeated invalid destinations, flooding, stale transition behavior or unacceptable performance. Architecture remains proposed until the matched device experiment passes. No phone acceptance has been recorded.

## After a successful bounded experiment

First prove complete reachable-path selection and reliable progress/transition handling. Then introduce expiring last-known target position and contextual pursue/search/reposition through one original command owner, using only legitimately perceived information. Map-specific cover, retreat/reload positioning, varied tendencies and teamwork follow after those relationships and mobile cost are measured.

Do not transplant historical Python prototypes or CrossFire PC formats as an assumed architecture. main remains the clean shared documentation backup; Version 3 owns this technical plan, candidate source and experiment records. No APKs, native/vendor payloads, keys, passwords or private device logs are pushed to Git.

## E1D: visible activation diagnostic (2026-10-18)

User requests an obvious activation clue. Add an optional diagnostic variant, leaving E1 available unchanged. E1D increments a saturating counter only after the injected recovery branch calls original NewDestination. A HUD helper entered from grAI.add shows the original GR score plus green E1 ON / RETRY count, refreshing at most twice per game second. It uses GR.i and its existing rls Text; null/Unity-destroyed objects are skipped. If this mode lacks GR/rls, no display is promised. A number increasing proves a retry request, never successful navigation. The user observes subsequent movement separately.

Own 16 zero-initialized bytes by extending the last writable LOAD p_memsz past its original BSS end 0x107f900; no original game field or managed pointer is stored. Position-independent accesses use PC-relative deltas. Source/spec pin both hooks, padding, RX sizes, and RW memsz. Preserve original add prologue and registers/VFP/stack, original score value and gameplay fields. Display enables rich text/overflow on the GR score label for this diagnostic build. Reset counts on process restart. Test exact guards/rollback, E1 parity, saturation, retry-only counting, HUD throttling/null/destroyed cases, strings and ABI. Android display/layout remains unverified. No OnGUI call from Update, teleport, forced failure or damage/camera effect is used.
