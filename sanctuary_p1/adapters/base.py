"""Adapter interface. Every model call returns a ModelCall with the full prompt/response chain."""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from datetime import datetime, timezone


class OwnerReviewNeeded(RuntimeError):
    """Raised where an owner decision is required before the code may proceed (halt and report)."""


@dataclass
class ModelCall:
    model_key: str
    model_display_name: str
    model_family: str
    model_version: str
    quantization: str | None
    role: str
    prompt: str
    prompt_template_hash: str
    response: str
    params: dict
    started_at: str
    ended_at: str
    latency_seconds: float
    is_mock: bool
    adapter: str
    energy: dict = field(default_factory=dict)


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="milliseconds")


class ModelAdapter:
    name = "base"
    is_mock = False

    def __init__(self, models_cfg: dict):
        self.models_cfg = models_cfg

    def _complete(self, model_key: str, role: str, prompt: str, params: dict) -> str:  # pragma: no cover
        raise NotImplementedError

    def model_version(self, model_key: str) -> str:  # pragma: no cover
        raise NotImplementedError

    def call(self, model_key: str, role: str, prompt: str, template_hash: str, params: dict) -> ModelCall:
        m = self.models_cfg["models"][model_key]
        t0, started = time.perf_counter(), now_iso()
        response = self._complete(model_key, role, prompt, params)
        ended, dt = now_iso(), time.perf_counter() - t0
        return ModelCall(
            model_key=model_key,
            model_display_name=m["display_name"],
            model_family=m["family"],
            model_version=self.model_version(model_key),
            quantization=None if m.get("quantization") in (None, "TBD") else m["quantization"],
            role=role,
            prompt=prompt,
            prompt_template_hash=template_hash,
            response=response,
            params=dict(params),
            started_at=started,
            ended_at=ended,
            latency_seconds=dt,
            is_mock=self.is_mock,
            adapter=self.name,
        )


def get_adapter(models_cfg: dict, name: str | None = None) -> ModelAdapter:
    name = name or models_cfg.get("adapter", "mock")
    if name == "mock":
        from .mock import MockAdapter
        return MockAdapter(models_cfg)
    if name == "live":
        from .live import LiveAdapter
        return LiveAdapter(models_cfg)
    raise ValueError(f"unknown adapter {name!r}")
