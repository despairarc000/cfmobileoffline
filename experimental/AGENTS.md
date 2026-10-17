# Experimental Python policies
This folder is **not** injected into the CrossFire Unity/IL2CPP APK. Code here is a portable, deterministic specification for eventual native integration.

- One independent policy/NavigationGuard instance per bot; never share hidden opponents, random streams, or failed-goal memory globally.
- Host must obtain actual physics visibility, team/death state, NavMesh reachable/complete paths, remaining distance, path pending, and command acceptance. Test mocks cannot supply real game evidence.
- Maintain field-of-view and line-of-sight gating, reaction delays, imperfect aim, and hard no-fire conditions for occluded targets.
- Never add a second movement/fire owner or bypass normal game damage calculation.
- Model navigation pending, intentionally stopped, arrived, invalid and stuck distinctly. The host alone may call SetDestination, and it must not spam it.
- Whenever behavior changes, add a deterministic unittest in \`tests/\`, update the source-linked \`knowledge/NAVIGATION.md\` or related topic and adjust the checkpoint.
- Do not import or commit proprietary game binaries, APKs, large decompilation dumps or keys here.
