> **Archive status:** This is a read-only research plan, not proof that runtime instrumentation ran on the user's phone. The diagnostic JavaScript currently lives at `../../knowledge-system/evidence/diagnostics/frida_trace_grai_movement.js` and is not an AI implementation. The user previously declined ADB/Frida setup; do not treat it as a prerequisite for continued documentation or instruct use without renewed consent.

# Dynamic movement tracing plan

## Result of sandbox attempt

A live trace could not be run in this sandbox because there is no connected Android device and no configured Android emulator/AVD. `adb devices` reports no devices. The sandbox does have `adb`, `emulator`, Frida Python tooling, and `frida-trace`, but those tools need a compatible runtime target.

The static movement map is complete enough to prepare a read-only device trace.

## Static movement map for the analyzed build

| Component | RVA | Meaning |
|---|---:|---|
| `grAI.Update` | `0xCC90F0` | Main per-frame bot controller |
| `grAI.NewDestination` | `0xCC9CEC` | Builds a random candidate and submits a movement destination |
| `grAI.checkTargetDirForMe` | `0xCC9E00` | Updates animation direction values from a target vector |
| `grAI.setAnim` | `0xCCA680` | Writes animation parameters |
| `NavMeshAgent.SetDestination` | `0xCC55D4` | Unity movement destination call |
| `NavMeshAgent.get_velocity` | `0xCC56DC` | Current agent velocity |
| `NavMeshAgent.get_remainingDistance` | `0xCC57B4` | Remaining path distance |
| `NavMeshAgent.get_hasPath` | `0xCC5854` | Whether a path exists |
| `NavMeshAgent.get_pathPending` | `0xCC58A4` | Whether path calculation is pending |
| `NavMeshAgent.set_isStopped` | `0xCC59CC` | Stop/start movement |

The recovered `grAI` object layout places its `NavMeshAgent agent` reference at object offset `0x0C`. This is a class layout observation, not a license to read arbitrary memory without validating the live object and build.

The `NewDestination` disassembly shows the important sequence:

1. Resolve the bot transform/position.
2. Generate a random vector using the radius constant at file offset/RVA `0xCC9D64`.
3. Call a native helper that appears to perform NavMesh sampling.
4. Branch if sampling fails.
5. Load `agent` from `grAI + 0x0C`.
6. Call `NavMeshAgent.SetDestination` at `0xCC55D4`.

The current routine visibly checks the result of the sampling helper, but the static body does not itself show a complete `pathPending`/`hasPath`/`remainingDistance` recovery loop. The dynamic trace is intended to establish whether `Update` or a coroutine performs those checks elsewhere.

## Read-only Frida trace

`knowledge-system/evidence/diagnostics/frida_trace_grai_movement.js` hooks the above methods and logs:

- How often `grAI.Update` runs
- When `NewDestination` is requested
- Whether `SetDestination` accepts the candidate
- Whether path state getters are called
- Whether the agent is stopped
- Raw destination-call argument registers for later ABI decoding

It does not modify the game.

On a compatible test device, from Termux:

```sh
pkg update
pkg install python
pip install frida-tools
termux-setup-storage
frida --version
adb devices
```

The APK must be installed as an isolated test build first. A typical trace command is:

```sh
frida -U -f <package.name> \
  -l /sdcard/Download/frida_trace_grai_movement.js \
  --no-pause
```

Depending on the device, Frida may require a rooted test device running `frida-server`, or an instrumented build containing Frida Gadget. Do not assume an ordinary unrooted production install can be attached.

## What to record

Run the same offline match with the original and patched builds and capture:

- `NewDestination` calls per bot
- `SetDestination` accepted/rejected result
- `pathPending` and `hasPath` sequence after each destination
- `remainingDistance` over several seconds
- `velocity` while the bot is visibly standing still
- `isStopped` changes
- Whether a new destination is requested after no movement

A likely recovery patch is justified only if the trace shows a repeatable failure such as `SetDestination` accepted but no path/velocity follows, with no subsequent retry. The replacement should use the game’s existing `SetDestination` path and preserve the original update/coroutine ownership.

## Limits

This trace is build-specific. RVAs change if the APK or `libil2cpp.so` changes. It is diagnostic only; it does not claim that the full Python policy is integrated into the APK.
