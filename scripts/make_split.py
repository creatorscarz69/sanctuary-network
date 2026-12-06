#!/usr/bin/env python3
"""Build data/scifact_split.json from the confirmed seed (data/SEED.txt) and print its SHA-256.

--check rebuilds in memory and compares with the committed file without writing.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sanctuary_p1 import scifact  # noqa: E402
from sanctuary_p1.hashing import sha256_bytes, sha256_file  # noqa: E402
from sanctuary_p1.paths import SPLIT_FILE, SPLIT_MANIFEST  # noqa: E402
from sanctuary_p1.seed import read_seed  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--check", action="store_true")
a = ap.parse_args()
seed = read_seed()
split = scifact.build_split(seed["seed_hex"], seed["seed_sha256"])
data = scifact.split_bytes(split)
digest = sha256_bytes(data)
if a.check:
    if not SPLIT_FILE.exists():
        sys.exit("no split file to check")
    on_disk = sha256_file(SPLIT_FILE)
    print(f"rebuilt={digest}\non_disk={on_disk}")
    sys.exit(0 if digest == on_disk else 1)
SPLIT_FILE.write_bytes(data)
manifest = {
    "status": "for PREREGISTRATION v1.0 (ADR-0017); seed confirmed by the owner 2026-12-06",
    "split_file": "data/scifact_split.json",
    "split_file_sha256": digest,
    "hash_command": "sha256sum data/scifact_split.json",
    "seed_file": "data/SEED.txt",
    "seed_sha256": seed["seed_sha256"],
    "counts": split["counts"],
}
SPLIT_MANIFEST.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(f"wrote {SPLIT_FILE}\nsha256 {digest}")
