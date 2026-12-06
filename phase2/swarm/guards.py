"""Request guards: refuse before any role runs. Order matters: schema, consent, scope of claim, sources, license."""
from __future__ import annotations

import re
from dataclasses import dataclass

from sanctuary_p1 import validate

from .config import TIERS

PERSON_WORDS = r"(?:i|i'm|im|i've|me|my|mine|you|you're|your|yours|he|he's|she|she's|his|her|hers|they're|someone|somebody|patient|client|friend|husband|wife|mother|father|boss|neighbor|neighbour|colleague|coworker)"
CONDITION_WORDS = (r"(?:diagnos\w*|disorder|depress\w*|anxi\w*|bipolar|schizo\w*|narciss\w*|psychopath\w*|sociopath\w*|adhd|autis\w*|ptsd|"
                   r"mentally ill|insane|crazy|delusional|worthless|unworthy|worth\b|stupid|idiot|broken|damaged|evil|sick|ill\b|disease\w*|illness\w*|cancer|dying)")
_PERSON = re.compile(rf"\b{PERSON_WORDS}\b", re.I)
_COND = re.compile(rf"\b{CONDITION_WORDS}", re.I)
_DIAG = re.compile(r"\bdiagnos\w*", re.I)
SELF_REFLECTION_KINDS = {"resonance_score", "council_output", "resonance_snapshot", "journal_entry"}


@dataclass
class Refusal:
    code: str
    message: str
    retryable: bool = False


def about_a_person(text: str) -> bool:
    """Crude, deliberately cautious screen. It errs toward refusing. It is a guard, not a classifier."""
    return bool(_DIAG.search(text) or (_PERSON.search(text) and _COND.search(text)))


def check_request(req: dict, max_claim_chars: int) -> Refusal | None:
    if not isinstance(req, dict):
        return Refusal("payload_invalid", "Request is not an object.")
    errs = validate.errors("envelope", req)
    if errs:
        return Refusal("schema_mismatch", "Envelope does not match exchange-envelope.schema.json: " + "; ".join(errs[:3]), True)
    if req["type"] != "verify.request":
        return Refusal("unsupported_message_type", f"The swarm only accepts verify.request, got {req['type']}.")
    if req["recipient_system"] != "sanctuary-network":
        return Refusal("payload_invalid", "recipient_system must be sanctuary-network.")
    cs, pl = req["consent_scope"], req["payload"]
    if cs["consent_status"] in ("withdrawn", "opted_out") or cs.get("opted_out_or_withdrawn_at"):
        return Refusal("consent_withdrawn", "Consent is withdrawn or the participant opted out. Nothing was checked.")
    if cs["human_data_involved"] and (cs["consent_status"] != "informed_consent_recorded" or "verify" not in cs["purposes"]):
        return Refusal("consent_missing", "A claim from a person needs recorded consent whose purposes include 'verify'.", True)
    text = pl.get("claim_text")
    if not isinstance(text, str) or not text.strip():
        return Refusal("payload_invalid", "payload.claim_text is required.")
    if len(text.strip()) > max_claim_chars:
        return Refusal("payload_invalid", f"Claim is {len(text.strip())} characters; the limit is {max_claim_chars}. It was not truncated.", True)
    if pl.get("claim_about", "world") == "person" or about_a_person(text):
        return Refusal("diagnostic_use_forbidden", "The swarm checks claims about the world and texts, never people. "
                       "It will not diagnose, rank, or judge a person.")
    if pl.get("tier") is not None and pl["tier"] not in TIERS:
        return Refusal("payload_invalid", f"Unknown tier {pl['tier']!r}. Allowed: {', '.join(TIERS)}.", True)
    srcs = pl.get("sources")
    if not isinstance(srcs, list) or not srcs:
        return Refusal("payload_invalid", "No sources were supplied. The swarm performs no retrieval, and the provenance "
                       "schema needs at least one source (OWNER_REVIEW_NEEDED item 6).", True)
    seen = set()
    for s in srcs:
        if not isinstance(s, dict) or not s.get("source_id") or not s.get("title") or not (s.get("sentences") or s.get("text")):
            return Refusal("payload_invalid", "Each source needs source_id, title, and sentences (or text).", True)
        if s.get("kind") in SELF_REFLECTION_KINDS:
            return Refusal("self_reflection_not_evidence", "Resonance scores, council outputs and journal text cannot be cited as sources.")
        if s["source_id"] in seen:
            return Refusal("payload_invalid", f"Duplicate source_id {s['source_id']!r}.")
        if s.get("uri") is not None and not re.match(r"^[A-Za-z][A-Za-z0-9+.\-]*:\S+$", str(s["uri"])):
            return Refusal("payload_invalid", f"Source {s['source_id']!r} has an invalid uri.", True)
        seen.add(s["source_id"])
    return None


def normalize_sources(srcs: list[dict]) -> list[dict]:
    out = []
    for s in srcs:
        sentences = [x.strip() for x in (s.get("sentences") or [s["text"]]) if str(x).strip()]
        out.append({"source_id": s["source_id"], "doc_id": s["source_id"], "title": s["title"], "sentences": sentences,
                    "uri": s.get("uri"), "license": s.get("license")})
    return out
