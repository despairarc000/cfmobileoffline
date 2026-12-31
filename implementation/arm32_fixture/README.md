# ARM32 freestanding synthetic reference

This compiles the **unchanged original C11 host policy and observation bridge**, then executes a stand-alone synthetic harness under Unicorn ARM32. It is not a library for the Unity game, no original native inputs, APK or device operations, and no generated ARM code is committed.

Tools used: Zig 0.14.1 official x86_64 Linux archive (`zig-x86_64-linux-0.14.1.tar.xz`, published SHA-256 `24aeeec8af16c381934a6cd7d95c807a8cb2cf7df9fa40d359aa884195c4716c`, verify before use); Node 24.24.0; Python 3.12.16; Unicorn 2.1.4 and pyelftools 0.32. Use an isolated local Python environment with the pinned dependencies. The authored `original_scan_adapter.js` file must come from authorized exact source commit 85aa953556762cf33417d4913d96534dd9d6ff00; build script checks its hash and all authored core hashes. No vendor or game binaries required.

From this directory:
```sh
python3 -B build_arm_fixture.py --zig /path/to/zig --adapter /path/to/authored/original_scan_adapter.js --out /new/scratch/fixture
python3 -B /new/scratch/fixture/run_arm.py
readelf -h -A -rW /new/scratch/fixture/arm_probe.elf
nm -u /new/scratch/fixture/arm_probe.elf
size /new/scratch/fixture/arm_probe.elf
```

The output directory is new and separate; do not commit compiled objects, ELF, input streams, caches or toolchains. The optional `--cache` points Zig to an isolated compiler cache. The run script reports actual synthetic emulated instructions and observed stack high-water, not phone FPS, throughput, WCET or Unity linkage. See HOST_ARM32_RECEIPT.md.
