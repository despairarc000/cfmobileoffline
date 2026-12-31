# Normal-speed ordinary TDM repair selection and compatibility

**Source-only, read-only integration preflight.** This implements an exact selection interface for the already authored components; no game bytes are generated or modified. The source is deliberately not an APK builder or ELF transformer. The old exact Phase2 adapter's three-component behavior is not quietly changed.

## What to select

| Scope | Authored recipe rows | Goal |
|---|---|---|
| `stock` | none | Comparison baseline |
| `phase2` | observer, death_gate, stale_guard | Preserve exact previously reviewed Phase2 arrangement |
| `death-movement` | death_gate | Isolate narrow movement stop condition |
| `stale-action` | stale_guard | Isolate stale-target action check |
| `lethal-credit` | lethal_credit | Isolate later positive hit attribution with active timed scope |
| `timed-respawn` | respawn_gr + respawn_bl | Omit only qualified replacement requests after exact timed-result admission |

The selector emits exact source pins, expected original entry digests, replacement transfer and payload digests, reservations, verified external edges and an explicit nondeployment status. No original code bytes or executable payloads appear in its output. Scope names are internal developer test selections, not owner-approved local trials. It refuses arbitrary stacking or half of the two-side respawn remedy. Each future trial remains attributable to its one selected candidate. Existing `phase2` remains a legacy combined candidate, not actual device evidence.

## Verified placement

Reviewed hypothetical RX base `0x1081000`, 4,096-byte page. Original ELF program headers, executable mapping and original native hash all checked from the already retained evidence. Ranges relative to RX are half-open.

| Allocation | Reservation | Actual payload bytes |
|---|---:|---:|
| New descriptor-table reservation | 0x000–0x200 | No new table generated |
| Observer | 0x200–0x400 | 144 |
| Death movement | 0x400–0x600 | 412 |
| Stale action | 0x600–0x800 | 380 |
| GR side entry | 0xA40–0xA60 | 12 |
| BL shared body | 0xA60–0xC00 | 400 |
| Lethal credit | 0xC00–0x1000 | 628 |

The separate normal Phase2 observer's flag, if selected, reserves RW+0x200..0x204. All six normal rows fit distinct capacities. All 15 unique nonempty subsets of the four independently selectable repair groups pass **only static placement checks**. The full set also passes static transfer analysis: actual SHA-pinned original relocated-word comparisons, file-backed executable mappings, authored payload digests/instruction boundaries, old/new B versus BL semantics, and external branches. The GR wrapper's transfer must target the BL body +8; no standalone GR or BL. No declared edge touches another changed original-entry word or another component's data/literal space.

**Stationary exclusion:** the separate diagnostic uses reservation 0x800..0xC00, overlapping both respawn rows despite not overlapping their actual emitted byte lengths; its observer also uses the same entry with distinct marker payload. It is rejected as a scope. The stationary diagnostic is not the normal-speed control.

**Do not pass this new selection output into the old d165d9f transformer.** Its exact pinned manifest, three fixed slots, ordinary nonlinked B transfer, and prohibition on indirect transfers cannot be repurposed by renaming files or substituting the new manifest. Spawn wrappers include linked BL entry transfers and an intentional BX LR return for the shared body. A future independent scope-aware native-layout/verification adapter must enforce this additional contract, not simply relax the old checks.

## Verification evidence

Six explicit scopes and 15 subset layout checks passed against the exact original archive; 17 negative controls rejected incorrect raw input, changed manifest, wrong expected word/payload/entry/edge properties, duplicate components, modified-original-entry target, invalid descriptor reservation, stationary collision, incomplete paired side and unsupported multi-selection. The test suite runs without writing game or output bytes. See [receipt](../evidence/receipts/NORMAL_SPEED_GUARD_SCOPE_PREFLIGHT.json) for exact controls.

Original method/section semantics were separately exercised by the pinned [full credit replay](https://github.com/despairarc000/cfmobileoffline/blob/ce7f5e52fa24a672ea4ba8d337bdc959c380f8c9/research/TEAM_DEATH_RESULT_BOUNDARY_REPLAY.md) and [full timed-result retirement iterator replay](https://github.com/despairarc000/cfmobileoffline/blob/e99c99b951c5e6604801d8547e553e1cd7a38796/research/TEAM_FULL_RETIREMENT_RESULT_REPLAY.md). Those are independent bounded ARM host results, not this static composer's behavioral tests. The spawn and credit predicates deliberately retain stock scoring pathways outside their narrow scope; **they do not freeze final team scores after result admission**. A later stock death update may still award the point. Interaction frequency, order, actual manager/lifetime identity, normal-speed owner baseline, loaded native code and unwind are unproven. No new unwind coverage is proposed or verified. Static consistency does not prove mixed runtime safety.

## Reproduce from pinned inputs

Python 3.12 standard library. The archived original native must match the exact source hash, 16,776,768 bytes; no APK. Point to read-only authored manifest files at the exact refs encoded in the selector:

- Phase2 `d165d9feaf0d9743f11b041daa14769e87eeaba8:implementation/manifest.json`.
- Spawn `f3e94fe119c63a3f72dfd44dc4bb66cc9f342f49:implementation/spawn_manifest.json`.
- Credit `a9d7a338c69d4471f87d43f19c52a60f889b08f2:implementation/manifest.json`.
- Stationary `72b7b400072fb728cbd4b763713f381219538173:implementation/manifest.json`, used solely for exclusion checks.

```sh
python3 -B implementation/select_normal_scope.py "$NATIVE" timed-respawn --phase2 "$PHASE2" --spawn "$SPAWN" --credit "$CREDIT" --stationary "$STATIONARY"
python3 -B implementation/test_select_normal_scope.py "$NATIVE" --phase2 "$PHASE2" --spawn "$SPAWN" --credit "$CREDIT" --stationary "$STATIONARY"
```

**Decision:** source planning preflight complete; generated ELF, local packaging, installation and device release not admitted. Choose the scope based on actual symptom/evidence, not automatically the largest collection of guards. No package delivery or phone command here. 
