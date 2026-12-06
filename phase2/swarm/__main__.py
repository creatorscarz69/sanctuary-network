"""Run the swarm locally on MOCK adapters.

    .venv/bin/python -m phase2.swarm --example example-finding-002 --tier cross_checked
    .venv/bin/python -m phase2.swarm --request my-request.json --out /tmp/swarm-out
    .venv/bin/python -m phase2.swarm --adapter live        # refuses: owner-review-needed
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from sanctuary_p1.adapters.base import OwnerReviewNeeded

from . import ROOT
from .envelope import make_verify_request
from .orchestrator import Orchestrator
from . import tb_export


def example_request(finding_id: str, tier: str | None) -> dict:
    ex = json.loads((ROOT / "phase2" / "examples" / "example-findings.json").read_text(encoding="utf-8"))
    f = next((x for x in ex["findings"] if x["finding_id"] == finding_id), None)
    if f is None:
        raise SystemExit(f"unknown example {finding_id!r}; have: " + ", ".join(x["finding_id"] for x in ex["findings"]))
    p = next(x for x in ex["provenance"] if x["provenance_id"] == f["provenance_id"])
    srcs = [{"source_id": s["source_id"], "title": s["identity"]["display_name"], "text": ex["source_texts"][s["source_id"]],
             "license": "Invented example text (no license issue)"} for s in p["sources"]]
    return make_verify_request(f["claim_text"], srcs, tier=tier, claim_id=f["finding_id"].replace("example-finding-", "ex"),
                               example=True, request_id=f"urn:sanctuary:envelope:verify-request:{f['finding_id']}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--example"); ap.add_argument("--request"); ap.add_argument("--tier")
    ap.add_argument("--adapter", default="mock"); ap.add_argument("--no-energy", action="store_true")
    ap.add_argument("--out"); ap.add_argument("--truthbeacon-demo-file", action="store_true",
                                             help="also write a Truth Beacon JSON-import file (demo:true, unresolved). Local file only.")
    a = ap.parse_args(argv)
    try:
        orch = Orchestrator(a.adapter, energy=not a.no_energy, out_dir=Path(a.out) if a.out else None)
    except OwnerReviewNeeded as e:
        print(str(e), file=sys.stderr)
        return 2
    if a.request:
        req = json.loads(Path(a.request).read_text(encoding="utf-8"))
    elif a.example:
        req = example_request(a.example, a.tier)
    else:
        ap.error("give --example ID or --request FILE")
    out = orch.run(req)
    if not out.ok:
        e = out.envelope["error"]
        print(f"REFUSED ({e['code']}): {e['message']}")
        return 1
    f, r = out.finding, out.report
    print(r["label"])
    print(f"tier: {f['verdict']['tier']}  verdict (placeholder): {f['verdict']['status']}")
    print("roles: " + ", ".join(x["role"] for x in r["roles"]))
    print(f"contradictions: {len(f['contradictions'])}  gaps: {len(f['gaps'])}  other views: {len(f['minority_views'])}  "
          f"spawn decisions: {len(out.spawn_log)}")
    if a.out:
        d = Path(a.out); d.mkdir(parents=True, exist_ok=True)
        for name, obj in (("finding.json", f), ("provenance.json", out.provenance), ("envelope.json", out.envelope), ("report.json", r)):
            (d / name).write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (d / "prov.ttl").write_text(out.turtle, encoding="utf-8")
        if a.truthbeacon_demo_file:
            c = tb_export.to_truthbeacon_claim(f, out.provenance, demo=True, at=f["created_at"], report=r)
            (d / "truthbeacon-import-demo.json").write_text(tb_export.ledger_json([c]), encoding="utf-8")
        print(f"wrote files to {d}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
