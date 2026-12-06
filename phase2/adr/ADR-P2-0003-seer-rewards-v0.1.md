# ADR-P2-0003: Seer rewards v0.1, no-cost recognition

- **Date:** 2026-12-06 (America/New_York)
- **Status:** proposed / pending formal merge into the root `DECISIONS.md` (not edited here). The no-cost direction was given by the owner on 2026-12-06.
- **Related:** ADR-0010, ADR-0011, ADR-0007, charter constraints 1, 2, 4, 6, 7, 9, [SEER_REWARDS_DESIGN_STUB.md](../SEER_REWARDS_DESIGN_STUB.md).

## Context

The owner defined a Seer rewards program (monetary rewards and community aid, graduated through matrix stages, no Seer paywalls) but left amounts and mechanics blank (ADR-0010). On 2026-12-06 the owner said to work on a structure that works best for now, because the store is the priority and their main source of income.

## Decision

1. Adopt **v0.1 as a no-cost / very-low-cost recognition structure**: participation acknowledgements, future stage badges, contributor acknowledgement, optional public credit with separate consent, and (not yet issued) non-cash community credits that may later be used for community aid or priority help, never for access.
2. **Commit no money.** Paid rewards stay a later path behind documented gates (funding that is not Seer payments, legal and tax review, the Mistral research-license constraint, owner-set amounts, stage rules, and owner approval). See the design document, §4.
3. Recognition is **opt-in**, **never a ranking of people**, and **never diagnostic**. The core principle stands: difference is density, not rank.
4. **Matrix stage names remain TBD.** They are not defined in the repository or the handoff, and none are invented. v0.1 issues no matrix-stage badges.
5. The prototype may show a minimal opt-in acknowledgement display, stored locally only, and persisted only if the person also chose to save on this device.

## Consequences

- The store can stay the present income path without a Seer paywall and without spending money the owner does not have.
- A later paid program can be added only after the gates; implementers must not slip amounts, payouts, or research-licensed model outputs into v0.1.
- How matrix progress will be recognized without ranking people remains an open design problem for the owner.

## Open

Merge into `DECISIONS.md`; owner definition of matrix stages, funding, and any later paid program.
