"""Condition runners C1 (single model), C2 (majority vote), C3 (retriever -> verifier -> cross-checker).

Runners receive gold-free inference inputs only (scifact.inference_input) and refuse the
test split while config says it is locked (pre-registration: test split runs once, after
the code is frozen at tag v0.1-frozen).
"""
from __future__ import annotations

import json
import subprocess
from collections import Counter
from dataclasses import asdict
from pathlib import Path

from . import prompts
from .adapters import ModelAdapter
from .energy import meter
from .hashing import content_hash
from .scifact import assert_gold_free

VERDICTS = ("supports", "refutes", "not_enough_info")


class TestSplitLocked(RuntimeError):
    __test__ = False  # not a pytest test class
    pass


def check_split_allowed(split_name: str, experiment_cfg: dict, repo_root: Path) -> None:
    if split_name != "test":
        return
    if experiment_cfg["corpus_a"].get("test_split_locked", True):
        raise TestSplitLocked("test split is locked in config/experiment.yaml (pre-registration)")
    tags = subprocess.run(["git", "tag", "--list", "v0.1-frozen"], cwd=repo_root, capture_output=True, text=True).stdout
    if "v0.1-frozen" not in tags:
        raise TestSplitLocked("test split requires git tag v0.1-frozen (pre-registration section 3)")


def parse_answer(text: str) -> dict:
    try:
        obj = json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start < 0 or end <= start:
            return {"_parse_error": "no JSON object found"}
        try:
            obj = json.loads(text[start:end + 1])
        except json.JSONDecodeError as exc:
            return {"_parse_error": str(exc)}
    if not isinstance(obj, dict):
        return {"_parse_error": "answer is not a JSON object"}
    return obj


def _verdict(ans: dict) -> str:
    v = str(ans.get("verdict", "")).lower()
    return v if v in VERDICTS else "error"


def _source_records(inp: dict) -> list[dict]:
    out = []
    for s in inp["candidate_sources"]:
        canon = s["title"] + "\n" + "\n".join(x.strip() for x in s["sentences"])
        out.append({"source_id": s["source_id"], "doc_id": s["doc_id"], "title": s["title"],
                    "content_hash": content_hash(canon, "utf-8; title + LF + abstract sentences stripped and LF-joined")})
    return out


class Runner:
    def __init__(self, adapter: ModelAdapter, models_cfg: dict, experiment_cfg: dict, energy_cfg: dict,
                 run_id: str, run_dir: Path | None, seed: int):
        self.adapter = adapter
        self.models_cfg = models_cfg
        self.exp = experiment_cfg
        self.energy_cfg = energy_cfg
        self.run_id = run_id
        self.run_dir = run_dir
        self.params = {**models_cfg["inference"], "seed": seed}
        self.params.pop("repeats_per_condition", None)

    def _call(self, model_key: str, role: str, prompt: str):
        return self.adapter.call(model_key, role, prompt, prompts.template_hash(role), self.params)

    def _trace(self, condition: str, variant: str, inp: dict, calls: list, verdict: str, cited: list,
               minority: list, contradictions: list, gaps: list, energy: dict, extra: dict | None = None) -> dict:
        return {
            "run_id": self.run_id, "condition": condition, "tier": self.exp["conditions"][condition]["tier"],
            "variant": variant, "claim_id": inp["claim_id"], "claim_text": inp["claim_text"],
            "sources": _source_records(inp), "calls": [asdict(c) for c in calls], "verdict": verdict,
            "cited_source_ids": cited, "minority_views": minority, "contradictions": contradictions, "gaps": gaps,
            "energy": energy, "is_mock": all(c.is_mock for c in calls), "params": self.params,
            "prompt_version": prompts.PROMPT_VERSION, **(extra or {}),
        }

    def _energy_dir(self, condition: str, variant: str):
        return None if self.run_dir is None else self.run_dir / self.energy_cfg.get("output_subdir", "energy") / f"{condition}-{variant}"

    def run_c1(self, inp: dict, model_key: str) -> dict:
        assert_gold_free(inp)
        with meter(self.energy_cfg, f"{self.run_id}:C1:{model_key}:{inp['claim_id']}", self._energy_dir("C1", model_key)) as en:
            call = self._call(model_key, "verifier", prompts.render("verifier", inp["claim_text"], inp["candidate_sources"]))
        ans = parse_answer(call.response)
        v = _verdict(ans)
        gaps = [f"answer unparseable: {ans['_parse_error']}"] if "_parse_error" in ans else []
        baseline = model_key == self.exp["conditions"]["C1"].get("designated_baseline")
        return self._trace("C1", model_key, inp, [call], v, list(ans.get("cited_source_ids") or []), [], [], gaps, en,
                           {"designated_baseline": baseline})

    def run_c2(self, inp: dict) -> dict:
        assert_gold_free(inp)
        cfg = self.exp["conditions"]["C2"]
        calls, votes = [], {}
        with meter(self.energy_cfg, f"{self.run_id}:C2:{inp['claim_id']}", self._energy_dir("C2", "majority")) as en:
            for mk in cfg["models"]:
                c = self._call(mk, "verifier", prompts.render("verifier", inp["claim_text"], inp["candidate_sources"]))
                calls.append(c)
                votes[mk] = parse_answer(c.response)
        labels = {mk: _verdict(a) for mk, a in votes.items()}
        top, n = Counter(labels.values()).most_common(1)[0]
        if n * 2 > len(labels) and top != "error":
            verdict = top
        else:
            verdict = "contested" if cfg.get("tie_policy") == "contested" else "error"
        minority = [f"{mk}: {lab}" for mk, lab in labels.items() if lab != verdict]
        contradictions = ([f"models disagree: {labels}"] if len(set(labels.values())) > 1 else [])
        cited = sorted({s for mk, a in votes.items() if labels[mk] == verdict for s in (a.get("cited_source_ids") or [])})
        return self._trace("C2", "majority", inp, calls, verdict, cited, minority, contradictions, [], en, {"votes": labels})

    def run_c3(self, inp: dict) -> dict:
        assert_gold_free(inp)
        cfg = self.exp["conditions"]["C3"]
        calls = []
        with meter(self.energy_cfg, f"{self.run_id}:C3:{inp['claim_id']}", self._energy_dir("C3", "pipeline")) as en:
            r = self._call(cfg["retriever"], "retriever", prompts.render("retriever", inp["claim_text"], inp["candidate_sources"]))
            calls.append(r)
            rans = parse_answer(r.response)
            by_id = {s["source_id"]: s for s in inp["candidate_sources"]}
            ranked = [s for s in (rans.get("ranked_source_ids") or []) if s in by_id][: cfg.get("retriever_top_k", 2)]
            chosen = [by_id[s] for s in ranked] or inp["candidate_sources"]
            vc = self._call(cfg["verifier"], "verifier", prompts.render("verifier", inp["claim_text"], chosen))
            calls.append(vc)
            xc = self._call(cfg["cross_checker"], "cross_checker",
                            prompts.render("cross_checker", inp["claim_text"], chosen, verifier_answer=vc.response))
            calls.append(xc)
        vans, xans = parse_answer(vc.response), parse_answer(xc.response)
        v_label, x_label = _verdict(vans), _verdict(xans)
        agree = bool(xans.get("agree")) and x_label == v_label
        gaps = [] if ranked else ["retriever returned no usable ranking; all candidates passed to verifier"]
        if agree and v_label != "error":
            verdict, minority, contra = v_label, [], []
        else:
            verdict = "contested" if cfg.get("disagreement_policy") == "contested" else v_label
            minority = [f"verifier ({cfg['verifier']}): {v_label}", f"cross_checker ({cfg['cross_checker']}): {x_label}"]
            contra = [f"cross-checker disagreed (agree={xans.get('agree')}, attribution_ok={xans.get('attribution_ok')})"]
        return self._trace("C3", "pipeline", inp, calls, verdict, list(vans.get("cited_source_ids") or []),
                           minority, contra, gaps, en, {"retrieved_source_ids": ranked})
