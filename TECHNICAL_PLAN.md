# Phase 4 portable host cue-policy reference

Scope: original portable C11 single-bot fixture implementation derived from the authored Python reference at ad0c2739787edc590ba253e35f5e88003ee3a265. No Android, Unity, APK, engine hooks, original assets, binary export, network, or claims of actual game behavior. The current game APK is untouched.

Goals: narrow fixed-capacity observation-only direct-sight memory, distinct episodes and delayed reaction, one deterministic intention, coarse cue/route identity, bounded retry/timeout, independent serialized executor with exact lifetime token, death and delayed quiet receipt guards. No hidden truth input. Host fixture alone supplies route grants, receipt times and quiet proof. Exclude coarse remote hints, personality/team coordination, actual geometry, motion/animation and native game ownership. No translation of the existing APK's code.

Verification: compile C11 with strict warnings and run standalone host tests; compare the same closed-loop fixture decisions and independent result summaries byte-for-byte in parsed form against the existing Python trace. Run paired counterfactual hidden trajectories, malformed/unchecked sense, distinct episodes, bounded retry, wrong surface, fresh lifetime, dead owner and replacement scenarios. Use sanitizers on host if available. Report fixed struct sizes, not benchmarks on phone.

Stage privately pending root review. If accepted, create separate plan-first work branch from latest main per repository AGENTS. Do not alter main or prior host branch or vendor artifacts.

Base documentation main: d92326463cba8ea5de4882aaff5e0a1907dc014f. Branch work/phase4-portable-c-host-policy-2026-12-31; this plan applies only to the original source host reference. Publication authorized after local verification of the staged implementation; plan is deliberately committed before source.
