# Phase Two changelog

Entries here are Phase Two only, to avoid colliding with Phase One edits to the root `CHANGELOG.md`. The lead can fold these into the root changelog on the next version. Dates are America/New_York.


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
