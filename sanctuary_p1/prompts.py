"""Fixed, version-controlled prompts. The prompt text hash is recorded in provenance."""
from __future__ import annotations

from pathlib import Path

from .hashing import sha256_text

PROMPT_DIR = Path(__file__).resolve().parent / "prompts"
PROMPT_VERSION = "v0.1"


def template(role: str) -> str:
    return (PROMPT_DIR / f"{role}_{PROMPT_VERSION}.txt").read_text(encoding="utf-8")


def template_hash(role: str) -> str:
    return sha256_text(template(role))


def sources_block(sources: list[dict]) -> str:
    lines = []
    for s in sources:
        lines.append(f"[SOURCE {s['source_id']}] {s['title']}")
        for i, sent in enumerate(s["sentences"]):
            lines.append(f"  ({i}) {sent.strip()}")
    return "\n".join(lines)


def render(role: str, claim_text: str, sources: list[dict], verifier_answer: str | None = None) -> str:
    kw = {"claim_text": claim_text, "sources_block": sources_block(sources)}
    if role == "cross_checker":
        kw["verifier_answer"] = verifier_answer or ""
    return template(role).format(**kw)
