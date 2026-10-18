# Historic Termux patch observations — research notes only

This folder intentionally has **no APK injector or bot AI implementation** on `version3/implementation3`. The earlier script and patch JSON were removed from the current branch tip because the user wants findings and original recovered files only.

The prior experimental edits are preserved in `../../knowledge-system/vault/BOT_PATCH_NOTES.md`:

- At `grAI.Update` offset `0xCC961C`, the native fire-timing float changed `0.35 → 0.15`.
- At `grAI.NewDestination` offset `0xCC9D64`, the ARM32 `vmov.f32` radius changed `30 → 12`.
- Original native SHA-256: `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`.
- Existing two-constant patch native SHA-256: `fc459343673783a836536b1f03400d0f62a0bc2a16e3379407c7b2cb7b5eabcd`.

These parameter changes do **not** implement patrol memory, target intelligence, path-failure recovery or an adaptive decision loop.

The previous `jarsigner` workflow encountered a stale ZIP CRC for a large Unity asset; successful signature generation does not prove Android install compatibility. Preserve this as historical diagnostic knowledge only. Do not uninstall or overwrite an existing signed game to conduct an unapproved experiment.

For future source verification refer to `../../knowledge-system/evidence/manifests/MANIFEST.json`; actual modified-game experiments must use a separate explicitly authorized branch.
