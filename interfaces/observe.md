# Observe

**Status:** stub, proposed / pending owner approval. Not implemented.

Observe is how an agent or module retrieves a source, records what was seen, and starts a chain of custody. It does not issue a verdict.

## Inputs

- A locator for something to observe: URI, corpus identifier, local path, or a human-provided document.
- A requesting agent (human or software), with enough identity to appear in custody.
- Optional: expected license or rights constraint; if unknown, the output must say so.

## Outputs

- One or more entries conforming to `sources[]` and at least one `chain_of_custody` step in [schemas/provenance.schema.json](../schemas/provenance.schema.json).
- Required on each source: source identity, `retrieved_at`, and a SHA-256 `content_hash` with canonicalization noted when known.
- `environmental_accounting` for the retrieval work, with `measured` set honestly (`false` if metering was not running).
- `epistemic_class` for what was recorded (a hash of bytes is `empirical_measurement`; a gloss of what the text "means" is not Observe's job and belongs on a later finding).

## Schema

- Writes: provenance record.
- Does not write a finding verdict.

## Governance constraints

- Public or openly licensed sources only, until a later approved exception exists. SciFact redistribution must follow [data/DATA_CARD.md](../data/DATA_CARD.md) (official licenses: CC BY 4.0 for claims and annotations, ODC-By 1.0 for abstracts, Apache-2.0 for upstream code; not a single CC BY-NC 2.0 or Apache-2.0 data license).
- No collection of personal data beyond what a participant has consented to provide.
- Observe must not label a person or issue a diagnostic.
- Hash mismatches are recorded; they are evidence about integrity of bits, not about truth of a claim (this matches Truth Beacon's own fingerprint disclaimer).
