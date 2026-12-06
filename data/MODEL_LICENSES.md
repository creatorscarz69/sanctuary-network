# Model licenses (Phase One trio)

**Status:** owner selected the three models on 2026-12-04 (ADR-0007, accepted). License notes below were checked against primary sources the same day (America/New_York).  
**Update 2026-12-06 (ADR-0018):** the cross-checker is now **Mistral Large 3 (2512)**, Apache-2.0 weights, because Mistral-Large-Instruct-2411 was retired on Mistral's API on 2026-05-31. Access is by hosted APIs (DeepInfra, Mistral API), not yet funded; the deviations are in PREREGISTRATION.md section 9.

These notes are factual summaries of published license texts. They are not legal advice. Read the linked agreements before redistributing weights or using outputs in a commercial setting.

---

## Retriever / Verifier — Qwen2.5-72B-Instruct (Alibaba Qwen)

- Hugging Face: https://huggingface.co/Qwen/Qwen2.5-72B-Instruct  
- License file: https://huggingface.co/Qwen/Qwen2.5-72B-Instruct/blob/main/LICENSE  
- Agreement: **Qwen LICENSE AGREEMENT**, release date September 19, 2024.

The agreement grants a non-exclusive, worldwide, non-transferable, royalty-free limited license to use, reproduce, distribute, copy, create derivative works of, and modify the materials, subject to its terms (attribution and notice requirements on redistribution; “Built with Qwen” / “Improved using Qwen” if the materials or their outputs are used to create, train, fine-tune, or improve a distributed AI model).

**Commercial use:** permitted under this agreement, with a scale restriction: if you are commercially using the materials and the product or service has more than 100 million monthly active users, you must request a license from Alibaba Cloud and cannot exercise the agreement’s rights without that express authorization (section 4 of the agreement, as fetched 2026-12-04).

---

## Cross-checker — Mistral Large 3 (2512) (Mistral AI), selected 2026-12-06

- Hugging Face: https://huggingface.co/mistralai/Mistral-Large-3-675B-Instruct-2512
- Licence: **Apache License 2.0** (model card `license: apache-2.0`; Mistral docs page lists "Apache 2.0"; checked 2026-12-06, see `docs/PROVIDER_CHECKS.md`). Apache 2.0 permits commercial use, so the research-only restriction described below for the retired model does **not** apply to this model's weights.
- **Not reviewed:** Mistral's API terms of service for hosted use, which apply in addition.
- **Availability risk:** Mistral marks it deprecated since 2026-10-31 and retires it on **2027-04-30**.
- Not a legal opinion.

## Retired, no longer used — Mistral-Large-2 (2411) / Mistral-Large-Instruct-2411 (Mistral AI)

The notes below are kept as the record for the model originally pre-registered on 2026-12-04.

- Hugging Face: https://huggingface.co/mistralai/Mistral-Large-Instruct-2411  
- License name on the model card: `mrl`, license link: https://mistral.ai/licenses/MRL-0.1.md  
- Agreement: **Mistral AI Research License** (MRL-0.1).

The model card states that the Mistral Research License “Allows usage and modification for non-commercial usages.”

The license text limits use of the Mistral Model, Derivatives, and Outputs to **Research Purposes**. In MRL-0.1, “Research Purposes” means use that is solely for (a) personal, scientific or academic research, and (b) for non-profit and non-commercial purposes, and not directly or indirectly connected to any commercial activities or business operations. Use outside that scope requires a separate license from Mistral AI (https://mistral.ai/contact/).

**This is the strictest commercial restriction in the Phase One trio.** Running the pre-registered research experiment is consistent with “scientific or academic research.” Using this model, its derivatives, or its outputs to operate a paid product, or to generate or fund monetary rewards as a commercial activity, is **not** authorized by MRL-0.1 unless Mistral grants a commercial license. This interacts with any later Seer rewards or “revenue supports sustainability” design: those must not rely on commercial use of this model or its outputs under the research license. That constraint is separate from the owner rule of no Seer paywalls.

---

## Single-model baseline — Llama-3.3-70B-Instruct (Meta Llama)

- Hugging Face: https://huggingface.co/meta-llama/Llama-3.3-70B-Instruct  
- License also published at: https://github.com/meta-llama/llama-models/blob/main/models/llama3_3/LICENSE  
- Agreement: **Llama 3.3 Community License Agreement**, version release date December 6, 2024.  
- Acceptable Use Policy (incorporated by reference): https://www.llama.com/llama3_3/use-policy

The agreement grants a non-exclusive, worldwide, non-transferable, royalty-free limited license to use, reproduce, distribute, copy, create derivative works of, and modify the Llama Materials, subject to its terms (provide the agreement on redistribution; prominently display “Built with Llama”; if using the materials or their outputs to create, train, fine-tune, or improve a distributed AI model, include “Llama” at the beginning of that model’s name; retain the specified Notice attribution; comply with the Acceptable Use Policy).

**Commercial use:** permitted under this agreement, with a scale restriction: if, on the Llama 3.3 version release date, the monthly active users of the products or services made available by or for the licensee or its affiliates is greater than 700 million monthly active users in the preceding calendar month, a separate license must be requested from Meta (section 2 of the agreement, as fetched 2026-12-04).

---

## Experiment implications

- The three models are from different families, as required by the pre-registration.
- Phase One, as a bounded research experiment, is describable as research use. The research-only constraint of MRL-0.1 applied to the retired Mistral-Large-Instruct-2411; with Mistral Large 3 2512 (Apache-2.0) it no longer applies to the cross-checker weights. Hosted-API terms and the Qwen and Llama licences still apply before any commercial packaging.
- Hosted-API use, if chosen later, may be under a provider’s own terms in addition to these weight licenses. The chosen path is hosted APIs (DeepInfra for Qwen2.5-72B and Llama-3.3-70B Turbo, both FP8; Mistral API for Large 3 2512); provider terms were not reviewed and no account exists yet.
