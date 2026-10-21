# E3: TD/GRais knife, chase and visible hop diagnostic

Date: 2026-10-21. Branch: `version3/implementation3`. Status: **implemented, host verified and packaged; Android install/gameplay pending**. No confirmed-runtime gameplay result. User requested an unmistakable correct-controller demonstration after unsuccessful grAI experiments in Shanxi two-team respawn mode.

## Build and provenance

Original local Drive APK SHA-256: `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`. Original native: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`. E3 native: `3b3538676db3edf3eae6e3e625f1abe04b5c1716c942691b7d0ad4e49e84b92e`.

Original metadata SHA-256 `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`; bundle `3b6c075214542e7f7b2cd80beaf6f044bccd13d97f749ea30265bbec2a079530`. Independently rechecked unchanged in the signed E3 package. Host package receipt is [TEAM_MELEE_CHASE_E3_PACKAGE.json](TEAM_MELEE_CHASE_E3_PACKAGE.json); its ephemeral host-only key was deleted and is unrelated to the persistent phone key. Signed APKs/native vendor payloads are local artifacts, excluded from Git.

Read [team routing](../findings/OFFLINE_AI_CONTROLLER_ROUTING.md), [behavior](../findings/TEAM_BOT_BEHAVIOR.md), [real asset report](../findings/TEAM_MELEE_ANIMATION_COMPATIBILITY_REAL_ASSET_REPORT.md) and [PR19/20 review](../vault/PR19_PR20_INTEGRATION_REVIEW_2026-10-20.md). This is a bounded diagnostic controller substitution, not a generic weapon switch, melee damage implementation or adaptive AI.

## Behavior and scope

Only TD modes `stt.sa=1/7`, only GR-side verified 樱-GR character. Initial and replacement GR character picks deliberately select TD.grs[4] after successful asset capture; the original random call still advances the game RNG. BL character choices/controllers remain original. Exact Shanxi scene alias and live controller identity remain unconfirmed until this test.

Before original moskket.Start destroys the unused mode managers, capture dz.knif2[0] 屠龙 and the Animator controller on dz.grs[7] 樱-GR. Validate names, bounds, generic Animator MethodInfo and four registered Unity internal calls. Persistent managed references use IL2CPP GC handles; missing prerequisites leave original control in place. The original GRais.Start still initializes dependencies and the firearm. The hook then attaches the knife at original GRais.shou, preserves the original controller/gun, hides the gun and selects the authentic melee controller.

Original mount pose from dai.Start: local scale (-1,-1,-1), position (-.0413,.1248,.0461), Euler (-3.48,6.45,20.08). No dai method executes on a GRais instance. Confirmed-static original sharedassets3 node SHA `7cebb06bec5f8d34c2eae4912cd3c578749a4901a452b28c8180c9265c08f4bc`: TD GO10463 hand GO11495/Transform43495 and melee GO24789 hand Transform29490/GO23750 share the decoded right-hand path/pose. Melee controller7439 has run/over parameters. A further original-asset binding check found knife idle clip4864 and run-knife clip4873 each contain 87 generic bindings, 29 unique path hashes; all 29 hashes match paths in the selected team hierarchy. This establishes a static compatibility candidate, not live playback/retargeting success. The controller has no verified jump state.

Equipped instances bypass GRais.Updates. Original AIHP retains death, score and replacement ownership. cess.Update supplies the frame tick before its original modulo-ten gate. Original fdis se/pl+sde flags gate target use. Subsequent original-byte research shows those flags can remain stale after an empty scan; they do not guarantee current LOS. The host tests cover cleared flags, not every original sensor transition. See [perception/async audit](../findings/TEAM_PERCEPTION_AND_ASYNC_OWNERS.md). Chase calls original NavMeshAgent.SetDestination at most once per .35 scaled seconds, speed6; stop within horizontal1.8m. No-target behavior uses original GRais.lus. No new attacks/damage are added; GR demo bots do not fire while equipped.

Hops use a **visual NavMeshAgent.baseOffset cycle**, 0.8m peak over .65s, at least1.6s apart, only while visibly chasing with actual horizontal velocity, a path, no pending path/off-mesh link and a live enabled on-mesh agent. This is not ballistic physics, obstacle traversal or a jump animation. Existing hops land even after target loss. Restore original offset/controller/gun on death or match end; clear destroyed instances and release references; mode startup resets all state. Slot capacity64 fails back to original control.

A separate cloned TD score Text displays `E3 TEAM KNIFE / GR ONLY`, ACTIVE/EQUIP/CHASE/HOP/ASSET/ERR, at most twice per second. Original score fields/text remain unchanged. Counters record hook requests/admissions, not visual success or complete reachable paths. ASSET=1 means capture passed; EQUIP increases after controller/model setup, CHASE after accepted destination requests, HOP after hop admission. ACTIVE counts retained live demo objects, which may include an object until health/death cleanup runs. ERR identifies capture failure (1 manager missing, 2 ICall missing, 3 name/registry mismatch, 4 MethodInfo failure, 5 Animator/controller missing, 6 handle failure). Counters cap display at9999; reset on mode start.

## Native integration and rollback

Source/spec/tools: `implementation/native/team_melee_chase_e3.{c,json,ld}`, `team_melee_chase_e3_stubs.s`, `build_team_melee_e3_spec.py`, `patch_team_melee_e3.py`. Exact expected/replacement bytes, appended bytes/hash, symbols and source hashes are in the JSON.

| Seam / original RVA and file offset | Action |
|---|---|
| moskket.Start 0x95E318 | pre-capture, replay push, resume0x95E31C |
| moskket.Start return0x96064C | bind final mode, replay pop/return |
| GRais.Start completion0xD1858C | equip, replay sub sp,fp,#0x1c, resume0xD18590 |
| GRais.Updates0xD187B0 | equipped skip; original push/resume0xD187B4 otherwise |
| cess.Update0xA49354 | per-frame policy; original push/resume0xA49358 |
| TD.Update0x4FA21C | separate HUD; original push/resume0x4FA220 |
| TD.chus0x4F9C84, TD.grup0x4FB5BC | original Range plus bounded GR roster override |

All sites reside in the original first LOAD where file offset equals RVA. ARM stubs preserve r0-r12/lr and d0-d7; C preserves AAPCS callee-saved d8-d15. Pick intentionally returns a new r0; original displaced stack behavior is replayed. Module load bias is derived with ADR and all resume branches are linker symbols, avoiding assembler relative-immediate mistakes.

E3 appends an RX LOAD: file0x1000000, RVA0x1090000, code0x1090200, 7,940 code bytes. Relocated mapped PHDR table has9 entries; e_phoff/header offset28 and e_phnum/header offset44 change. Original writable LOAD p_memsz extends8,192 bytes past original end0x107F900, without overlap. New code has no added unwind-table coverage or dynamic dependencies. Android loader, actual IL2CPP/Unity ABI and internal-call behavior remain device risks. Exact hash and expected-byte guards refuse mismatches. Apply/rollback never overwrite input; rollback restores original bytes and length, verified byte-for-byte. Rebuild from the original APK for APK rollback; do not install a loose native library.

## Host verification

17 unittest cases passed, including execution of compiled ARM bytes with mocked Unity calls and deliberately clobbered caller-scratch/VFP registers. Covered: two load biases (0 and0x40000000), every stub/register/stack resume, equipped skip/original fallback, GC roots/capture/name/ICall gates, roster isolation, original mount, death restoration, current-visibility chase cadence, no unseen position reads, navigation hop gates/peak/landing, match/reset cleanup, independent bots/capacity, separate throttled HUD, exact guards/overlap/refusals/rollback, ELF program headers/load permissions, branch targets, and deterministic source reproduction with Zig0.13.0.

Reproduce with `CF_ORIGINAL_NATIVE=/path/to/original/libil2cpp.so CF_E3_ZIG=/path/to/zig-0.13.0 python -m unittest discover -s implementation/tests -p test_team_melee_e3.py -v`. Host dependencies: unicorn, pyelftools, capstone, keystone-engine. Phone does not require these or a compiler.

Complete APK rebuild/signing passed using an ephemeral verification-only key. Independently checked full ZIP CRCs, native hash and unchanged metadata/bundle hashes. Original known stale bundle ZIP CRC metadata repaired by established builder; bundle payload unchanged. No emulator, Android install or NavMesh/Animator simulation ran. These tests establish host mechanics only.

## Smallest phone test and rejection

Reuse `~/storage/shared/cfmobileoffline/cf.apk`, download only the five scripts/spec files, build a complete new signed APK with existing `~/cfmobileoffline-test.keystore` aliascfmobileoffline. See [Termux command](../../implementation/termux/README.md). Manually install the complete output; stop on signature conflict without uninstalling/deleting saves.

Use Shanxi/two-team/respawn, ideally join BL to see enemy GR bots. Look for the E3 label, ASSET0001, increasing EQUIP, knife-equipped GR characters, then CHASE/HOP increases with visible chasing and repeated vertical hops. Observe20–30s and at least one GR death/replacement. Compare BL originals. A label alone proves only TD HUD hook execution; EQUIP/CHASE/HOP plus corresponding video distinguish setup/action execution from visual success. Check target loss, restored death appearance, respawn, match exit/re-entry, ordinary scores and performance.

Report absent label, ASSET/ERR values, counters without matching visuals, crash/loading failure, knife mount/animation faults, stale hop/death state or performance regression. Do not stack more changes on a failed build. Preserve the original and known-good signed APK; return using a signing-compatible, data-preserving complete package. No uninstall or signing-key replacement is authorized.

