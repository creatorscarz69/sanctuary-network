# Shared interfaces (stubs)

**Status:** stubs, proposed / pending owner approval (2026-12-04). These are short specifications, not implementations. The MOS connector and exchange envelope were added at home-base v0.3.0.

The handoff requires five shared interfaces so Sanctuary modules, the Monstrum Integrity Swarm, Monstrum Truth Beacon, and future tools can interconnect through the provenance schema and finding records:

| Interface | Stub | Primary schema | Phase One use |
|---|---|---|---|
| Observe | [observe.md](observe.md) | Provenance (sources, retrieval, hashes) | Retriever; corpus loaders |
| Exchange | [exchange.md](exchange.md) | Finding record + provenance | Moving findings between tools, without new walls |
| Verify | [verify.md](verify.md) | Finding record + provenance | Verifier and cross-checker; scoring |
| Spawn | [spawn.md](spawn.md) | (none yet) | **Out of scope** for the 90-day experiment |
| Interconnect | [interconnect.md](interconnect.md) | Optional `truthbeacon_interop` field | Mapping TBD; no implementation yet |
| MOS connector (Interconnect mapping) | [mos-connector.md](mos-connector.md) | [exchange-envelope.schema.json](../schemas/exchange-envelope.schema.json), finding + provenance records | Handshake, consent, and verify/exchange traffic with the Manifestation Operating System; not implemented |

All five inherit the [CHARTER.md](../CHARTER.md) non-negotiables: consent and opt-out, no diagnostic authority over humans, hard separation of empirical measurement from speculation, proportional verification, transparent governance, environmental accounting, and open core access.
