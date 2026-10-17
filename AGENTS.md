# cfmobileoffline — working rules for development agents

## First-read route (required)
1. Read this root \`AGENTS.md\`.
2. Read \`knowledge/CURRENT_STATE.md\`, then \`knowledge/INDEX.md\`.
3. Select the smallest relevant topic in \`knowledge/ROUTES.json\`; use \`python3 tools/context_router.py navigation\` (or another supported topic) to list the files to read.
4. Consult source-linked evidence *before* making claims or binary changes; distinguish verified disassembly, an inference, a tested Python prototype, and confirmed on-device gameplay.

## Current priorities
1. Maintain a small, Git-native knowledge system with versioned evidence and a navigable function graph.
2. Validate and improve *navigation behavior* before coupling combat personalities to native movement. Protect the game's existing NavMeshAgent and command ownership.
3. Integrate mixed, individually different bot traits only after the relevant live \`grAI\` movement, aim and fire ownership is established.
4. All user-facing Android steps must be **Termux commands**, with no new ~1 GB download while the user's \`cf.apk\` exists locally.

## Safety / IP boundaries
- Do **not** commit proprietary APKs, \`.so\`/DLL/native game binaries, assets, generated IL2CPP headers/metadata dumps, decryption keys, keystores or login tokens. The historical removal of \`analysis/il2cpp.h\` and \`analysis/script.json\` from current branch heads does not remove them from old commits.
- Work with minimal snippets and non-sensitive summaries or existing reviewed extracts. Local-only processing of the original APK is permitted; preserve it and verify native fingerprints before any patch.
- Do not bypass file hashes or expected-byte guards. A patched archive is not proof that an Android game behaves as expected.
- Read-only Frida logging requires an authorized compatible device; don't assume it's installed or usable.
- Do not turn a desktop Python prototype into a falsely claimed Android integration.

## Self-maintaining context (ICM-inspired but Git-native)
Whenever a meaningful change affects architecture, current status, or evidence:
- Update \`knowledge/CURRENT_STATE.md\` with completed/pending/blocked items.
- Add/adjust evidence in \`knowledge/NAVIGATION.md\` (or appropriate topic) and grounded edges in \`knowledge/GRAPH.json\`, with evidence and confidence labels.
- Update \`knowledge/INDEX.md\` and \`knowledge/ROUTES.json\` when a new topic/file should be discoverable.
- Add an \`AGENTS.md\` inside a significant new folder when the rules for that folder need clarification; **do not** create a copy in every tiny directory.
- Remove outdated claims rather than accumulating contradictory "latest" notes.
- Run \`python3 -m unittest discover -s tests -v\` and \`python3 tools/context_router.py --validate\` before proposing a merge. If CI/device validation unavailable, say so explicitly.

## Branches and release honesty
- \`main\` is currently the small static baseline, **not** the advanced AI integration.
- Develop in a feature branch, open a draft PR, keep main and the user's local APK intact.
- Unit-test results are for Python model behavior only. Actual Android bot navigation, LOS, aim and action scheduling require native instrumentation and user-device evidence.
