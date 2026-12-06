# ADR-P2-0002: Book promotion placement (Home and end of each stage)

- **Date:** 2026-12-06 (America/New_York)
- **Status:** proposed / pending formal merge into the root `DECISIONS.md` (not edited here). The placement itself was chosen by the owner on 2026-12-06 ("A & B").
- **Related:** ADR-0011, [docs/PROMOTION_POLICY.md](../../docs/PROMOTION_POLICY.md), charter constraint 9.

## Context

ADR-0011 accepted occasional, clearly labeled, dismissible promotional spots for *The Garden of Eve* and *A Scar Upon Creation*, with purchases only through external Gumroad links, never inside the research experiment or in front of Seer progress, rewards, or aid. Frequency was left unspecified. The first prototype showed one panel on the Home page only.

The owner was asked to choose placement and answered **"A & B"**: keep the Home panel and also show a labeled, dismissible promo at the end of each stage.

## Decision

1. **A.** Keep the existing dismissible, labeled panel on the Home page.
2. **B.** Also show a labeled, dismissible promo **at the end** of each *prototype-flow stage*, after the person has finished that stage's task, never as a gate they must pass through.
3. Prototype-flow stages in this version (these are not matrix stages; matrix stage names remain **TBD (owner)**):
   - Arrival (Home) — the Home panel (A).
   - Consent — **no promo** on this page (it would stand in front of entry).
   - Explore a question — promo only after a question has been submitted, below the "Your question" panel and **above** the example-answer list, so it is not inside results.
   - Example answer (a finding) — **no promo** (policy: never inside findings or results).
   - My data, including recognition — promo only after recognition and data controls, never in front of them.
   - Stepped back — promo at the bottom, after the step-back message and actions.
   - About — not a participant flow stage; no promo.
4. **Dismissal** is remembered across visits **only if** the person has turned on "save on this device." Otherwise it lasts for the current visit only.
5. Spots stay clearly labeled as advertisements, skippable, not targeted with Seer data, and linked only to the two owner-supplied Gumroad URLs. There is still no in-app checkout and no Seer paywall.
6. Exact numeric frequency (for example "every N visits") is still unspecified and is not invented. Placement A & B is the frequency decision for this prototype.

## Consequences

- The store remains reachable without becoming a gate. Book sales stay "revenue from elsewhere."
- Implementers must not add a promo to finding pages, consent, or the front of a recognition or aid surface.
- A later matrix, once named by the owner, needs its own placement review so a promo never interrupts progress, rewards, or aid.

## Open

Formal merge into `DECISIONS.md` is for the lead. Numeric frequency, if the owner later wants one, would be a new decision.
