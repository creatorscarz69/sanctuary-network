# Provider and model-availability checks

**Checked:** 2026-12-06, 05:42 (America/New_York), from this box, by fetching the primary pages listed below. Page snapshots are kept locally in gitignored `data/external/provider_checks/`. Prices and availability change; re-check before spending. **Nothing was bought and no account was opened.**

Source of the claims being checked: the owner's Boris agent (relayed 2026-12-06), "not yet verified". Result of the check below.

## Result summary

| Claim relayed | Verified? | What the primary page says |
|---|---|---|
| Mistral-Large-Instruct-2411 retired 2026-05-31 | **Yes** | Mistral's models overview, "Deprecated & retired models": `mistral-large-2411` (Mistral Large 2.1, 24.11), deprecation **Feb 27, 2026**, retirement **May 31, 2026**. The page's named alternative is **Mistral Medium 3.5**, not Mistral Large 3. |
| "No hosted endpoint; OpenRouter shows 0 endpoints" | **Partly** | OpenRouter's model list (`/api/v1/models`) has no `mistral-large-2411`. The page `openrouter.ai/mistralai/mistral-large-2411` now resolves to "Mistral Large 3 2512". The "0 endpoints" figure itself was not seen. Other hosts were not exhaustively checked. |
| Mistral Large 3 (2512) is the closest substitute at $0.50 / $1.50 per 1M tokens, retiring 2027-04-30 | **Mostly, with a catch** | Price confirmed: OpenRouter lists Mistral as provider of `mistral-large-2512` at $0.50 in / $1.50 out, and Mistral's pricing page uses "Mistral Large costs $0.5/M in and $1.5/M out" as its example. Retirement **Apr 30, 2027** confirmed. **Catch: Mistral says Large 3 has been deprecated since Oct 31, 2026** ("Use Mistral Large 4 for new integrations") and names **Mistral Large 4** (v26.10) as its alternative. Large 4 is listed on OpenRouter at $0.70 / $2.10. |
| Llama-3.3-70B-Instruct-Turbo on DeepInfra, FP8, $0.10 / $0.32 | **Yes** | DeepInfra model page: "$0.10 in $0.32 out / 1M tokens"; description: "utilizing FP8 quantization … with a minor trade-off in accuracy". The plain `meta-llama/Llama-3.3-70B-Instruct` page on DeepInfra returned 404, so the hosted model is the Turbo variant, not the exact pre-registered weights. |
| Qwen2.5-72B-Instruct on DeepInfra, FP8, $0.36 / $0.40 | **Yes** | DeepInfra model page: "$0.36 in $0.40 out / 1M tokens", precision tag `fp8`, context 32,768, "Zero retention". |
| Full run about 400 claims, about $2-3, budget $5 | **Reproduced, with a range** | `scripts/estimate_cost.py` on the real rendered prompts: **about $0.8 to $4.2** for 400 claims depending on whether C2 reuses C1 outputs, 1 or 3 repeats, and Mistral Large 3 vs 4 (output in `docs/cost_estimate_output.txt`). A $5 cap covers the full run but leaves little for dev-split prompt tuning. Token counts are a chars/4 heuristic and Corpus B is assumed to look like Corpus A. |
| SciFact dev = 300 unique claims | **Yes** | Counted from the official `claims_dev.jsonl`: 300 claims, 300 unique IDs. |

## Licences of the substitute

- **Mistral Large 3 2512:** weights under **Apache 2.0** (Hugging Face model card `license: apache-2.0`; Mistral docs page lists "Apache 2.0"). This is **not** research-only, unlike the MRL-0.1 licence on Mistral-Large-Instruct-2411 (see `data/MODEL_LICENSES.md`). If it is used, the commercial-use tension noted for Seer rewards goes away for the weights. Mistral's API terms would still apply to hosted use; not reviewed here.
- **Mistral Large 4:** licence **not verified** (the docs URL I guessed returned 404). Do not assume it is open.
- Qwen2.5-72B-Instruct and Llama-3.3-70B-Instruct licences: unchanged from `data/MODEL_LICENSES.md`. Hosting them through DeepInfra adds DeepInfra's terms; not reviewed here.

## Owner decisions on these findings (relayed 2026-12-06, 5:52 AM America/New_York)

1. Cross-checker substitute: **Mistral Large 3 2512** (not Medium 3.5). Its retirement on 2027-04-30 is recorded as a risk; fallback = same model from another provider, else stop and report (no move to Large 4 without a logged amendment).
2. FP8 Qwen2.5-72B-Instruct and FP8 Llama-3.3-70B-Instruct-Turbo on DeepInfra: accepted as a documented deviation from full precision.
3. Energy for remote calls: estimated from token counts and labelled as an estimate (coefficients still to be sourced; see `config/energy_logger.yaml`).
4. Scoring: macro-F1 over three labels; contested = NOT ENOUGH INFO.
5. Corpus B: the 74 drafted claims are reviewed as they are; memorisation caveat added to the docs.
Recorded in ADR-0018 (accepted) and ADR-0019; the pre-registration is locked as v1.0 with these deviations (section 9).

## Consequences for the pre-registration (written before the owner's decisions above) (see PREREGISTRATION.md section 9 and ADR-0018)

1. **Cross-checker deviation (proposed, NOT owner-approved):** the pre-registered cross-checker no longer exists as a hosted model. A same-family substitute is Mistral Large 3 2512 (cheaper, deprecated but live until 2027-04-30, which covers the 13-week window ending 2027-03-07) or Mistral Large 4 (supported, costs more, licence unverified). A different family is not acceptable under the owner's fallback rule.
2. **"Full precision via API" cannot be honoured as written** for two of the three models: DeepInfra serves Qwen2.5-72B-Instruct and Llama-3.3-70B-Instruct-Turbo in **FP8**. FP8 hosting must be recorded as a quantization deviation. Mistral's precision for its API was not stated on the pages checked.
3. **Temperature 0 is not bit-deterministic across hosts.** Batching, kernel choice and FP8 hardware paths can change outputs between providers and even between calls. Reproducibility will be reported as "same prompts and recorded outputs", not "same outputs on rerun".
4. **Energy measurement changes.** CodeCarbon measures the local process only. With hosted APIs it measures the client, not the remote GPUs. Energy per claim for hosted models can only be an estimate from token counts and a stated method, or must be reported as not measured. This affects a pre-registered metric (energy per claim) and is logged as a deviation.
5. **Hardware regions:** DeepInfra = US (`USA`). Mistral = EU. Mistral's pages checked do not name a hosting country, so no ISO country code is invented for it (`config/energy_logger.yaml`).

## When funded: signup steps and cost

Cost estimate: about **$0.8-$4.2** for the full 400-claim run; **budget $5** (about $1 more for dev tuning). Steps for the owner are in `OWNER_REVIEW_NEEDED.md` ("When funded").

## URLs checked

- https://docs.mistral.ai/getting-started/models/models_overview/ (deprecated and retired table, Large 3/4)
- https://docs.mistral.ai/models/mistral-large-3-25-12 (Apache 2.0, deprecated since 2026-10-31)
- https://mistral.ai/pricing (API price example)
- https://huggingface.co/mistralai/Mistral-Large-3-675B-Instruct-2512 (licence: apache-2.0)
- https://openrouter.ai/api/v1/models and https://openrouter.ai/mistralai/mistral-large-2411
- https://deepinfra.com/meta-llama/Llama-3.3-70B-Instruct-Turbo
- https://deepinfra.com/Qwen/Qwen2.5-72B-Instruct
