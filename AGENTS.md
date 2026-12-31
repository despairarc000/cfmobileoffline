# Closed-loop host bot reference branch
Branch: work/closed-loop-host-bot-2026-12-31
Owner: Dot's single-actor host research lane; the project owner retains product decisions.

Read IDEA_PLAN.md, knowledge-system/README.md, knowledge-system/icm/ROUTES.json, the scoped AGENTS.md files, and TECHNICAL_PLAN.md before work. Review the existing original-game studies and previous experiments before making changes.

This branch starts from the main documentation/knowledge baseline `bb316bc3d22ad399a2500f7cca6619a8ec2b24ed`. It owns only an original deterministic host reference policy, virtual fixtures, tests, and test receipts. The inherited knowledge-system files and original-game evidence are read-only in this approach. Maintain explicit distinctions between static inspection, archived instruction replay, synthetic host fixture, and device observations. Test with Python's standard library and verify the exact branch output before reporting.

Allowed outputs: the authored technical plan, implementation/ original host model, fixture scenarios, tests, and receipts. No native integration or conversion instructions, actual game binary, APK, assets, phone/emulator/ADB activity, network services, credentials, or paid CI. Do not download original game data or change existing implementation branches. Do not run gameplay automation against real game files. Main stays the documentation/recovery baseline. No merging or force updates.

Future work: review evidence first; change the plan only when evidence justifies a different design; implement and verify original host behavior; record limitations and exact reproduction; seek separately authorized scope before any game-side work.
