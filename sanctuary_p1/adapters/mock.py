"""MOCK adapter: deterministic placeholder text for testing plumbing only.

Every response is JSON with "MOCK": true and a warning string. Verdicts are chosen by
hashing (model, role, prompt, seed); they carry no information about the claim and must
never be reported, scored as, or described as model results. The mock sees only the
rendered prompt, which never contains gold labels.
"""
from __future__ import annotations

import json
import re

from ..hashing import sha256_text
from .base import ModelAdapter

MOCK_WARNING = "MOCK OUTPUT - deterministic placeholder, not a model result, not evidence."
_SRC = re.compile(r"^\[SOURCE ([^\]]+)\]", re.M)
_VERDICTS = ("supports", "refutes", "not_enough_info")


class MockAdapter(ModelAdapter):
    name = "mock"
    is_mock = True

    def model_version(self, model_key: str) -> str:
        return f"MOCK-0.1 (stand-in for {self.models_cfg['models'][model_key]['display_name']}; no model was run)"

    def _complete(self, model_key: str, role: str, prompt: str, params: dict) -> str:
        h = sha256_text(f"{model_key}|{role}|{params.get('seed')}|{prompt}")
        n = int(h[:8], 16)
        sources = _SRC.findall(prompt)
        ranked = sorted(sources, key=lambda s: sha256_text(h + s))
        cited = ranked[:1]
        if role == "retriever":
            out = {"ranked_source_ids": ranked, "relevant_sentences": {s: [0] for s in ranked}}
        elif role == "cross_checker":
            verdict = _VERDICTS[n % 3]
            out = {"agree": bool(n % 2), "verdict": verdict, "attribution_ok": bool((n >> 3) % 2),
                   "cited_source_ids": cited, "notes": "mock"}
        else:
            out = {"verdict": _VERDICTS[n % 3], "cited_source_ids": cited,
                   "cited_sentences": {s: [0] for s in cited}, "confidence": None,
                   "uncertainty": "mock output; no uncertainty estimate"}
        return json.dumps({"MOCK": True, "warning": MOCK_WARNING, **out}, sort_keys=True)
