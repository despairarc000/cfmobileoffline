# Position-independent ARM32 callable reference (synthetic host only)

Original authored policy/observation consumer from 96d0dee and synthetic ARM fixture from 1f4e55a, unchanged. New versioned ordinary in-process C entry `p4_call_v1` in `phase4_callable_abi.h/.c`. The caller owns separate, aligned, bounded port/policy/bridge storage (fresh zeroed on first initialization). Query `P4_LAYOUT` for exact build-specific sizes/alignments and the wire length. Existing C core remains the sole arbiter of behavior and lease ownership. This is not native game integration, no game pointers or actual device access.

Zig 0.14.1 official x86_64 Linux archive SHA-256 `24aeeec8af16c381934a6cd7d95c807a8cb2cf7df9fa40d359aa884195c4716c` (verify before extraction). Node 24.24.0, Python 3.12.16, Unicorn 2.1.4, pyelftools 0.32 were used. Supply only the authorized authored `original_scan_adapter.js` source from 85aa953556762cf33417d4913d96534dd9d6ff00; build checks hashes of that file and all reused core/fixture source. No vendor or engine files required.

```sh
python3 -B build_callable_fixture.py --zig /path/to/zig --adapter /path/to/authored/original_scan_adapter.js --out /new/scratch/fixture
python3 -B /new/scratch/fixture/run_callable.py
readelf -h -d -rW --dyn-syms --unwind /new/scratch/fixture/phase4_callable.so
nm -u /new/scratch/fixture/phase4_callable.so
```

Output is a new isolated scratch directory. Never commit generated ELF, object files, fixture streams, compilers or caches. The independently compiled caller invokes the single exported C entry, not statically linked policy code. Unicorn loads the exact same ordinary ELF segments at two isolated synthetic bases with no relocations applied.

The API is for a trusted serialized in-process adapter: caller-provided memory addresses must be mapped, valid C objects and retained for their scopes, not arbitrary untrusted pointers. It checks version/size, alignment, capacity, overlaps and operation flags; it cannot authenticate actual owner or producer. The existing independent observation record remains canonical PCO1, distinct from this A32 compiler-layout ABI. No real action adapter, authentic sensor/route/lifetime source, Unity linkage, phone performance or EHABI compatibility with game frames is verified. Read HOST_CALLABLE_RECEIPT.md.
