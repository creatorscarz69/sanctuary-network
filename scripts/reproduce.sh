#!/usr/bin/env bash
# One-command reproducibility check without `make` (same steps as `make reproduce`).
# Rebuilds the PROPOSED split twice in fresh processes, runs the tests, then a 5-claim MOCK dry run.
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PY:-.venv/bin/python}
[ -f data/external/scifact/data/corpus.jsonl ] || { echo "SciFact missing: run 'make data' or the curl steps in the Makefile" >&2; exit 1; }
$PY scripts/make_split.py --check
$PY scripts/make_split.py --check
$PY -m pytest -q
$PY -m sanctuary_p1.dry_run
