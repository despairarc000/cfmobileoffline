# Reserved implementation folder — **no running bot AI**

This branch is currently a research archive only, matching `main`.

**No adaptive bot controller has been implemented in this branch.** There is no native policy bridge, standalone personality module, behavior tree, Unity source project, or tested gameplay integration here.

The previous legacy Termux APK writer and configuration were removed to avoid mistaking a constant patch for artificial intelligence. Keep its exact original/patched offsets and hashes as research in `../patches/BOT_PATCH_NOTES.md` and `../knowledge-system/vault/NATIVE_POLICY_SLICE.md`.

The earlier read-only Frida movement trace was moved to `../analysis/diagnostics/frida_trace_grai_movement.js`. It is diagnostic only, not a functional AI module; no device-side trace is proven.

Go to `../source-evidence/` for original recovered inputs and hashes, `../analysis/` for disassembly, and `../knowledge-system/vault/` for findings and proposed architectures.

Only a newly authorized implementation branch may introduce actual bot behavior code.
