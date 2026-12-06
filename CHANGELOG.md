# Changelog

All notable changes to the Sanctuary Network home base are recorded here.  
The academic rewrite of the original proposal is documented separately in [changes.md](changes.md).

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versioning follows [SemVer](https://semver.org/). Dates are in America/New_York.

## [0.4.0] - 2026-12-06

Phase One infrastructure (execution prompt v1.0), **mock adapters only**. Proposed / pending owner approval (ADR-0016). Committed locally; not pushed.

### Added
- `sanctuary_p1/` package: SciFact loader and seeded split, gold-free inputs, C1/C2/C3 runners, mock and (refusing) live adapters, CodeCarbon wrapper, records builder, JSON Schema 2020-12 validation, PROV-O Turtle exporter, dry run.
- `data/PROPOSED_SEED.txt`, `data/scifact_split.json` and its manifest (PROPOSED; PREREGISTRATION.md not locked).
- `data/corpus_b/` templates and blank gold-label sheets (Corpus B blocked on the owner's claim list).
- `config/` (models, experiment, energy_logger), `scripts/`, `tests/`, `Makefile`, `requirements.txt`, `requirements-lock.txt`.
- `OWNER_REVIEW_NEEDED.md`, `docs/PHASE_ONE_INFRASTRUCTURE.md`, `reports/model_access_log.csv` (BLOCKED rows), ADR-0016.

### Changed
- `.gitignore`: `data/external/`, `runs/`, CodeCarbon CSVs, pytest cache, and the relayed execution prompt.
- DATA_CARD: Phase One preparation section. 90-day plan: pre-Week-1 infrastructure row (partial). README: status and Phase One infrastructure pointer. PREREGISTRATION change log: pointer to the proposed values (placeholders unchanged).

### Blocked (owner-review-needed)
- C6–C7 model access and quantization, live inference, the pre-registration lock and tag, archive upload, Corpus B.

## [0.3.3] - 2026-12-06
- ADR-0015 (accepted by owner): byline confirmed as Richard Paul Shover II (writing as Boris Scarz Sanctuary Wolf), Independent Researcher, The Sanctuary Network. Applied to PREREGISTRATION, README, CONTRIBUTORS, LICENSE, DATA_CARD, the two-page summary, and the Phase One protocol; PREREGISTRATION gains a contact line.

## [0.3.2] - 2026-12-06
- ADR-0014: owner name Richard Paul Shover II added to the byline docs; Phase Two runs in parallel (start week TBD).

## [0.3.1] - 2026-12-06
- ADR-0013: MOS is Seer-facing; no Seer paywalls bind the MOS UI (owner decision).

## [0.3.0] - 2026-12-04

### Added

- [interfaces/mos-connector.md](interfaces/mos-connector.md): proposed Sanctuary-side interface for the Manifestation Operating System (MOS) `SanctuaryConnector` / `ExternalNode` (`connect`, `disconnect`, `send`, `receive`).
- [schemas/exchange-envelope.schema.json](schemas/exchange-envelope.schema.json): transport-agnostic message envelope (`id`, `type`, schema version, provenance, consent scope, timestamps, SHA-256 hash, environmental accounting).
- ADR-0012 in [DECISIONS.md](DECISIONS.md) (proposed, 2026-12-04).

### Notes

- Defaults: nothing leaves a MOS device without explicit per-item consent; journal entries are private by default; resonance scores and council outputs are self-reflection only (`speculation_or_interpretation`), never diagnostic or ranking signals.
- Transport, authentication, and a live Verify endpoint remain TBD. This does not start Phase Two construction (ADR-0004).
- The MOS starter's `SanctuaryConnector` is an in-memory `StubNode` (no network, no protocol). The Dart sketch tells that stub how to carry the exchange envelope; this repository does not modify the MOS tree.

## [0.2.1] - 2026-12-04

### Changed

- Filled the two Gumroad purchase links in [docs/PROMOTION_POLICY.md](docs/PROMOTION_POLICY.md), the Phase Two document, and ADR-0011, from owner-supplied URLs checked against the live listings the same day.

## [0.2.0] - 2026-12-04

Owner updates after v0.1.0. Contact email, the Phase One model trio, verified SciFact licenses, Seer rewards / no Seer paywalls, and a book-promotion policy. Documents remain pre-prototype; no experiment code or results.

### Added

- [data/DATA_CARD.md](data/DATA_CARD.md): Corpus A (SciFact) licenses verified from primary sources, including the Hugging Face metadata discrepancy.
- [data/MODEL_LICENSES.md](data/MODEL_LICENSES.md): license notes for the owner-selected model trio.
- [docs/PROMOTION_POLICY.md](docs/PROMOTION_POLICY.md): occasional, clearly labeled spots for the owner's manuscripts (accepted ADR-0011).
- Charter non-negotiable 9: no Seer paywalls. Seer rewards program described in [phases/phase-2-accessible-sanctuary.md](phases/phase-2-accessible-sanctuary.md).
- ADRs 0007–0011 in [DECISIONS.md](DECISIONS.md) (accepted, 2026-12-04).

### Changed

- Contact email set to scarzfrmgod@gmail.com (Code of Conduct enforcement contact, README, summary, and related docs). Surname remains [OWNER SURNAME TBD].
- Pre-registration, README, 90-day plan, and Phase One protocol name the model trio. Quantization, hardware/API access, and seed stay TBD.
- SciFact license is no longer listed as unconfirmed; official terms and the Hugging Face tag conflict are documented.

## [0.1.0] - 2026-12-04


First versioned snapshot of the home base. **Draft / pre-prototype.** No experiment code or results. Documents and schemas are proposed, pending owner approval.

### Added

- [CHARTER.md](CHARTER.md): core principle, eight non-negotiables, open-critique-of-founder clause, handoff mandate, and the handoff success criteria quoted verbatim.
- [DECISIONS.md](DECISIONS.md): dated ADR log, beginning with workspace-as-home-base on 2026-12-04.
- Draft JSON Schemas: [schemas/provenance.schema.json](schemas/provenance.schema.json) and [schemas/finding-record.schema.json](schemas/finding-record.schema.json).
- Interface stubs: Observe, Exchange, Verify, Spawn, Interconnect under [interfaces/](interfaces/).
- [phases/phase-1-source-verification.md](phases/phase-1-source-verification.md): draft experiment protocol, aligned with the existing 90-day plan and [PREREGISTRATION.md](PREREGISTRATION.md).
- [phases/phase-2-accessible-sanctuary.md](phases/phase-2-accessible-sanctuary.md): short skeleton only.
- Root working copies of the 2026-12-03 repo-starter documents (the original pack is preserved unchanged under [repo-starter/](repo-starter/)).
- `.gitignore` excluding outreach lists, the internal handoff note, and generated binaries from version control.

### Notes

- `Sanctuary_Network_Handoff_Specification.md` and `DISTRIBUTABLE_PROMPT.md` are referenced by the local handoff note and remain missing.
- Placeholders still open: owner surname, contact email, the 2–3 models to compare, SciFact license confirmation, and pre-registration seeds/split hashes.
