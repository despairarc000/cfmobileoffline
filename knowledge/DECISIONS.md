# Durable decisions and guardrails

- **Game target:** user's personal/offline CrossFire Mobile Unity/IL2CPP build; avoid claims about CrossFire PC bot files being part of this Android game.
- **Behavior objective:** five bots should have different, continuous trait mixtures. "Camper", "rusher", "sweaty" are *tendencies*, not permanent assigned classes. Every bot should adapt to danger, objectives, memory and allies.
- **Navigation objective:** use existing NavMeshAgent; avoid writing a second independent movement owner. Failed paths should be verified and recovered, not just masked with a smaller wandering radius.
- **Distribution:** all phone setup, downloading small scripts, inspection, diagnostic capture and patching should be **Termux commands**. Do not ask the user to re-download the ~1 GB original game when their local `cf.apk` and `cf_botpatch.apk` exist.
- **Repository content:** keep source summaries, self-written code, minimal evidence and reproducible test fixtures. No third-party native game files, APKs, large generated IL2CPP outputs, keys, or tokens; Git-history risk noted separately.
- **Development structure:** preserve main; use focused feature branches/draft PRs and verified tests. Do not conflate policy unit tests or successful packaging with real bot behavior in a running game.
- **Evidence bar:** every address/offset is build-specific, describe confidence; no offset patch before expected-byte/full-build hash checks, native ABI proof and rollback path.

- **Remote Termux workflow (2026-10-18):** no direct SSH capability is available in this chat. Prefer a low-data authenticated GitHub Issues task queue and **explicitly started** Termux worker, with strict fixed read-only task allowlist, author/title/payload validation and small sanitized results. Do not install an unrestricted remote shell or autoexecute issue body commands. Default watch interval 30 minutes; on-demand `once` avoids background traffic.

- **Static analysis after skipping wireless ADB (2026-10-18):** follow the user's explicit preference to avoid further ADB/Frida pairing. The original ARM disassembly shows a candidate `grAI.raw` inverse-cosine angular check with a 90.0-degree threshold. Do not equate this with guaranteed LOS or actual camera FOV. Develop `termux/phase2_flow.py` as a SHA-gated, read-only bounded branch-condition analyzer with a fixed `phase2_flow` bridge action; require deliberate local script update, and do not commit native code/data dumps or claim live integration.
