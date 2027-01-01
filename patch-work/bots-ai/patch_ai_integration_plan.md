# Bot Damage Root Causes, Guarded Patches, and Realistic AI Integration Plan

**Owner:** `bots-ai` (`d:\AI WORKSPACE\cfstuff\cfapk\patch-work\bots-ai\`)  
**Target Binary (Immutable Reference):** `lib\armeabi-v7a\libil2cpp.so`  
- SHA-256: `ED5B510562D576B4607790A5D8741920C3C08A256EFB223D95AC045C3455408E`  
- Metadata (`global-metadata.dat`): `CFC2B0DEBD688F23FF5731039808C17BCE6462F725314CAA823724136E4D6C36`  
- ABI / Machine: ARMv7-A A32 little-endian (`PT_LOAD[1]` RX file offset == RVA)

---

## 1. Exact Root Causes: "bots cant damage each other" (`bug1_bots_damage.json`)

Full ARM32 control-flow inspection across **TDM (`GRais`, `fdis`, `AIHP`)**, **FFA (`GR`, `grAI`, `grsethp`)**, and **Melee (`dai`, `AIHPs`)** isolated **11 discrete bugs** preventing bots from damaging one another:

### 1.1 Team Deathmatch (`GRais` / `fdis` / `AIHP`)
1. **0% Bot-vs-Bot Hit Chance (`GRais.kiddai` @ `0x00D19498..0x00D194AC`)**:
   - `GRais.kiddai` sets `r0 = 0`, `r1 = 1` (`0x00D1949C`: `e3a01001`) and calls `UnityEngine.Random.Range(int, int)` (`0x0041F964`). Because `Random.Range(0, 1)` is half-open `[0, 1)`, it **always returns `0`**. The following `cmp r0, #1; bne 0x00d19640` **always jumps past the damage block**, so `AIHP.hp` is never decremented and `AIHP.hit()` is never called.
   - **Patch (`tdm_kiddai_hit_chance`)**: Change `0x00D1949C` from `mov r1, #1` (`0110a0e3`) to `mov r1, #2` (`0210a0e3`) for a 50% hit chance matching `GRais.kidd`.
2. **Null-Player Abort Prevents Bot-vs-Bot Firing (`GRais.goji1` @ `0x00D190C4`)**:
   - `GRais.goji1` checks `this.player != null` at `0x00D190BC` and branches (`0x00D190C4`: `beq 0x00d19038`) to the early exit if `player == null`. Instructions `0x00D190C8..0x00D1912C` only read `player.transform.position` and immediately overwrite `[sp, #4]` with `this.transform.position` without using `player`, before entering the bot/player firing selector at `0x00D19130` (`this.fdis`). When the local player is absent or null, bots never enter `kii2` (`kiddai`).
   - **Patch (`tdm_goji1_null_player_bypass`)**: Change `0x00D190C4` to `beq 0x00d19130` (`1900000a`), bypassing the unused `player.transform` dereference while still landing at `0x00D19130` so `team-shot-guard` continues to guard stale sight flags.
3. **Null-Player Abort, Foot-Level Raycast, & Child-Collider Rejection (`fdis.CanSeePlayer1` @ `0x009FDA94`)**:
   - `0x009FDB38`: Early-aborts with `false` if `this.player == null` (`beq 0x009fdd48`), even though `this.player` is never read again when evaluating enemy bot candidate `s` (`r9`). **Patch (`tdm_fdis_null_player_bypass`)**: replace with `nop` (`0000a0e1`).
   - `0x009FDC40`: Builds the `Ray` from `zhu.transform.position` (`y = 0` feet) to `s.transform.position` (`y = 0` feet), causing ground seams, curbs, and NavMesh offsets to occlude LOS. **Patch (`tdm_fdis_ray_lift_y_site` + cave `0x00E3216C`)**: hook `mov r2, r7` to add `+1.1f` (`0x3F8CCCCD`) to `origin.y`, shifting the entire ray to chest height while preserving `dir = s - zhu`.
   - `0x009FDD34`: Calls `Object.op_Equality(hit.collider.gameObject, s)` (`0x0056FDA4`). If the ray hits any child hitbox collider (`aiges`, head/body collider, or attached weapon), `hit.collider.gameObject != s` and `CanSeePlayer1` returns `false`. **Patch (`tdm_fdis_parent_walk_site` + cave `0x00E32184`)**: when direct equality returns `0`, walk up to 8 `Transform.get_parent()` (`0x00423BFC`) ancestors comparing `t.gameObject == s` (`0x005701D4`, `0x0056FDA4`).

### 1.2 Free-For-All (`GR` / `grAI` / `grsethp`)
1. **Unpopulated `grAI.enemys` Roster (`GR.Start` @ `0x00D15E64`)**:
   - `grAI.add` (`0x00CC9848`) iterates `this.enemys` (`grAI+0x64`), skipping `index == this.id` (`+0x28`), to find rival FFA bots, and `GR.Start` sets `id = 0..N-1` while calling `GR.lists.Add(bot)` (`GR+0x18`). However, neither `GR.Start` nor `grAI.Start` writes `bot.enemys` (`+0x64`; zero `str [rX, #0x64]` instructions exist across `GR`/`grAI`), leaving `enemys` empty so FFA bots only chase `GR.i.pl` (the human player).
   - **Patch (`ffa_gr_populate_enemys_site` + cave `0x00E321E0`)**: Hook `GR.Start` (`0x00D15E64`, after `grAI.type` store) to assign `bot.enemys = GR.lists` whenever `bot.enemys == null` or `Count == 0`.
2. **Foot-Level Raycast & Child-Collider Rejection (`grAI.raw` @ `0x00CCA2F8`, `0x00CCA3F0`)**:
   - Like `fdis.CanSeePlayer1`, `grAI.raw` raycasts from foot height (`[sp, #0x20]`) and rejects child hitbox hits via direct `hit.collider.gameObject == target` equality (`0x00CCA3EC`).
   - **Patches**: `ffa_grai_raw_lift_y_site` (`+1.1f` Y origin lift at `0x00CCA2F8`, cave `0x00E32200`) and `ffa_grai_raw_parent_walk_site` (8-hop `Transform.get_parent()` ancestor match at `0x00CCA3F0`, cave `0x00E3221C`).
3. **Null Root `grsethp` Silent Abort (`grAI.kidd` @ `0x00CCAC80`)**:
   - When `this.zhu == 0` (bot-vs-bot target `sde`), `grAI.kidd` calls `sde.GetComponent<grsethp>()` (`0x00CCAC40`). If `grsethp` is placed on a child collider (matching `grsethp.Start` supporting `SphereCollider` head hitboxes and `fire.tus` hitting `hit.collider.gameObject`), root `sde.GetComponent<grsethp>()` returns `null` and `0x00CCAC84` aborts with zero damage.
   - **Patch (`ffa_grai_kidd_fallback_site` + cave `0x00E3227C`)**: If `sde.GetComponent<grsethp>()` is `null`, verify `stt.stts.sa == 8`, fetch `target_grAI = sde.GetComponent<grAI>()`, verify `over == 0 && hp >= 1`, apply damage directly via `grAI$$shp(target_grAI, this.dehp, 0, false)` (`0x00CCAF44`), and assign `target_grAI.enemy = this.gameObject` so attacked FFA bots retaliate.

### 1.3 Melee Bots (`dai` / `AIHPs`)
1. **Dead-Target Latch on `s16 == 0.0f` (`dai.zuse` @ `0x009F25BC`)**:
   - `dai.zuse` initializes `minDist` (`s16`) to `0.0f` and only checks `AIHPs.hp > 0.0f` on the `s16 != 0.0f` comparison branch (`0x009F2538`). When `s16 == 0.0f` (`i = 0` or after invalid candidates), `0x009F25BC` blindly latches `ta[i]` without checking `AIHPs.hp`, locking melee bots onto dead `ta[0]` bots.
   - **Patch (`melee_dai_zuse_hp_guard_site` + cave `0x00E322FC`)**: Guard the `s16 == 0.0f` branch with `ta[i].GetComponent<AIHPs>().hp > 0.0f`.
2. **Premature `NavMeshAgent` Freeze During Attack Windup (`dai.<gosai>d__29.MoveNext` @ `0x00CE72E4`)**:
   - `dai.killai` triggers `StartCoroutine("gosai")` at up to `Random.Range(2.0f, 8.0f)`, but `gosai` state 0 immediately sets `dai.run = 0` (`0x00CE72EC`), which causes `dai.Update` to disable `NavMeshAgent` (`enabled = false; speed = 0`) for the `0.8..1.0s` windup. State 1 then applies `-120.0f` HP damage only if `dist < 2.2f`, so bots freeze between `2.2m` and `8.0m` and swing at air indefinitely.
   - **Patch (`melee_dai_gosai_keep_moving`)**: Keep `dai.run = 1` at `0x00CE72E4` (`mov r0, #1`) so bots keep closing into contact range during the windup.

---

## 2. Side-Branch Ports & `HOLD` Caveats (`side_branch_ports.json`)

Proven side-branch fixes verified against `ED5B5105...` were consolidated and relocated from `0x01081xxx` into unclaimed, all-zero RX caves inside `PT_LOAD[1]` with exact external-branch and PC-relative literal relocation:

| Port ID | Source Branch | Original Hook Site(s) | Relocated RX Cave | Status / Notes |
|---|---|---|---|---|
| `ffa-marker-range` | `origin/work/ffa-marker-range-candidate-2026-12-31` | `0x00D15C64` (`GR.Start`), `0x00CEB128` (`grAI.oves`) | In-place (8B each) | `subs r1, r0, #1; movgt r1, r0` fixes exclusive upper bound. |
| `team-respawn-end-guard` | `origin/work/team-respawn-end-guard-2026-12-31` | `0x0059E6C8`, `0x0059E764` (`AIHP.s1`) | `0x00E2CE48` (`412B`) | Relocated GR (12B) + BL (400B) guard; checks `TD.kes==1`, `jm==0`, `jiess==0`, `qings==0`, `stt.sa==1`. |
| `team-death-gate` | `origin/work/team-death-gate-native-2026-12-31` | `0x00D18818` (`GRais.Updates`) | `0x00E32D10` (`412B`) | Relocated cadence-bypass death gate admitting defeated bots to movement stop. |
| `team-shot-guard` | `origin/work/team-shot-guard-native-2026-12-31` | `0x00D19130` (`GRais.goji1`) | `0x00E33384` (`380B`) | Suppresses stale shots when `fdis.pl==0 && fdis.se==0`; interoperates cleanly with Bug 1 `0x00D190C4 -> 0x00D19130`. |
| **`team-lethal-hit-ownership` (`c342c3e`)** | Historical side commit | — | **EXCLUDED (HOLD)** | **HOLD caveat:** Fails 12/12 `TD.kes` end-scope checks; superseded in research by `634f442` / `a9d7a33`. Not included in `side_branch_ports.json`. |

---

## 3. Immediate Native Behavior Improvements (`bug2_bots_behavior.json`)

While preserving full single-owner safety, `patches/bug2_bots_behavior.json` applies four low-risk immediate native improvements verified in `libil2cpp.so`:
1. **`beh_grai_roam_radius_12m` (`grAI.NewDestination` @ `0x00CC9D64`)**: Reduces random patrol sphere radius from `30.0f` (`0xeeb30a0e`) to `12.0f` (`0xeeb20a08`), keeping FFA bots in combat lanes instead of getting stuck against outer map bounds.
2. **`beh_grai_fire_cadence_fast` (`grAI.Update` @ `0x00CC961C`)**: Lowers `grAI` fire/re-evaluation period constant from `0.35f` (`0x3eb33333`) to `0.15f` (`0x3e19999a`) for tighter reaction cadence.
3. **`beh_dai_gosai_swing_cadence` (`dai.<gosai>d__29.MoveNext` @ `0x00CE7570..78`)**: Shortens melee swing recovery from `Random.Range(0.8f, 1.0f)` to `Random.Range(0.5f, 0.75f)`.
4. **`beh_dai_gosai_hit_reach` (`dai.<gosai>d__29.MoveNext` literal @ `0x00CE7778`)**: Widens melee strike threshold from `2.2f` (`0x400ccccd`) to `2.5f` (`0x40200000`) to eliminate near-miss stalls against moving targets.

---

## 4. Research Synthesis: Human-Like FPS Bot Architecture for CF Mobile ARM32

Synthesizing prior repository research (`ref_player_like_plan.md`, `ref_dynamic_personalities_v1.md`) with published FPS AI designs (Halo Infinite bot architecture [GDC 2022], Game AI Pro 3 Utility Considerations, Unreal EQS tactical positioning, CS:S `BotProfile.db`, BotPrize Turing-test FPS findings):

1. **Human Perception & Decaying Episodic Memory (vs. Omniscient Snap-Aim)**:
   - Require confirmed FOV + occlusion raycasts (`PCO_POS_FLAGS`) before engagement; suppress ghost shooting when stale (`team-shot-guard`).
   - Maintain a per-target episodic memory with bounded decay (`~4.0 s` inspect/search window), transitioning smoothly `ENGAGE -> SEARCH (last_known) -> ROAM/PATROL` instead of instant target forgetting or wall-tracking.
2. **Human Reaction Latency & Critically-Damped Spring / PD Aim**:
   - Humans exhibit `220–450 ms` acquisition/reaction latency (`pc_reaction_ready`) plus speed-limited angular slew with micro-overshoot and stance/recoil motor noise, rather than frame-1 `Transform.LookAt` snapping.
   - Drive physical body/weapon rotation (`jiaodu` / root yaw) every frame via bounded angular velocity (`deg/s`) + damped spring settling while decoupling Animator upper-body look weights (`checkTargetDirForMe`).
3. **Burst-Fire, Counter-Strafing & Cover Discipline**:
   - Replace constant full-auto (`goji1` / `kii1` / `kii2`) with distance-gated burst lengths, reload-under-cover (`hp` / `amme` thresholds), and lateral micro-strafing (`REPOSITION` / `FLANK` / `RETREAT`) sampled from reachable `NavMesh.CalculatePath(PathComplete)` candidates.
4. **Dynamic Utility Scoring + Squad Blackboard (Non-Uniform Personalities)**:
   - Use 7 continuous per-bot traits (`aggression`, `patience`, `caution`, `adaptability`, `teamwork`, `precision`, `curiosity`) + hysteresis/boredom decay (`DynamicBot`) so bots switch smoothly between `HOLD`, `PUSH`, `FLANK`, `REPOSITION`, `SEARCH`, `RETREAT`, and `RELOAD`.
   - Coordinate squads via an **allied-intention-only blackboard** (`SquadBrain`: staggered priority rotation + spatial reservation penalty) without leaking hidden enemy positions.
5. **Android ARM32 Budget**:
   - Run full visibility/LOS sensing at `5–10 Hz` (staggered across bots by `id % N`), tactical destination/utility scoring at `~1 Hz`, and continuous motor yaw smoothing every frame, keeping total Phase 4 policy overhead well within mobile frame budgets (standalone `libphase4.so` `.text = 14,968 B`, zero heap allocation, max observed stack `792 B`).

---

## 5. Concrete Phase 4 ARM32-Callable Integration Roadmap (`p4_call_v1`)

`ref_phase4_callable.md` and `ref_phase4_abi.h` define an already-compiled, relocation-free PIC C11 ARMv7 library exporting **`p4_call_v1`** (`.text = 14,968 B`, zero `.data`/`.bss`, verified under Unicorn A32 at dual load biases):

### 5.1 Fixed Binary Memory Contract (ARM32 `P4_ABI_VERSION = 1`)
- **Request / Response**: `p4_request` (`184 B`) -> `p4_response` (`176 B`), `P4_LAYOUT_WORDS = 18`.
- **Per-Bot Caller-Owned Arena (`3,392 B`, 8-byte aligned, freshly zeroed at match start)**:
  - `pc_policy`: `2,728 B` (episodic memory `PC_MEMORY_CAP=16`, known tracks `PC_TRACK_CAP=16`, failures `PC_FAILURE_CAP=32`, cooldowns)
  - `pc_port`: `168 B` (lease owner `pc_scope`, `pc_phase`, monotonic `progress_at`, `stop_count`)
  - `pco_bridge`: `496 B` (canonical observation validation, route cache `PC_ROUTE_CAP=8`)
- **Observation Wire (`PCO_WIRE_BYTES = 112 B`)**:
  - Header: `magic=0x314F4350`, `version=1`, `size=112`, `kind`, `flags` (`PCO_COMPLETE|PCO_RAY|PCO_EXACT_LIFE|PCO_ORIGIN|PCO_POSITIVE|PCO_CUE`), quantized millimeter position (`+-10^7 mm`), observer `pc_scope` (`scene, round, slot, birth, epoch`), target `pc_track`.

### 5.2 Runtime Integration Steps (Single-Owner Architecture)
1. **Per-Bot Slot Pool & Helper `.so` Loader**:
   - Load freestanding `libp4policy.so` via `dlopen` / `dlsym("p4_call_v1")` (or embed `.text` directly in a dedicated RX cave page if extending `PT_LOAD`) and maintain a fixed-size C array of `MAX_BOTS * 3,392 B` arenas keyed by `(scene, round, bot_slot, birth_counter, epoch)`.
2. **Scoped Adapter Hooks & Single State-Ownership Rules**:
   - Enforce `TEAM_STATE_OWNERSHIP`: only one controller owns `NavMeshAgent.SetDestination`, `GRais.state`/`goji1` firing, and `Animator` locomotion per bot tick.
   - **Pre-decision Ingress (`GRais.Updates` @ `0x00D187B0` / `grAI.Update` @ `0x00CC90F0`)**: Construct the `112 B` little-endian `PCO` wire record from `fdis.CanSeePlayer1` / `grAI.raw` raycast results + active `TD`/`GR` round flags (`TD.kes == 0`, `TD.jm == 0`, `AIHP.hp > 0`), sample reachable NavMesh tactical anchors (`pco_route_view`, `PCO_ROUTE_TTL_MS = 500`), and invoke `p4_call_v1(P4_STEP, ...)`.
   - **Motor Order Execution (`TEAM_NAVIGATION_MOTOR_ORDER`)**: Translate `pco_step_result.offer` (`PC_IDLE`, `PC_NOTICE`, `PC_RESPOND`, `PC_WATCH`, `PC_INSPECT`, `PC_ROAM`, `PC_RECOVER`, `PC_OBSERVE`) into a single destination write, reaction-gated fire permit (`P4_REACTION`), and smooth yaw slew; suppress stock `GRais`/`grAI` random roaming when an active `pc_port` lease is held.
   - **Lifecycle Receipts & Fallbacks**: Emit `P4_PORT_RECEIPT` (`PC_ACK`, `PC_PROGRESS`, `PC_DONE`, `PC_FAILED`, `PC_RELEASED`) as NavMesh/combat transitions settle, call `P4_TARGET_RETIRE` on bot death (`AIHP.hp <= 0` / `over != 0`), and fall back to stock `P4_STOCK` whenever `p4_call_v1` returns `PC_STOCK` or scope mismatch.
3. **Verification Gate**:
   - Validate on-device with fixed seed matches across 2/4/8 bots measuring: engagement latency (`220–450 ms`), zero ghost shots (`pl==0 && se==0`), zero corpse locks, stuck seconds, and ARM32 per-frame time before shipping beyond research.
