import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from sanctuary_p1.paths import SCIFACT_DIR  # noqa: E402

needs_scifact = pytest.mark.skipif(not (SCIFACT_DIR / "corpus.jsonl").exists(),
                                   reason="SciFact not downloaded: run `make data`")
