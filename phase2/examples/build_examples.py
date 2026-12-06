#!/usr/bin/env python3
"""Regenerate examples/example-findings.json.

Everything here is EXAMPLE DATA invented only to show the shape of a finding
record and its provenance record. None of it is a real source, a real
verification run, or a real measurement of energy use. The only computed
values are SHA-256 digests of the literal example strings below, which anyone
can reproduce.

Run:  python3 phase2/examples/build_examples.py
"""
import hashlib
import json
import pathlib

OUT = pathlib.Path(__file__).with_name("example-findings.json")
T = "2026-12-06T05:30:00-05:00"
NOTE = "EXAMPLE DATA. Invented for the Phase Two prototype to show the record shape. Not a real investigation."

TEXTS = {
    "example-source-a": "EXAMPLE TEXT A. The harbor lamp is lit at dusk.",
    "example-source-b": "EXAMPLE TEXT B. The harbor lamp is lit at dawn.",
    "example-source-c": "EXAMPLE TEXT C. The ferry runs on weekdays.",
}


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def source(sid):
    return {
        "source_id": sid,
        "identity": {
            "display_name": "Example " + sid.split("-")[-1].upper() + " (invented text)",
            "uri": None,
            "publisher": None,
            "identifier_type": "example-fixture",
            "identifier_value": sid,
            "license": "Invented for this prototype; no outside rights involved.",
            "accessed_locator": "whole text",
            "archive_uri": None,
        },
        "retrieved_at": T,
        "retrieval_method": "inline fixture (no retrieval happened)",
        "content_hash": {"algorithm": "sha-256", "value": sha(TEXTS[sid]), "canonicalization": "utf-8, exact string"},
    }


FIXTURE = {
    "agent_id": "fixture-no-model",
    "agent_type": "software",
    "display_name": "Example fixture (no model or agent was run)",
    "model_family": None,
    "model_version": None,
    "quantization": None,
    "prompt_hash": None,
    "role": "other",
}

ENV = {
    "measured": False,
    "method": "unmeasured (example fixture)",
    "method_version": None,
    "energy_kwh_estimate": None,
    "co2e_kg_estimate": None,
    "duration_seconds": None,
    "hardware_description": None,
    "notes": "No energy figure exists for this example. Not measured does not mean zero.",
}

CONSENT = {"human_data_involved": False, "consent_status": "not_applicable", "opt_out_available": True}


def make(n, claim, eklass, status, tier, srcs, contradictions, gaps, uncertainty, minority):
    fid = "example-finding-%03d" % n
    pid = "example-prov-%03d" % n
    prov = {
        "schema_version": "0.1.0",
        "provenance_id": pid,
        "finding_id": fid,
        "created_at": T,
        "updated_at": T,
        "sources": [source(s) for s in srcs],
        "chain_of_custody": [
            {
                "step_id": pid + "-s1",
                "sequence": 1,
                "activity": "hash",
                "agent": FIXTURE,
                "started_at": T,
                "ended_at": T,
                "input_hashes": [],
                "output_hash": None,
                "notes": "SHA-256 of each example string computed when the fixture was built.",
            }
        ],
        "verification": {"status": status, "tier": tier, "verifier": FIXTURE, "confidence": None, "label_note": NOTE},
        "epistemic_class": eklass,
        "consent": CONSENT,
        "environmental_accounting": ENV,
        "notes": NOTE,
    }
    find = {
        "schema_version": "0.1.0",
        "finding_id": fid,
        "claim_text": claim,
        "corpus": None,
        "gold_label": None,
        "epistemic_class": eklass,
        "verdict": {"status": status, "tier": tier, "condition": None, "verifier": FIXTURE, "confidence": None},
        "provenance_id": pid,
        "cited_source_ids": srcs,
        "contradictions": contradictions,
        "gaps": gaps,
        "remaining_uncertainty": uncertainty,
        "minority_views": minority,
        "consent": CONSENT,
        "environmental_accounting_ref": None,
        "truthbeacon_interop": None,
        "created_at": T,
        "updated_at": T,
        "notes": NOTE,
    }
    return find, prov


EM, SP = "empirical_measurement", "speculation_or_interpretation"
pairs = [
    make(1, "[EXAMPLE] Example Text A says the harbor lamp is lit at dusk.", EM, "supports", "single_model",
         ["example-source-a"], [], [],
         "This only reports what the one example text says. It does not show that a real lamp is lit at dusk.", []),
    make(2, "[EXAMPLE] The harbor lamp is lit at dusk.", EM, "contested", "cross_checked",
         ["example-source-a", "example-source-b"],
         ["Example Text A says dusk; Example Text B says dawn."], [],
         "Two example texts disagree and nothing here decides between them.",
         ["Example Text B (dawn) is kept as a minority view, not removed."]),
    make(3, "[EXAMPLE] The ferry runs on weekends.", EM, "not_enough_info", "single_model",
         ["example-source-c"], [],
         ["Example Text C mentions weekdays only; no example text addresses weekends."],
         "Absence of a statement about weekends is not evidence either way.", []),
    make(4, "[EXAMPLE] The harbor lamp is a symbol of welcome.", SP, "not_enough_info", "intake",
         ["example-source-a"], [],
         ["No example text says what the lamp means."],
         "This is an interpretation. It is kept apart from measurements and is not a finding of fact.",
         ["Reading 1: the lamp is a signal for ships.", "Reading 2: the lamp is decoration."]),
]

doc = {
    "label": "EXAMPLE DATA ONLY. Invented to show record shapes. Not real investigations, sources, verifications, or measurements.",
    "schema_versions": {"finding_record": "0.1.0", "provenance": "0.1.0"},
    "source_texts": TEXTS,
    "findings": [p[0] for p in pairs],
    "provenance": [p[1] for p in pairs],
}
OUT.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("wrote", OUT)
