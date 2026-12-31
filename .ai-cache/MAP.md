# CrossFire Mobile Offline

## Start with the play mode

Read [the branch rules](../AGENTS.md), [project overview](../README.md) and [intended bot behavior](../IDEA_PLAN.md). The goal is to improve an existing offline Unity build. Keep main for documentation and shared evidence. Put implementation work on a separate approach branch.

## Find evidence

- [Knowledge system](../knowledge-system/README.md) and [routes](../knowledge-system/icm/ROUTES.json) describe how to find and qualify evidence.
- [Native project contract](../knowledge-system/NATIVE_IL2CPP_PROJECT_CONTRACT.md) and [Android test workflow](../knowledge-system/vault/TERMUX_APK_UPDATE_WORKFLOW.md) cover build identity and verification. Compare the native library, metadata and Unity data separately.
- [Earlier bot experiment](../knowledge-system/vault/BOT_PATCH_NOTES.md) covers historical grAI tuning. Confirm the mode’s controller before reusing those findings.
- [December 2026 gameplay study](diary/0001.md) records the Softonic build, temporary item edit and synthetic firing tests. Live Android validation is open.

## Historical research outside main

The archived Version 3 [manifest](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/evidence/manifests/MANIFEST.json), [mode routing](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/findings/OFFLINE_AI_CONTROLLER_ROUTING.md) and [team behaviors](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/findings/TEAM_BOT_BEHAVIOR.md) distinguish team respawn from other modes. The [E3 packaging record](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/experiments/TEAM_MELEE_CHASE_E3_PACKAGE.json) explicitly leaves phone testing open. These links pin one research snapshot. Check build identity and current evidence before applying its conclusions.