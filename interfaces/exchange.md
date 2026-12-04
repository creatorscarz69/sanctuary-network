# Exchange

**Status:** stub, proposed / pending owner approval. Not implemented.

Exchange is how finding records and their provenance move between apps or agents without creating new walls, and without silently dropping uncertainty, dissent, or consent state.

## Inputs

- One or more finding records ([schemas/finding-record.schema.json](../schemas/finding-record.schema.json)) and the provenance records they reference.
- A destination (another module, a file export, or a later interconnect target).
- The sender's agent identity and the consent state attached to each record.

## Outputs

- The same records, or a documented subset, still schema-valid.
- A custody step recording the transfer (when, by whom, hash of the payload).
- If a record cannot be sent because of consent, license, or opt-out, a refusal is returned; the finding is not copied anyway.

## Schema

- Reads and writes: finding records and provenance records.
- Must preserve `epistemic_class`, `contradictions`, `gaps`, `remaining_uncertainty`, `minority_views`, `consent`, and environmental accounting. These fields must not be stripped to make a payload "cleaner."

## Governance constraints

- Opt-out and withdrawal are honored at the point of exchange. A withdrawn record is not forwarded.
- Minority views travel with the finding. Exchange must not collapse them into a single consensus statement.
- No new access wall that the sender and recipient cannot inspect (charter: findings flow between apps without creating new walls; core access remains open).
- Human participants control what they share.

## Envelope

When findings move over a session with a peer such as MOS, they are wrapped in the draft [exchange envelope](../schemas/exchange-envelope.schema.json). See [mos-connector.md](mos-connector.md). The envelope does not replace this interface or permit dropping required finding-record fields.
