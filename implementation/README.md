# What the stock team bot requests when sight flags clear

The [read-only replay](team_shot_replay.py) checks one question: **does the original team-bot shot selector require any stored positive sight flag before requesting a shot?** For the tested, otherwise admissible 0/0 inputs, it does not. The comparison suppresses only *new shot requests* for one **supplied** respawn/state-1 scope and rejoins the stock reload check. This comparison is in the interpreter only. No game was changed.

## Run, if you already have the original

With Python 3 (standard library only), from this directory:

```sh
python3 team_shot_replay.py "$HOME/storage/shared/cfmobileoffline/cf.apk"
python3 -m unittest -v test_team_shot_replay
```

For a developer holding the matching authorized standalone ELF, pass its path instead. The program does not download files, install an APK, request privileges or write a report to disk. It reads only the complete original through one open descriptor; the original, signed packaging control and saved games remain untouched. An APK run reads the full file once to verify its identity (~1.06 GB of *local reads*, no network), then checks the native and metadata entries, not the Unity bundle. An ELF run verifies the original native identity but is **not** evidence about any particular APK or scene. Wrong inputs fail closed rather than applying anything.

## How to read the result

- `stock_vs_host_only_counterfactual`: 3,456 combinations of the two stored sight flags, both player policies, nominal controller state 0/1/2, three **supplied** contexts (respawn/elimination/unknown), negative/zero/positive ammo, busy, ready, valid player/reference path and request-only vs modeled immediate shot booking. Some state/flag combinations are deliberately unreachable controls. There is no statistical weighting.
- The stock selector checks the player-policy byte and conditionally the player-seen byte; absent a player selection it defaults to the bot shot request. This selector does **not** read the bot-seen byte. The host supplies a separate B/P predicate for the comparison; it does not imply original access to a current scan or a mode switch.
- In all 12 otherwise-admissible supplied respawn/state-1/0-0 combinations stock requested a bot shot and the hypothetical edge did not. Other 3,444 event sequences matched. All four independently owed negative-ammo reloads in the changed set were retained. In two zero-ammo cases, the stock shot's modeled immediate ammo decrement created a reload; suppressing that shot correctly did not manufacture a reload.
- `overlapping_callback_fixture`: 8 imposed histories (both shot selectors for old/new work × presence/absence of a separate synthetic outstanding waypoint wait). The 48 selected original register/field-write slices yielded identical `[ready,busy,ammo]=[1,0,7]` first while a newer shot remained outstanding and later after its completion. The pending-operation ledger is ground truth **supplied by the fixture**, not a field read from the game. A callback finishing, or a clear busy flag, does not prove all earlier/later work is drained.

## Evidence and hard limits

[Original study](../knowledge-system/vault/TEAM_BOT_EVIDENCE_2026-12-31.md) · [Immutable input identity and provenance](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/evidence/manifests/MANIFEST.json) · [field/call catalog](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/vault/OFFLINE_AI_FUNCTION_CATALOG.json) · [original metadata archive path](https://github.com/despairarc000/cfmobileoffline/blob/b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f/knowledge-system/evidence/tools/collect_static_evidence.sh) · [verification](VERIFICATION.md).

The authenticated original A32 words drive the selected conditional paths and field writes. The Python subset exits on unrecognized paths. Earlier player/object/transform results, coroutine request identities, engine calls, equipment/capacity, outstanding waiter and callback order are fixtures. The executable compares both arms with independent expected dispatch sequences, not only against each other. It is not a general emulator and is not the archived 8,833-case suite.

`0/0` is not automatically a fresh miss: a candidate-level failure can still precede a later acceptance; empty/partial/unobserved scans and retained targets remain separate. The E4 host recorder distinguishes normal exits but does not verify live actor ownership. The matched stock-shot gate neither repairs stale aim nor resumes patrol. No hit/damage, physical phone run, live Shanxi alias, installed build, real-time scheduling, signed output, map graph, whole-round completion or on-device controller is verified by this tool.

**Why no APK:** the inspected 484-byte shot-method window contains 112 executable words and nine referenced literal-pool words. No canonical ARM NOP or register-self no-op `MOV r0,r0` was found in that executable body. A retarget of one existing flag branch cannot distinguish valid bot contact from both flags clear, and the stock selector does not identify respawn vs elimination or state 1 vs state 0. This does not rule out every possible rewrite. It rules out treating this host edge as proven deployable code. Keep the original game/control unchanged until a separately scoped implementation and an ordinary on-device comparison exist.
