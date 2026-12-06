from sanctuary_p1 import records
from sanctuary_p1.hashing import content_hash
from sanctuary_p1.prov_export import check_graph, export_turtle
from sanctuary_p1.validate import errors, validator


def _trace(energy=None):
    call = {"model_key": "llama-3.3-70b-instruct", "model_display_name": "Llama-3.3-70B-Instruct",
            "model_family": "Meta Llama", "model_version": "MOCK-0.1", "quantization": None, "role": "verifier",
            "prompt": "p", "prompt_template_hash": "0" * 64, "response": "{}", "params": {"temperature": 0, "seed": 1},
            "started_at": "2026-12-06T05:00:00.000-05:00", "ended_at": "2026-12-06T05:00:01.000-05:00",
            "latency_seconds": 1.0, "is_mock": True, "adapter": "mock", "energy": {}}
    return {"run_id": "t", "condition": "C1", "tier": "single_model", "variant": "llama-3.3-70b-instruct",
            "claim_id": "scifact:1", "claim_text": "c",
            "sources": [{"source_id": "s2orc:1", "doc_id": 1, "title": "T", "content_hash": content_hash("T")}],
            "calls": [call], "verdict": "error", "cited_source_ids": [], "minority_views": [], "contradictions": [],
            "gaps": ["x"], "energy": energy or {"measured": False, "method": "unmeasured"}, "is_mock": True}


def test_schemas_are_valid_2020_12():
    for k in ("provenance", "finding", "envelope"):
        validator(k)


def test_records_validate():
    t = _trace()
    p = records.provenance_record(t, "2026-12-06T05:00:00-05:00")
    f = records.finding_record(t)
    e = records.exchange_envelope(f, p)
    assert errors("provenance", p) == []
    assert errors("finding", f) == []
    assert errors("envelope", e) == []
    assert f["gold_label"] is None


def test_schema_rejects_missing_epistemic_class():
    f = records.finding_record(_trace())
    del f["epistemic_class"]
    assert errors("finding", f)


def test_prov_turtle_complete_and_detects_gaps():
    ttl = export_turtle([_trace({"measured": True, "method": "codecarbon", "energy_kwh_estimate": 1e-9})],
                        {"run_id": "t", "is_mock": True})
    assert check_graph(ttl) == []
    assert "prov:wasAssociatedWith" in ttl and "sn:energyKwh" in ttl
    bad = export_turtle([_trace({"measured": True, "method": "codecarbon"})], {"run_id": "t", "is_mock": True})
    assert any("measured but no kWh" in e for e in check_graph(bad))
