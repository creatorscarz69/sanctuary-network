import json

import yaml

from conftest import ROOT, needs_scifact
from sanctuary_p1 import prompts
from sanctuary_p1.adapters import get_adapter
from sanctuary_p1.adapters.mock import MOCK_WARNING

CFG = yaml.safe_load((ROOT / "config/models.yaml").read_text())
SOURCES = [{"source_id": "s2orc:1", "title": "T1", "sentences": ["a."]},
           {"source_id": "s2orc:2", "title": "T2", "sentences": ["b."]}]


def test_mock_is_deterministic_and_labelled():
    a = get_adapter(CFG, "mock")
    p = prompts.render("verifier", "claim", SOURCES)
    r1 = a.call("qwen2.5-72b-instruct", "verifier", p, prompts.template_hash("verifier"), {"temperature": 0, "seed": 1})
    r2 = a.call("qwen2.5-72b-instruct", "verifier", p, prompts.template_hash("verifier"), {"temperature": 0, "seed": 1})
    assert r1.response == r2.response
    obj = json.loads(r1.response)
    assert obj["MOCK"] is True and obj["warning"] == MOCK_WARNING
    assert r1.is_mock and "MOCK" in r1.model_version
    assert obj["cited_source_ids"][0] in {"s2orc:1", "s2orc:2"}


def test_prompts_render_all_roles():
    for role in ("retriever", "verifier"):
        assert "CLAIM:" in prompts.render(role, "c", SOURCES)
    assert "VERIFIER ANSWER" in prompts.render("cross_checker", "c", SOURCES, verifier_answer="{}")


@needs_scifact
def test_dry_run_mock_end_to_end(tmp_path):
    from sanctuary_p1 import dry_run
    s1 = dry_run.run(n_claims=2, out_root=tmp_path, energy=False)
    assert s1["ok"], s1
    assert s1["claims_per_condition"] == {"C1": 2, "C2": 2, "C3": 2}
    assert s1["gold_label_leaks"] == [] and s1["schema_errors"] == {} and s1["prov_problems"] == []
    s2 = dry_run.run(n_claims=2, out_root=tmp_path / "again", energy=False)
    assert s1["verdict_digest"] == s2["verdict_digest"]  # temperature 0 + fixed seed -> identical chain


@needs_scifact
def test_dry_run_with_codecarbon(tmp_path):
    from sanctuary_p1 import dry_run
    s = dry_run.run(n_claims=1, out_root=tmp_path, energy=True)
    assert s["ok"], s
    assert s["energy_measured_every_trace"] and s["energy_csv_files"] >= 1
