# Origin-qualified provisional replacement witness

Previous pinned source [d05663c](https://github.com/despairarc000/cfmobileoffline/blob/d05663cd14bf7e19412777f4a2f1fce87d709f73/implementation/README.md) corrected initial binder ownership and withheld replacement entirely. This candidate restores **only a provisional staged replacement receipt** when the original caller relationship is explicitly witnessed. Not an actual game repair, no original payload changes.

## Original evidence and new interfaces

All 13 exact narrow archival source-range digests independently matched the previous manifest. Six additional original displaced sites are now in the bounded host comparison. The two original replacement routines save 36 registers-bytes (nine registers), allocate 52 local bytes, and call binders after setting both r0/r1 to the returned clone. Their first r0 is actually TD, unlike the binder itself. The original retirement iterator still has r4 as iterator and r5 as old health immediately before loading TD into r5; r6 contains the old slot. Normal source calls and returns are:

| Stage | GR | BL |
|---|---|---|
| Prior native Destroy-return witness | 0x59e624 | 0x59e624 |
| Verify old iterator/HP/slot before manager load | 0x59e69c | 0x59e738 |
| Original manager entry | 0x4fb550 | 0x4fb774 |
| Retirement iterator's manager return address | 0x59e6cc | 0x59e768 |
| Manager binder return address | 0x4fb758 | 0x4fb97c |
| Normal manager terminal | 0x4fb75c | 0x4fb980 |

Core candidate:

1. Hold original selected death-latch and returned Destroy-request identity, old iterator pointer and original parent frame. Request return is not removal.
2. An observed selected pre-manager-overwrite event must match old HP, iterator, frame, slot, and manager. At the selected manager entry require this origin, current manager r0, exact slot, parent frame and side-specific original return LR; record manager entry SP and the item/roster values.
3. At binder entry require exact selected origin, parent frame and SP = manager entry SP minus 88; exact native return, same clone in r0/r1, expected independent item/roster stack words and original replacement flag. Reject reuse of any previous root/component address. Original binder health/controller/root/return gates remain and check the binder frame.
4. Binder terminal stages the new birth but does not publish it. Keep the prior retirement classification. Only exact normal manager terminal, original parent frame, observed binder completion, mode/manager and timed-end guard permits fresh provisional publication. Any unsupported ordering clears publication and poisons scope. No live activation occurs.

## Test results

- 208 ordered scenarios (52 per side and load bias), 128 APSR/GE families; 2,612/2,612 exact GPR/APSR/VFP/SP/continuation and 2,612/2,612 write-boundary comparisons with original displaced sites in the bounded host interpreter.
- Positive initial and distinct replacement controls retain prior semantics (new life only after manager terminal).
- Explicit missing/wrong origin, wrong iterator, wrong manager, wrong call return, wrong binder frame, wrong clone alias, wrong inherited arguments, parent return without binder, and timed-end during staged replacement are refused. Old component/address reuse and post-replacement delayed callback controls also pass.
- Authored proposed block 7,132 bytes SHA-256 099249ad178d793e48593b1554ea761c4e6f5661bd1307727c0efa6b07f0e678, 18 sites. Inline branch-skipped literal pools keep all literal loads in range; manifest's legacy instruction_bytes value denotes complete encoded span including inline literal data, not a count of decoded executable opcodes. Hypothetical placement only; actual ELF mapping/unwind not evaluated here.

The test uses exact original narrow archived ranges and executes original displaced words plus candidate wrapper bytes, not surrounding Unity functions. Its actor/component/frame/clock contexts are supplied fixtures. No original full ELF rehash for this narrow test; the full-input CLI refuses incorrect SHA and mappings. Counts overlap earlier tests and are not gameplay prevalence or independent Android trial counts.

```sh
node generate_lifetime.js
node test_lifetime_host.js /path/to/owner-authorized/exact/libil2cpp.so
```

## Critical remaining boundary

This proves host handling for a supplied, serialized sequence, not real actor lifetime, true Unity Start/root/registry membership, actual destruction/neutralization or absence of exceptions. Stack addresses, raw pointers and caller-return addresses can repeat. A real interrupted/unwound owner transaction could outlive a stale private stamp; an external authenticated invocation/epoch, teardown/reset/cancellation journal and actual native coverage/order are still necessary. The earlier frame and clone facts do not establish production authenticity. All LIVE_READY, removal-confirmed and origin-time-valid fields remain zero. No production policy consumption, native insertion, APK or phone test.
