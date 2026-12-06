"""Corpus A (SciFact) loading, seeded split, and gold-free inference inputs.

Upstream: https://github.com/allenai/scifact (official tarball
https://scifact.s3-us-west-2.amazonaws.com/release/latest/data.tar.gz).
Licenses (data/DATA_CARD.md): claims and evidence annotations CC BY 4.0; corpus
abstracts ODC-By 1.0; upstream code Apache-2.0. Cite Wadden et al., EMNLP 2020.

Gold labels are read ONLY by `gold_labels()` (for scoring and for the pre-run
stratified sampling design). `inference_input()` never includes evidence or labels.
"""
from __future__ import annotations

import json
from pathlib import Path

from .hashing import sha256_file, sha256_text
from .paths import SCIFACT_DIR, SPLIT_FILE

UPSTREAM_TARBALL_URL = "https://scifact.s3-us-west-2.amazonaws.com/release/latest/data.tar.gz"
UPSTREAM_LICENSE_URL = "https://raw.githubusercontent.com/allenai/scifact/master/LICENSE.md"
POOL_FILES = ("claims_dev.jsonl",)  # owner decision 2026-12-06 (ADR-0017): SciFact's OFFICIAL dev set. claims_train has been dropped; claims_test.jsonl has no public labels
LABELS = ("supports", "refutes", "not_enough_info")

# Subset = all 300 claims of the official dev file (PREREGISTRATION: "fixed subset of ~300 claims").
# Build-dev / held-out-test division: 100 / 200, stratified by label, ordered by the confirmed seed (ADR-0017).
SUBSET_SIZE = 300
DEV_SIZE = 100


class GoldLabelLeak(RuntimeError):
    pass


def _read_jsonl(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def claim_label(claim: dict) -> str:
    ev = claim.get("evidence") or {}
    if not ev:
        return "not_enough_info"
    labs = {s["label"] for doc in ev.values() for s in doc}
    if labs == {"SUPPORT"}:
        return "supports"
    if labs == {"CONTRADICT"}:
        return "refutes"
    return "mixed"


def load_pool(data_dir: Path = SCIFACT_DIR) -> list[dict]:
    pool = []
    for fname in POOL_FILES:
        for c in _read_jsonl(data_dir / fname):
            pool.append({**c, "_upstream_file": fname})
    return pool


def load_corpus(data_dir: Path = SCIFACT_DIR) -> dict[int, dict]:
    return {d["doc_id"]: d for d in _read_jsonl(data_dir / "corpus.jsonl")}


def _largest_remainder(total: int, weights: dict[str, int]) -> dict[str, int]:
    s = sum(weights.values())
    raw = {k: total * v / s for k, v in weights.items()}
    out = {k: int(raw[k]) for k in raw}
    rem = total - sum(out.values())
    # ties broken by label name so the result is deterministic
    for k in sorted(raw, key=lambda k: (-(raw[k] - out[k]), k))[:rem]:
        out[k] += 1
    return out


def build_split(seed_hex: str, seed_sha256: str, data_dir: Path = SCIFACT_DIR,
                subset_size: int = SUBSET_SIZE, dev_size: int = DEV_SIZE) -> dict:
    pool = load_pool(data_dir)
    strata: dict[str, list[dict]] = {}
    for c in pool:
        strata.setdefault(claim_label(c), []).append(c)
    if "mixed" in strata:
        raise ValueError(f"{len(strata['mixed'])} claims have mixed SUPPORT/CONTRADICT evidence; decide handling first")
    quota = _largest_remainder(subset_size, {k: len(v) for k, v in strata.items()})
    selected: dict[str, list[dict]] = {}
    for lab, items in strata.items():
        items = sorted(items, key=lambda c: sha256_text(f"{seed_hex}:select:scifact:{c['id']}"))
        selected[lab] = items[: quota[lab]]
    dev_quota = _largest_remainder(dev_size, {k: len(v) for k, v in selected.items()})
    dev, test = [], []
    for lab, items in selected.items():
        items = sorted(items, key=lambda c: sha256_text(f"{seed_hex}:assign:scifact:{c['id']}"))
        dev += [c["id"] for c in items[: dev_quota[lab]]]
        test += [c["id"] for c in items[dev_quota[lab]:]]
    files = {f: sha256_file(data_dir / f) for f in (*POOL_FILES, "corpus.jsonl")}
    return {
        "status": "Corpus A split for PREREGISTRATION v1.0 (ADR-0017). Names \"dev\" and \"test\" are OUR build/held-out division of SciFact's official dev file, not SciFact's own dev/test files. Do not run the held-out test split before tag v0.1-frozen.",
        "corpus": "A",
        "dataset": "SciFact (Wadden et al., 2020, EMNLP)",
        "licenses": {
            "claims_and_evidence_annotations": "CC BY 4.0",
            "corpus_abstracts": "ODC-By 1.0",
            "upstream_code": "Apache-2.0",
            "see": "data/DATA_CARD.md",
        },
        "upstream": {"tarball_url": UPSTREAM_TARBALL_URL, "file_sha256": files},
        "seed_sha256": seed_sha256,
        "procedure": {
            "pool": "all claims in SciFact claims_dev.jsonl (official dev set; claims_train.jsonl not used; claims_test.jsonl excluded: no public labels)",
            "claim_label": "no evidence -> not_enough_info; all evidence SUPPORT -> supports; all CONTRADICT -> refutes",
            "stratification": "proportional to pool label counts, largest-remainder rounding, ties by label name",
            "selection_order": "ascending sha256('<seed_hex>:select:scifact:<claim_id>') within each label stratum",
            "assignment_order": "ascending sha256('<seed_hex>:assign:scifact:<claim_id>'); first dev quota -> dev, rest -> test",
            "subset_size": subset_size,
            "dev_size": dev_size,
            "train": "empty by design: PREREGISTRATION.md specifies dev/test only and no model is trained or fine-tuned",
            "why_100_200": "PREREGISTRATION: only the dev split is used while building, the test split runs once after the code is frozen. 100 build claims keep the dry runs and prompt tuning small and leave 200 untouched claims for the confirmatory run. The 100/200 size is a drafter's choice recorded before any model output exists.",
        },
        "counts": {
            "pool_by_label": {k: len(v) for k, v in sorted(strata.items())},
            "selected_by_label": {k: quota[k] for k in sorted(quota)},
            "dev_by_label": {k: dev_quota[k] for k in sorted(dev_quota)},
            "dev": len(dev),
            "test": len(test),
        },
        "splits": {"train": [], "dev": sorted(dev), "test": sorted(test)},
    }


def split_bytes(split: dict) -> bytes:
    return (json.dumps(split, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")


def load_split(path: Path = SPLIT_FILE) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def inference_input(claim: dict, corpus: dict[int, dict]) -> dict:
    """Gold-free model input: claim text plus the benchmark's candidate abstracts.

    The candidate set is SciFact's own cited_doc_ids (the source inventory named in
    phases/phase-1-source-verification.md section 2). Evidence and labels are dropped.
    """
    out = {
        "claim_id": f"scifact:{claim['id']}",
        "claim_text": claim["claim"],
        "candidate_sources": [
            {
                "source_id": f"s2orc:{d}",
                "doc_id": d,
                "title": corpus[d]["title"],
                "sentences": list(corpus[d]["abstract"]),
            }
            for d in claim["cited_doc_ids"]
        ],
    }
    assert_gold_free(out)
    return out


def assert_gold_free(obj) -> None:
    banned = {"evidence", "label", "gold_label", "rationales"}
    if isinstance(obj, dict):
        bad = banned & set(obj)
        if bad:
            raise GoldLabelLeak(f"gold fields in inference input: {sorted(bad)}")
        for v in obj.values():
            assert_gold_free(v)
    elif isinstance(obj, list):
        for v in obj:
            assert_gold_free(v)


def claims_for_split(split: dict, name: str, data_dir: Path = SCIFACT_DIR) -> list[dict]:
    ids = set(split["splits"][name])
    by_id = {c["id"]: c for c in load_pool(data_dir)}
    return [by_id[i] for i in sorted(ids)]


def gold_labels(split: dict, name: str, data_dir: Path = SCIFACT_DIR) -> dict[str, str]:
    """Scoring only. Never pass the result to a runner or adapter."""
    return {f"scifact:{c['id']}": claim_label(c) for c in claims_for_split(split, name, data_dir)}
