# Pre-registration: Cross-Model Source Verification (RQ1)

**Author:** Richard Paul Shover II (writing as Boris Scarz Sanctuary Wolf), Independent Researcher, The Sanctuary Network  ·  **Contact:** scarzfrmgod@gmail.com  ·  **Date first committed:** 2026-12-04 (America/New_York; first home-base commit)  ·  **Version:** 1.0  ·  **Status: LOCKED** on 2026-12-06 (America/New_York). The timestamp of record is the hash of the git commit that first contains this status line (also tag `preregistration-v1.0`; see [`docs/PREREGISTRATION_TIMESTAMP.md`](docs/PREREGISTRATION_TIMESTAMP.md)). No model output exists yet. Section 9 lists the deviations from the original plan and the operational conditions that are still open; after the lock, every change is a dated amendment in the change log.
Commit this file before any test-split data is run. A fuller operational protocol, which must not override the hypotheses or analysis plan here, is in [`phases/phase-1-source-verification.md`](phases/phase-1-source-verification.md). Changes after that are logged at the bottom with a date and reason.

## 1. Research question
Does cross-checking by 2-3 language models from different families beat the best single model at identifying correct sources and flagging unsupported or contradicted claims, and at what energy cost per claim?

## 2. Hypotheses
- **H1:** The cross-checked pipeline improves macro-F1 on Corpus A (the primary metric defined in section 5: macro-F1 over SUPPORTS, REFUTES and NOT ENOUGH INFO; the owner confirmed this reading on 2026-12-06) by at least 5 points over the best single model, with a 95% bootstrap confidence interval that excludes 0.
- **H0:** The improvement is under 5 points or its confidence interval includes 0.
- **Secondary (exploratory, not confirmatory):** the same comparison on Corpus B; energy per verified claim for each condition; inter-model error correlation.

## 3. Data
- **Corpus A:** SciFact's **official dev set** (`claims_dev.jsonl`, 300 claims, 300 unique IDs; owner decision 2026-12-06, ADR-0017) = the fixed subset of ~300 claims. Observed labels: 112 NOT ENOUGH INFO, 124 SUPPORTS, 64 REFUTES (no claim mixes SUPPORT and CONTRADICT evidence). SciFact's own train file is not used and its test labels are not public. Official licenses (checked 2026-12-04 against https://github.com/allenai/scifact/blob/master/LICENSE.md): claims and evidence annotations CC BY 4.0; corpus abstracts ODC-By 1.0; upstream code Apache-2.0. See [`data/DATA_CARD.md`](data/DATA_CARD.md). Our **build/held-out division** of those 300 claims (not SciFact's own dev/test files): 100 `dev` (38 NEI / 41 SUPPORTS / 21 REFUTES) and 200 `test` (74 / 83 / 43), stratified by label and ordered by the seed, in `data/scifact_split.json`.
- **Master seed** (`openssl rand -hex 32`, confirmed by the owner 2026-12-06, ADR-0017; recorded in `data/SEED.txt`): `6372ce5c0bed1f92de4f4e30bf6cd3df0ac6178cb75115d8c93d7f0f0d4a1ee7`. SHA-256 of that string (UTF-8, no newline): `5f2b74244621f48112810fde7b05e2016f55d7326aa90dac529e4aa6044159b8`. The seed is not secret; it is published so that the split can be reproduced.
- **Split file hash** (`sha256sum data/scifact_split.json`): `7281c4c3f6aa48ae118fd37636d2be3a02427624571d842b19fb00b989cd978e`. Rebuilt in separate processes and compared (`scripts/make_split.py --check`).
- **Corpus B:** historical claims annotated by 2 annotators against public-domain primary sources; Cohen's kappa reported; disagreements adjudicated; ambiguous items labeled "contested" and analysed separately. The original plan said ~100 claims; the owner decided on 2026-12-06 to review the 74 drafted candidates as they are and not broaden for now, so Corpus B has **at most 74 claims** (`data/corpus_b/CANDIDATES_FOR_OWNER_REVIEW.csv`, still DRAFT - NOT APPROVED, no gold labels). All 74 are about nine famous American texts from 1620-1865, which the models have very likely memorised. Corpus B is therefore **not** a clean low-contamination check and is exploratory only (section 7).
- Only the dev split is used while building. The test split is run once, after the code is frozen (tag `v0.1-frozen`).

## 4. Models and conditions
- Models (owner-selected 2026-12-04, ADR-0007, amended 2026-12-06, ADR-0018): Retriever/Verifier **Qwen2.5-72B-Instruct** (Alibaba Qwen, https://huggingface.co/Qwen/Qwen2.5-72B-Instruct); Cross-checker **Mistral Large 3 (2512)** (Mistral AI, https://huggingface.co/mistralai/Mistral-Large-3-675B-Instruct-2512), which replaces the originally named Mistral-Large-Instruct-2411 (retired on Mistral's API on 2026-05-31; deviation D1); single-model baseline **Llama-3.3-70B-Instruct** (Meta Llama, https://huggingface.co/meta-llama/Llama-3.3-70B-Instruct), served as the FP8 Turbo variant (deviation D3). Each is from a different family. Access is by hosted API (section 9). Licence notes: [`data/MODEL_LICENSES.md`](data/MODEL_LICENSES.md).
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
- Benchmark contamination (models may have seen SciFact in training); Corpus B is **not** a reliable low-contamination check: its claims concern famous texts that the models have very likely memorised, so a Corpus B result cannot be read as free of training-data exposure.
- Small sample sizes; results are a first signal, not a general claim.
- Energy figures depend on hardware and are estimates. For hosted models they are token-based estimates, not measurements (D4).
- The cross-checker differs from the one first planned (D1), models are served in FP8 (D3), and temperature 0 is not bit-deterministic across hosts, so a rerun may not reproduce outputs exactly.

## 8. Decision rule (Week 13)
- H1 supported: extend to a third corpus and apply for compute credits or small grants.
- H1 not supported: publish the negative result, analyse why, test one revised hypothesis.
- Either way, no expansion to swarms, the language layer or infrastructure without a measured result.

## 9. Deviations and operational conditions (recorded 2026-12-06, before any model output exists)
Sections 2, 5 and 6 (hypotheses, metrics, analysis plan) are unchanged in substance. Wording changes: D5 and D6 below clarify the scoring and the metric name, both decided by the owner. The deviations below were all decided by the owner on 2026-12-06 (ADR-0017, ADR-0018, ADR-0019) and are listed so a reader can see exactly where the study differs from the plan first written on 2026-12-04.

**Deviations (decided):**
- **D1. Cross-checker substituted.** Mistral-Large-Instruct-2411 (`mistral-large-2411`) was deprecated 2026-02-27 and retired 2026-05-31 (Mistral models overview, checked 2026-12-06) and is absent from OpenRouter's model list. The owner chose **Mistral Large 3 2512** (same family; Apache-2.0 weights, https://huggingface.co/mistralai/Mistral-Large-3-675B-Instruct-2512; $0.50 in / $1.50 out per 1M tokens on OpenRouter's Mistral listing) over Mistral Medium 3.5 (Mistral's named alternative) and Large 4. It is a different and newer model from the one first named, so H1 is tested against that cross-checker. **Risk:** Mistral has marked Large 3 deprecated since 2026-10-31 and retires it on **2027-04-30**. All runs must finish before then. If it becomes unavailable, the fallback rule applies (below). Using Large 4 or any other model would be a further deviation needing a logged amendment and owner approval.
- **D2. Model access.** Hosted APIs. Qwen2.5-72B-Instruct and Llama-3.3-70B-Instruct through DeepInfra (US); Mistral Large 3 2512 through the Mistral API (EU; hosting country not documented). Prices checked 2026-12-06 are in `docs/PROVIDER_CHECKS.md`. Estimated cost of the full run about $0.8 to $4.2 (budget $5).
- **D3. Quantization.** The owner's default was full precision via API. The owner accepted FP8 for Qwen2.5-72B-Instruct and for Llama-3.3-70B-Instruct as served by DeepInfra; the Llama model is the **Turbo FP8 variant** `meta-llama/Llama-3.3-70B-Instruct-Turbo`, not the exact weights linked above (DeepInfra's plain Llama-3.3-70B-Instruct page returned 404 on 2026-12-06). The precision of the Mistral API was not stated on the pages checked and will be recorded at run time. FP8 can change outputs slightly relative to full precision.
- **D4. Energy per claim.** CodeCarbon measures only the local process, so it cannot measure remote GPUs. For hosted calls, energy and CO2e per claim are **estimates from recorded token counts** and are always labelled as estimates. The method is defined in `config/energy_logger.yaml` (`hosted_api_estimate`) and `sanctuary_p1/energy.py`. The per-token coefficients and their published source are not chosen yet; they must be committed as a dated amendment before the first live run, otherwise energy for hosted calls is reported as "not measured". Energy is a secondary, exploratory outcome and does not affect H1. Temperature 0 is not bit-deterministic across hosts, so reproducibility is claimed for the recorded prompts and outputs, not for reruns.
- **D5. Scoring of `contested`.** A `contested` verdict (a three-way split in the majority vote, or a cross-checker disagreement) is scored as NOT ENOUGH INFO, and the count of `contested` verdicts is reported alongside (`sanctuary_p1/scoring.py`).
- **D6. Metric.** The primary metric is macro-F1 over all three labels (SUPPORTS, REFUTES, NOT ENOUGH INFO), as section 5 states. H1's earlier phrase "contradiction-detection macro-F1" is read as that metric.
- **D7. Corpus B size and standing.** At most 74 claims instead of ~100; exploratory only; memorisation caveat in sections 3 and 7.

**Also decided (ADR-0017):** fallback = the same model from another provider, otherwise stop and report, never a different family; timestamp = the GitHub commit hash (no OSF); Corpus A = SciFact's official dev set; Zenodo deposit approved; feedback in GitHub Discussions.

**Operational conditions still open (they do not change the design, but the study cannot start until they are met):**
- **O1. Funding.** No money is available and no provider account exists; nothing has been spent and no live model has been run. All code so far uses mock adapters. The study starts only after the owner funds access.
- **O2. Exact model identifiers.** The exact provider model IDs and served precision will be recorded in the run log before the first live call. Any difference from section 4 and D1-D3 is logged as a dated amendment before the test split is run.
- **O3. Energy coefficients** (D4). Rule: hosted-call energy is reported as "not measured" unless coefficients with a cited published source are committed as a dated amendment before the first live run. No coefficient is assumed here.
- **O4. Corpus B** needs the owner's approval of the claim list and two-annotator labelling before it can be used.
- **O5. Model availability.** If a model is unavailable at run time, the owner's fallback applies: the same model from another provider; if none, stop and report. No other family or model may be used without an amendment.

**Timestamp.** The commit that first contains the "Status: LOCKED" line is the timestamp of record. A commit becomes a public timestamp when it is pushed to https://github.com/creatorscarz69/sanctuary-network. Its hash is recorded in `docs/PREREGISTRATION_TIMESTAMP.md` and the git tag `preregistration-v1.0`.

## Change log
| Date | Change | Reason |
|---|---|---|
| 2026-12-04 | Working copy promoted to repo root; placeholders clarified; date committed filled; pointer added to the Phase One protocol. Hypotheses, metrics, and analysis plan unchanged. | Home-base v0.1.0. |
| 2026-12-04 | Named the owner-selected model trio; recorded verified SciFact licenses and the Hugging Face metadata discrepancy; left quantization, hardware/API access, and seed as TBD. Hypotheses, metrics, and analysis plan unchanged. | Owner update; primary-source license check. |
| 2026-12-06 | Author line set to the owner-confirmed byline (Richard Paul Shover II (writing as Boris Scarz Sanctuary Wolf), Independent Researcher, The Sanctuary Network) and a contact line added (ADR-0015). Hypotheses, metrics, and analysis plan unchanged. | Owner decision. |
| 2026-12-06 | No change to the design or placeholders. A PROPOSED seed (`data/PROPOSED_SEED.txt`, SHA-256 5f2b7424…59b8) and PROPOSED split (`data/scifact_split.json`, SHA-256 b3bb8716…255d) were generated for owner review (ADR-0016). They will be copied here, and this file marked LOCKED, only after owner confirmation. | Execution prompt v1.0, section A; owner decision pending. |
| 2026-12-06 | Corpus A set to SciFact's official dev set; seed confirmed and recorded; split hash recorded; section 9 added (quantization and fallback defaults, Mistral-Large-Instruct-2411 retirement, energy method, contested scoring, open items). Version 1.0-rc, NOT locked. Hypotheses, metrics and analysis plan unchanged except D5 (owner decision). | ADR-0017, ADR-0018. |
| 2026-12-06 | **LOCKED as version 1.0.** Owner decisions applied: cross-checker Mistral Large 3 2512 (D1), FP8 Qwen2.5-72B and Llama-3.3-70B Turbo on DeepInfra (D3), token-based energy estimates (D4), macro-F1 over three labels (D6), Corpus B reviewed as-is, at most 74 claims, with a memorisation caveat (D7). Sections 3, 4, 7 and 9 updated; H1 wording clarified to name the section 5 metric. Hypotheses, metrics and analysis plan unchanged in substance. Open operational conditions O1-O5 listed. | ADR-0018 (accepted), ADR-0019. |
