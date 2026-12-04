# Interconnect

**Status:** stub, proposed / pending owner approval. Not implemented. Mapping to live apps is TBD except where existing fields have been observed.

Interconnect is how shared finding and provenance records are projected into, or read from, related apps without inventing a second source of truth.

## Inputs

- A finding record and its provenance record.
- A named target system.

## Outputs

- A projection the target can accept, or a documented refusal.
- A custody step recording the projection (and any field that could not be mapped).

## Schema

- Finding records may carry an optional `truthbeacon_interop` object ([schemas/finding-record.schema.json](../schemas/finding-record.schema.json)). Until a mapping is approved, `mapping_status` stays `unmapped`.

## What is known about Monstrum Truth Beacon (observed, not designed here)

From the Truth Beacon / MONSTRUM documentation in the related public repo and local copies:

- Ledger fields on new records include: `id`, `text`, `status`, `hash`, `hashAlgorithm`, `rounds`, `tags`, `createdAt`, `updatedAt`, `sources`, `notes`, `broadcasts`, `lastBroadcastAt`, `demo`, and review `history`.
- `status` values: `unresolved`, `probable`, `certain` (older `verified` / `disputed` / `unverified` values migrate to that set).
- SHA-256 fingerprints the exact trimmed submitted text. A fingerprint match means the text is unchanged, not that the claim is true.
- The SWARM tab is **local attestations only**, not a peer network and not an AI verifier. Two local rounds may label a claim `PROBABLE`, four may label it `CERTAIN`. `CERTAIN` is a local confidence label, never independent verification.
- Published JSON Feed 1.1 items (non-demo `CERTAIN` claims) include a `_truthbeacon` block with status, SHA-256, round count, and http(s) sources.

**Assumption / TBD:** a later, approved mapping might carry an experiment finding into a Truth Beacon ledger as a new `UNRESOLVED` claim (the same way followed feeds are saved), with the experiment verdict and provenance in notes or an extension block — and must not auto-assign `CERTAIN`. This is not approved and is not implemented.

## What is known about the Monstrum Integrity Swarm

The original proposal describes the Integrity Swarm as an existing *concept* to be extended. The two-page summary lists it as existing as a concept, not as a built prototype. There is no implemented Integrity Swarm API on disk to map to. Interconnect with that swarm is TBD.

## What is known about the Manifestation Operating System (MOS)

From the MOS specs on disk (`01-architecture.md`, `03-riverpod-state.md`, `04-drift-repository.md`, and the folder-structure note): MOS is specified as a local-first Flutter / Riverpod / Drift app with a 72-agent council, journal, goals, resonance score, experiment log, and an Integration Gateway that names a Sanctuary connector. The generic peer interface is `ExternalNode` (`connect`, `disconnect`, `send`, `receive`). A finished connector and a live interconnect are not implemented here.

The proposed Sanctuary-side mapping is [mos-connector.md](mos-connector.md). It is not approved and is not implemented. Transport and authentication are TBD. Resonance scores and council outputs, if ever exchanged, are self-reflection data marked `speculation_or_interpretation`, not empirical measurement and not diagnostic or ranking signals.

## Governance constraints

- Do not treat a Truth Beacon local label as an experiment verdict, or the reverse, without an approved mapping.
- Do not drop contradictions, gaps, remaining uncertainty, minority views, consent, or environmental accounting in order to fit a target format. If a target cannot hold a field, record that as a gap in the custody step.
- Interconnect must not create a new wall around findings (handoff success criterion).
- No publish or push of someone else's claim into a public feed without their consent.
