# Owner-local pass-through team observer package

**Debug only; no gameplay fix; no Android runtime proof.** The author and host fixtures verified the existing original-method pass-through diagnostic and isolated append structure, not device loading or actual log invocation. The original EHABI table has nine repeated start addresses with different descriptor identities. No new unwind coverage is provided. Exception propagation and backtraces crossing the new diagnostic frame can fail or truncate; the candidate is not a production-ready behavior modification.

## Exact dependencies (original authored code only)
- `build_observer_package.py` SHA-256 `33d916204b65192b6f0e186f95a76f4eaf2a988d98cd9391d35748d25f7509f2`.
- `build_packaging_control.py` unchanged from [b139b8e6](https://github.com/despairarc000/cfmobileoffline/blob/b139b8e6a8f01efe2418b7288e992098710bd146/implementation/termux/build_packaging_control.py), SHA-256 `a7c4747d92d5742103965a0cb71d6d8a71eea2542cfc8e47e38a822dff2d144c`.
- `transform_debug_elf.py` and `manifest.json` unchanged from [5f8717c2](https://github.com/despairarc000/cfmobileoffline/tree/5f8717c2afccd1c3132823fd90e95660d1b88076/implementation), SHA-256 respectively `2260791bab590b7cd7b3cc1da948277be1ec097bb0ecb3246c6bacfa4b559ee7` and `b5421bd998e601721d2b7cdbfbc7c5b1b303c78bec5341525dd6af64a93a96dc`. The adapter pins and verifies all three dependency bytes before using them.
- `tests/test_transform_debug_elf.py` identical synthetic fixture copied from same commit, SHA-256 `82b1d23aff99e6aaf4f132394f6763f14b88671b4d7449629fa8a4c7ac1c17cb`.

The only intended effect is a one-shot debug log that the selected original controller entry was reached. Existing original logic is preserved; no aiming, decision, movement or damage changes. Exact native target bytes and output layout are independently checked against the fixed reviewed recipe; original prefix may change only in three reviewed spans. New RX/RW areas are isolated, original BSS/RELRO/GOT/EXIDX unchanged; new RW page and unused padding initially zero. Candidate full SHA is computed locally, not claimed in advance.

## Local generation (after project owner's explicit debug-risk acceptance and exact commit verification)
Only the four authored files listed above are needed from the pinned branch commit. Put them in the same local directory and verify their SHA values. Keep original `cf.apk`, signed control, any previous input/outcomes and private local key intact. Require at least about 2.4 GB free beside the original. Existing owner key at `$HOME/cfmobileoffline-control-20261231.keystore`, alias `cfmobileoffline-control`, unless owner selects another existing authorized key. Password stays at the local ordinary signer prompt and must never be sent to Git or chat.

```sh
python3 -B build_observer_package.py \
  "$HOME/storage/shared/cfmobileoffline/cf.apk" \
  "$HOME/storage/shared/cfmobileoffline/cf-team-debug-observer-$(date +%Y%m%d_%H%M%S).apk"
```

If the owner knows the exact working signed-control file path, supply `--control /path/to/control.apk` to verify the actual signing certificate matches. This compares certificate identity and exact original native, not independently the complete control payload. If there is no comparator, signer comparison is unverified. A certificate problem is a stop, never uninstall or erase data. No output or receipt paths may already exist.

All 161 other payloads are independently hashed against the exact original and compared before and after signing. Known old stored-bundle CRC is normalized only after exact literal payload CRC/SHA. Exact candidate native is reread and independently verified before signing, after signing and after any ordinary alignment. New signature metadata is normal and separate from payload comparison. All stored .so payloads must be page aligned at 4096 bytes, all other stored payloads 4-byte aligned. Ordinary signing uses jarsigner; verify JAR authentically. Prefer installed SDK zipalign and apksigner checks. If zipalign is absent and our fresh JAR/v1 signed ZIP needs alignment, a new plain ZIP32 copy preserves *all* decompressed entry bytes including signature records, verifies pre/post authentic JAR signature, independently rereads all entry hashes, and rejects modern/unknown signing blocks, detached signing sidecars and unknown gaps/descriptors/trailers. No signature content is rewritten. The official SDK check is explicitly labeled unavailable if absent. JAR verification and ZIP alignment do not prove Android signing scheme/loader compatibility. Stop on refusals. Only final local APK and local JSON receipt are written; no installation step. Share only JSON/diagnostic text.

## Verified host tests
```sh
python3 -B -m unittest discover -s implementation/tests -p test_build_observer_package.py -v
```

42/42 tests passed on Linux Python 3.12, including the exact published transformer's own synthetic fixture through packaging, unauthorized prefix/wrapper/state/PHDR modifications, JAR/ZIP signature metadata boundaries, ordinary v1-only alignment content and fake-verifier failure checks, native and non-target readback, certificate parsing and exclusive output refusal. Fake JAR signature contents are explicitly fictitious; no signing key, real APK, real SDK or Android fixture was executed in this lane. Separately recorded transformer 22/22 structural, actual-placement host 1,024/1,024 twice and earlier synthetic executable fixture 6,144/6,144 remain separate evidence. Actual owner generation, candidate hash, cryptographic signing and loader/log behavior pending.
