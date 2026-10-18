# Knowledge-system schema

This repository separates recovered facts from interpretation and design. Every substantive record must answer four questions: **what is claimed, where did it come from, how confident are we, and what would falsify it?**

## Confidence vocabulary

- **High** — directly supported by a hash-pinned repository artifact, mapped native instruction/call, or an observed test result. The exact scope must still be stated.
- **Medium** — a strong interpretation supported by several static clues or an external API contract, but missing runtime ownership, full disassembly, or build-specific validation.
- **Low** — a plausible hypothesis, analogy, or proposal that has not been verified against this game's runtime.

Confidence is not the same as importance. A low-confidence hypothesis can still be the next best experiment.

## Finding record

Use this shape in Markdown tables or prose:

| Field | Required content |
|---|---|
| Claim | One falsifiable statement, not a broad narrative |
| Confidence | High / medium / low |
| Evidence label | confirmed-static / confirmed-runtime / user-observation / inferred / proposed |
| Provenance | File, method/RVA, commit, hash, or external URL |
| Reasoning | How the evidence supports the claim |
| Boundary | What the evidence does not establish |
| Falsifier / next test | The smallest test that could disprove or refine it |

## Module boundaries

- `findings/` — reverse-engineering facts and constrained interpretations.
- `experiments/` — test plans and result records; plans are not results.
- `decisions/` — architecture choices and implementation gates.
- `vault/legacy/` — preserved historical source documents; read only for migration context.
- `vault/` — curated reports and handoffs retained for compatibility with the existing router.
- `evidence/` — immutable or hash-pinned artifacts and their provenance.

## Reading order

Start at `knowledge-system/README.md`, then `icm/ROUTES.json`, then the topic module. Do not infer runtime behavior from a proposal or from a method name alone. Do not start native implementation until the applicable decision gate is satisfied.
