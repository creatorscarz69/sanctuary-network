"""verify.request / verify.result / verify.refusal envelopes (schemas/exchange-envelope.schema.json).

The payload shape of verify.request is the swarm's proposed local extension of
interfaces/mos-connector.md: claim_text (required), optional tier or stakes, and inline sources.
Sources are SUPPLIED by the requester. The swarm performs no retrieval (Observe is not implemented).
"""
from __future__ import annotations

from sanctuary_p1.adapters.base import now_iso
from sanctuary_p1.hashing import canonical_json, content_hash, sha256_text

SYSTEM = "sanctuary-network"
CANON = "json: sort_keys, separators=(',', ':'), ensure_ascii=False, utf-8, envelope body without content_hash (NOT RFC 8785 JCS)"
SWARM_AGENT = {
    "agent_id": "urn:sanctuary:agent:swarm:orchestrator", "agent_type": "software",
    "display_name": "Monstrum Integrity Swarm orchestrator (Phase Two, local, mock adapters only)",
    "model_family": None, "model_version": None, "quantization": None, "prompt_hash": None, "role": "other",
}
ENV_AGENT = {"agent_id": SWARM_AGENT["agent_id"], "agent_type": "software", "display_name": SWARM_AGENT["display_name"]}
UNMEASURED_REQUEST = {"measured": False, "method": "unmeasured", "method_version": None, "energy_kwh_estimate": None,
                      "co2e_kg_estimate": None, "duration_seconds": None, "hardware_description": None,
                      "notes": "Envelope construction only; no run happened. Not measured does not mean zero."}


def _seal(env: dict) -> dict:
    env["content_hash"] = content_hash(canonical_json(env), CANON)
    return env


def make_verify_request(claim_text: str, sources: list[dict], *, tier: str | None = None, stakes: str | None = None,
                        claim_about: str = "world", human_data_involved: bool = False,
                        consent_status: str | None = None, purposes: list[str] | None = None,
                        commercial_use: bool = False, claim_id: str | None = None, request_id: str | None = None,
                        sender_system: str = SYSTEM, created_at: str | None = None, example: bool = False) -> dict:
    """Build a schema-valid verify.request. sources: [{source_id, title, sentences|text, uri?, license?, kind?}]."""
    created_at = created_at or now_iso()
    claim_id = claim_id or sha256_text(claim_text.strip())[:12]
    rid = request_id or f"urn:sanctuary:envelope:verify-request:{claim_id}"
    status = consent_status or ("informed_consent_recorded" if human_data_involved else "not_applicable")
    payload = {"claim_text": claim_text, "claim_id": claim_id, "claim_about": claim_about, "sources": sources,
               "commercial_use": bool(commercial_use), "example": bool(example)}
    if tier:
        payload["tier"] = tier
    if stakes:
        payload["stakes"] = stakes
    env = {
        "schema_version": "0.1.0", "id": rid, "type": "verify.request", "sender_system": sender_system,
        "recipient_system": SYSTEM, "session_id": None, "in_reply_to": None, "created_at": created_at,
        "queued_at": None, "sent_at": None, "expires_at": None,
        "provenance": {"sender": {"agent_id": f"urn:sanctuary:agent:{sender_system}:requester", "agent_type": "software",
                                  "display_name": f"{sender_system} requester"},
                       "provenance_id": None, "finding_id": None, "epistemic_class": "speculation_or_interpretation",
                       "record": None},
        "consent_scope": {"human_data_involved": bool(human_data_involved), "consent_status": status,
                          "opt_out_available": True, "item_type": "claim", "item_id": claim_id,
                          "purposes": purposes if purposes is not None else ["verify"], "granted_at": None,
                          "opted_out_or_withdrawn_at": None, "expires_at": None,
                          "retention_or_deletion_note": "The swarm keeps nothing after it returns the result."},
        "environmental_accounting": dict(UNMEASURED_REQUEST), "payload": payload,
        "notes": "Local request. Not transmitted by this code.",
    }
    return _seal(env)


def make_refusal(request: dict, code: str, message: str, retryable: bool = False) -> dict:
    rid = request.get("id") if isinstance(request, dict) else None
    cs = (request.get("consent_scope") if isinstance(request, dict) else None) or {}
    env = {
        "schema_version": "0.1.0", "id": f"urn:sanctuary:envelope:verify-refusal:{sha256_text(str(rid))[:12]}",
        "type": "verify.refusal", "sender_system": SYSTEM,
        "recipient_system": (request.get("sender_system") if isinstance(request, dict) and
                             request.get("sender_system") in ("manifestation-os", "sanctuary-network", "truth-beacon")
                             else SYSTEM),
        "session_id": None, "in_reply_to": rid if isinstance(rid, str) else None, "created_at": now_iso(),
        "queued_at": None, "sent_at": None, "expires_at": None,
        "provenance": {"sender": dict(ENV_AGENT), "provenance_id": None, "finding_id": None,
                       "epistemic_class": "speculation_or_interpretation", "record": None},
        "consent_scope": {"human_data_involved": bool(cs.get("human_data_involved", False)),
                          "consent_status": cs.get("consent_status", "not_applicable"), "opt_out_available": True,
                          "item_type": "none", "item_id": None, "purposes": [], "granted_at": None,
                          "opted_out_or_withdrawn_at": None, "expires_at": None,
                          "retention_or_deletion_note": "Refused. Nothing was kept."},
        "environmental_accounting": dict(UNMEASURED_REQUEST) | {"notes": "Refused before any role ran. Not measured does not mean zero."},
        "error": {"code": code, "message": message, "retryable": retryable, "related_envelope_id": rid if isinstance(rid, str) else None,
                  "details": None},
        "payload": {"refused": True},
        "notes": "verify.refusal: no finding was produced.",
    }
    return _seal(env)


def make_result(request: dict, finding: dict, prov: dict, report: dict, energy: dict) -> dict:
    cs = request["consent_scope"]
    env = {
        "schema_version": "0.1.0", "id": finding["finding_id"].replace("finding", "envelope"), "type": "verify.result",
        "sender_system": SYSTEM, "recipient_system": request["sender_system"], "session_id": request.get("session_id"),
        "in_reply_to": request["id"], "created_at": finding["created_at"], "queued_at": None, "sent_at": None,
        "expires_at": None,
        "provenance": {"sender": dict(ENV_AGENT), "provenance_id": prov["provenance_id"],
                       "finding_id": finding["finding_id"], "epistemic_class": finding["epistemic_class"],
                       "record": prov},
        "consent_scope": {"human_data_involved": cs["human_data_involved"], "consent_status": cs["consent_status"],
                          "opt_out_available": True, "item_type": "finding", "item_id": finding["finding_id"],
                          "purposes": ["verify"], "granted_at": cs.get("granted_at"),
                          "opted_out_or_withdrawn_at": cs.get("opted_out_or_withdrawn_at"), "expires_at": cs.get("expires_at"),
                          "retention_or_deletion_note": "The swarm keeps nothing after it returns this result."},
        "environmental_accounting": energy,
        "payload": {"finding": finding, "swarm_report": report},
        "notes": "Local result. Not transmitted by this code. " + (finding.get("notes") or ""),
    }
    return _seal(env)
