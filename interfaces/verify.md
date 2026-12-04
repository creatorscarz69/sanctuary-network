# Verify

**Status:** stub, proposed / pending owner approval. Not implemented.

Verify is how a claim is checked against sources and a proportional verdict is recorded. In Phase One this is the Verifier and, at a higher tier, the Cross-checker.

## Inputs

- A finding record in progress (`claim_text`, optional gold label only on splits where it is allowed).
- One or more observed sources, via a provenance record (Observe must already have run, or Verify must call Observe first and record that).
- A declared **tier**: `intake`, `single_model`, `majority_vote`, or `cross_checked` (see [phases/phase-1-source-verification.md](../phases/phase-1-source-verification.md)).
- For model agents: exact model family, version, quantization, and a hash of the fixed prompt.

## Outputs

- An updated finding record: `verdict.status` in `{supports, refutes, not_enough_info, contested, error}`, plus `contradictions`, `gaps`, `remaining_uncertainty`, and `minority_views`.
- Updated provenance: verifier identity, confidence if available, custody step, and environmental accounting for that run.
- No output may omit `epistemic_class`.

## Schema

- Writes: [schemas/finding-record.schema.json](../schemas/finding-record.schema.json) and the linked provenance record.

## Governance constraints

- Verification is proportional: a higher tier is not applied automatically to every claim; the experiment assigns tiers by condition.
- A verdict is not diagnostic authority over a person.
- `remaining_uncertainty` is required even when the status is `supports` or `refutes`.
- Disagreement among models is recorded (minority views / contested), not erased.
- Truth Beacon local labels (`UNRESOLVED` / `PROBABLE` / `CERTAIN`) are **not** Verify outputs. They must not be written here until an approved Interconnect mapping exists.
