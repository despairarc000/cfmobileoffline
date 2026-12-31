# CrossFire Mobile Offline

## Start with the current status

- [Six reported issues and current evidence](../CURRENT_STATE.md) links the three development checkpoints, owner observations, implementation pins and open Android checks. The [Wave 3 checkpoint](../knowledge-system/vault/GAMEPLAY_DEVELOPMENT_WAVE_3_2026-12-31.md) keeps the separate respawn package on hold. Use a normal-speed control for movement comparisons.
- [Advanced bot lineage](../knowledge-system/vault/ADVANCED_BOT_POLICY_LINEAGE_2026-12-31.md) distinguishes the Python prototype, previous ARM32 checks, actor ownership and the [C cooldown fix](https://github.com/despairarc000/cfmobileoffline/blob/098e592e8e4ab6664f81871a4005eaf21cd8c837/implementation/README.md). The [ARM32 route replay](https://github.com/despairarc000/cfmobileoffline/blob/f16418e7127385146c98646ecc495ee06f7d8017/implementation/README.md#arm32-route-replay) compares 18,824 steps per version with native results and checks stale events on the same living bot. The original game’s [motion and callback identity](../knowledge-system/vault/TEAM_MOTION_OBSERVATION_RECEIPT_2026-12-31.md) require separate live evidence.
- [Movement test course](https://github.com/despairarc000/cfmobileoffline/blob/c6190f63d845424a019b5d08873b236b83ed55a2/implementation/README.md) records actual body positions in Godot. The 144 runs compare the original four-second timeout and a bounded progress extension, including late releases, urgent interruptions, walls and detours. Android movement remains open.
- [Offline motion checker](https://github.com/despairarc000/cfmobileoffline/blob/f961e7cecf0256399061a463632208a05ffe7900/implementation/README.md) measures visible subject motion against two scenery references in an existing clip. Use the [single-match card](../knowledge-system/vault/OWNER_SINGLE_MATCH_OBSERVATION_CARD_2026-12-31.md) without a recording. Neither establishes hidden commands.

## Find a system or trace a match

- [App hierarchy](../knowledge-system/vault/APP_SYSTEM_HIERARCHY_2026-12-31.md) covers both original game assemblies. Use the 14-system index and 95 responsibility groups for menu, inventory, player input, weapon, AI, lifecycle, HUD or rendering questions. Follow the linked declarations or one of the eight event paths. The groups are analytical and the calls are static.
- [Death and round transitions](../knowledge-system/vault/TEAM_BOT_DEATH_SYSTEM_2026-12-31.md) separates lethal HP, score, movement stop, retirement and the next spawn. [Dynamic bot design review](../knowledge-system/vault/TEAM_BOT_DYNAMIC_DESIGN_REVIEW_2026-12-31.md) covers proposals and model tests.
- [Owner library layout](../knowledge-system/vault/OWNER_ELF_LAYOUT_2026-12-31.md) records native layout checks and remaining uncertainty.

## Start with the play mode

Read [the branch rules](../AGENTS.md), [project overview](../README.md) and [intended bot behavior](../IDEA_PLAN.md). The goal is to improve an existing offline Unity build. Keep main for documentation and shared evidence. Put implementation work on a separate approach branch.

## Current team bot evidence

- [Original controller map](../knowledge-system/vault/ORIGINAL_BOT_ARCHITECTURE_2026-12-31.md) distinguishes modes and lifecycle owners. Start here for a new mode.
- [Team behavior](../knowledge-system/vault/TEAM_BOT_BEHAVIOR_2026-12-31.md) resolves the state and action rules left open in the controller map. Compare target loss at a waypoint with loss during travel and swap sides.
- [Fixture and scene inventory](../knowledge-system/vault/TEAM_BOT_EVIDENCE_2026-12-31.md) separates original ARM replay from geometric predictions and the [earlier models](../knowledge-system/vault/TEAM_BOT_MODEL_RECEIPTS_2026-12-31.md).
- [Control receipt](../knowledge-system/vault/LOCAL_PACKAGING_CONTROL_2026-12-31.md) distinguishes the owner’s signed match report from the earlier unsigned receipt. The signed build and match behavior still lack independent verification.

## Maps and proposed team decisions

- [Original map architecture](../knowledge-system/vault/ORIGINAL_MAP_ARCHITECTURE_2026-12-31.md) distinguishes the owner's archive from the separate Softonic scene inventory. Do not assume that a menu label identifies an internal level or that a patrol marker establishes a valid route.
- [Team design study](diary/0001.md#2026-12-31--player-like-decisions-after-losing-sight) compares the historical [base policy](https://github.com/despairarc000/cfmobileoffline/blob/f17a878c57166f90724e1703099e5784933d0441/experimental/player_like_bot.py) and [squad prototype](https://github.com/despairarc000/cfmobileoffline/blob/f17a878c57166f90724e1703099e5784933d0441/experimental/dynamic_squad.py) with a proposed loss-of-sight decision. Read the new timing and feedback cases before reusing either Python model. No change to gameplay or the technical plan.

## Find evidence

- [Knowledge system](../knowledge-system/README.md) and [routes](../knowledge-system/icm/ROUTES.json) describe how to find and qualify evidence.
- [Native project contract](../knowledge-system/NATIVE_IL2CPP_PROJECT_CONTRACT.md) and [Android test workflow](../knowledge-system/vault/TERMUX_APK_UPDATE_WORKFLOW.md) cover build identity and verification. Compare the native library, metadata and Unity data separately.
- [Earlier bot experiment](../knowledge-system/vault/BOT_PATCH_NOTES.md) covers historical grAI tuning. Confirm the mode’s controller before reusing those findings.
- [December 2026 gameplay study](diary/0001.md) records the Softonic build, temporary item edit and synthetic firing tests. The owner’s later control uses a different APK and Unity bundle with the same recorded native and metadata hashes.

## Historical research outside main

The archived Version 3 [manifest](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/evidence/manifests/MANIFEST.json), [mode routing](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/findings/OFFLINE_AI_CONTROLLER_ROUTING.md) and [team behaviors](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/findings/TEAM_BOT_BEHAVIOR.md) distinguish team respawn from other modes. The [E3 packaging record](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/experiments/TEAM_MELEE_CHASE_E3_PACKAGE.json) explicitly leaves phone testing open. These links pin one research snapshot. Check build identity and current evidence before applying its conclusions.