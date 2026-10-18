# Technical plan

`main` intentionally does not select one native integration strategy. The current target is a Unity IL2CPP ARM32 Android build, but each native patch must remain pinned to an analyzed APK identity and verified byte context.

The implementation branch should progress in bounded stages:

1. Evidence inventory: APK identity, ABI, Unity/IL2CPP metadata, recovered classes, method RVAs, and disassembly.
2. Read-only diagnostics: native symbol maps, optional device traces, and repeatable observation logs.
3. Parameter experiments: guarded constant changes with original-byte checks.
4. Control-flow integration: only after the relevant state machine, Unity API calls, object fields, and ABI are mapped.
5. Device validation: original versus one-change test builds using the same map, bots, weapon, and scenario.

The project must keep health/death behavior separate from bot movement experiments. Camera, hit response, tracer effects, movement recovery, rotation, strafe, and crouch should remain independently switchable where practical.
