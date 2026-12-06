"""Read the master seed (data/SEED.txt). Its STATUS line says PROPOSED or CONFIRMED."""
from __future__ import annotations

from pathlib import Path

from .hashing import sha256_text
from .paths import SEED_FILE


class SeedError(RuntimeError):
    pass


def read_seed(path: Path = SEED_FILE) -> dict:
    if not path.exists():
        raise SeedError(f"{path} not found. Run scripts/generate_seed.sh.")
    vals = {}
    status = "unknown"
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# STATUS:"):
            status = "CONFIRMED" if line.startswith("# STATUS: CONFIRMED") else ("PROPOSED" if "PROPOSED" in line else line.split(":", 1)[1].strip())
        elif "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            vals[k.strip()] = v.strip()
    seed = vals.get("seed_hex", "")
    if len(seed) != 64:
        raise SeedError("seed_hex must be 64 hex characters")
    if sha256_text(seed) != vals.get("seed_sha256"):
        raise SeedError("seed_sha256 does not match seed_hex; the seed file was altered")
    return {"seed_hex": seed, "seed_sha256": vals["seed_sha256"], "status": status, "path": str(path)}


def derived_seed(seed_hex: str, label: str) -> int:
    """Deterministic sub-seed (e.g. per inference repeat) derived from the master seed."""
    return int(sha256_text(f"{seed_hex}:{label}")[:16], 16)
