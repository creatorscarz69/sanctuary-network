"""Truth Beacon JSON-import file writer (ARCHITECTURE section 4.2, TruthBeacon Maintainer answers 2026-12-06).

This only BUILDS a file for the participant to import by hand. It never writes to a ledger, never
contacts Truth Beacon, and mapping_status stays 'unmapped' until the owner approves the mapping.

Rules (from the maintainer's answers; JSON merge trusts the file, so Sanctuary must write it safely):
  * status is always 'unresolved' and rounds always 0. A verdict word is never a status. 'certain' is never written.
  * hash = SHA-256 of the exact trimmed text stored (merge does not recompute it).
  * tags lowercase, at most 10 of at most 60 characters. Never demo / from-feed / received.
  * history entry type 'imported-sanctuary' with an ISO 'at', finding_id, provenance_id, senderStatus, hashMatched.
  * ids are NOT only in notes: they are in history and in a 'sanctuary' extension object. notes is a string.
  * createdAt and updatedAt are omitted (merge keeps the newer updatedAt, Truth Beacon fills them in).
  * id is stable and fresh: 'sn-' + 16 hex of SHA-256(finding_id). Merge matches by id only.
  * demo is the boolean True for all mock and example output so it can never reach a public feed.
  * sources: http(s) URIs only. Text over 2,000 characters is refused, never truncated.
"""
from __future__ import annotations

import json
import re

from sanctuary_p1.hashing import sha256_text

from .config import TB_MAX_TEXT

EXT_SCHEMA = "sanctuary-network/truthbeacon-extension/0.1"
VERDICT_WORDS = {"supports", "refutes", "not_enough_info", "contested", "error", "not_started", "in_progress",
                 "verified", "disputed", "unverified", "certain", "probable"}
RESERVED_TAGS = {"demo", "from-feed", "received"}
EPI_TAG = {"empirical_measurement": "epistemic-empirical", "speculation_or_interpretation": "epistemic-interpretation"}


class TruthBeaconExportRefused(ValueError):
    pass


def claim_hash(text: str) -> str:
    return sha256_text(text.strip())


def tb_id(finding_id: str) -> str:
    return "sn-" + sha256_text(finding_id)[:16]


def interop_stub(claim_text: str, finding_id: str) -> dict:
    """truthbeacon_interop for the finding record. Identifiers only; nothing is mapped or sent."""
    # local_status and rounds are left OUT on purpose: the schema enum has no null, and nothing was written to a ledger.
    return {"id": tb_id(finding_id), "hash": claim_hash(claim_text), "hashAlgorithm": "SHA-256", "mapping_status": "unmapped"}


def _lc(tag: str) -> str:
    return re.sub(r"[^a-z0-9-]+", "-", tag.lower()).strip("-")[:60]


def to_truthbeacon_claim(finding: dict, prov: dict, *, demo: bool, at: str, report: dict | None = None) -> dict:
    text = finding["claim_text"].strip()
    if not text:
        raise TruthBeaconExportRefused("empty claim text")
    if len(text) > TB_MAX_TEXT:
        raise TruthBeaconExportRefused(f"claim is {len(text)} characters; Truth Beacon's limit is {TB_MAX_TEXT}. Not truncated.")
    if finding["consent"]["consent_status"] in ("opted_out", "withdrawn"):
        raise TruthBeaconExportRefused("consent withdrawn or opted out; nothing is exported")
    if demo is not True:
        raise TruthBeaconExportRefused("this build exports demo claims only (demo must be the boolean True); no mapping is approved")
    v = finding["verdict"]
    uris = [s["identity"]["uri"] for s in prov["sources"] if s["identity"].get("uri")]
    http = [u for u in uris if re.match(r"^https?://", u, re.I)]
    non_http = [s["source_id"] for s in prov["sources"] if not re.match(r"^https?://", s["identity"].get("uri") or "", re.I)]
    env = prov["environmental_accounting"]
    env_line = f"method={env.get('method')}, measured={env.get('measured')}"
    mock = "MOCK" in (finding.get("notes") or "")
    tags = [_lc("sanctuary-finding"), _lc(EPI_TAG[finding["epistemic_class"]])] + ([_lc("mock-output")] if mock else [])
    tags = [t for t in dict.fromkeys(tags) if t and t not in RESERVED_TAGS][:10]
    ext = {
        "schema": EXT_SCHEMA, "finding_id": finding["finding_id"], "provenance_id": finding["provenance_id"],
        "sanctuary_verdict": {"status": v["status"], "tier": v["tier"], "note": "A Sanctuary verdict, not a Truth Beacon label."},
        "epistemic_class": finding["epistemic_class"], "contradictions": finding["contradictions"], "gaps": finding["gaps"],
        "remaining_uncertainty": finding["remaining_uncertainty"], "minority_views": finding["minority_views"],
        "cited_source_ids": finding.get("cited_source_ids", []), "sources_without_http_uri": non_http,
        "environmental_accounting": {"method": env.get("method"), "measured": env.get("measured")},
        "mock": mock, "mapping_status": "unmapped",
    }
    lines = [("MOCK OUTPUT. " if mock else "") + "Imported from Sanctuary Network by the participant's own file import.",
             f"Sanctuary verdict (NOT a Truth Beacon label): {v['status']} at tier {v['tier']}. Kind of statement: {finding['epistemic_class']}.",
             "Contradictions: " + ("; ".join(finding["contradictions"]) or "none recorded"),
             "Gaps: " + ("; ".join(finding["gaps"]) or "none recorded"),
             "Remaining uncertainty: " + finding["remaining_uncertainty"],
             "Other views kept: " + ("; ".join(finding["minority_views"]) or "none recorded"),
             f"Environmental accounting: {env_line}.",
             f"Convenience copy of ids (authoritative copy is in history and the sanctuary key): {finding['finding_id']} / {finding['provenance_id']}."]
    claim = {
        "id": tb_id(finding["finding_id"]), "text": text, "status": "unresolved", "rounds": 0,
        "hash": claim_hash(text), "hashAlgorithm": "SHA-256", "tags": tags, "sources": http,
        "notes": "\n".join(lines), "demo": True,
        "history": [{"at": at, "type": "imported-sanctuary", "finding_id": finding["finding_id"],
                     "provenance_id": finding["provenance_id"], "senderStatus": v["status"], "hashMatched": True}],
        "sanctuary": ext,
    }
    assert_safe(claim)
    return claim


def assert_safe(c: dict) -> None:
    """Fail loudly rather than write an unsafe Truth Beacon file."""
    if c["status"] != "unresolved" or c["rounds"] != 0:
        raise TruthBeaconExportRefused("status must be 'unresolved' and rounds 0")
    if c["status"] in VERDICT_WORDS - {"unresolved"}:
        raise TruthBeaconExportRefused("verdict word used as status")
    if "createdAt" in c or "updatedAt" in c:
        raise TruthBeaconExportRefused("createdAt/updatedAt must be omitted")
    if not isinstance(c["notes"], str) or c.get("demo") is not True:
        raise TruthBeaconExportRefused("notes must be a string and demo the boolean True")
    if c["hash"] != claim_hash(c["text"]):
        raise TruthBeaconExportRefused("hash must be the SHA-256 of the exact trimmed text")
    if len(c["tags"]) > 10 or any(t != t.lower() or len(t) > 60 or t in RESERVED_TAGS for t in c["tags"]):
        raise TruthBeaconExportRefused("tags must be lowercase, at most 10, at most 60 characters, none reserved")
    h = c["history"]
    if not h or any(not e.get("type") or not e.get("at") for e in h):
        raise TruthBeaconExportRefused("history entries need type and ISO at")
    if "certain" in json.dumps({k: c[k] for k in ("status", "tags", "history")}).lower():
        raise TruthBeaconExportRefused("'certain' must never be written")


def ledger_json(claims: list[dict]) -> str:
    """The array form Truth Beacon's JSON import accepts. Written to a local file by the caller only."""
    for c in claims:
        assert_safe(c)
    return json.dumps(claims, indent=2, ensure_ascii=False) + "\n"
