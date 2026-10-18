# Patches directory

Keep one record per native experiment. Each record must state the exact APK/native SHA-256, ABI, file offset/RVA, expected bytes, replacement bytes, meaning, rollback, and device result. Never add a patch solely because a disassembly guess sounds plausible. The current known parameter edits are documented in `BOT_PATCH_NOTES.md`; reusable Termux logic lives under `../implementation/termux/`.
