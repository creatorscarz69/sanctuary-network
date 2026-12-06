# Week 0 infrastructure report: **PARTIAL**, not complete

**Date:** 2026-12-06 (America/New_York) · **Version:** v0.4.0 · **Decision record:** ADR-0016 · **Byline:** Richard Paul Shover II (writing as Boris Scarz Sanctuary Wolf), Independent Researcher, The Sanctuary Network

The file name follows the execution prompt. The honest status is **partial**. Everything that does not depend on an owner decision is built and tested with **mock** model adapters. Live model access, the pre-registration lock, and Corpus B are blocked ([OWNER_REVIEW_NEEDED.md](../OWNER_REVIEW_NEEDED.md)). **No experiment results exist.** Mock verdicts are placeholders and must not be scored or reported.

## What works

| Section | Done | Where |
|---|---|---|
| A. Seed and hashes | Seed via `openssl rand -hex 32`, **confirmed by the owner 2026-12-06**; seed SHA-256 `5f2b7424…59b8`. Split SHA-256 `7281c4c3f6aa48ae118fd37636d2be3a02427624571d842b19fb00b989cd978e`. PREREGISTRATION.md is version 1.0-rc with these filled in, **not locked**, no tag (ADR-0017, ADR-0018). | `data/SEED.txt`, `data/scifact_split.json`, `data/scifact_split.manifest.json` |
| B. Corpus A | Official SciFact tarball (SHA-256 `11c62128…6d76be`) in gitignored `data/external/`. Corpus A = SciFact's official dev set (300 claims: 112 NEI / 124 supports / 64 refutes), divided 100 dev / 200 test by label-stratified seeded ordering. | `sanctuary_p1/scifact.py`, `scripts/make_split.py`, `data/DATA_CARD.md` |
| B. Corpus B | Annotation template, two blank gold-label sheets, adjudication sheet, and (2026-12-06) a DRAFT list of 74 sourced candidates for owner review, not approved. | `data/corpus_b/` |
| C8. Energy | CodeCarbon 3.3.3 offline tracker around every call group; CSV logs per condition. | `sanctuary_p1/energy.py`, `config/energy_logger.yaml` |
| D. Runners | C1 (all three single models, Llama = designated baseline), C2 majority vote (split → `contested`), C3 Qwen retriever → Qwen verifier → Mistral cross-checker (disagreement → `contested`). Mock adapters only. | `sanctuary_p1/runners.py`, `sanctuary_p1/adapters/` |
| D. Schemas | Provenance, finding-record, and exchange-envelope records validated against the existing `schemas/*.schema.json` as JSON Schema 2020-12, with date-time/URI format checks. | `sanctuary_p1/records.py`, `sanctuary_p1/validate.py` |
| D. PROV-O | Turtle exporter covering model versions, timestamps, energy per claim, and full prompt/response chains, with structural completeness checks. | `sanctuary_p1/prov_export.py` |
| E. Dry run | 5 dev claims per condition, 25 traces, 45 mock calls. 0 parse failures, 0 schema errors, 0 PROV problems, energy logged for every trace, 0 gold-label leaks. | `sanctuary_p1/dry_run.py`, `reports/dry-run-mock-summary.json` |
| E. Reproducibility | Split rebuilt identically in separate processes (verified twice). The dry-run digest of every prompt, response and verdict was identical across two separate runs (earlier split: `f6b5bdcd…0438`; with the official-dev split and the Large 3 2512 key: `9461d95c…a850`). Temperature 0. `pip freeze` lockfile. | `scripts/reproduce.sh`, `Makefile`, `requirements-lock.txt` |
| Tests | 22 pytest tests pass (Python 3.13.5). | `tests/` |
| F. Docs | This report, the infrastructure guide, OWNER_REVIEW_NEEDED.md, ADR-0016, CHANGELOG 0.4.0, a pre-Week-1 row in the 90-day plan (partial). | `docs/PHASE_ONE_INFRASTRUCTURE.md` |

## What is blocked (halted subsections only)

- **C6–C7:** model access check, latency, cost, quantization, one test inference per model. This box has no GPU and 15.6 GiB RAM, so access has to come from the owner's choice (Q2–Q4). See `reports/model_access_log.csv`, which has BLOCKED rows.
- **E12:** live inference. The `live` adapter refuses with `OwnerReviewNeeded`.
- **A:** the LOCKED status, tag `preregistration-v1.0`, `git archive` of that tag, and the Zenodo upload (needs a token; package prepared).
- **B:** Corpus B claims and annotation (Q7).

## Needs owner review

Q1–Q12 in [OWNER_REVIEW_NEEDED.md](../OWNER_REVIEW_NEEDED.md): Phase Two start week, model access/provider/budget, quantization, fallback, seed/split/timestamp/archive, feedback platform, Corpus B list, Corpus A sampling, `contested` scoring, energy country, whether the execution prompt goes public, and push approval.

## Energy note

The mock dry run's CodeCarbon total was about 4.3 × 10⁻⁷ kWh (estimate, CPU-load/TDP mode, CPU-only box). It measures the mock plumbing, not any model, and is reported only to show that logging works.


## Update, 2026-12-06 (v0.5.0)
Owner answers applied (ADR-0017). The pre-registered cross-checker Mistral-Large-Instruct-2411 was found retired on Mistral's API (2026-05-31); logged as a proposed deviation with a same-family substitute awaiting approval (ADR-0018, `docs/PROVIDER_CHECKS.md`). Still mocks only, nothing spent, pre-registration not locked.

## Update, 2026-12-06 (v0.6.0)
The owner chose Mistral Large 3 2512 as the cross-checker and accepted FP8 and token-based energy estimates (ADR-0018 accepted, ADR-0019). PREREGISTRATION.md is **locked as v1.0**. Still mocks only; nothing spent; no live model run.
