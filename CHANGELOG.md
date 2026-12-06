# Changelog

All notable changes to the Sanctuary Network home base are recorded here.  
The academic rewrite of the original proposal is documented separately in [changes.md](changes.md).

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versioning follows [SemVer](https://semver.org/). Dates are in America/New_York.

## [0.6.0] - 2026-12-06

Owner's five lock answers applied (ADR-0018 accepted, ADR-0019). **PREREGISTRATION.md locked as v1.0**, tag `preregistration-v1.0`, lock commit (timestamp of record) `266ecd055a491ddfcbfc9840e06fd0f176a1ce4a`. Mock adapters only; nothing spent; no live model run; no Zenodo upload.

### Changed
- PREREGISTRATION.md: cross-checker is Mistral Large 3 (2512); deviations D1-D7 and open conditions O1-O5 in section 9; Corpus B at most 74 claims with a memorisation caveat (sections 3 and 7); H1 wording names the section 5 metric; status LOCKED.
- config: `mistral-large-2512` is the cross-checker; FP8 recorded for Qwen and Llama; `hosted_api_estimate` block in energy_logger.yaml (no coefficients yet).
- data/MODEL_LICENSES.md (Large 3 2512 is Apache-2.0; 2411 kept as retired record), docs/PROVIDER_CHECKS.md (owner decisions), DATA_CARD (Corpus B caveat), README, 90-day plan, phase doc, candidates CSV banner.

### Added
- `sanctuary_p1/energy.py: estimate_hosted` (token-based estimate or "not measured"), tests, `docs/PREREGISTRATION_TIMESTAMP.md`.
- Zenodo package rebuilt from the lock commit (outside the repo, `/workspace/sanctuary-network-archives/zenodo/`); still not uploaded (no token).

## [0.5.0] - 2026-12-06

Owner answers applied (ADR-0017) and the Mistral-Large-Instruct-2411 retirement logged as a deviation (ADR-0018, proposed). Still mock adapters only; nothing spent; no accounts.

### Added
- `docs/PROVIDER_CHECKS.md`, `docs/cost_estimate_output.txt`, `scripts/estimate_cost.py`: primary-page checks of Mistral, DeepInfra and OpenRouter (2026-12-06) and a cost estimate (about $0.8 to $4.2, budget $5).
- `data/corpus_b/CANDIDATES_FOR_OWNER_REVIEW.csv` (74 candidates, DRAFT - NOT APPROVED), built by `scripts/build_corpus_b_candidates.py` with verbatim-quote checks.
- `sanctuary_p1/scoring.py` (contested scored as not_enough_info) and tests.
- ADR-0017, ADR-0018. PREREGISTRATION.md section 9 (deviations D1-D6).
- GitHub Discussions enabled on the repository as the feedback platform.

### Changed
- Corpus A is SciFact's official dev set (112 NEI / 124 supports / 64 refutes). New split SHA-256 `7281c4c3f6aa48ae118fd37636d2be3a02427624571d842b19fb00b989cd978e`; 100 dev / 200 test.
- Seed confirmed: `data/PROPOSED_SEED.txt` renamed `data/SEED.txt` (seed SHA-256 `5f2b7424...59b8`). `scripts/generate_proposed_seed.sh` renamed `generate_seed.sh`.
- PREREGISTRATION.md: seed, split hash, Corpus A, deviations filled in; version 1.0-rc, **not locked**. No tag.
- config: models.yaml (retired status, proposed substitutes, candidate providers), energy_logger.yaml (US for DeepInfra, EU for Mistral, pending a funded provider).
- Phase Two has no fixed start week (ADR-0014 amended); feedback moves to GitHub Discussions with a public-posting notice.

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
