# Promotion policy: occasional book spots

**Status:** accepted by the owner, 2026-12-04 (America/New_York). Placement in the Phase Two prototype clarified by the owner on 2026-12-06 ("A & B"). See [DECISIONS.md](../DECISIONS.md) ADR-0011 and [phase2/adr/ADR-P2-0002-promotion-placement.md](../phase2/adr/ADR-P2-0002-promotion-placement.md).  
**Scope:** Phase Two Sanctuary app and site surfaces only. Implemented in the local Phase Two prototype as described below.

This policy describes occasional, clearly labeled promotional spots for the owner's manuscripts. It does not invent prices, schedules, ad frequency, or copy.

---

## What may be promoted

- *The Garden of Eve*
- *A Scar Upon Creation*
- Future books in the Eternal Scars Saga, as they are written

Purchase links, supplied by the owner on 2026-12-04 and checked against the live Gumroad pages the same day (America/New_York):

- *The Garden of Eve* (Gumroad listing title: “Garden of Eve”): https://wolfscar5.gumroad.com/l/etogb
- *A Scar Upon Creation* (Gumroad listing title: “A Scar Upon Creation... 33 degrees of Cipher”): https://wolfscar5.gumroad.com/l/clhamu

---

## Where they appear

The owner said these spots appear in **“both tiers.”** This policy reads that phrase as the **free and paid levels of the app**, not as Phase One and Phase Two. That reading is recorded because it was not spelled out further.

This reading does **not** create a Seer paywall. If paid app levels exist, they must not be required for a Seer to enter, to progress through the self-help matrix, or to receive rewards or community aid. Promotional spots may appear on both the free and paid surfaces. Charter non-negotiable 9 (no Seer paywalls) remains in force.

---

## Where they must never appear

- Inside the Phase One research experiment, its corpora, its runs, or its outputs (findings, provenance records, preprints, data cards, score tables, or exported feeds of experiment verdicts).
- As a gate, interstitial, or interruption on a Seer’s path through the matrix, or in front of rewards or community aid.

**Why the experiment is off-limits.** A conservative rule is applied because of a license discrepancy: the official SciFact GitHub `LICENSE.md` is CC BY 4.0 (claims) and ODC-By 1.0 (abstracts), which permit commercial use with attribution, but the Hugging Face dataset card currently tags the set `cc-by-nc-2.0`. Until that inconsistency is resolved in writing by the dataset authors, promotional spots stay out of the research experiment and its outputs. See [data/DATA_CARD.md](../data/DATA_CARD.md).

---

## How they must behave

- **Clearly labeled** as promotional, so they cannot be mistaken for findings, verification results, or Sanctuary guidance.
- **Occasional**, not constant. A numeric frequency (for example every N visits) is still unspecified and is not invented here. For the Phase Two prototype, the owner chose placement **A & B** on 2026-12-06, which is the frequency decision for that surface (see below).
- **Skippable or dismissible.** A person can pass them without buying anything. In the Phase Two prototype, a dismissal is remembered across visits **only if** the person has turned on “save on this device.” Otherwise it lasts for the current visit only.
- **Never targeted using Seer data.** No use of a Seer’s progress, rewards, aid, questions, or other participation data to choose, time, or personalize a spot.
- **Purchases only through external Gumroad links.** There is **no in-app checkout**. The app or site may show a labeled spot and an outbound Gumroad link; payment happens on Gumroad.

---

## Placement in the Phase Two prototype (owner, 2026-12-06)

The owner chose **A & B**:

- **A.** A clearly labeled, dismissible panel on the Home page.
- **B.** A clearly labeled, dismissible panel **at the end** of each prototype-flow stage, after the person has finished that stage’s task.

These are prototype-flow stages, not self-help matrix stages (matrix stage names remain unspecified). In the current prototype:

| Surface | Promo |
|---|---|
| Home (arrival) | Yes (A) |
| Consent (“Before you come in”) | No. A promo here would stand in front of entry. |
| Explore a question | Yes (B), only after a question has been submitted, below the “Your question” panel and above the example-answer list. |
| Example answer / finding / result | **No.** Never inside findings or results. |
| My data, including recognition | Yes (B), only after recognition and data controls, never in front of rewards or aid. |
| Stepped back | Yes (B), at the bottom, after the step-back message and actions. |
| About | No. Not a participant flow stage. |

A promo must never be a gate, interstitial, or interruption on a Seer’s path, and must never stand in front of rewards or community aid.

These rules keep **no Seer paywalls** intact: Seers never pay to enter, progress, or receive rewards or aid. Optional book purchases are a source of revenue from elsewhere, and only if someone chooses to follow a link.

---

## Related documents

- [phases/phase-2-accessible-sanctuary.md](../phases/phase-2-accessible-sanctuary.md)
- [CHARTER.md](../CHARTER.md) (non-negotiable 9: no Seer paywalls)
- [data/DATA_CARD.md](../data/DATA_CARD.md)
- [data/MODEL_LICENSES.md](../data/MODEL_LICENSES.md)
