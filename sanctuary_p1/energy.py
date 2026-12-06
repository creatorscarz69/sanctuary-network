"""CodeCarbon wrapper used around every model call group (charter non-negotiable 7).

If CodeCarbon is missing or fails, the record says measured: false with null quantities.
Zero is never reported as if a run were free.
"""
from __future__ import annotations

import logging
import os
import platform
import warnings
from contextlib import contextmanager
from pathlib import Path

import yaml

from .paths import CONFIG


def load_energy_config(path: Path = CONFIG / "energy_logger.yaml") -> dict:
    cfg = yaml.safe_load(path.read_text(encoding="utf-8"))
    cfg["country_iso_code"] = os.environ.get("SANCTUARY_CODECARBON_COUNTRY", cfg.get("country_iso_code"))
    return cfg


def unmeasured(reason: str) -> dict:
    return {"measured": False, "method": "unmeasured", "method_version": None, "energy_kwh_estimate": None,
            "co2e_kg_estimate": None, "duration_seconds": None, "hardware_description": None, "notes": reason}


def estimate_hosted(model_key: str, tokens_in: int, tokens_out: int, region: str, cfg: dict) -> dict:
    """Token-based ESTIMATE of energy for a call to a hosted API (PREREGISTRATION.md D4, ADR-0019).

    Returns the same fields as the measured path with method "token-estimate". If any coefficient is not set in
    config/energy_logger.yaml it returns an unmeasured record, never zero.
    """
    est = (cfg.get("hosted_api_estimate") or {})
    if not est.get("enabled", False):
        return unmeasured("hosted-API token estimate disabled")
    c = (est.get("coefficients") or {}).get(model_key) or {}
    ein, eout = c.get("joules_per_input_token"), c.get("joules_per_output_token")
    grid = (est.get("grid_kgco2e_per_kwh") or {}).get(region)
    if ein is None or eout is None or c.get("source") in (None, ""):
        return unmeasured(f"not measured: no sourced per-token energy coefficient for {model_key} (D4)")
    kwh = (tokens_in * float(ein) + tokens_out * float(eout)) / 3.6e6
    return {"measured": False, "method": "token-estimate", "method_version": "1",
            "energy_kwh_estimate": kwh, "co2e_kg_estimate": (kwh * float(grid) if grid is not None else None),
            "duration_seconds": None, "hardware_description": f"remote hosted API ({region}); not measured",
            "notes": f"ESTIMATE from token counts, not a measurement. Coefficient source: {c.get('source')}"}


@contextmanager
def meter(cfg: dict, label: str, output_dir: Path | None):
    """Yields a dict that is filled with environmental_accounting fields on exit."""
    result: dict = {}
    if not cfg.get("enabled", True):
        result.update(unmeasured("energy logging disabled in config/energy_logger.yaml"))
        yield result
        return
    try:
        import codecarbon
        from codecarbon import OfflineEmissionsTracker
    except Exception as exc:  # pragma: no cover
        result.update(unmeasured(f"codecarbon unavailable: {exc}"))
        yield result
        return
    logging.getLogger("codecarbon").setLevel(logging.ERROR)
    kwargs = dict(country_iso_code=cfg["country_iso_code"], measure_power_secs=cfg.get("measure_power_secs", 1),
                  tracking_mode=cfg.get("tracking_mode", "process"), log_level=cfg.get("log_level", "error"),
                  project_name=label)
    if output_dir is not None:
        output_dir.mkdir(parents=True, exist_ok=True)
        kwargs.update(save_to_file=True, output_dir=str(output_dir), output_file="emissions.csv")
    else:
        kwargs.update(save_to_file=False)
    tracker = None
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            tracker = OfflineEmissionsTracker(**kwargs)
            tracker.start()
    except Exception as exc:
        tracker = None
        result.update(unmeasured(f"codecarbon failed to start: {exc}"))
    try:
        yield result
    finally:
        if tracker is not None:
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    tracker.stop()
                d = tracker.final_emissions_data
                hw = f"CPU: {d.cpu_model} x{d.cpu_count}; GPU: {d.gpu_model or 'none'}; OS: {platform.platform()}"
                result.update({
                    "measured": True,
                    "method": "codecarbon (OfflineEmissionsTracker)",
                    "method_version": codecarbon.__version__,
                    "energy_kwh_estimate": float(d.energy_consumed),
                    "co2e_kg_estimate": float(d.emissions),
                    "duration_seconds": float(d.duration),
                    "hardware_description": hw,
                    "notes": (f"Estimate. tracking_mode={d.tracking_mode}; country={d.country_iso_code} "
                              f"(config placeholder); PUE={d.pue}. CodeCarbon falls back to CPU-load/TDP "
                              "estimation when RAPL counters are unreadable; see the CodeCarbon log for the mode used."),
                })
            except Exception as exc:
                result.clear()
                result.update(unmeasured(f"codecarbon failed to stop: {exc}"))
