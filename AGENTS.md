# CrossFire Mobile Offline — agent entry point

Read `IDEA_PLAN.md` before making architectural changes. Keep `main` clean and implementation-independent: it contains the project contract, research conventions, and workspace scaffolding, not APKs, recovered proprietary payloads, private keystores, or version-specific native patches.

Build-specific reverse-engineering work belongs on a versioned implementation branch such as `version3/implementation3`. Keep recovered metadata, disassembly, patch specifications, tests, and device results together there. Distinguish confirmed static evidence, user observations, runtime measurements, inferred behavior, and proposed changes.

Do not claim that an APK patch adds a behavior unless it has been tested on the target build. Do not force a patch when expected bytes do not match. Prefer additive, reversible changes that reuse the original Unity movement, animation, firing, camera, and health systems.
