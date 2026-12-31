# Two independently owned bots: actor identity at the Phase 4 callable boundary

**What changes for the project:** a late or misrouted callback from bot A can no longer end bot B, return B to stock operation, or settle B's movement command just because both bots acquired local claim number 1. This is a fix to **our authored adaptive-bot component**, not a fix to the original game and not a report from a match.

## Why it failed

Every independent port starts allocating its own claim and offer counters. Equal counters are expected, including on the first claim of a new bot. The observation bridge already compared the actor scope on incoming evidence, but the separate lifecycle/action entry points did not always do so. For example, initialize two different actors normally, then send the first policy and the second port to the public end operation. The old version marks the first policy non-live and the second port dead. Sending the correct token for B to B's port with A as the policy could also consume B's command and update A's local bookkeeping. The tests deliberately present that wiring mistake; they do not measure its frequency.

The candidate requires the full scene, round, slot, birth and controller epoch **and** matching local claim for current authority. A delayed receipt instead matches the original offer's actor plus claim and exact token, not the port's *new* current owner: this matters when the old actor's command still needs to finish after death/rebinding. The port's independent settlement endpoint is unchanged. End returns value zero for a rejected/no-op request rather than unconditional success. The ordinary exported function name, version, request/response layout and available operations are unchanged; the internal C end helper now returns a boolean. No behavior scores, movement paths, original game components, assets or APK are changed.

## Executable evidence

| Same test inputs | Archived callable at `db49695` | Candidate |
|---|---:|---:|
| Incorrectly paired histories that violate at least one invariant | 140 / 160 | 0 / 160 |
| Legitimate same-owner and old-lease controls passing | 9 / 9 | 9 / 9 |
| Individual assertions passing in this new matrix | 193 / 553 | 553 / 553 |

Each history varies exactly one scope field, direction, lifecycle operation/receipt or port state. The checks verify both actors' storage and the public result. A nonzero baseline failure means *at least one* of those checks failed. The 20 baseline histories already ignored invalid progress or redundant receipt combinations; they are not counted as newly fixed. These are deliberately constructed histories, not independent matches or real-world percentages. The host suite passed in x86-64 optimized C11 and UBSan builds. Removing any one of the five scope fields from the new checks causes 28 histories to fail, with valid controls still passing. These repeated builds and mutations are not extra independent scenarios.

The **same public calls** reproduced both results in emulated ARMv7 A32 at `0x900000` and `0x1400000` for the ordinary source-built, reloc-free host policy. The caller was compiled separately from the policy. The synthetic matrices exercise publication and routing, not original-game registration, frame callbacks, Android ABI integration or device performance.

The separate pre-existing successful single-bot scenario also passed on the revised A32 image at both addresses: 553 archived assertions, 820 ABI-preserving calls per address, 21 unchanged offer events and the seven reference summary values. All 128 serialized words matched between addresses. This is a different suite from the 553-assertion ownership matrix (the counts happen to coincide). Observed stack depth was 800 bytes versus 792 recorded for the old artifact. Total observed artifact instructions for the archived workload were 2,675,298, not a frame-time measurement.

## Reproduction

All sources on this branch are the repository's authored policy or fixtures; the minimal run needs only Python 3 and a C11 compiler. No network or game files.

```sh
cd implementation
python3 -B verify_scope.py --ubsan --mutations
```

For the before/after comparison, additionally pass `--baseline /path/to/db49695/implementation` from the immutable [upstream revision](https://github.com/despairarc000/cfmobileoffline/tree/db49695aae299bf1b010af906fdc54944b93953d/implementation). For optional ARM32 replay, have the published upstream implementation, the [authored scan adapter](https://github.com/despairarc000/cfmobileoffline/blob/85aa953556762cf33417d4913d96534dd9d6ff00/implementation/original_scan_adapter.js), Zig 0.14.1, Node, pyelftools and Unicorn already available. No remaining paths are hard-coded.

```sh
python3 -B verify_scope_arm.py --upstream /path/to/db49695/implementation \
  --adapter /path/to/original_scan_adapter.js --zig /path/to/zig
```

The ARM recipe validates hashes in `upstream_pins.json`, uses fresh temporary build output and reruns the archived valid single-bot scenario. The corrected C source is in this isolated branch, not on the documentation-only main branch. To discard the candidate use the untouched upstream.

## What remains open

* This check cannot distinguish two callers supplying the **same complete** externally stamped scope and claim. Production still needs a reliable source of unique actor births, round/scene changes, authenticated clocks/observations and action completion; neither a reused slot nor a pointer proves life identity.
* Only serialized calls on valid, caller-owned storage are supported. An independently wired actual actor registry, callbacks and parallel/thread-safety guarantees are not delivered here.
* The test intentionally keeps delayed settlement alive; it does not implement engine cancellation, measure visible smarter behavior, or establish that the original AI's death bug has this cause.
