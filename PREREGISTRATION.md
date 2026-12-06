# Pre-registration: Cross-Model Source Verification (RQ1)

**Author:** Richard Paul Shover II (writing as Boris Scarz Sanctuary Wolf), Independent Researcher, The Sanctuary Network  ·  **Contact:** scarzfrmgod@gmail.com  ·  **Date committed:** 2026-12-04 (America/New_York; first home-base commit)  ·  **Version:** 0.1 (draft)
Commit this file before any test-split data is run. A fuller operational protocol, which must not override the hypotheses or analysis plan here, is in [`phases/phase-1-source-verification.md`](phases/phase-1-source-verification.md). Changes after that are logged at the bottom with a date and reason.

## 1. Research question
Does cross-checking by 2-3 language models from different families beat the best single model at identifying correct sources and flagging unsupported or contradicted claims, and at what energy cost per claim?

## 2. Hypotheses
- **H1:** The cross-checked pipeline improves contradiction-detection macro-F1 on Corpus A by at least 5 points over the best single model, with a 95% bootstrap confidence interval that excludes 0.
- **H0:** The improvement is under 5 points or its confidence interval includes 0.
- **Secondary (exploratory, not confirmatory):** the same comparison on Corpus B; energy per verified claim for each condition; inter-model error correlation.

## 3. Data
- **Corpus A:** SciFact, fixed subset of ~300 claims. Official licenses (checked 2026-12-04 against https://github.com/allenai/scifact/blob/master/LICENSE.md): claims and evidence annotations CC BY 4.0; corpus abstracts ODC-By 1.0; upstream code Apache-2.0. See [`data/DATA_CARD.md`](data/DATA_CARD.md). Dev/test split and random seed recorded here before use: [SEED TBD], [SPLIT FILE HASH TBD].
- **Corpus B:** ~100 historical claims, annotated by 2 annotators against public-domain primary sources; Cohen's kappa reported; disagreements adjudicated; ambiguous items labeled "contested" and analysed separately.
- Only the dev split is used while building. The test split is run once, after the code is frozen (tag `v0.1-frozen`).

## 4. Models and conditions
- Models (owner-selected 2026-12-04; ADR-0007): Retriever/Verifier **Qwen2.5-72B-Instruct** (Alibaba Qwen, https://huggingface.co/Qwen/Qwen2.5-72B-Instruct); Cross-checker **Mistral-Large-Instruct-2411** / Mistral-Large-2 (2411) (Mistral AI, https://huggingface.co/mistralai/Mistral-Large-Instruct-2411); single-model baseline **Llama-3.3-70B-Instruct** (Meta Llama, https://huggingface.co/meta-llama/Llama-3.3-70B-Instruct). Each is from a different family. Quantization: [QUANTIZATION TBD]. Hardware or API access: [HARDWARE / API ACCESS TBD]. License notes: [`data/MODEL_LICENSES.md`](data/MODEL_LICENSES.md).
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

## Change log
| Date | Change | Reason |
|---|---|---|
| 2026-12-04 | Working copy promoted to repo root; placeholders clarified; date committed filled; pointer added to the Phase One protocol. Hypotheses, metrics, and analysis plan unchanged. | Home-base v0.1.0. |
| 2026-12-04 | Named the owner-selected model trio; recorded verified SciFact licenses and the Hugging Face metadata discrepancy; left quantization, hardware/API access, and seed as TBD. Hypotheses, metrics, and analysis plan unchanged. | Owner update; primary-source license check. |
| 2026-12-06 | Author line set to the owner-confirmed byline (Richard Paul Shover II (writing as Boris Scarz Sanctuary Wolf), Independent Researcher, The Sanctuary Network) and a contact line added (ADR-0015). Hypotheses, metrics, and analysis plan unchanged. | Owner decision. |
| 2026-12-06 | No change to the design or placeholders. A PROPOSED seed (`data/PROPOSED_SEED.txt`, SHA-256 5f2b7424…59b8) and PROPOSED split (`data/scifact_split.json`, SHA-256 b3bb8716…255d) were generated for owner review (ADR-0016). They will be copied here, and this file marked LOCKED, only after owner confirmation. | Execution prompt v1.0, section A; owner decision pending. |
