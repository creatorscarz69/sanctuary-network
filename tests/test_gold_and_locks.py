import pytest
import yaml

from conftest import ROOT, needs_scifact
from sanctuary_p1 import scifact
from sanctuary_p1.adapters import OwnerReviewNeeded, get_adapter
from sanctuary_p1.runners import TestSplitLocked, check_split_allowed


def test_assert_gold_free_rejects_gold_fields():
    with pytest.raises(scifact.GoldLabelLeak):
        scifact.assert_gold_free({"claim_text": "x", "candidate_sources": [{"label": "SUPPORT"}]})
    with pytest.raises(scifact.GoldLabelLeak):
        scifact.assert_gold_free({"evidence": {}})


@needs_scifact
def test_inference_input_has_no_gold():
    sp = scifact.load_split()
    corpus = scifact.load_corpus()
    for c in scifact.claims_for_split(sp, "dev")[:20]:
        inp = scifact.inference_input(c, corpus)
        assert set(inp) == {"claim_id", "claim_text", "candidate_sources"}


def test_test_split_is_locked():
    exp = yaml.safe_load((ROOT / "config/experiment.yaml").read_text())
    with pytest.raises(TestSplitLocked):
        check_split_allowed("test", exp, ROOT)
    check_split_allowed("dev", exp, ROOT)


def test_live_adapter_halts_for_owner_review():
    cfg = yaml.safe_load((ROOT / "config/models.yaml").read_text())
    with pytest.raises(OwnerReviewNeeded):
        get_adapter(cfg, "live")


def test_no_credentials_in_config():
    cfg = yaml.safe_load((ROOT / "config/models.yaml").read_text())
    for m in cfg["models"].values():
        assert m["api_key_env"] is None
        assert not any(k.lower() in ("api_key", "token", "secret") for k in m)
