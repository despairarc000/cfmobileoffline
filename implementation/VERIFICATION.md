# Stationary diagnostic source verification

**Source only. Actual owner-native candidate digest not computed; no real game native, APK, phone, Unity movement or Android loader executed.** Owner explicitly requested the conspicuous no-motion test. The previous Phase2 source `ecebf47f21458ce8d4c466fb64708cd4e8674e94` remains unchanged and independently available. Main docs-only base `4b43cd57d747069b232edf7e92ebebfe7799fb71`.

## Exact narrow scope and recipe
Original owner native SHA ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e, original size16,776,768. Exact prior APK hash96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209. Original setter entry-call word hash `da478fbe6ef1c3c5ce48b315bd92125d3340a4955af7107279116ad1208e0f6d`; exact target and decoded VFP soft-float arg contract verified from authorized bounded original GRais.Updates instructions. Method SHA434f6f1de6e6168e2b5f30de73acaa0dff8134b6ab771ec40b9a2626a08d14e9. New linked entry word SHA77399f9a92ba00a9b009059bad4498cf9f90c69fca467dca04c4a8db986a28c6. Original linked call and stock setter tail return preserved; only saved scratch r1 argument changes from 3 or6 to positive 0 in strict modeled context. No new Unity call or direct game-object state store: decoded guard store-like ops are stack push plus one saved-argument stack store. No gear/animation/physics/transform forcing. Protect actual link speed4 by leaving it unchanged; exact runtime pointer validity and all-map/all-bot eligibility unverified.

Expected native output size16,785,408 (+8,640). Same two append pages and 10-entry mapped PHDR as Phase2; old BSS/RELRO/GOT/EXIDX original bytes retained. Approved original prefix spans (offset,length): (28,4), (44,2), (13731760,4), (13731864,4), (13732088,4), (13734192,4). All other prefix bytes exact; no RWX or new dependency/security changes. New RX row (1,16777216,17305600,17305600,4096,4096,5,4096); RW row (1,16781312,17321984,17321984,4096,4096,6,4096). Only private one-shot marker uses RW; initially zero. Fixed marker CFTeamNoMove / entry-stationary-v1.

| Component | RX page-relative offset / capacity | Length | SHA-256 |
|---|---:|---:|---|
| Observer | 512/512 | 152 | dfca38151178acfdb95183dbb70fb8bf48b9becf26a64aeff9c48866628f4560 |
| Death gate | 1024/512 | 412 | cb3608f57b601b00e2192a5bf6e102e065b7399f2f691cd785bdbd15e6387f78 |
| Stale guard | 1536/512 | 380 | ca58dafba70a4011753997a49b5efc805612026e7bae45639f2a36d9dc797593 |
| Stationary guard | 2048/1024 | 516 | 40dd685f2baa9cb2fa27dc46dc5e1f2b4d2ca4a814b6ea295cffa242a5a907ba |

Death and stale guard component definitions compare exactly to previous Phase2 except the explicit entry-link field (both nonlink). Stationary component linked entry (BL) and one tail branch to original setter, no new call. Extra 1024 capacity preserves defensive checks and does not expand the RX page. Original EXIDX terminal CANTUNWIND remains unchanged; no new unwind coverage (debug diagnostic only, user should understand risk of truncated backtrace or failed unwind).

## Actual host verification
- Stationary guard authored instructions at two actual candidate-relative load biases matched byte-for-byte. **1,800/1,800 paired fabricated-actor ARM execution trials**, 128 eligible intended speed argument zero substitutions, 1,672 unchanged; 43 modeled invalid scope cases; 640 noncandidate speed cases made no additional game-memory reads. Both modeled team identities, all NZCV controls, modeled GPR/FPSCR/FPEXC/VFP/status/stack and original linked setter mock invocation once and real synthetic BX LR continuation. Exact original Unity setter behavior and actual game movement not run.
- Final stationary structural/refusal suite **17/17 passed**, including all four old entry hashes, exact six-span allowlist, slot capacity/overlap, missing guard, conditional/link/indirect branch guard, wrong manifest hash/output/prefix/candidate code. Prior Phase2 unchanged suite **16/16 reran pass**. Prior guard author encoded results remain separately documented at 9978617 death and 6819fd7 stale.
- Unique marker actual placement host **1,024/1,024**, plus **1,024/1,024** four-slot coexistence (other authored guard bytes unchanged), ordinary/error/reentrant/reservation-control branches with ARM and Thumb mocked log targets. Two deliberate unresolved GOT faults in each fixture demonstrate runtime import resolution necessary, not graceful forwarding. No actual engine body, Android loader or logger.
- Independent Capstone decoded all authored instruction extents: observer29, death103, stale91, stationary125 instructions, expected external direct edges 2/3/2/1. Stationary only stack push/store and tail original setter.

## Tested source IDs
- transform_stationary_elf.py 2f2f0d45176d9b7649fd0ed522d8906980f5004f25780e4889f3da88b532c53f
- manifest.json 9a37c5dbec50a27b52218ddaaf32a438a71a71e8e4af69407e287690c268150c
- test_transform_stationary_elf.py e078ebe188e5faa65637827d28e24469a1a825fed8f26d4df910c6fc783b70a0
- stationary_guard.py df255f1d94380a91a550b82ea93c83b3d80107cc52ae965193c4a4c0f75f158c
- test_stationary_guard_host.py ae44a6e46410a5515b322b92fb10c599c54beec832a6189ce2e6fc27309ce158
- placement_host_fixture.py 64f241c4dd3e5db46cfa01bd727b1dced5ed228bdcad0e77c0be3c82041fa5c9
- combined_slots_host_fixture.py b208c6dde65069780d60ca7f4e58f83d895aaf60ec2effb0b0c0317fe022b2d0

Pending owner-local exact native output receipt, reviewed ordinary packaging, signing-compatible update and recovery, device game behavior. No claim that all bots stop, that owner already installed this variant, or that the prior Phase3 succeeded. No security/protection change.
