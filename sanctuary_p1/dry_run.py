"""Section E dry run: N dev claims per condition through MOCK adapters.

Checks: outputs parse, records validate against the JSON Schemas, PROV-O Turtle exports and
passes structural checks, energy logs exist, and no gold label reaches any model input.
Mock outputs are not results; the summary says so in every file.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import yaml

from . import prompts, records, scifact
from .adapters import get_adapter
from .energy import load_energy_config
from .hashing import canonical_json, sha256_file, sha256_text
from .paths import CONFIG, ROOT, RUNS, SPLIT_FILE
from .prov_export import check_graph, export_turtle
from .runners import Runner, check_split_allowed
from .seed import derived_seed, read_seed
from .validate import errors


def _git_commit() -> str | None:
    r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip() or None


def verdict_digest(traces: list[dict]) -> str:
    """Timestamp-free digest of every prompt, response and verdict (for reproducibility checks)."""
    core = [{"c": t["condition"], "v": t["variant"], "id": t["claim_id"], "verdict": t["verdict"],
             "calls": [[c["model_key"], c["role"], sha256_text(c["prompt"]), sha256_text(c["response"])] for c in t["calls"]]}
            for t in traces]
    return sha256_text(canonical_json(core))


def run(n_claims: int | None = None, adapter_name: str | None = None, out_root: Path = RUNS,
        energy: bool = True) -> dict:
    models_cfg = yaml.safe_load((CONFIG / "models.yaml").read_text())
    exp = yaml.safe_load((CONFIG / "experiment.yaml").read_text())
    energy_cfg = load_energy_config()
    if not energy:
        energy_cfg["enabled"] = False
    split_name = exp["dry_run"]["split"]
    check_split_allowed(split_name, exp, ROOT)
    n = n_claims or exp["dry_run"]["claims_per_condition"]
    seed = read_seed()
    split = scifact.load_split(SPLIT_FILE)
    adapter = get_adapter(models_cfg, adapter_name)

    corpus = scifact.load_corpus()
    claims = scifact.claims_for_split(split, split_name)
    claims = sorted(claims, key=lambda c: sha256_text(f"{seed['seed_hex']}:dryrun:{c['id']}"))[:n]
    inputs = [scifact.inference_input(c, corpus) for c in claims]  # raises GoldLabelLeak if gold present

    run_id = "dryrun-" + datetime.now().astimezone().strftime("%Y%m%dT%H%M%S%z")
    run_dir = out_root / run_id
    run_dir.mkdir(parents=True, exist_ok=False)
    retrieved_at = datetime.now().astimezone().isoformat(timespec="seconds")
    runner = Runner(adapter, models_cfg, exp, energy_cfg, run_id, run_dir, derived_seed(seed["seed_hex"], "inference-0"))

    traces = []
    for inp in inputs:
        for mk in exp["conditions"]["C1"]["models"]:
            traces.append(runner.run_c1(inp, mk))
        traces.append(runner.run_c2(inp))
        traces.append(runner.run_c3(inp))

    # gold-label audit: no model prompt may contain the claim's evidence structure or label fields
    gold_leaks = []
    for t in traces:
        for c in t["calls"]:
            if '"evidence"' in c["prompt"] or '"gold_label"' in c["prompt"]:
                gold_leaks.append(f"{t['claim_id']}:{c['role']}")

    meta = {"run_id": run_id, "is_mock": adapter.is_mock, "git_commit": _git_commit(),
            "split_sha256": sha256_file(SPLIT_FILE), "seed_sha256": seed["seed_sha256"], "seed_status": seed["status"],
            "split_name": split_name, "prompt_version": prompts.PROMPT_VERSION}
    ttl = export_turtle(traces, meta)
    (run_dir / "provenance.ttl").write_text(ttl, encoding="utf-8")
    prov_problems = check_graph(ttl)

    schema_errors = {}
    for sub in ("provenance", "findings", "envelopes"):
        (run_dir / sub).mkdir()
    with open(run_dir / "traces.jsonl", "w", encoding="utf-8") as fh:
        for t in traces:
            fh.write(json.dumps(t, ensure_ascii=False) + "\n")
            p = records.provenance_record(t, retrieved_at)
            p["prov_export"] = {"format": "turtle", "serialization": "provenance.ttl", "validated": not prov_problems}
            f = records.finding_record(t)
            e = records.exchange_envelope(f, p)
            name = f"{t['condition']}-{t['variant']}-{t['claim_id'].replace(':', '_')}.json"
            for kind, obj, sub in (("provenance", p, "provenance"), ("finding", f, "findings"), ("envelope", e, "envelopes")):
                errs = errors(kind, obj)
                if errs:
                    schema_errors[f"{sub}/{name}"] = errs
                (run_dir / sub / name).write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    parse_failures = [f"{t['claim_id']}:{t['condition']}:{t['variant']}" for t in traces if t["verdict"] == "error"]
    energy_logged = all(t["energy"].get("measured") for t in traces)
    energy_csvs = sorted(str(p.relative_to(run_dir)) for p in run_dir.rglob("emissions.csv"))
    per_condition = {}
    for t in traces:
        per_condition.setdefault(t["condition"], set()).add(t["claim_id"])
    summary = {
        "WARNING": "MOCK DRY RUN. Verdicts are deterministic placeholders. They are NOT results and must not be scored or reported.",
        **meta,
        "claims_per_condition": {k: len(v) for k, v in sorted(per_condition.items())},
        "claim_ids": [i["claim_id"] for i in inputs],
        "traces": len(traces),
        "model_calls": sum(len(t["calls"]) for t in traces),
        "parse_failures": parse_failures,
        "schema_errors": schema_errors,
        "prov_problems": prov_problems,
        "prov_triples_file": "provenance.ttl",
        "energy_measured_every_trace": energy_logged,
        "energy_csv_files": len(energy_csvs),
        "energy_kwh_total_estimate": (sum(t["energy"]["energy_kwh_estimate"] for t in traces) if energy_logged else None),
        "gold_label_leaks": gold_leaks,
        "gold_labels_read_during_inference": False,
        "verdict_digest": verdict_digest(traces),
        "temperature": models_cfg["inference"]["temperature"],
        "ok": not (parse_failures or schema_errors or prov_problems or gold_leaks) and (energy_logged or not energy),
    }
    (run_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    summary["run_dir"] = str(run_dir)
    return summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--claims", type=int, default=None)
    ap.add_argument("--adapter", default=None, help="mock (default) or live (halted: owner-review-needed)")
    ap.add_argument("--no-energy", action="store_true")
    a = ap.parse_args(argv)
    s = run(a.claims, a.adapter, energy=not a.no_energy)
    print(json.dumps({k: s[k] for k in ("run_dir", "ok", "claims_per_condition", "traces", "model_calls",
                                         "parse_failures", "schema_errors", "prov_problems",
                                         "energy_measured_every_trace", "energy_csv_files", "gold_label_leaks",
                                         "verdict_digest")}, indent=2))
    return 0 if s["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
