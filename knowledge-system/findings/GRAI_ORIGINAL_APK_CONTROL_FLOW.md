# grAI control ownership from the verified original APK

Date: 2026-10-18. Owner: Codex, version3/implementation3. Scope: confirmed-static native and serialized-asset analysis, plus separately labeled host execution. No Android runtime observation is claimed.

## Input identity

Downloaded Drive file `1GrWS-oaGqfYeXegIfpntODVyDsmr9UBR`, CrossFire_Mobile_Offline_9.99_.apk. Actual size is **1,062,994,494 bytes**, correcting the earlier manifest count. SHA-256 matches the recorded original: `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`.

The extracted native library matches `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`; global-metadata.dat matches `cfc2b0debd688f23ff5731039808c17bce6462f725314caa823724136e4d6c36`. ELF32 ARM EABI flags identify soft-float ABI. The bundle identifies Unity `2020.3.12f1c1`; metadata version is 27. AndroidManifest identifies package `com.gz.cfm`, version `9.99`, minimum SDK 19, target SDK 29. Native/metadata inputs and APK were preserved read-only locally; no vendor payload is added to Git.

Provenance for the claims below is the matched native bytes, matched metadata/dump, and successfully decoded asset ranges in this exact APK. [Receipt](../experiments/GRAI_RECOVERY_E1_EVIDENCE.json) records hashes, sites, strings, serialized identities and host results.

## Claim records

| Claim | Confidence / label | Provenance and reasoning | Boundary | Falsifier / next test |
|---|---|---|---|---|
| Update already checks pathPending, remainingDistance, stoppingDistance, hasPath and velocity. | High, confirmed-static | 0xCC94CC, 0xCC94F0, 0xCC9514, 0xCC9580, 0xCC95A8, decoded from the verified ELF and joined to metadata. | Getter presence does not prove adequate recovery. | Matched phone observations of stopped and moving bots. |
| The hasPath/velocity checks are behind the arrival-distance gate. A non-arrived stationary bot can bypass both. | High, confirmed-static; corroborated by host ARM execution | At 0xCC9524, bytes `0e00009a` branch to 0xCC9564 only when remainingDistance <= stoppingDistance. Otherwise run=true, direction animation from pathEndPosition, then skip to 0xCC9668. Eight original-instruction scenarios replay this distinction. | Mocked Unity values establish branch reachability, not frequency of real stalls or NavMesh behavior. | Phone baseline with a stationary bot still short of its destination; compare recovery candidate. |
| Positive infinity remainingDistance follows the non-arrival path in this code. | High, host control-flow result / confirmed-static semantics | Original ARM replay with infinity returns no hasPath/velocity/retry calls. | Unknown distance may have several legitimate causes; not itself a live defect. | Correlate pending/path/progress on the target device. |
| Update physically turns toward an accepted combat target. | High, confirmed-static | Transform.LookAt(Vector3) at 0xCC97CC after raw succeeds. Target x/z are combined with the bot's current y, then kd runs. | It cannot acquire a target rejected by the prior facing/LOS gate; physical muzzle alignment still needs observation. | Compare body/muzzle/target facing during a phone match. |
| The historical 0.35 literal is a running-effect timer, not firing cooldown. | High for branch context, confirmed-static; effect role inferred | Literal 0xCC961C=`3333b33e` is loaded at 0xCC92C0 only in the run=true branch. It updates +0x58, instantiates a random global prefab, and destroys it after 0.5 s. Actual shooting cadence waits on iteme's fire-interval field. | Exact spawned prefab's audio/visual role is not asserted. | Trace/observe effect cadence separately; do not describe 0.35->0.15 as faster firing. |
| kii1 is the shot/cooldown coroutine. | High, confirmed-static | MoveNext 0xCEAACC: se=true, amme--, Animator trigger `ki`, weapon audio, kidd(), effect active, WaitForSeconds(iteme.+0xC), then se=false. kd's resolved string is `kii1`. | Not proof of real hit rate or complete weapon behavior. | Observe shots, ammo, reload and damage in the matched game. |
| rell is reload. | High, confirmed-static | MoveNext 0xCEB364: ammee=false and se=true, Animator `rel`=true, reload audio, wait 2.8 s; then rel=false, ammo from iteme.+0x1C, se=false, ammee=true. kd resolves `rell`. | Coroutine suspension timing and gameplay effects remain unobserved on-device. | Compare one complete reload and resumed firing. |
| oves is death/respawn, not a wander action. | High, confirmed-static | hp<1/over gate at 0xCC9440 starts `oves`; MoveNext 0xCEAD70 disables agent, applies jiaodu death response, waits 3 s, clears targeting, relocates to a root spawn, waits 0.1 s, enables agent, resets hp=100/over=false/collider. | Death side effects and serialized spawn validity still require a phone test. | One death/respawn followed by normal movement and combat. |
| jiaodu.ove forwards to checkTargetDirForMe. | High, confirmed-static | 0xCD1754 contains `ffffffea`, an ARM branch to 0xCD1758. Its body and setAnim use animation state `over`, bool `over`, and float `overs`; no physical rotation setter appears there. | Update already has LookAt; this is not evidence that rotation is absent. | Observe death animation/body transform separately. |
| GR scene managers reference grAI character prefabs. | High, confirmed-static | 25 grAI components in sharedassets3.assets, script pointer to globalgamemanagers.assets MonoScript 231. Thirty-seven decoded GR manager records reference these character GameObjects. | Serialized reachability is stronger than class presence, but still not a live instance trace in every mode. | Test the selected offline GR mode; do not assume other controllers share this behavior. |
| All 25 examined grAI prefab agents use stoppingDistance=0 and autoRepath=true; root motion is disabled. | High, confirmed-static serialized values | Agent and Animator on each grAI GameObject; agent mask AllAreas, height about 1.85, radius about 0.4. Initial speeds 3.5/5 and angular speeds 120/500 vary; Update overrides speed to 6.5/0 from run. | Serialized values may be changed by other runtime code; zero stopping distance alone is not a proved gameplay bug. | Measure actual progress/arrival and any runtime configuration changes. |

## State and command ownership

| State / command | Mapped owner | Consequence for E1 |
|---|---|---|
| run +0x14; agent.speed; Animator run | Update | Preserve original running/animation path. |
| dao +0x15; nextfire +0x18 | Update's per-bot wander-wait scheduler | E1 extends this scheduler before arrival; these are not gun cadence fields. |
| act +0x24, zhu +0x54, sde +0x40 | add/Update target selection and validity; death clears flags | E1 excludes act=true rather than issuing a competing combat destination. |
| se +0x25 | kii1/rell shot and reload gating | Exclude while true. |
| ammee +0x3C | constructor/rell reload-ready gate | Exclude while false. |
| over +0x26, hp +0x44, agent enabled, spawn transform | Update/oves/grsethp damage path | Original death gate remains before the E1 hook. No new teleport path. |
| enemy +0x60, was +0x55, tou +0x27 | Damage receiver and death response | Do not reinterpret these as free visibility/memory data. |
| physical facing | Update LookAt after raw | Preserve. |
| sample and destination submission | NewDestination | Reuse; a newly sampled point is not guaranteed to have a complete route. |

The timer-field ownership above is based on the mapped controller/coroutine bodies, not a claim that every external reference to a public field has been exhaustively eliminated. No new persistent state is introduced; phone transition tests remain necessary.

## String provenance

For v27 string usages, follow the native PC-relative GOT reference to a slot containing an encoded string token; the literal index is `(token & 0x1fffffff) >> 1`, then consult metadata's string literal record/data tables. Examples: kii1 token 0xA0002B01/index 5504; rell 0xA0002E63/index 5937; oves 0xA0002DB5/index 5850. This resolves the actual native StartCoroutine targets rather than guessing from factory names.

## Asset-reading limits

The original data.unity3d payload SHA-256 is `3b6c075214542e7f7b2cd80beaf6f044bccd13d97f749ea30265bbec2a079530`. Its stored ZIP CRC says bdcc3e03, while the actual payload CRC is 57863c9a. The original ZIP remains unchanged. Raw stored-payload inspection avoids silently treating a failed CRC check as successful verification.

Standard LZ4 decoding rejects 2,186 of 17,388 bundle blocks. Cause is undetermined; this is not a claim that a CRC correction repairs those blocks or that the game cannot load them. Only serialized ranges whose required blocks decoded successfully were inspected; failed ranges were not zero-filled or used as evidence. Sharedassets3.assets and the cited prefabs/controller decode successfully. Unity AnimatorOverrideController 8147 links controller 7437 (`TDnan`), whose string table includes run, runs, ki, rel, hit, over and overs, consistent with the native calls.

## Next falsifiable action

The E1 candidate is a **narrow laboratory experiment**, supported by the native branch evidence and host controls. Its architecture remains proposed until a matched device test passes. See [decision](../decisions/GRAI_RECOVERY_E1.md) and [results/phone protocol](../experiments/GRAI_RECOVERY_E1_RESULTS.md). A new signed APK and host tests do not establish the project's in-game adaptive-bot milestone.
