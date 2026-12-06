import subprocess
import sys

from conftest import ROOT, needs_scifact
from sanctuary_p1 import scifact
from sanctuary_p1.hashing import sha256_bytes, sha256_file, sha256_text
from sanctuary_p1.paths import SPLIT_FILE
from sanctuary_p1.seed import read_seed


def test_seed_file_is_proposed_and_consistent():
    s = read_seed()
    assert s["status"] == "CONFIRMED"
    assert sha256_text(s["seed_hex"]) == s["seed_sha256"]


@needs_scifact
def test_same_seed_same_split_twice_in_process():
    s = read_seed()
    a = scifact.split_bytes(scifact.build_split(s["seed_hex"], s["seed_sha256"]))
    b = scifact.split_bytes(scifact.build_split(s["seed_hex"], s["seed_sha256"]))
    assert a == b
    assert sha256_bytes(a) == sha256_file(SPLIT_FILE)


@needs_scifact
def test_split_reproduces_in_two_fresh_processes():
    for _ in range(2):
        r = subprocess.run([sys.executable, "scripts/make_split.py", "--check"], cwd=ROOT, capture_output=True, text=True)
        assert r.returncode == 0, r.stdout + r.stderr


@needs_scifact
def test_split_shape():
    sp = scifact.load_split()
    dev, test = set(sp["splits"]["dev"]), set(sp["splits"]["test"])
    assert not dev & test
    assert len(dev) == 100 and len(test) == 200
    assert sp["splits"]["train"] == []
    assert sp["status"].startswith("Corpus A split")


@needs_scifact
def test_different_seed_changes_split():
    s = read_seed()
    other = "0" * 64
    a = scifact.build_split(s["seed_hex"], s["seed_sha256"])["splits"]
    b = scifact.build_split(other, sha256_text(other))["splits"]
    assert a != b
