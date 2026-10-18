# Knowledge index (Git-native routing)

**Entry point:** [CURRENT_STATE.md](CURRENT_STATE.md). The root [AGENTS.md](../AGENTS.md) defines evidence, update and IP rules.

This is a small, explicit routing system analogous in purpose to a Markdown vault + context router. It is **not** an installed Obsidian vault, a running Graphify service, or an automatic runtime code index.

| Question / task | Read first | Supporting files |
|---|---|---|
| Current project state / checkpoint | [CURRENT_STATE.md](CURRENT_STATE.md) | [DECISIONS.md](DECISIONS.md) |
| How can we test wider roaming without overwriting the installed game? | [R1 native radius experiment](../research/ROAMING_RADIUS_EXPERIMENT_2026-10-18.md) | [local fail-closed build/check script](../termux/roam_experiment.py), [unit tests](../tests/test_roam_experiment.py) |
| What is the ranked plan to improve bot behavior? | [2026-10-18 bot study](../research/BOT_RESEARCH_2026-10-18.md) | [personality architecture](../research/BEHAVIOR_ARCHITECTURE.md), [native integration options](../research/NATIVE_IMPLEMENTATION_OPTIONS.md), [experiment plan](../research/EXPERIMENT_AND_ACCEPTANCE.md) |
| How can ChatGPT exchange diagnostic tasks with Termux using minimal mobile data? | [Termux bridge guide](../bridge/README.md) | [restricted worker](../bridge/termux_worker.py), [bridge tests](../tests/test_termux_bridge.py) |
| Which bot-state flags are set or cleared together? | [Real original APK paired state transitions](../research/PHASE24_DEVICE_FLAG_TRANSITIONS_2026-10-18.md) | [Phase 2.3 write inventory](../research/PHASE23_DEVICE_FIELD_WRITES_2026-10-18.md), [actual game improvement gates](../research/NATIVE_IMPLEMENTATION_OPTIONS.md) |
| Which native methods change the bot's act/zhu flags? | [Real phone Phase 2.3 candidate writes](../research/PHASE23_DEVICE_FIELD_WRITES_2026-10-18.md) | [ARM kidd zero write](../analysis/grAI_key_methods_arm.txt), [write-value decoder](../termux/phase2_flow.py) |
| Are the `act` and `zhu` checks on the actual bot instance? | [Real phone r10 evidence](../research/PHASE22_DEVICE_INSTANCE_EVIDENCE_2026-10-18.md) | [grAI metadata](../analysis/grAI_definition.txt), [bounded field access scanner](../termux/phase2_flow.py) |
| Which two flag checks precede grAI.raw target evaluation? | [Phase 2.1 real phone cmp/ldrb evidence](../research/PHASE21_DEVICE_OPERAND_EVIDENCE_2026-10-18.md) | [metadata field offsets](../analysis/grAI_definition.txt), [instance-register v3 analyzer](../termux/phase2_flow.py) |
| What did the real phone confirm about conditional bot decisions? | [Phase 2 on-phone evidence](../research/PHASE2_DEVICE_EVIDENCE_2026-10-18.md) | [branch/angle interpretation](../research/PHASE2_STATIC_TARGET_GATES.md), [updated operand hints](../termux/phase2_flow.py) |
| What did the disassembly reveal about target-angle eligibility and how can we check Update branches? | [Phase 2 static target gates](../research/PHASE2_STATIC_TARGET_GATES.md) | [SHA-gated local analyzer](../termux/phase2_flow.py), [synthetic unit tests](../tests/test_phase2_flow.py) |
| What did the verified original APK reveal about native bot calls? | [Real device static call evidence](../research/PHASE1_DEVICE_EVIDENCE_2026-10-18.md) | [grAI class methods](../analysis/grAI_definition.txt), [BP candidate methods](../analysis/bot_classes.txt), [function graph](GRAPH.json) |
| How do I start Phase 1 now without redownloading the game? | [Phase 1 command-only guide](../research/PHASE1_COMMAND_ONLY.md) | [local ELF inspector](../termux/phase1_probe.py), [guarded tracer template](../termux/phase1_activity_template.js) |
| Why did a bot fail to move? | [NAVIGATION.md](NAVIGATION.md) | [function graph](GRAPH.json), [movement trace plan](../research/DYNAMIC_MOVEMENT_TRACE.md), [ARM evidence](../analysis/grAI_key_methods_arm.txt) |
| What do the actual `grAI` methods do? | [BOT_BEHAVIOR_REVIEW.md](../BOT_BEHAVIOR_REVIEW.md) | [grAI class](../analysis/grAI_definition.txt), [function graph](GRAPH.json) |
| How do bot personalities vary? | [dynamic bot prototype](../experimental/dynamic_squad.py) | [personality research](../research/DYNAMIC_BOT_PERSONALITIES.md), [behavior tests](../tests/test_dynamic_squad.py) |
| How do I update the bot APK on Termux? | [command-only instructions](../termux/COMMAND_ONLY_START.md) | [local patcher](../termux/local_apk_patch.py), [native limits](../integration/NATIVE_POLICY_SLICE.md) |
| What is verified vs hypothesized? | [NAVIGATION.md](NAVIGATION.md) | [BOT_BEHAVIOR_REVIEW.md](../BOT_BEHAVIOR_REVIEW.md) |

## Query / maintenance

```sh
python3 tools/context_router.py --list
python3 tools/context_router.py bridge
python3 tools/context_router.py roam
python3 tools/context_router.py phase2
python3 tools/context_router.py phase1
python3 tools/context_router.py research
python3 tools/research_evidence_audit.py --validate
python3 tools/context_router.py navigation
python3 tools/context_router.py --validate
python3 -m unittest discover -s tests -v
```

The router only prints the smallest relevant set of tracked files; it does not automatically download large third-party binaries, consult private chats, run Frida or change the APK.

## Knowledge storage

- `CURRENT_STATE.md`: single source of truth for milestone status.
- `DECISIONS.md`: durable user choices and technical guardrails.
- `NAVIGATION.md`: source-grounded navigation understanding, gaps, tests.
- `GRAPH.json`: machine-checkable small function/component graph.
- `ROUTES.json`: topic-to-file routing manifest.
- `AGENTS.md`: evidence writing standards for this folder.
