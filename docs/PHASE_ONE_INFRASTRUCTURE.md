# Phase One infrastructure (sanctuary_p1)

**Status:** v0.4.0, proposed / pending owner approval (2026-12-06, America/New_York). **All model adapters are MOCK.** Live inference is halted until the owner decides how the models run ([OWNER_REVIEW_NEEDED.md](../OWNER_REVIEW_NEEDED.md)). Nothing here is a result.

Hypotheses, metrics, and the analysis plan are in [PREREGISTRATION.md](../PREREGISTRATION.md) and are not changed by this code. Decision record: ADR-0016 in [DECISIONS.md](../DECISIONS.md).

## Quick start

```bash
uv venv .venv -p 3.13 && uv pip install --python .venv/bin/python -r requirements-lock.txt
make data            # or the curl/sha256sum/tar steps in the Makefile: official SciFact into data/external/ (gitignored)
./scripts/reproduce.sh   # split rebuilt twice + tests + 5-claim MOCK dry run (same as `make reproduce`)
```

## Layout

| Path | What it is |
|---|---|
| `data/SEED.txt` | Master seed from `openssl rand -hex 32`, with its SHA-256. **Confirmed by the owner 2026-12-06** (ADR-0017). `scripts/generate_seed.sh` refuses to overwrite it. |
| `data/scifact_split.json`, `.manifest.json` | Corpus A split (SciFact's official dev set, 100 dev / 200 test): claim IDs only (no SciFact text), procedure, upstream file hashes, counts. Hash with `sha256sum data/scifact_split.json`. |
| `data/external/` | Gitignored. Official SciFact tarball (`data.tar.gz`, SHA-256 `11c62128…6d76be`), extracted files, and upstream `LICENSE.md`. |
| `data/corpus_b/` | Corpus B templates and blank gold-label sheets. Blocked: no claim list yet. |
| `config/models.yaml` | Model trio, licenses, `access_method`/`quantization`/`fallback` = TBD, temperature 0, `api_key_env` (env vars only, no credentials). |
| `config/experiment.yaml` | C1/C2/C3 settings, proposed tie and disagreement policies, test-split lock. |
| `config/energy_logger.yaml` | CodeCarbon settings (offline tracker, per claim per condition). |
| `sanctuary_p1/scifact.py` | Loader, seeded stratified split, gold-free inference inputs, gold-label guard. |
| `sanctuary_p1/adapters/` | `mock.py` (deterministic, labelled `"MOCK": true`), `live.py` (raises `OwnerReviewNeeded`). |
| `sanctuary_p1/prompts/` | Fixed, versioned prompt templates (v0.1). Template SHA-256 is recorded for every call. |
| `sanctuary_p1/runners.py` | C1 single model (all three, Llama = designated baseline), C2 majority vote, C3 retriever → verifier → cross-checker. |
| `sanctuary_p1/energy.py` | CodeCarbon wrapper around every call group. If metering fails: `measured: false`, nulls, never zero. |
| `sanctuary_p1/records.py`, `validate.py` | Provenance, finding-record, and exchange-envelope JSON, validated against `schemas/*.schema.json` (JSON Schema 2020-12, with format checks). |
| `sanctuary_p1/prov_export.py` | W3C PROV-O Turtle exporter: model versions, timestamps, energy per claim, and full prompt/response chains, plus structural completeness checks. |
| `sanctuary_p1/dry_run.py` | Section E dry run. Writes `runs/<run_id>/` (gitignored): traces, records, `provenance.ttl`, energy CSVs, `summary.json`. |
| `scripts/check_model_access.py` | C6 access log. Writes BLOCKED rows while access is TBD. |
| `tests/` | pytest suite (passes with mocks). |
| `requirements.txt`, `requirements-lock.txt` | Direct deps and `pip freeze` lockfile (Python 3.13.5). |

## Safeguards built in

- **No gold labels during inference.** Inputs contain only `claim_id`, `claim_text`, and the benchmark's candidate abstracts (`cited_doc_ids`). `assert_gold_free` raises on `evidence`, `label`, `gold_label` or `rationales`. Finding records always carry `gold_label: null`, and scoring joins gold separately.
- **Test split locked.** Runners refuse `test` while `config/experiment.yaml` has `test_split_locked: true` and until tag `v0.1-frozen` exists (pre-registration §3).
- **No full corpus run.** The dry run is capped at 5 dev claims per condition by config.
- **Mock outputs are labelled everywhere:** the JSON (`"MOCK": true`), agent names, `model_version` ("MOCK-0.1 … no model was run"), provenance notes, finding notes, PROV-O (`sn:isMock true`), and the run summary warning.
- **No credentials** are stored in files. Live adapters must read keys from environment variables.
- **Irreversible steps are not automated.** The seed script won't overwrite, nothing pushes or uploads, and `make archive` writes only to `../sanctuary-network-archives/`.

## Known limits

- Energy figures for the mock dry run measure the mock code on this CPU-only box, using CodeCarbon's CPU-load/TDP estimate, because RAPL counters can't be read here. They say nothing about model energy.
- PROV-O checks are structural (required triples present, Turtle parses). They are not W3C PROV-CONSTRAINTS validation (ADR-0006).
- In C3 the retriever ranks SciFact's own candidate abstracts. It is not open-corpus retrieval. That matches the protocol's source-inventory definition (§2), but it should be stated in the preprint.
- Energy is metered per (condition, claim) group, not per individual model call.
