import csv
import json
import re

from conftest import ROOT, needs_scifact
from sanctuary_p1 import scifact
from sanctuary_p1.scoring import macro_f1, scored_label


def test_contested_scores_as_nei():
    assert scored_label("contested") == "not_enough_info"
    assert scored_label("supports") == "supports"
    gold = {"a": "not_enough_info", "b": "supports"}
    r = macro_f1(gold, {"a": "contested", "b": "supports"})
    assert r["macro_f1"] > 0 and r["contested_count"] == 1
    assert r["per_label"]["not_enough_info"]["recall"] == 1.0


@needs_scifact
def test_corpus_a_is_official_dev_set_with_observed_counts():
    sp = scifact.load_split()
    assert sp["counts"]["pool_by_label"] == {"not_enough_info": 112, "refutes": 64, "supports": 124}
    assert sp["counts"]["dev"] + sp["counts"]["test"] == 300
    assert "claims_dev.jsonl" in sp["upstream"]["file_sha256"] and "claims_train.jsonl" not in sp["upstream"]["file_sha256"]
    seed = (ROOT / "data/SEED.txt").read_text()
    assert sp["seed_sha256"] in seed


def test_corpus_b_candidates_are_draft_and_ungolded():
    path = ROOT / "data/corpus_b/CANDIDATES_FOR_OWNER_REVIEW.csv"
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines[0].startswith("# DRAFT - NOT APPROVED")
    rows = list(csv.DictReader(lines[1:]))
    assert 50 <= len(rows) <= 100
    for r in rows:
        assert r["gold_label"] == ""
        assert r["approval_status"] == "DRAFT - NOT APPROVED"
        assert r["source_url"].startswith("https://www.gutenberg.org/ebooks/")
        assert re.fullmatch(r"[0-9a-f]{64}", r["fetched_text_sha256"])
        if r["proposed_support_type"] == "unclear":
            assert r["source_excerpt_verbatim"] == "" and r["terms_checked_absent"]
        else:
            assert r["source_excerpt_verbatim"]
    assert {r["proposed_support_type"] for r in rows} == {"supports", "contradicts", "unclear"}


def test_live_adapter_still_off():
    import yaml
    cfg = yaml.safe_load((ROOT / "config/models.yaml").read_text())
    assert cfg["adapter"] == "mock"


def test_hosted_energy_is_estimate_or_not_measured_never_zero():
    from sanctuary_p1.energy import estimate_hosted, load_energy_config
    cfg = load_energy_config()
    r = estimate_hosted("mistral-large-2512", 1000, 100, "EU", cfg)  # no coefficient committed yet
    assert r["energy_kwh_estimate"] is None and r["method"] == "unmeasured" and "not measured" in r["notes"]
    cfg["hosted_api_estimate"]["coefficients"]["mistral-large-2512"] = {
        "joules_per_input_token": 0.5, "joules_per_output_token": 2.0, "source": "TEST ONLY"}
    r = estimate_hosted("mistral-large-2512", 1000, 100, "EU", cfg)
    assert r["method"] == "token-estimate" and abs(r["energy_kwh_estimate"] - (1000 * 0.5 + 100 * 2.0) / 3.6e6) < 1e-12
    assert "ESTIMATE" in r["notes"]


def test_cross_checker_is_the_approved_substitute():
    import yaml
    exp = yaml.safe_load((ROOT / "config/experiment.yaml").read_text())
    assert "mistral-large-2512" in (ROOT / "config/experiment.yaml").read_text()
    cfg = yaml.safe_load((ROOT / "config/models.yaml").read_text())
    assert "mistral-large-2512" in cfg["models"] and "RETIRED" in cfg["models"]["mistral-large-instruct-2411"]["status"]
