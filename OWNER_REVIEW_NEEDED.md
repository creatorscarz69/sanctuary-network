# Owner review needed

**Label:** `owner-review-needed`  
**Opened:** 2026-12-06 (America/New_York). **Updated:** 2026-12-06 after the owner's answers (ADR-0017, ADR-0018 accepted, ADR-0019).  
**Why this file exists:** blocked decisions are listed here instead of public GitHub issues. Each item names what it blocks.

## Standing instruction from the owner (2026-12-06)
**Lowest-cost path, free tiers acceptable.** No money is available now, so: mock adapters only, nothing spent, no paid account opened, no account of any kind created by the agents. Hardware country is TBD until a provider is picked (US for DeepInfra, EU for Mistral, pending a funded provider). I checked: no free tier or free route exists for the three models (see `docs/PROVIDER_CHECKS.md`); if you find one, tell us and it will be tested first.

## Answered (kept for the record, ADR-0017)
Q1 Phase Two start week (no fixed week) · Q3 quantization default · Q4 fallback default · Q5 seed confirmed, timestamp = GitHub commit hash, Zenodo upload approved · Q6 feedback platform = GitHub Discussions (enabled) · Q8 Corpus A = SciFact official dev set · Q9 `contested` scored as NOT ENOUGH INFO · Q11 execution prompt stays private · Q12 push approved. Byline: ADR-0015.

## What is blocked right now
| Item | Blocked by | State |
|---|---|---|
| Live model runs | O1: no funding, no provider account | Halted. Mocks only; the `live` adapter refuses. |
| Zenodo deposit | No Zenodo token on the box | Package (locked v1.0) rebuilt in `/workspace/sanctuary-network-archives/zenodo/`; **not uploaded**. |
| Corpus B use | Your approval of the 74 claims, then two-annotator labelling | Draft, no gold labels. |
| Energy per claim for hosted calls | Sourced per-token coefficients | Reported as "not measured" until committed (before the first live run). |

## Decided 2026-12-06 (5:52 AM), kept for the record
D1 cross-checker = **Mistral Large 3 2512** (ADR-0018 accepted) · D3 FP8 Qwen2.5-72B and FP8 Llama-3.3-70B Turbo on DeepInfra accepted as a documented deviation · D4 energy estimated from token counts · D5/D6 macro-F1 over three labels, contested = NEI · D7 Corpus B reviewed as-is (74), memorisation caveat added.
**PREREGISTRATION.md is LOCKED as v1.0** (ADR-0019). Timestamp = the lock commit hash `266ecd055a491ddfcbfc9840e06fd0f176a1ce4a` (`docs/PREREGISTRATION_TIMESTAMP.md`, tag `preregistration-v1.0`).

## Still needs you
1. **Money / provider (O1).** Nothing can run live until access is funded. Estimate $0.8-$4.2 for the full run, budget $5 (steps below).
2. **Time limit on the cross-checker.** Mistral retires Large 3 2512 on **2027-04-30** and already marks it deprecated. Runs must finish before then. If it is unavailable, the rule is: same model from another provider, else stop and report. Moving to Large 4 would need your approval and a logged amendment.
3. **Corpus B (Q7).** Approve, delete or replace rows in `data/corpus_b/CANDIDATES_FOR_OWNER_REVIEW.csv`. These are famous texts the models have probably memorised, so results are exploratory only.
4. **Energy coefficients.** Someone must pick a published per-token energy figure (with its source) for each model and for the US and EU grids; until then hosted-call energy is "not measured".
5. **Zenodo (Q13).** Upload steps are in `/workspace/sanctuary-network-archives/zenodo/README_OWNER_STEPS.md`: either upload by hand or put a token with deposit:write and deposit:actions on the box as `ZENODO_TOKEN` (never paste it into chat, GitHub or a file). The package is the locked v1.0, so uploading it now is appropriate.
6. **Energy country (Q10).** US for DeepInfra, EU for Mistral; confirm once funded.

## Cost estimate and sign-up steps, "when funded"
Estimate for the 400-claim run (300 Corpus A + 100 Corpus B, assumed similar): **about $0.8 to $1.4 for one repeat, $2.4 to $4.2 for the pre-registered 3 repeats** (`docs/cost_estimate_output.txt`; token counts approximate, chars/4). Suggested budget cap **$5**. Prices checked 2026-12-06: DeepInfra Llama-3.3-70B Turbo $0.10/$0.32, Qwen2.5-72B $0.36/$0.40; Mistral Large 3 2512 $0.50/$1.50.
Steps, only after you decide to spend, and done by you (agents will not open accounts or enter payment details):
1. DeepInfra: create an account at deepinfra.com, add a small prepaid balance if offered (or set a monthly spending limit), create an API key. Export it as `DEEPINFRA_API_KEY` on the box.
2. Mistral: create an account at console.mistral.ai, add billing, set a spending limit, create an API key. Export it as `MISTRAL_API_KEY`.
3. Tell the agents; they implement and test the live adapter on 3 dev claims first, record the exact model IDs and precision served, then proceed.
These steps describe the usual flow of each service and were not tested (no account was opened); check the provider pages for current wording.

## Conflicts between the execution prompt and the charter, pre-registration or ADRs
Resolved in favour of the charter or pre-registration and logged in ADR-0016: (1) C1 runs every model, Llama flagged as the baseline; (2) no train split; (3) no lock, tag or "complete" claim while items are open; (4) the 90-day plan has no Week 0 (a pre-Week-1 row, marked partial); (5) existing schema file names kept; (6) temperature 0 and "3 seeds per condition" both kept, identical repeats will be reported.
