# Original bot visual event audit (analysis only)

- Read inherited controller, map, death, presentation and assets evidence. Compare ordinary team and FFA event requests with old declared controllers without assuming old controllers active.
- Map Animator/visual/audio object owners and direct API references; distinguish deactivation/cleanup helpers from line and particle rendering. Inspect source-selected instruction windows only, no game code edits. Check current vs historical visual fields and known archived prefab identities.
- Extract original instruction windows read-only (pinned Git blob plus per-window SHA), test actual effect-request argument/state and late cleanup field identity in Unicorn with mocked endpoints; do not execute entire game or actual render engine. No raw bytes in report/test source. Record branch/call scope and omissions.
- Document falsifiable alternatives and the exact missing prefab/renderer/observer joins. Preserve main, verify readback and return to parent atlas integration. Phone symptom remains user report, not verified cause.
