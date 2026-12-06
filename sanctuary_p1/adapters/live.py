"""Live model access is HALTED (execution prompt C6-C7): owner-review-needed.

The owner has not chosen how the three models run (own GPU vs hosted API), the provider,
the budget, the quantization, or the fallback. See OWNER_REVIEW_NEEDED.md. When decided,
implement _complete() here, reading any API key only from os.environ[api_key_env].
"""
from __future__ import annotations

from .base import ModelAdapter, OwnerReviewNeeded


class LiveAdapter(ModelAdapter):
    name = "live"

    def __init__(self, models_cfg: dict):
        super().__init__(models_cfg)
        tbd = [k for k, m in models_cfg["models"].items() if m.get("access_method") in (None, "TBD")]
        if tbd:
            raise OwnerReviewNeeded(
                "owner-review-needed: access_method is TBD for " + ", ".join(tbd)
                + ". Live inference is halted (C6-C7, E12). See OWNER_REVIEW_NEEDED.md."
            )

    def model_version(self, model_key: str) -> str:  # pragma: no cover
        raise OwnerReviewNeeded("live adapter not implemented")

    def _complete(self, model_key, role, prompt, params):  # pragma: no cover
        raise OwnerReviewNeeded("live adapter not implemented")
