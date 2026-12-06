"""Scoring helpers fixed before any model output exists (PREREGISTRATION.md section 9, D5).

`contested` verdicts are scored as not_enough_info (owner decision 2026-12-06, ADR-0017); the number of
contested verdicts is always reported alongside. Gold labels are joined here and nowhere upstream.
"""
from __future__ import annotations

from collections import Counter

LABELS = ("supports", "refutes", "not_enough_info")


def scored_label(verdict: str) -> str:
    """Map a verdict to a scoring label. `contested` -> not_enough_info. `error` stays wrong via 'error'."""
    return "not_enough_info" if verdict == "contested" else verdict


def macro_f1(gold: dict[str, str], pred: dict[str, str]) -> dict:
    ids = sorted(gold)
    missing = [i for i in ids if i not in pred]
    if missing:
        raise KeyError(f"{len(missing)} claims have no prediction")
    p = {i: scored_label(pred[i]) for i in ids}
    per = {}
    for lab in LABELS:
        tp = sum(1 for i in ids if gold[i] == lab and p[i] == lab)
        fp = sum(1 for i in ids if gold[i] != lab and p[i] == lab)
        fn = sum(1 for i in ids if gold[i] == lab and p[i] != lab)
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
        per[lab] = {"precision": prec, "recall": rec, "f1": f1}
    return {"macro_f1": sum(v["f1"] for v in per.values()) / len(LABELS), "per_label": per,
            "contested_count": sum(1 for i in ids if pred[i] == "contested"),
            "error_count": sum(1 for i in ids if pred[i] == "error"), "n": len(ids),
            "pred_distribution": dict(Counter(p.values()))}
