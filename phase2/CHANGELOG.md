# Phase Two changelog

Entries here are Phase Two only, to avoid colliding with Phase One edits to the root `CHANGELOG.md`. The lead can fold these into the root changelog on the next version. Dates are America/New_York.


## [Unreleased] - 2026-12-06 (Integrity Swarm first build)

### Added
- `phase2/swarm/`: first working Monstrum Integrity Swarm, **mock adapters only**. Local orchestrator (`verify.request` in, `verify.result` or `verify.refusal` out), code roles (`scoper`, `retriever`, `verifier`, `cross_checker`, `contradiction_finder`, `gap_reporter`, spawn-only `second_opinion_verifier`), proportional tiers, bounded non-recursive Spawn (depth 1, at most 2 children, model-call budget, decisions logged), per-run CodeCarbon accounting, PROV-O export through Phase One's exporter plus role and spawn triples, schema validation, request guards (people, consent, self-reflection sources, license), live adapters that refuse. See `phase2/swarm/README.md`.
- `phase2/swarm/tb_export.py`: Truth Beacon JSON-import file writer for demo and mock output, following the TruthBeacon Maintainer's rules (`unresolved`, `rounds` 0, lowercase tags, `imported-sanctuary` history, ids outside notes, no `createdAt` or `updatedAt`, stable ids). `mapping_status` stays `unmapped`.
- `phase2/adr/ADR-P2-0004-integrity-swarm-first-build.md` (proposed). The brief suggested 0002, which was already taken.
- Prototype: optional, collapsed **Investigate this claim (example / mock)** section on each example finding page, from stored output in `phase2/examples/swarm-mock-runs.json` (also `.ttl` and a Truth Beacon demo import file). Runs nothing; typed text never reaches the swarm.
- Tests: `phase2/tests/test_swarm.py` (Python, scripted test double for disagreement cases) and `phase2/tests/swarm_ui.test.js` (jsdom, optional).
- `phase2/notes/truthbeacon-maintainer-answers-2026-12-06.md`.

### Changed
- `ARCHITECTURE.md` §4.2 to §4.5 rewritten to match the TruthBeacon Maintainer's answers (items 1 to 4, conflicts (a) to (h)): §4.5 marked answered, the hand-off is now `#c=` for a bare claim plus Truth Beacon JSON import for the full finding, and a ledger-side guard is noted as needing the owner's approval. §0, §3, §5, §6 updated for the swarm build.
- `OWNER_REVIEW_NEEDED.md` item 7: build started. New section D (S1 to S5).
- Prototype server allow-list gains `swarm-mock-runs.json`. About page text updated to say mock swarm runs are shown for examples only.

### Notes
- No Phase One files, `PREREGISTRATION.md`, `data/`, Truth Beacon, or MOS files were edited. Nothing was pushed, published, or sent. No other agent was messaged.
- No real verification exists. Mock verdicts are hash-chosen placeholders.

## [Unreleased] - 2026-12-06 (owner answers applied)

### Added
- Seer rewards v0.1 no-cost structure in [SEER_REWARDS_DESIGN_STUB.md](SEER_REWARDS_DESIGN_STUB.md): opt-in acknowledgements, future stage badges (names TBD), optional public credit (not published here), community credits described but not issued. Path to paid rewards is gated. No money committed.
- Minimal opt-in acknowledgement display in the prototype (local only; persisted only if saving is on).
- [adr/ADR-P2-0002-promotion-placement.md](adr/ADR-P2-0002-promotion-placement.md) and [adr/ADR-P2-0003-seer-rewards-v0.1.md](adr/ADR-P2-0003-seer-rewards-v0.1.md).
- End-of-stage book promo (owner "A & B") after Explore (once a question is submitted), My data (after recognition), and Step back. Home panel kept. None on consent, findings, or About.
- Agent-run accessibility audit and [ACCESSIBILITY_REPORT.md](ACCESSIBILITY_REPORT.md). Real-user testing remains pending.

### Changed
- Dismissal of promotions is remembered across visits only when "save on this device" is on.
- [docs/PROMOTION_POLICY.md](../docs/PROMOTION_POLICY.md) records placement A & B.
- [OWNER_REVIEW_NEEDED.md](OWNER_REVIEW_NEEDED.md) updated for the 2026-12-06 answers.

### Notes
- `phase2/swarm/` and ARCHITECTURE.md §4 were not edited (another worker).
- This update is a local commit only; the Phase One worker handles pushing.

## [Unreleased] - 2026-12-06

### Added
- `phase2/ARCHITECTURE.md`: Accessible Sanctuary design, Integrity Swarm design (concept, not built), Truth Beacon field mapping (proposed), MOS connector alignment, success-criteria check.
- `phase2/prototype/`: local Accessible Sanctuary prototype. Consent and opt-out, question explorer, structured feedback from example findings, export and delete, accessibility baseline, environmental accounting display, home-only dismissible book promotion.
- `phase2/examples/`: invented example findings and provenance (validate against `schemas/`), prototype accounting file, and the script that rebuilds them.
- `phase2/SEER_REWARDS_DESIGN_STUB.md`: owner-defined concept only. Amounts and mechanics TBD.
- `phase2/OWNER_REVIEW_NEEDED.md`: owner-pending and blocked items.
- `phase2/adr/ADR-P2-0001-prototype-stack-and-scope.md`: proposed.
- `phase2/tests/`: Python and Node tests.

### Notes
- No Phase One files, `PREREGISTRATION.md`, `data/`, root docs, Truth Beacon, or MOS files were edited.
- Nothing was pushed or published.
- Byline used: Richard Paul Shover II (writing as Boris Scarz Sanctuary Wolf), Independent Researcher, The Sanctuary Network.
