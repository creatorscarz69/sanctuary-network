"""Build provenance, finding-record, and exchange-envelope JSON from a runner trace."""
from __future__ import annotations

from .hashing import canonical_json, content_hash

PROV_SCHEMA_VERSION = "0.1.0"
SOURCE_LICENSE = "ODC-By 1.0 (SciFact corpus abstracts from S2ORC; see data/DATA_CARD.md)"
MOCK_NOTE = "MOCK DRY RUN - placeholder outputs from a deterministic mock adapter. Not a result. Not evidence."
NO_HUMAN = {"human_data_involved": False, "consent_status": "not_applicable", "opt_out_available": True,
            "opted_out_or_withdrawn_at": None,
            "retention_or_deletion_note": "Public, openly licensed corpus; no participant data."}


def ids(trace: dict) -> tuple[str, str]:
    base = f"{trace['run_id']}:{trace['condition']}:{trace['variant']}:{trace['claim_id']}"
    return f"urn:sanctuary:prov:{base}", f"urn:sanctuary:finding:{base}"


def _agent(call: dict) -> dict:
    return {
        "agent_id": f"urn:sanctuary:agent:{call['adapter']}:{call['model_key']}",
        "agent_type": "software" if call["is_mock"] else "model",
        "display_name": (f"MOCK adapter standing in for {call['model_display_name']}" if call["is_mock"]
                         else call["model_display_name"]),
        "model_family": call["model_family"],
        "model_version": call["model_version"],
        "quantization": call["quantization"],
        "prompt_hash": {"algorithm": "sha-256", "value": call["prompt_template_hash"],
                        "canonicalization": "utf-8 prompt template file"},
        "role": call["role"],
    }


def _aggregator(trace: dict) -> dict:
    return {"agent_id": f"urn:sanctuary:agent:sanctuary_p1:{trace['condition']}", "agent_type": "software",
            "display_name": f"sanctuary_p1 runner {trace['condition']} ({trace['tier']})", "model_family": None,
            "model_version": None, "quantization": None, "prompt_hash": None, "role": "other"}


def provenance_record(trace: dict, retrieved_at: str) -> dict:
    prov_id, finding_id = ids(trace)
    calls = trace["calls"]
    sources = [{
        "source_id": s["source_id"],
        "identity": {"display_name": s["title"], "uri": None, "publisher": "Semantic Scholar S2ORC, via SciFact",
                     "identifier_type": "corpus-id", "identifier_value": f"SciFact corpus.jsonl doc_id {s['doc_id']}",
                     "license": SOURCE_LICENSE, "accessed_locator": None, "archive_uri": None},
        "retrieved_at": retrieved_at,
        "retrieval_method": "local file: official SciFact tarball, data/external/scifact/data/corpus.jsonl",
        "content_hash": s["content_hash"],
    } for s in trace["sources"]]
    steps = [{"step_id": "load", "sequence": 1, "activity": "retrieve",
              "agent": _aggregator(trace) | {"role": "other"}, "started_at": retrieved_at, "ended_at": retrieved_at,
              "input_hashes": [], "output_hash": None, "notes": "Gold-free inference input built (claim + candidates)."}]
    for i, c in enumerate(calls, start=2):
        steps.append({"step_id": f"call-{i - 1}", "sequence": i, "activity": c["role"], "agent": _agent(c),
                      "started_at": c["started_at"], "ended_at": c["ended_at"],
                      "input_hashes": [content_hash(c["prompt"])], "output_hash": content_hash(c["response"]),
                      "notes": ("MOCK call. " if c["is_mock"] else "") + f"params={canonical_json(c['params'])}"})
    steps.append({"step_id": "aggregate", "sequence": len(steps) + 1, "activity": "verify",
                  "agent": _aggregator(trace), "started_at": calls[-1]["ended_at"], "ended_at": calls[-1]["ended_at"],
                  "input_hashes": [content_hash(c["response"]) for c in calls], "output_hash": None,
                  "notes": f"verdict={trace['verdict']}"})
    verifier = _agent(calls[-1]) if trace["condition"] == "C1" else _aggregator(trace)
    return {
        "schema_version": PROV_SCHEMA_VERSION, "provenance_id": prov_id, "finding_id": finding_id,
        "created_at": calls[-1]["ended_at"], "sources": sources, "chain_of_custody": steps,
        "verification": {"status": trace["verdict"], "tier": trace["tier"], "verifier": verifier, "confidence": None,
                         "label_note": MOCK_NOTE if trace["is_mock"] else None},
        # A model verdict is a judgment about a text, not a measurement (CHARTER constraint 3).
        "epistemic_class": "speculation_or_interpretation",
        "consent": dict(NO_HUMAN),
        "environmental_accounting": trace["energy"],
        "prov_export": {"format": "turtle", "serialization": None, "validated": False},
        "notes": MOCK_NOTE if trace["is_mock"] else "",
    }


def finding_record(trace: dict) -> dict:
    prov_id, finding_id = ids(trace)
    unc = ("MOCK dry run: the verdict is a placeholder chosen by hashing, so it carries no information about "
           "the claim.") if trace["is_mock"] else "See gaps and minority views; confidence not calibrated."
    return {
        "schema_version": "0.1.0", "finding_id": finding_id, "claim_text": trace["claim_text"], "corpus": "A",
        "gold_label": None,  # never written during inference; scoring joins gold labels separately
        "epistemic_class": "speculation_or_interpretation",
        "verdict": {"status": trace["verdict"], "tier": trace["tier"], "condition": trace["condition"],
                    "verifier": None, "confidence": None},
        "provenance_id": prov_id, "cited_source_ids": trace["cited_source_ids"],
        "contradictions": trace["contradictions"], "gaps": trace["gaps"], "remaining_uncertainty": unc,
        "minority_views": trace["minority_views"], "consent": dict(NO_HUMAN),
        "environmental_accounting_ref": prov_id, "truthbeacon_interop": None,
        "created_at": trace["calls"][-1]["ended_at"],
        "notes": MOCK_NOTE if trace["is_mock"] else "",
    }


def exchange_envelope(finding: dict, prov: dict) -> dict:
    """A local verify.result envelope. Written to disk only; never transmitted by this code."""
    return {
        "schema_version": "0.1.0", "id": finding["finding_id"].replace("finding", "envelope"),
        "type": "verify.result", "sender_system": "sanctuary-network", "recipient_system": "sanctuary-network",
        "session_id": None, "in_reply_to": None, "created_at": finding["created_at"], "queued_at": None,
        "sent_at": None, "expires_at": None,
        "provenance": {"sender": {"agent_id": "urn:sanctuary:agent:sanctuary_p1", "agent_type": "software",
                                  "display_name": "sanctuary_p1 Phase One runner"},
                       "provenance_id": prov["provenance_id"], "finding_id": finding["finding_id"],
                       "epistemic_class": finding["epistemic_class"], "record": None},
        "consent_scope": {"human_data_involved": False, "consent_status": "not_applicable", "opt_out_available": True,
                          "item_type": "finding", "item_id": finding["finding_id"], "purposes": ["verify"],
                          "granted_at": None, "opted_out_or_withdrawn_at": None, "expires_at": None,
                          "retention_or_deletion_note": "Local dry-run file; not sent."},
        "content_hash": content_hash(canonical_json(finding), "canonical JSON of payload.finding"),
        "environmental_accounting": prov["environmental_accounting"],
        "payload": {"finding": finding},
        "notes": "Local file only; not transmitted. " + (finding.get("notes") or ""),
    }
