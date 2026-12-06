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


def test_retired_model_cannot_be_used_live():
    import yaml
    cfg = yaml.safe_load((ROOT / "config/models.yaml").read_text())
    m = cfg["models"]["mistral-large-instruct-2411"]
    assert "RETIRED" in m["status"] and m["proposed_substitutes"]
    assert cfg["adapter"] == "mock"
