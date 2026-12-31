# Debug-source verification receipt (2026-12-31)

## Static input and exact boundaries

Owner-reported actual read-only receipt matches original native SHA-256 ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e and 4 KiB page size. Main documentation baseline d92326463cba8ea5de4882aaff5e0a1907dc014f records exact archived original layout evidence separately. The old library has 48,929 raw nondecreasing exception-index starts, including nine equal starts; no original unwind-table bytes are rewritten. Terminal original CANTUNWIND is confirmed, and new unwind coverage is NOT provided. Unwinding/backtraces through the added frame may fail or truncate. This is not evidence of a verified launch failure; it is an explicit debug-only limitation. Production behavior changes need separate validated unwind treatment.

Original native input size 16,776,768; expected output size 16,785,408 (+8,640). Actual owner-local candidate SHA not yet computed. The only permitted original-prefix ranges (file offset, length) are (28,4), (44,2), (13731760,4). Original entry instruction SHA-256 (generic decoded original stack-save operation) 22c3e6c6f5e09b8b8b48fdf71daf6556605838fea4a72c1e4d22c9678e4e848e; expected branch-word SHA-256 c3d8535edabcb7451a6169f59ffc6df6b5e316b4226c42ad8f03f9ed907d4f61. New mapped load records (type, offset, virtual, physical, file size, memory size, flags, alignment):
- RX (1, 16777216, 17305600, 17305600, 4096, 4096, 5, 4096).
- RW (1, 16781312, 17321984, 17321984, 4096, 4096, 6, 4096).
Original BSS, RELRO, GOT, dynamic metadata and EXIDX remain unchanged. Relocated PHDR table contains ten entries and is mapped readably in RX. New private marker initially zero. The original existing log import is proven statically from its dynamic symbol, ordinary JUMP_SLOT relocation and exact PLT semantics; real Android loader binding is not executed. No authentication, protections, integrity, or other unrelated code changed.

## Tests actually executed

- Exact earlier synthetic host fixture at 188a862: independently 6,144/6,144 paired instructions/ABI tests passed. It is independent of this source tool.
- Exact original GRais body ideal-transform interpreter: 2,844 pairs, under mocked boundaries; not an emitted wrapper.
- Exact staged actual-placement source SHA256 3d8887cb5069e51bbb06740aa19cd3cbb44a69edaae1e58cf9bc04d574361569: **1,024/1,024 paired host trials passed twice** (256 each normal, logger error, recursive reentry, forced reservation loss). Executed original assembled observer, reconstructed A32 entry/PLT and synthetic continuation at candidate positions, both ARM/Thumb mocked targets, paired full modeled GPR/VFP/status/frame/FPSCR/FPEXC states, exact bounded stack writes and separate state, same bytes across two biases. Two unresolved mock GOT controls faulted in the emulator (not graceful diagnostic refusal). Actual game body, actual logger, Android loading and APK untested.
- Standard-library synthetic transformer suite: **22/22 passed**, including positive deterministic fabricated ELF; refusal on input/hash/header/entry/PLT/relocation/symbol, EXIDX decrease/terminal drift, manifest tampering, RX/RW alignment/overlap/WX, branch span, wrong output size/append/code/state/original data/RELRO/table, wrong ZIP and duplicate member, no overwrite. No actual owner game native was transformed. Synthetic test output does not claim real file compatibility.

## Tested original source IDs

- transform_debug_elf.py SHA256 2260791bab590b7cd7b3cc1da948277be1ec097bb0ecb3246c6bacfa4b559ee7
- manifest.json SHA256 b5421bd998e601721d2b7cdbfbc7c5b1b303c78bec5341525dd6af64a93a96dc
- test_transform_debug_elf.py SHA256 82b1d23aff99e6aaf4f132394f6763f14b88671b4d7449629fa8a4c7ac1c17cb
- observer_host_derived.s SHA256 34da85fc864db0d2f336cc560ddc193ae67cfa7ca5cbdacf6cacde67e3ce0d7f
- Authored observer length 141 bytes; SHA256 d0b04d83457de4783084275d5862a663c2c27f130aa8a1ee1801b3c2ffea9085, independently assembled at two biases with identical bytes. No vendor raw bytes or standalone executable patch delivered.

## Pending gates

Independent packaging adapter and source review; actual owner-local exact input and candidate diff receipt; ordinary existing log binding and separately approved tag/PID-restricted local log retrieval; owner understanding of diagnostic-only no-unwind limitation and signing-compatible recovery. No APK, device, runtime or gameplay acceptance. Main remains documentation-only.
