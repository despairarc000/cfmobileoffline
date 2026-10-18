# Native implementation area

`frida_trace_grai_movement.js` is read-only diagnostic tooling. It records movement-related calls and must not be described as an AI integration. `README.md` defines the evidence required before writing native control-flow changes.

The next investigation target is the relationship among `grAI.Update`, `NewDestination`, NavMesh path getters, `jiaodu`, Animator parameters, and compiler-generated action coroutines. Keep ABI assumptions and build hashes beside any future patch.
