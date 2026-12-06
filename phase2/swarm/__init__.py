"""Monstrum Integrity Swarm, first working local build (Phase Two).

Status: proposed / pending owner approval (ADR-P2-0002). MOCK model adapters only.
Live model access refuses to run until the owner decides model access.
Reuses sanctuary_p1 (adapters, prompts, records, validation, PROV-O exporter, energy meter)
without modifying it.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:  # sanctuary_p1 lives at the repo root
    sys.path.insert(0, str(ROOT))

__version__ = "0.1.0"

from .orchestrator import Orchestrator, SwarmOutcome  # noqa: E402
from .envelope import make_verify_request  # noqa: E402

__all__ = ["Orchestrator", "SwarmOutcome", "make_verify_request", "__version__"]
