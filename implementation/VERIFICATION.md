# Verification receipt — 31 December 2026

**Result: original team action dispatch characterized. No native gameplay repair, APK, or Android test.**

The test input here was four narrow original ARM32 windows from the owner's archived ELF at Version 3 commit `b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f`, Git blob `2401fc1c29241fdfddc91938141e3197adf004a2`. The archive identifies its complete native SHA-256 as `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`. For this run each window was obtained through the authorized repository by byte range and checked against its own SHA-256. A full original APK/ELF was **not** fetched or rehashed in this run: the CLI's full-input checks were covered using explicitly synthetic ZIPs and ELF fixtures, not represented as a new test on the owner's phone. The immutable archive records the exact original APK/ELF/metadata identities. Neither the receipt nor the published source contains original code bytes.

| Original method window (exclusive end) | Bytes | SHA-256 |
|---|---:|---|
| `0xcf7aa8..0xcf7d4c` | 676 | `bf3d6f1ef763f6ad2897fce39926b609b96bc665681ad9a2f1e04575697cafde` |
| `0xcf7d4c..0xcf7ff0` | 676 | `6559d974d7ced447ede7626e6b40acfb305814335f3569e02db69a329c8c067e` |
| `0xcf7ff0..0xcf8274` | 644 | `643c00d6bf15bff16a05dfe42f9f31f6bcfda595ca93d8a4986422b48e5ce50c` |
| `0xd18fd0..0xd191b4` | 484 | `71e5a8afed2580bb8b258835e0fdc6ebb6e6bf09b90224212703446227c646d5` |

- Executed the exact published original Python source on these verified windows twice. Per run: **3,456** stock-vs-counterfactual scenario pairs (3,444 matching; 12 with only the intended new shot removed, or that shot plus the reload it alone would create); **8** callback-order histories, **48** entry/completion field slices. Results reproduced exactly; the second run is not extra coverage. A separately coded research interpreter produced the same counts.
- **9/9** Python test methods passed with synthetic data (including valid fake APK container with substituted test-only hashes, modified whole-file/native/metadata, duplicate/missing members, mapping, unexecutable/ambiguous ranges, unknown inputs and unsupported instructions). All **4** one-bit perturbations, one per *original* window, failed before replay. No command-line override of original digests.
- Source SHA-256 `09b510b6afb2f30873a27ffdafc0b8fdf1461045b35198142533be62a5377100`; unit suite `b01044becac9e5b0bf7f64458202e7d2b69262376f784ea363179134744ee391`. Staged and verified with Python 3.12.16.

**Decision:** do not ship a global behavior change from these measurements. Preserve the separate target-vs-reload boundaries and all in-flight action owners. For a later implementation, compare against the unchanged signed team control in one verified target mode/map, with ordinary bot contacts, both player policies, negative ammo, prior actions, transit vs arrival, empty scans, death and elimination controls. This gate does not resolve the waypoint-state lock, establish live actor/round identity, or deliver human-like movement.
