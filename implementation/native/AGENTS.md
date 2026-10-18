# Native implementation area

This directory is for Codex’s eventual IL2CPP/ARM32 integration after the technical plan identifies a bounded target. Begin by mapping the method, call sites, object fields, ABI, and Unity API relationships from `source-evidence/raw/` and the evidence extracts.

When creating an editable native copy or patch, record the original hash, file offset/RVA, expected bytes, replacement or injected region, register/stack assumptions, rollback, and device test. The read-only movement tracer under `knowledge-system/evidence/diagnostics/` is a diagnostic aid, not proof of runtime behavior.
