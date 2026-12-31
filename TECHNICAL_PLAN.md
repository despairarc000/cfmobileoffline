# Isolated player touch lifecycle source revision

User symptom: a second simultaneous touch interrupts movement. In the baseline QA model, an unqualified delayed disable can cancel a fresh hold, even if qualified pointer events are handled correctly. The ordinary Down/Drag/EndDrag model cannot tell whether Android dispatched both contacts in the user's match.

1. Keep the old comparator and original game unchanged; anchor the comparison to `knowledge-system/evidence/diagnostics/PLAYER_POINTER_OWNERSHIP_CONTRACT_2026-12-31.md` from main b646772d8004bd74cb5d9bfddc9b1895f3adb25e.
2. Add a small authored, host-only lifecycle adapter, with origin-qualified close / reopen / scene invalidation. Reject stale calls before mutation and preserve valid unrelated and later work. State what source guarantees are assumed. Keep contact-up semantics separate from Unity's press/drag transfer.
3. Test against the actual old comparator and directly replay the old compiled-in fixture suite via a synchronous test harness. Exercise adversarial stale operations, fresh positive controls, and split press/drag versus true contact termination.
4. Publish the reproducer, exact command, observed results and limits. A verified distinguishing active HUD/receiver observation remains the next Android gate; no package is eligible here.
