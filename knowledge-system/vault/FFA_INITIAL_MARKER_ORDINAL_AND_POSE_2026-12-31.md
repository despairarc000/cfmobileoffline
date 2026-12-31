# FFA initial spawns: cover the last marker without changing either engine RNG call

**Result: a working host selector, not an installed fix.** The original initial-spawn loop supplies an ordinal we can use to vary which marker is omitted. This gives an alternative to expanding the engine's random-number range. It narrows an engineering risk, not the cause of any particular Android spawn symptom. Only `GR.Start` first placement is in scope. This is not TDM replacement, FFA retained-life reactivation, or a global spawn rewrite.

## Original evidence: position and rotation can have different sources

Source is the owner's archived [original revision](https://github.com/despairarc000/cfmobileoffline/tree/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f). Native member previously pinned to `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`, Git blob `2401fc1c29241fdfddc91938141e3197adf004a2`. The [read-only ARM replay](https://github.com/despairarc000/cfmobileoffline/blob/3db3c2ef740cf7be53917ca100638003c8b1097b/research-models/ffa_initial_pose_replay.py) ran the exact original 1,008-byte window starting at RVA `0xD15BC0` (window SHA-256 `a39c204a8375222efe3e2496d9da7ee312a8cc7a2ab31fcca06a548e53f80d19`). The remote-window run verified the original blob identity and the window digest; it did not rehash the complete native file. Its full-file entry point separately requires the pinned native SHA. Two wrong-window CLI controls were rejected.

The original loop initializes and increments its own ordinal. It draws the marker and the unrelated character separately. It reloads the marker list for position and rotation. New evidence goes past the first lookup: actual ARM instructions through the **arguments to the original instantiation boundary** were run under Unicorn. The engine RNG, GameObject/Transform getters and runtime metadata are supplied; no Unity instantiation is performed. Every case had the original two calls with **different** bounds (0,2 marker; 0,4 prefab) and the same selected prefab.

| Change injected between position and rotation | Observed original boundary |
|---|---|
| No change; or edit an unused entry | Position and rotation both from marker 1 |
| Replace whole list with an equally long list | Position from marker 1, rotation from marker 4 |
| Same list, same count, replace just the selected entry | Position from marker 1, rotation from marker 6 |
| Shrink list so the original index is invalid | Original bounds handler entry; no placement |
| Selected entry becomes null | Original null handler entry; no placement |

Six cases at two independent load addresses = **12 bounded histories**. These mutations were deliberate fixtures, **not evidence the engine mutates a map or that players see incorrect facing**. They demonstrate why “same count”, and even “same count and list address”, cannot certify a coherent pose. A previous [two-word candidate](FFA_MARKER_RANGE_CANDIDATE_2026-12-31.md) did not establish root lifetime. Nothing here claims stability on the owner's device.

## New authored alternative

[Selector, independent host checks and limits](https://github.com/despairarc000/cfmobileoffline/blob/3db3c2ef740cf7be53917ca100638003c8b1097b/research-models/ffa_initial_marker_rotation.py). For a stable valid table of N≥2 locations, the stock index is in 0…N−2. Let the omitted slot for the current initial spawn be its zero-based loop ordinal modulo N. Only if the stock index equals the omitted slot, offer the last marker's **complete** pose instead. Otherwise leave the stock placement alone. When the omitted slot is already the last one, the result is always stock. No extra game RNG draw, re-seed, clamp/retry, persistent counter or external entropy is required. Because the policy operates *after* the original result and keeps it verbatim, stock failures can be passed through without having to reconstruct a hypothetical stock RNG draw.

The API requires successful in-scope original placement, coherent stock marker IDs and pose, and an immutable ordered table with a qualified scene/manager/list/pose generation throughout both reads and handoff. **No live producer of these inputs has been established**; never mint those generations from matching pointers/counts or trust stale final-marker transforms. Invalid, stale, missing or mismatched inputs return the exact supplied stock result, including non-completion. A real adapter would have to preserve stock control flow and prove these conditions without correspondingly disturbing execution.

- Enumerated 1,342 (ordinal, possible stock draw) pairs for complete cohorts of size 2,3,4,5,7,10,16,31. **70** promoted to the previously excluded last marker; **1,272** retained the exact original placement. Every marker had exactly N−1 eligible pairs per complete cohort. **42** separate adverse fixtures preserved the original object/result.
- The unchanged ARM replay's six semantic outcomes were also sent through the selector using *fixture-supplied* generations: one stable case promoted; five preserved the stock placement or failure. These are linked checks of the same cases, not additional original histories or an installed game adapter.
- This is balanced **support**, not proof of uniform actual game RNG, equal observed frequencies, or fairness per bot. At a fixed ordinal one marker remains unavailable. Short batches, changing lists or duplicate/invalid map entries can remain biased; an individual retained bot does not acquire this initial-loop ordinal. The earlier proposed range change is different: it can include all markers per individual draw but changes the engine's bounds.

**Decision:** keep this source candidate separate and do not build a package. If FFA initial distribution is worth pursuing, compare the active ordered marker table and transform identities on one real map against the stock first placements. First establish that the last entry is a valid distinct location and that a coherent pose is obtainable; otherwise retain stock. Missing TDM actors or delayed reactivation require their own investigation.

Reproduce the host policy: `python3 research-models/ffa_initial_marker_rotation.py`. Reproduce the bounded original replay from an authorized pinned local native file with Python and Unicorn 2.x: `python3 research-models/ffa_initial_pose_replay.py --native <local-native> --linked-policy`. No download, APK, APK patch, install or native output. [Machine-readable receipt](../evidence/manifests/FFA_INITIAL_MARKER_ORDINAL_AND_POSE_2026-12-31.json).
