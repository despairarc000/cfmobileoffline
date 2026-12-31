# Phase 4 movement feedback

The [previous controller](https://github.com/despairarc000/cfmobileoffline/tree/f16418e7127385146c98646ecc495ee06f7d8017/implementation) stopped a clear 10 m trip at 4.000 s. At 60 Hz, the bot had 2.03 m left and had reported progress just 33 ms earlier. Under the [updated policy](phase4_policy.c) the same body reached the goal at 5.000 s. It also completed a 14 m detour at 7.000 s.

These are **Godot test-course measurements** of the standalone C controller. No Unity calls, vendor data, Android package, phone timing or in-match bot behavior enter this result.

## Decision and limits

The previous four-second deadline applied even while motion was healthy. The change affects only the timeout decision. A running roam or inspection command that has accumulated at least 50 mm of accepted progress now has a 16 s limit measured from its original offer. The test uses four old windows to accommodate a 14.3 s slow trip with some margin. This provisional bound intentionally ends a 20 s trip early. Route loss, an urgent action, or a stall can still end the trip sooner. The course exercises roaming. Inspection retains its existing independent evidence and eligibility checks.

The acknowledgment limit remains 450 ms, the stall limit 1,800 ms and the ordinary action limit 4,000 ms. A stall is measured from acknowledgment or the last accepted increase of at least 50 mm on the same command and route. New grants, repeated acknowledgments, identical distances, 49 mm gains and mismatched reports cannot postpone it. After stopping, the rig confirms that motion has ceased before sending a separate release.

## Measurements

At 30, 60 and 90 physics ticks per second, all 12 scenarios passed on x86-64 and emulated ARMv7 for each revision. That is **144 runs**. The 72 pairs agreed on every output trace, including sampled positions, timestamps and the SHA-256 of all requests and replies. Across the 36 runs per CPU, the control exchanged 16,568 packets and the candidate exchanged 23,095. The six unaffected scenarios also matched across revisions. Times in this table use the 60 Hz runs and the first offer as time zero.

| Scenario | Control | Candidate |
|---|---|---|
| Short, 3 m | Arrived at 1.500 s | Same |
| Clear, 10 m | Stopped with 2.03 m left | Arrived at 5.000 s |
| Four-point detour, 14 m | Stopped with 6.03 m left | Arrived at 7.000 s |
| 10 m at 0.7 m/s | Stopped with 7.21 m left | Arrived at 14.283 s |
| 10 m at 0.5 m/s | Stopped at 4.000 s | Stopped at 16.000 s with 2.01 m left |
| Early obstacle | Stopped at 2.850 s, released, reached alternate goal at 4.917 s | Same |
| Obstacle beyond the former limit | Stopped before reaching it | Contact, then stop at 6.067 s, 1.800 s after last progress |
| Disconnected island | Observed for 1 s without moving | Same |
| Repeat destination | Visited 1, 2, 1 and ignored the first trip’s late release | Same |
| Withheld release | Arrived at 1.500 s and held still through 7.500 s without another offer | Same |
| Tour | Completed 40 successive distinct goals | Same |
| Urgent interruption | Stopped before the signal | Interrupted at 4.200 s, resumed and arrived at 5.067 s |

In the interruption run the original command released at 4.217 s. The rig immediately settled the recovery signal at 4.233 s without displacement. Command 3 resumed the same route at 4.250 s. At 4.617 s an extra release from command 1 arrived while command 3 was moving. The controller ignored it. Removing the serial comparison in a disposable policy copy made both delayed-event cases fail at 60 Hz.

## How the measurement works

- The [course](rig/course.gd) waits for a known path to become usable, then starts the clock. It uses GodotPhysics3D, a 25 cm radius body and a hand-authored navigation mesh. A disconnected goal must fail an endpoint check. Some walls are intentionally absent from navigation so that path acceptance and physical movement can disagree.
- Each accepted path stays fixed. After each collision step the rig measures the decrease in remaining path length from the actual body position. Arrival requires the last segment and a goal distance within 3 mm. A timer captures the issuing command number before delivering a delayed result.
- The [driver](motor_driver.c) uses the version 1 dispatcher, one immutable actor lifetime per process, one surface and fresh route grants. Sight is unknown. Its little-endian pipe carries eight 32-bit request words and six response words. The command numbers are supplied by this fixture. It does not establish where real game callbacks get their identity.
- The [A32 driver](arm_motor.py) runs the same C code as a freestanding executable under Unicorn, checking return state and buffer guards. Godot always runs on the host. The separate [ARM route regression](verify_route_arm.py) still matches 18,824 steps and 56,595 dispatcher calls at each of two load addresses. The earlier ownership, policy and observation suites also passed, including 553 ownership assertions, 523 policy checks and 890 bridge checks.

## Reproduce on Linux

Run from this directory with a C11 compiler, Python 3.12 and Godot 4.8 on PATH. The native run needs only the standard Python library. Use the optional packages in a virtual environment for ARM. Provide the [control implementation directory](https://github.com/despairarc000/cfmobileoffline/tree/f16418e7127385146c98646ecc495ee06f7d8017/implementation) from a separate checkout as CONTROL. The runner verifies the control policy digest and the other five controller files.

```sh
python3 -B verify_motor.py
python3 -m pip install ziglang==0.14.1 unicorn==2.1.4 pyelftools==0.32
python3 -B verify_motor.py --arm --baseline "$CONTROL" --traces "$(mktemp -d)"
python3 -B verify_route_arm.py
```

The [verifier](verify_motor.py) also checks millisecond timer boundaries independently of the physics tick. Traces and executables are disposable. To roll back the controller, use the pinned control's phase4_policy.c. No header, dispatcher, observation bridge or persistent state format changed.

| Input | SHA-256 |
|---|---|
| Control policy | `4aa4c79019035617c11631826cc2da96056871d6b933488c7a84df55916c5681` |
| Candidate policy | `8462c2d5b470e4ebd586322294b53d91c23a22657c017cf6520f057c2a8a32b2` |
| Course | `187fcf831490a593f8f6e3fb6562b388d73de96cf5b9e5505c2dc19d2e3bc722` |
| Godot project | `64b6ddc96374df6680378c0615406b65b0dd85169283010cc9e79c935dd410f9` |
| C driver | `b82d5c2d4742cc56b54287d852af92c93533209268a8573a4b9791c569d11357` |
| A32 driver | `5cbefc10901d53916f72f0d46df504f7661240ad0bbbb2b2d2206d110d1362fb` |
| Course verifier | `f2cb1be08170dc57bd1d3dfc61bb8823875813dc881153afd3d336afe51bcc4b` |

For the original game, the [motion observation requirements](../knowledge-system/vault/TEAM_MOTION_OBSERVATION_RECEIPT_2026-12-31.md) still apply. The next useful comparison is one confirmed normal-speed bot’s command, actual displacement and release through a route change. The Godot measurements cannot fill those fields.
