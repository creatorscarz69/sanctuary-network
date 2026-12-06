from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
# Large upstream downloads live here; the folder is gitignored (see .gitignore).
EXTERNAL = DATA / "external"
SCIFACT_DIR = EXTERNAL / "scifact" / "data"
SCHEMAS = ROOT / "schemas"
CONFIG = ROOT / "config"
RUNS = ROOT / "runs"  # gitignored; dry-run and later run outputs
PROPOSED_SEED_FILE = DATA / "PROPOSED_SEED.txt"
SPLIT_FILE = DATA / "scifact_split.json"
SPLIT_MANIFEST = DATA / "scifact_split.manifest.json"
