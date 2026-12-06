# Owner review needed

**Label:** `owner-review-needed`  
**Opened:** 2026-12-06 (America/New_York). **Updated:** 2026-12-06 after the owner's answers (ADR-0017) and the provider checks (ADR-0018).  
**Why this file exists:** blocked decisions are listed here instead of public GitHub issues. Each item names what it blocks.

## Standing instruction from the owner (2026-12-06)
**Lowest-cost path, free tiers acceptable.** No money is available now, so: mock adapters only, nothing spent, no paid account opened, no account of any kind created by the agents. Hardware country is TBD until a provider is picked (US for DeepInfra, EU for Mistral, pending a funded provider). I checked: no free tier or free route exists for the three models (see `docs/PROVIDER_CHECKS.md`); if you find one, tell us and it will be tested first.

## Answered (kept for the record, ADR-0017)
Q1 Phase Two start week (no fixed week) · Q3 quantization default · Q4 fallback default · Q5 seed confirmed, timestamp = GitHub commit hash, Zenodo upload approved · Q6 feedback platform = GitHub Discussions (enabled) · Q8 Corpus A = SciFact official dev set · Q9 `contested` scored as NOT ENOUGH INFO · Q11 execution prompt stays private · Q12 push approved. Byline: ADR-0015.

## What is blocked right now
| Subsection | Blocked by | State |
|---|---|---|
| Live model runs (C6, C7, E12) | Q2: no funding or account | Halted. Mocks only; `live` adapter refuses. |
| **Locking PREREGISTRATION.md**, tag `preregistration-v1.0` | **D1 to D3 below** | Version 1.0-rc, seed and hashes filled in, **not locked**, no tag. |
| Zenodo deposit | No Zenodo token on the box | Package ready in `/workspace/sanctuary-network-archives/zenodo/`; **not uploaded**. |
| Corpus B | Q7: your review | 74 draft candidates; none approved, none labelled. |

## Decisions needed now (to unlock the pre-registration)

**D1. Cross-checker substitute (proposed deviation, ADR-0018).** Mistral-Large-Instruct-2411 was retired on Mistral's API on 2026-05-31. Same-family options only: **Mistral Large 3 2512** (Apache-2.0, $0.50/$1.50 per 1M tokens, available to 2027-04-30; Mistral already marks it deprecated) or **Mistral Large 4** (current, $0.70/$2.10 on OpenRouter, licence not verified). Suggested: Large 3 2512 (cheaper, verified licence, lasts past the 90-day deadline). Or tell us to stop and wait for funding without substituting.

**D2. Accept hosted-API access as the plan?** Providers are only candidates until funded: DeepInfra (US) for Qwen and Llama, Mistral API (EU) for the cross-checker.

**D3. Quantization reality.** Your default was full precision via API. DeepInfra serves Qwen2.5-72B in **FP8** and offers Llama-3.3-70B only as the **FP8 Turbo** variant. Accept FP8 as a recorded deviation, or look for a full-precision host (more expensive, not yet priced)? Also accepted as stated: CodeCarbon cannot measure remote GPU energy, so energy per claim becomes a token-based estimate or "not measured" (D4); temperature 0 is not bit-deterministic across hosts.

**D6. Metric wording.** H1 says "contradiction-detection macro-F1"; the metric section says macro-F1 over all three labels. The pre-registration follows the metric section. Confirm, or say which you meant.

When you answer D1 to D3, the file is locked, committed and tagged in one step (the commit hash is the timestamp).

## Cost estimate and sign-up steps, "when funded"
Estimate for the 400-claim run (300 Corpus A + 100 Corpus B, assumed similar): **about $0.8 to $1.4 for one repeat, $2.4 to $4.2 for the pre-registered 3 repeats** (`docs/cost_estimate_output.txt`; token counts approximate, chars/4). Suggested budget cap **$5**. Prices checked 2026-12-06: DeepInfra Llama-3.3-70B Turbo $0.10/$0.32, Qwen2.5-72B $0.36/$0.40; Mistral Large 3 2512 $0.50/$1.50.
Steps, only after you decide to spend, and done by you (agents will not open accounts or enter payment details):
1. DeepInfra: create an account at deepinfra.com, add a small prepaid balance if offered (or set a monthly spending limit), create an API key. Export it as `DEEPINFRA_API_KEY` on the box.
2. Mistral: create an account at console.mistral.ai, add billing, set a spending limit, create an API key. Export it as `MISTRAL_API_KEY`.
3. Tell the agents; they implement and test the live adapter on 3 dev claims first, record the exact model IDs and precision served, then proceed.
These steps describe the usual flow of each service and were not tested (no account was opened); check the provider pages for current wording.

## Other questions

**Q2. How the three models run (still open: funding).** See the standing instruction above.

**Q7. Corpus B candidates.** `data/corpus_b/CANDIDATES_FOR_OWNER_REVIEW.csv` (74 rows). Approve, delete or replace rows; or send your own list. Famous American texts are probably memorised by the models, so consider other material.

**Q10. Energy country.** Pending a provider: US (DeepInfra) / EU (Mistral). Confirm once funded.

**Q13. Zenodo.** To upload yourself or to give the agents a token: see `/workspace/sanctuary-network-archives/zenodo/README_OWNER_STEPS.md`. The upload should wait until the pre-registration is locked, or be marked as a release candidate (the current package is).

## Conflicts between the execution prompt and the charter, pre-registration or ADRs
Resolved in favour of the charter or pre-registration and logged in ADR-0016: (1) C1 runs every model, Llama flagged as the baseline; (2) no train split; (3) no lock, tag or "complete" claim while items are open; (4) the 90-day plan has no Week 0 (a pre-Week-1 row, marked partial); (5) existing schema file names kept; (6) temperature 0 and "3 seeds per condition" both kept, identical repeats will be reported.
