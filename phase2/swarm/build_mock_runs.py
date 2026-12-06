"""Regenerate phase2/examples/swarm-mock-runs.json (+ .ttl, + Truth Beacon demo import file).

    .venv/bin/python phase2/swarm/build_mock_runs.py

Runs the swarm on MOCK adapters over the four invented example claims. Outputs are placeholders. Verdicts are
chosen by hashing and carry no information. Timestamps and the energy figures change on every run (the energy
figures measure the Python plumbing only).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from phase2.swarm.__main__ import example_request  # noqa: E402
from phase2.swarm.orchestrator import Orchestrator  # noqa: E402
from phase2.swarm import tb_export  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "examples"
TIERS = {"example-finding-001": "single_model", "example-finding-002": "cross_checked",
         "example-finding-003": "majority_vote", "example-finding-004": "cross_checked"}
LABEL = ("MOCK OUTPUT ONLY. These are pretend runs of the Integrity Swarm's plumbing over invented example texts. "
         "The verdicts are placeholders chosen by hashing. They carry no information about any claim and are not results.")


def build(energy: bool = True) -> dict:
    orch = Orchestrator("mock", energy=energy)
    runs, ttl, tb = [], [], []
    for fid, tier in TIERS.items():
        out = orch.run(example_request(fid, tier))
        assert out.ok, out.envelope.get("error")
        runs.append({"example_finding_id": fid, "finding": out.finding, "provenance": out.provenance, "report": out.report})
        ttl.append(f"# ---- {fid}\n" + out.turtle)
        tb.append(tb_export.to_truthbeacon_claim(out.finding, out.provenance, demo=True, at=out.finding["created_at"]))
    return {"doc": {"label": LABEL, "generated_by": "phase2/swarm/build_mock_runs.py", "adapter": "mock",
                    "swarm_version": "0.1.0", "truth_beacon_mapping_status": "unmapped"}, "runs": runs, "_ttl": ttl, "_tb": tb}


def main() -> None:
    b = build()
    (OUT / "swarm-mock-runs.json").write_text(json.dumps({"label": b["doc"]["label"], "meta": b["doc"], "runs": b["runs"]},
                                                         indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / "swarm-mock-runs.ttl").write_text("\n".join(b["_ttl"]), encoding="utf-8")
    (OUT / "swarm-mock-truthbeacon-import-demo.json").write_text(tb_export.ledger_json(b["_tb"]), encoding="utf-8")
    print("wrote", OUT / "swarm-mock-runs.json", "and .ttl and the Truth Beacon demo import file")


if __name__ == "__main__":
    main()
