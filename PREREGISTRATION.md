# Pre-registration: Cross-Model Source Verification (RQ1)

**Author:** Richard Paul Shover II (writing as Boris Scarz Sanctuary Wolf), Independent Researcher, The Sanctuary Network  ·  **Contact:** scarzfrmgod@gmail.com  ·  **Date first committed:** 2026-12-04 (America/New_York; first home-base commit)  ·  **Version:** 1.0-rc (release candidate)  ·  **Status: NOT LOCKED.** Seed, split hash and deviations are filled in. The lock waits on three owner decisions listed in section 9 (D1-D3). No model output exists yet.
Commit this file before any test-split data is run. A fuller operational protocol, which must not override the hypotheses or analysis plan here, is in [`phases/phase-1-source-verification.md`](phases/phase-1-source-verification.md). Changes after that are logged at the bottom with a date and reason.

## 1. Research question
Does cross-checking by 2-3 language models from different families beat the best single model at identifying correct sources and flagging unsupported or contradicted claims, and at what energy cost per claim?

## 2. Hypotheses
- **H1:** The cross-checked pipeline improves contradiction-detection macro-F1 on Corpus A by at least 5 points over the best single model, with a 95% bootstrap confidence interval that excludes 0.
- **H0:** The improvement is under 5 points or its confidence interval includes 0.
- **Secondary (exploratory, not confirmatory):** the same comparison on Corpus B; energy per verified claim for each condition; inter-model error correlation.

## 3. Data
- **Corpus A:** SciFact's **official dev set** (`claims_dev.jsonl`, 300 claims, 300 unique IDs; owner decision 2026-12-06, ADR-0017) = the fixed subset of ~300 claims. Observed labels: 112 NOT ENOUGH INFO, 124 SUPPORTS, 64 REFUTES (no claim mixes SUPPORT and CONTRADICT evidence). SciFact's own train file is not used and its test labels are not public. Official licenses (checked 2026-12-04 against https://github.com/allenai/scifact/blob/master/LICENSE.md): claims and evidence annotations CC BY 4.0; corpus abstracts ODC-By 1.0; upstream code Apache-2.0. See [`data/DATA_CARD.md`](data/DATA_CARD.md). Our **build/held-out division** of those 300 claims (not SciFact's own dev/test files): 100 `dev` (38 NEI / 41 SUPPORTS / 21 REFUTES) and 200 `test` (74 / 83 / 43), stratified by label and ordered by the seed, in `data/scifact_split.json`.
- **Master seed** (`openssl rand -hex 32`, confirmed by the owner 2026-12-06, ADR-0017; recorded in `data/SEED.txt`): `6372ce5c0bed1f92de4f4e30bf6cd3df0ac6178cb75115d8c93d7f0f0d4a1ee7`. SHA-256 of that string (UTF-8, no newline): `5f2b74244621f48112810fde7b05e2016f55d7326aa90dac529e4aa6044159b8`. The seed is not secret; it is published so that the split can be reproduced.
- **Split file hash** (`sha256sum data/scifact_split.json`): `7281c4c3f6aa48ae118fd37636d2be3a02427624571d842b19fb00b989cd978e`. Rebuilt in separate processes and compared (`scripts/make_split.py --check`).
- **Corpus B:** ~100 historical claims, annotated by 2 annotators against public-domain primary sources; Cohen's kappa reported; disagreements adjudicated; ambiguous items labeled "contested" and analysed separately.
- Only the dev split is used while building. The test split is run once, after the code is frozen (tag `v0.1-frozen`).

## 4. Models and conditions
- Models (owner-selected 2026-12-04; ADR-0007): Retriever/Verifier **Qwen2.5-72B-Instruct** (Alibaba Qwen, https://huggingface.co/Qwen/Qwen2.5-72B-Instruct); Cross-checker **Mistral-Large-Instruct-2411** / Mistral-Large-2 (2411) (Mistral AI, https://huggingface.co/mistralai/Mistral-Large-Instruct-2411); single-model baseline **Llama-3.3-70B-Instruct** (Meta Llama, https://huggingface.co/meta-llama/Llama-3.3-70B-Instruct). Each is from a different family. Quantization, hardware or API access, and the cross-checker's availability: see section 9 (deviations D1-D4). In short: hosted API, provider not yet funded; **Mistral-Large-Instruct-2411 was retired on Mistral's API on 2026-05-31**, so the cross-checker named here cannot be run as written. License notes: [`data/MODEL_LICENSES.md`](data/MODEL_LICENSES.md).
- Conditions: (1) each single model as verifier; (2) majority vote; (3) Retriever, Verifier, Cross-checker pipeline.
- Prompts are fixed and version-controlled; 3 seeds per condition.

## 5. Metrics
- Primary: macro-F1 over SUPPORTS / REFUTES / NOT ENOUGH INFO on Corpus A.
- Also: precision and recall per label, provenance accuracy (correct source cited), share of verdicts with a complete schema-valid PROV chain (target 95% or more), energy (kWh) and estimated CO2e per claim.

## 6. Analysis plan
- 10,000-sample bootstrap over claims for confidence intervals.
- Calibration of model confidence where available.
- Hand-examined error taxonomy of at least 30 errors.
- Results reported for every condition, whether or not H1 is supported.

## 7. Known limitations stated in advance
- Benchmark contamination (models may have seen SciFact in training); Corpus B is the less-contaminated check.
- Small sample sizes; results are a first signal, not a general claim.
- Energy figures depend on hardware and are estimates.

## 8. Decision rule (Week 13)
- H1 supported: extend to a third corpus and apply for compute credits or small grants.
- H1 not supported: publish the negative result, analyse why, test one revised hypothesis.
- Either way, no expansion to swarms, the language layer or infrastructure without a measured result.

## 9. Operational decisions and open deviations (recorded 2026-12-06, before any model output exists)
These do not change the hypotheses, metrics or analysis plan in sections 2, 5 and 6, except D5, which the owner decided and which is marked.

**Decided by the owner (ADR-0017):** quantization default = full precision via API; fallback = the same model from another provider, otherwise stop and report, never a different family; timestamp = the GitHub commit hash (no OSF); Corpus A = SciFact's official dev set; Zenodo deposit approved; feedback form = GitHub Discussions.

**Open items (the reason this file is not locked):**
- **D1. Cross-checker unavailable (proposed deviation, NOT owner-approved).** Mistral-Large-Instruct-2411 (`mistral-large-2411`) was deprecated 2026-02-27 and retired 2026-05-31 (Mistral models overview, checked 2026-12-06). It is not on OpenRouter's model list. Proposed same-family substitute: **Mistral Large 3 2512** (Apache 2.0 weights; deprecated since 2026-10-31, retires 2027-04-30; $0.50/$1.50 per 1M tokens) or **Mistral Large 4** (licence not verified; $0.70/$2.10 on OpenRouter). Different-family substitutes are not allowed. Until the owner picks one, condition C3's cross-checker is **undefined**. See ADR-0018 and `docs/PROVIDER_CHECKS.md`.
- **D2. Model access.** Hosted API; provider and funding undecided; no account exists and nothing has been spent. Candidates: DeepInfra (US) for Qwen2.5-72B-Instruct and Llama-3.3-70B-Instruct, Mistral API (EU) for the cross-checker.
- **D3. Quantization.** "Full precision" cannot be honoured as written: DeepInfra serves Qwen2.5-72B-Instruct in FP8 and offers only the **FP8 Turbo** variant of Llama-3.3-70B-Instruct, not the exact weights named in section 4. If used, FP8 and the Turbo variant will be recorded as deviations.
- **D4. Energy per claim (metric in section 5).** CodeCarbon measures the local process only, so for hosted APIs it cannot measure remote GPU energy. Energy per claim will be a token-based estimate with a stated method, or reported as not measured. Temperature 0 is also not bit-deterministic across hosts, so reproducibility is claimed for recorded prompts and outputs, not for reruns.
- **D5. Scoring of "contested" (owner decision; analysis-plan detail).** A `contested` verdict (a three-way split in the majority vote, or a cross-checker disagreement) is scored as NOT ENOUGH INFO for macro-F1, and the count of `contested` verdicts is reported alongside. Decided by the owner on 2026-12-06 before any model output existed.
- **D6. Metric wording, not yet confirmed by the owner.** Section 2's H1 says "contradiction-detection macro-F1"; section 5 defines the primary metric as macro-F1 over all three labels. This file follows section 5. The owner has not confirmed that reading (phases/phase-1-source-verification.md, section 10, Q3).
- **Corpus B** is exploratory only. Its claim list is a draft for the owner (`data/corpus_b/CANDIDATES_FOR_OWNER_REVIEW.csv`, DRAFT - NOT APPROVED). Famous texts like these are likely memorised by the models, which weakens Corpus B as a "less contaminated" check; the owner may want different material.

**Lock rule.** This file will be marked LOCKED (version 1.0), committed, and tagged `preregistration-v1.0` once the owner decides D1-D3 (D4-D6 are recorded as stated). The commit hash of the locking commit is the timestamp; it becomes a public timestamp when pushed.

## Change log
| Date | Change | Reason |
|---|---|---|
| 2026-12-04 | Working copy promoted to repo root; placeholders clarified; date committed filled; pointer added to the Phase One protocol. Hypotheses, metrics, and analysis plan unchanged. | Home-base v0.1.0. |
| 2026-12-04 | Named the owner-selected model trio; recorded verified SciFact licenses and the Hugging Face metadata discrepancy; left quantization, hardware/API access, and seed as TBD. Hypotheses, metrics, and analysis plan unchanged. | Owner update; primary-source license check. |
| 2026-12-06 | Author line set to the owner-confirmed byline (Richard Paul Shover II (writing as Boris Scarz Sanctuary Wolf), Independent Researcher, The Sanctuary Network) and a contact line added (ADR-0015). Hypotheses, metrics, and analysis plan unchanged. | Owner decision. |
| 2026-12-06 | No change to the design or placeholders. A PROPOSED seed (`data/PROPOSED_SEED.txt`, SHA-256 5f2b7424…59b8) and PROPOSED split (`data/scifact_split.json`, SHA-256 b3bb8716…255d) were generated for owner review (ADR-0016). They will be copied here, and this file marked LOCKED, only after owner confirmation. | Execution prompt v1.0, section A; owner decision pending. |
| 2026-12-06 | Corpus A set to SciFact's official dev set; seed confirmed and recorded; split hash recorded; section 9 added (quantization and fallback defaults, Mistral-Large-Instruct-2411 retirement, energy method, contested scoring, open items). Version 1.0-rc, NOT locked. Hypotheses, metrics and analysis plan unchanged except D5 (owner decision). | ADR-0017, ADR-0018. |

