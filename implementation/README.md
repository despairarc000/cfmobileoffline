# Debug-only owner-local passive observer ELF tool

**Source only, not a game build.** Requires ordinary Python 3 and its standard library for the future owner-local transform; the immutable sibling manifest pins one exact build and one reviewed original authored procedure. There are no runtime Python package dependencies.

`transform_debug_elf.py` exposes a fixed `build_native(original_bytes)` and `verify_native(original_bytes, candidate_bytes)` API for independent packaging review. It offers no arbitrary offsets, manifest overrides, or patch stacking. It accepts the exact owner original native or exact local APK through its command-line entry point, verifies the known native SHA, actual full layout, original frame-save semantics, existing standard log import/PLT and EXIDX boundary; only a separate exclusive candidate native can be created. It never packages, signs, installs, communicates with the game or modifies its source.

**Do not transform/package/install until separate review and informed owner approval.** This one-off marker is diagnostic only. New unwind coverage is not established: a backtrace can stop, and an exception through the added frame may fail to unwind. No bot behavior change.

The source code exercises only the private one-shot state and calls the original standard log interface, forwarding the original entry. The manifest contains the reviewed original authored 141-byte code and exact pinned recipe; no vendor library or game assets. The device-verified marker is not yet demonstrated. Output hash must be computed on the owner device, never inferred from this source.

Reproduce structural tests on synthetic inputs only:

```sh
cd implementation
python3 -B -m unittest -v test_transform_debug_elf.py
```

The independent actual-placement host fixture can be rerun using public open-source packages specified in requirements-host-only.txt. It maps reconstructed entry/PLT semantics at reviewed layout positions inside Unicorn, not a game file. It tests real assembled original observer instructions against a synthetic continuation and mocked log targets.

```sh
python3 -m pip install -r requirements-host-only.txt
python3 -B placement_host_fixture.py
```

Read VERIFICATION.md and ../TECHNICAL_PLAN.md before interpreting results. Never commit generated native candidates or APK files.
