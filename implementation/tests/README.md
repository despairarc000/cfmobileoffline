# Host verification

Install `requirements-host.txt`, then run from the repository root:

```sh
CF_ORIGINAL_NATIVE=/path/to/original/libil2cpp.so python -m unittest discover -s implementation/tests -v
```

The eleven tests check exact-build refusal, rollback, allowed byte ranges, source-to-payload assembly, ELF segment coverage, original versus candidate movement branches, action/path/link exclusions, retry spacing, motion reset, register/stack preservation, and APK input/output refusal. A missing original input skips the suite; it is not a passing verification result. Keep the input outside Git.

The diagnostic at `knowledge-system/evidence/diagnostics/replay_grai_movement_gate.py` separately replays eight original branch scenarios. Unity returns are mocked. These results establish ARM control-flow behavior only.
