"""Swarm limits and deployment flags. Hard ceilings live in code so a config edit cannot lift them."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

HARD_MAX_DEPTH = 1
HARD_MAX_CHILDREN = 2
HARD_MAX_MODEL_CALLS = 12
HARD_MAX_SOURCES = 10
TB_MAX_TEXT = 2000
CONFIG_FILE = Path(__file__).resolve().parent / "swarm_config.yaml"

TIERS = ("intake", "single_model", "majority_vote", "cross_checked")
STAKES_TO_TIER = {"low": "single_model", "medium": "majority_vote", "high": "cross_checked"}
DEFAULT_TIER = "single_model"


@dataclass(frozen=True)
class Limits:
    max_spawn_depth: int = 1
    max_children_per_run: int = 1
    max_model_calls_per_run: int = 6
    max_sources: int = 5
    max_claim_chars: int = 2000

    def clamped(self) -> "Limits":
        return Limits(
            max_spawn_depth=max(0, min(int(self.max_spawn_depth), HARD_MAX_DEPTH)),
            max_children_per_run=max(0, min(int(self.max_children_per_run), HARD_MAX_CHILDREN)),
            max_model_calls_per_run=max(0, min(int(self.max_model_calls_per_run), HARD_MAX_MODEL_CALLS)),
            max_sources=max(1, min(int(self.max_sources), HARD_MAX_SOURCES)),
            max_claim_chars=max(1, min(int(self.max_claim_chars), TB_MAX_TEXT)),
        )


def load_config(path: Path | None = None, overrides: dict | None = None) -> dict:
    cfg = yaml.safe_load((path or CONFIG_FILE).read_text(encoding="utf-8"))
    cfg["limits"] = {**cfg.get("limits", {}), **((overrides or {}).get("limits") or {})}
    for k in ("deployment", "owner_decision"):
        cfg[k] = {**cfg.get(k, {}), **((overrides or {}).get(k) or {})}
    cfg["limits_obj"] = Limits(**cfg["limits"]).clamped()
    return cfg
