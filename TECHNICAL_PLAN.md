# Host-only pass-through diagnostic feasibility

## Question
Can a separately assembled original synthetic ARM32 observer do one bounded non-secret logging attempt and resume a stock entry-frame contract while preserving all represented behavior? This is an isolated test of an ABI design, not a gameplay repair or Android integration.

## Evidence and design
- Prior original-method ideal observer replay evaluated 2,844 pairs; no divergence under its modeled boundaries. It did not execute an observer payload.
- Historical local experiments used a guarded native extension but lacked Android acceptance. Their update-intercept fallback does not establish exact preservation.
- Read-only exact-build dynamic-table audit established the existing standard Android native logging dependency and a matching imported function relocation. That establishes a candidate diagnostic channel, not a live call, permission to retrieve logs, or loader compatibility.

Implement a synthetic standalone ARM32 assembly fixture using exclusively synthetic addresses, no game files, no game payload. Model the decoded original entry-frame semantics independently. Compare the noninstrumented synthetic baseline against actual assembled observer instructions in a host ARM emulator. Preserve modeled GPR/VFP/FPSCR/status, stack alignment and original continuation. Private one-shot state saturates at the claimed marker; an atomic claim attempt is bounded, reentry cannot duplicate the log, and failure cannot block normal forward. Call only an intentionally clobbering mocked logger with constant non-secret tag and message.

Cross product: two synthetic load biases, separate D16/D32 save variants, register and stack seeds, all initial NZCV combinations plus Q/GE controls, floating status controls, empty/claimed/other nonzero marker state and ordinary/error/reentrant/forced reservation failure cases. Require matching resume/final snapshots, expected marker and log counts, original stack-frame writes and bounded scratch writes with canaries.

## Stop gate
No actual game addresses/bytes or patch binary, no APK, no device, no remote game interaction. Do not label a synthetic host test as an original Android result. Any future owner-local diagnostic requires a separately reviewed real linked wrapper, full ELF/page geometry and unwind behavior, logging ABI, permission to retrieve a filtered local log, signing-compatible rollback, and no protection changes. Positive output proves an entry was invoked, not mode, bot identity or gameplay improvement.
