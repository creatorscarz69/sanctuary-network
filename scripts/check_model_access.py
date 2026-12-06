#!/usr/bin/env python3
"""Section C6: log model_name | access_method | latency_test | cost_estimate for each model.

HALTED (owner-review-needed): access_method, quantization and fallback are TBD in
config/models.yaml. This script writes the log with BLOCKED rows rather than guessing, and
records only facts it can observe about this box. It runs no inference.
"""
import csv
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
cfg = yaml.safe_load((ROOT / "config/models.yaml").read_text())
out = ROOT / "reports" / "model_access_log.csv"
mem_gb = None
try:
    with open("/proc/meminfo") as fh:
        mem_gb = round(int(fh.readline().split()[1]) / 1024 / 1024, 1)
except OSError:
    pass
box = f"box: {os.cpu_count()} CPU threads, {mem_gb} GiB RAM, GPU tool nvidia-smi {'present' if shutil.which('nvidia-smi') else 'absent'}"
rows = []
for key, m in cfg["models"].items():
    tbd = m.get("access_method") in (None, "TBD")
    rows.append({
        "checked_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "model_name": m["display_name"],
        "access_method": m.get("access_method"),
        "quantization": m.get("quantization"),
        "fallback": m.get("fallback"),
        "latency_test": "BLOCKED owner-review-needed (no access method chosen)" if tbd else "not run",
        "cost_estimate": "BLOCKED owner-review-needed (provider/budget not chosen)" if tbd else "not run",
        "test_inference": "BLOCKED owner-review-needed" if tbd else "not run",
        "notes": box,
    })
out.parent.mkdir(exist_ok=True)
with open(out, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print(f"wrote {out}")
sys.exit(2 if any(r["latency_test"].startswith("BLOCKED") for r in rows) else 0)
