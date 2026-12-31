# FFA marker draw: isolated two-operation candidate, encoded comparison

**HOLD / not installed or released.** This is the smallest count-correction candidate examined for the original fictional offline FFA game (`GR.Start` initial marker and `grAI.oves` retained-life marker, separately). Do not use for TDM or other modes, change character count, health, targeting, scores, respawn/round behavior or bundle data. **No native transform file, game APK, owner install or actual Android trial.** A read-only analysis tool is supplied on this branch, not a patch producer.

## Existing original cause and exact identity

Source: [acb9c517 retained-lifetime audit](https://github.com/despairarc000/cfmobileoffline/blob/acb9c517f85c1f8e3311b258a796f98cfb8fbe01/knowledge-system/vault/ORIGINAL_BOT_LIFETIME_DEEP_AUDIT_2026-12-31.md#1-new-ffa-finding--final-marker-excluded-at-initial-and-replacement-selection), [controller atlas](ORIGINAL_CONTROLLER_MECHANICS_2026-12-31.md). Original owner APK SHA-256 `96bbd6f3f1f1d53a7e4ee6543aa32f302bb22f28ae442edf9375071a50de5209`; native SHA-256 `ed5b510562d576b4607790a5d8741920c3c08a256efb223d95ac045c3455408e`; pinned native Git blob `2401fc1c29241fdfddc91938141e3197adf004a2` archived at `b2a9ec05f39d16f4ea6fda860dd0896f5d737c8f`. Newly checked only seven bounded original byte ranges from that authorized archive, exact blob and per-range SHA verified; no full binary downloaded, redisclosed or transformed. The previous original full native hash is preserved as provenance; the new local script independently refuses any complete input file hash mismatch if run. ARM32 mapped RX scopes, no source C# reconstruction.

For positive marker Count, the original calls integer Random.Range with lower 0 and **exclusive upper Count−1**. Prior actual original-CPU host replay of retained-life state1/2 established the missing final index. The initial path was previously static. For exactly one marker the stock call is Range(0,0); preserving merely selected index0 while changing to Range(0,1) is insufficient because actual RNG state consumption is unknown. Preserve exact original arguments for all signed Count<=1, including invalid/empty data; do not make those collections safe or change their existing guard behavior.

## Candidate: in-place conditional count normalization only

A naive unconditional arithmetic change alters unsupported Count<=1 calls. Borrowing a null-check instruction slot moves r2 preparation before a potential invalid memory read. Do **not** do that. The selected analysis variant makes no changes before successful count read and does not change the original null guard, call target, call-site placement, lower bound or subsequent lookup. Existing unrelated prefab draw is unchanged.

Previously audited exact call-site anchors:

| Scope | Count load | Local preparatory operations examined | Original Range call |
|---|---|---|---|
| GR.Start first-spawn marker only | D15C60 | D15C64, D15C68 | D15C70 |
| grAI.oves state1 marker only | CEB124 | CEB128, CEB12C | CEB134 |

In the verified original, both sites zero r2 and subtract 1 from count into r1; the subsequent original instruction zeros r0. The in-memory analysis variant replaces those two preparatory operations with signed subtraction writing flags, followed by conditional move of the original count into r1 only when signed Count>1. Mathematically: `upper = Count>1 ? Count : signed32(Count-1)`. For INT_MIN the wrapping result remains stock and the signed comparison's overflow-aware condition remains false. The actual lower argument, existing one marker RNG call and ordinary lookups remain unchanged. No altered program headers, code cave, branch trampoline, new call, stack-changing operation or emitted executable.

Why the otherwise omitted r2 and changed APSR do not automatically disqualify this narrow calculation: the exact original direct Range wrapper at 41F964 saves r0/r1, **unconditionally overwrites r2 before reading caller r2** at 41F96C, loads the resolved engine target, and sets comparison flags at 41F97C before branching. Its cached and resolver paths then restore r0/r1 and tailcall the resolved function. Prior r2 setup and incoming condition flags are dead for this exact wrapper path, not a claim about arbitrary functions or all indirect calls. The comparison executes original encoded wrapper instructions with a synthetic cache/resolve stub, as below. Null check and count-read instruction precede the changed slots, so their guard/fault contexts are unaffected within the tested windows.

**Separation:** the analysis code tests one site variant at a time. It is intentionally not a payload-producing or owner-local application script. Do not treat an instruction-level comparison as release of a combined initial+rebirth patch.

## New encoded bounded host evidence

[Receipt](../evidence/manifests/FFA_MARKER_RANGE_CANDIDATE_2026-12-31.json). Authored read-only checker `research-models/ffa_marker_bound_analysis.py` (this branch only): a deliberately narrow A32 interpreter of the actual original encoded windows plus two in-memory variant instructions; not Unicorn, a complete original-function execution, a full game, or a measurement of Android. Exact window SHA-256 constants, direct operation assertions and two load biases (0, +0x02000000). Shared original instruction bytes are never embedded in the published source. With an exact owner-native file, Python reads only after verifying its full SHA-256 and prints a JSON analysis. The archive-window run used the same test function and matched those range digests. Synthetic memory, null-guard stop, cache resolver, RNG return support, valid list backing and marker values. No call into the Unity engine. No inference about actual RNG advancement on unequal bounds.

| Per independent site | Evaluated | Result |
|---|---:|---|
| Positive Count>1 argument pairs, incl signed max, at 2 biases | 8 | New max exactly Count, lower remains 0; all other observed pre-call registers except intended r1/r2 and flags matched. |
| Count<=1 including INT_MIN, negative, zero, singleton | 10 | Exact original lower/upper on supported and deliberately malformed input; no claim malformed lists are legal. |
| Cached or resolver original-wrapper path pairs across all counts | 36 | Same tail target, normalized register/flag state except intended r1, memory accesses/writes, identical resolver target/name pointer and no extra invocation. Resolver output stub, actual icall not executed. |
| Complete Count 1/2/3/10 legal index lookup support, old and variant, at 2 biases | 58 | Actual original lookup instructions select the expected synthetic marker, including previously omitted final marker in variant. Shared valid indices have matching observed lookup state/memory/calls; first-spawn unrelated prefab draw still exactly once with original supplied arguments. |
| Null guard entry and invalid count-pointer read fault pairs at 2 biases | 4 | Same exact stop boundary, register/flag state, call and memory trace. Null handler behavior itself and Android exception delivery are not executed. |
| Supplied Count2 draw → Count1 use counterexample at 2 biases | 2 | Stock index0 is still valid, candidate index1 reaches the existing bounds-failure guard. Actual shrink is not established. |

Counts have different units (pairs vs individual original+variant lookup traces); not a cumulative regression test total. Two sites are independently checked, not two real separate devices. The previously published original CPU revival tests are not rerun. Actual encoded arithmetic/branch/lookup semantics in the narrow interpreter are separate from mapped authentic engine behavior.

| Valid stable count | Stock legal selected indices | Candidate legal selected indices |
|---:|---|---|
| 1 | 0 | 0 |
| 2 | 0 | 0,1 |
| 3 | 0,1 | 0,1,2 |
| 10 | 0…8 | 0…9 |

## Why engine release remains blocked despite this positive result

1. **Root collection must stay valid through lookup.** GR.Start reloads manager root list at D15CC8, and again at D15D38 after original intermediate calls. Each checks bounds before using the selected index. The newly admitted final index can be out of bounds if a list changed between draw and later reads. The supplied shrink fixture demonstrates a definite **conditional behavioral difference**; no claim that this happens normally, or any new actual crash. Do not remove the original checks to make it pass. Require independently justified stable collection ownership/content validity through selection and use, or design a separately reviewed scoped invalid fallback preserving original draws and guards. In normal retained-life `grAI.oves`, original CEB0D0/CEB0E0 sets r4/r6 from the same root then CEB0E4 branches to CEB118; the apparent helper/re-read at CEB10C…114 belongs to the exceptional receiver-null path, not a demonstrated normal race. Even same pointer does not prove list immutability across engine call. The supplied shrink is an adversarial state, not a recovered original runtime sequence.
2. **Actual engine behavior and mode evidence.** No original Android RNG state/distribution, selected level, live list membership/markers, first-spawn vs retained actor identification or resulting gameplay is verified. Candidate intentionally leaves Count<=1 semantics as stock, including potentially invalid values; no generalized spawn fix or new lifecycle behavior. Successful final-index support in a synthetic table alone cannot establish all marker entries are legal spawn locations.
3. **Independent, isolated gate.** First independently review the source/encoded contrast and actual valid stable-list precondition for FFA initial marker alone. Retained-life path remains separate; original lifecycle, ownership and old pending work remain unmodified. Keep prior TDM changes and held candidates separate. No combined package, no install or owner action. If necessary relevant original event evidence is unavailable, keep the release gate closed rather than add unverified code or assume safety.

**Decision:** a much smaller candidate is now supported for stable valid-list marker **selection semantics**, preserving singleton/empty/invalid-count RNG argument and exact pre-count stop behavior in this scope. An unconditional deployable native transformer is not justified without the actual collection-lifetime/marker validity guarantee; do not interpret this as a gameplay repair release. No main code update or physical game change.
