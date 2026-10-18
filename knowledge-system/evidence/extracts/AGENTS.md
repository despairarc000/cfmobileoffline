# Analysis directory

This directory contains curated, build-specific recovered outputs, not original C# source. Start with `grAI_definition.txt` for fields/methods, then `grAI_key_methods_arm.txt` for movement/action disassembly, and use `bot_classes.txt` for related combat, health, weapon, and animation classes. `AIBehaviour_definition.txt` is a separate sample/alternate implementation; do not assume it controls the live bots.

For raw IL2CPP recovery outputs and exact source hashes, see `../source-evidence/`. For conclusions and open questions, see `../knowledge-system/vault/`.

Read-only diagnostics are under `knowledge-system/evidence/diagnostics/` (including the relocated Frida movement tracer). They are research aids, **not native AI implementations**. No bot behavior-changing code belongs in Version 3.
