# Seer rewards program: design stub

**Status:** stub, proposed / pending owner approval. Created 2026-12-06 (America/New_York).
**Rule for this file:** it records only what the owner has defined (ADR-0010, accepted 2026-12-04; ADR-0013, accepted 2026-12-06). It invents **no** amounts, stages, payment methods, eligibility rules, thresholds, partners, or timelines. Anything not defined by the owner is marked **TBD (owner)**.

## 1. What the owner defined

| Aspect | Owner-defined concept |
|---|---|
| Name | **Seer rewards program** (not "witness" rewards) |
| Who earns | Seers: perceptual outliers moving through the self-help matrix |
| Reward types | Monetary rewards and community aid options |
| Timing | Graduated: earned as Seers progress through matrix stages |
| Purpose | Support and incentivize Seers' growth and verification work |
| Hard rule | **No Seer paywalls.** Seers never pay to enter, to progress, or to receive rewards or community aid. Any revenue comes from elsewhere. Also binds MOS (ADR-0013) |

## 2. Constraints from the charter that any design must satisfy

These are tests a future design must pass, not design decisions.

1. **No payment from Seers**, in any form: fees, premiums, subscriptions, "unlock" steps, or required purchases (charter 9). Book promotions are optional, external, and never a condition (PROMOTION_POLICY).
2. **No diagnosis, label, rank, or worth-certification of a person** (charter 2). A reward must not imply that a Seer has been judged. How "matrix stage" is assessed without ranking or diagnosing people is therefore an open design problem, and the owner has not defined it.
3. **Voluntary and informed** (charter 1). Joining, progressing, and receiving a reward must each be opt-in, and opt-out must remain available (charter 4).
4. **No harvesting** of personal data as a commercial source (proposal §4). Reward eligibility must not require data the Seer did not agree to share.
5. **Environmental accounting** applies to any compute used to run the program (charter 7).
6. **Model license limit.** A monetary program is a commercial activity. It must not rely on commercial use of Mistral-Large-Instruct-2411 or its outputs (research-only license, ADR-0007). SciFact's official licenses allow commercial use with attribution, but the Hugging Face tag conflicts, so the Phase One experiment stays separate from commercial surfaces.
7. **Open critique.** The program's rules, funding, and any founder role in it are open to challenge and recorded in the decision log (charter 6).

## 3. Left TBD by the owner (nothing invented)

| Item | State |
|---|---|
| Reward amounts, currency, or ranges | **TBD (owner)** |
| Payment mechanism and provider | **TBD (owner)** |
| Matrix stages: names, number, order, entry and exit criteria | **TBD (owner)** |
| Who or what judges progress, and how without labeling people | **TBD (owner)** |
| Which "community aid options" exist and who provides them | **TBD (owner)** |
| Funding source (the owner stated only: "from elsewhere", not from Seers) | **TBD (owner)** |
| Legal, tax, and regulatory review (payments, prizes, benefits) | **Not started. TBD (owner)** |
| Eligibility, fraud and abuse handling, appeals | **TBD (owner)** |
| Whether and how "verification work" by Seers is recorded or credited | **TBD (owner)** |
| Start timing relative to Phase Two | **TBD (owner)** |

## 4. What exists in the prototype

Nothing for rewards. The prototype has **no** reward surface, matrix, stage, balance, or payout. It deliberately shows no reward numbers. If a reward display is ever added it must come from owner-approved definitions, sit outside the promotion panel, and carry no label or rank of a person.

## 5. Next step

The owner answers the questions in [OWNER_REVIEW_NEEDED.md](OWNER_REVIEW_NEEDED.md), starting with the matrix-stage definition and the funding source. Until then this stub stays a stub.
