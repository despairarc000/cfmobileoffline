# Version3 implementation workspace

This is Codex’s editable workspace, separate from immutable evidence. Do not modify `source-evidence/raw/` in place. When the technical plan identifies a file or binary to change, copy the original into the appropriate implementation area and record its source path, hash, build identity, and intended transformation.

The expected sequence is review and reverse engineering first, then `TECHNICAL_PLAN.md`, then working-copy implementation. `native/` is for native/IL2CPP integration tools and mapped copies. `termux/` is for the APK rebuild/sign/install workflow once a patch is authorized. `tests/` is for refusal checks, host-side validation, and reproducible package tests.

Do not claim an adaptive AI exists until a complete test APK has been exercised on the phone and the result is recorded. Keep camera, damage/death, movement, rotation, strafing, crouch, tracer, and bot-policy experiments independently identifiable.
