#!/usr/bin/env python3
"""Rough API cost estimate for the full Phase One run (no network, no spending).

Token counts use a crude heuristic (characters / 4) on the REAL rendered prompts for the 300
Corpus A claims; Corpus B (not yet annotated) is assumed to look like Corpus A. Output tokens are
an assumption (OUT_TOKENS per call). Prices are per 1M tokens, copied from provider pages checked
2026-12-06 (docs/PROVIDER_CHECKS.md) and may change. This is an estimate, not a quote.
"""
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from sanctuary_p1 import prompts, scifact  # noqa: E402

PRICES = {  # USD per 1M tokens (input, output)
    "qwen2.5-72b-instruct (DeepInfra, FP8)": (0.36, 0.40),
    "llama-3.3-70b-instruct-turbo (DeepInfra, FP8)": (0.10, 0.32),
    "mistral-large-2512 (Mistral API; deprecated 2026-10-31, retires 2027-04-30)": (0.50, 1.50),
    "mistral-large-4 (OpenRouter listing, 26.10)": (0.70, 2.10),
}
OUT_TOKENS = {"verifier": 120, "retriever": 60, "cross_checker": 100}
CORPUS_B_CLAIMS = 100


def main():
    corpus = scifact.load_corpus()
    claims = scifact.claims_for_split(scifact.load_split(), "dev") + scifact.claims_for_split(scifact.load_split(), "test")
    n_in = {"verifier": [], "retriever": [], "cross_checker": []}
    for c in claims:
        inp = scifact.inference_input(c, corpus)
        for role in n_in:
            p = prompts.render(role, inp["claim_text"], inp["candidate_sources"], verifier_answer="x" * 400)
            n_in[role].append(len(p) / 4)
    avg = {r: sum(v) / len(v) for r, v in n_in.items()}
    total_claims = len(claims) + CORPUS_B_CLAIMS
    print(f"claims: {len(claims)} Corpus A + {CORPUS_B_CLAIMS} Corpus B (assumed alike) = {total_claims}")
    print("avg input tokens per call (chars/4):", {k: round(v) for k, v in avg.items()})
    cfg = {  # model -> list of roles per claim, for each scenario
        "A: runner as implemented (C1: 3 verifier calls, C2: 3 more, C3: retriever+verifier+cross-checker)": {
            "qwen": ["verifier", "verifier", "retriever", "verifier"], "llama": ["verifier", "verifier"],
            "mistral": ["verifier", "verifier", "cross_checker"]},
        "B: C2 reuses C1 outputs (C1 3 calls, C3 3 calls)": {
            "qwen": ["verifier", "retriever", "verifier"], "llama": ["verifier"], "mistral": ["verifier", "cross_checker"]},
    }
    mistral_choices = [k for k in PRICES if k.startswith("mistral")]
    for scen, roles_by_model in cfg.items():
        for repeats in (1, 3):
            row = {}
            for mk, price_key in (("qwen", list(PRICES)[0]), ("llama", list(PRICES)[1])):
                row[mk] = price_key
            totals = {}
            for mk, roles in roles_by_model.items():
                tin = sum(avg[r] for r in roles) * total_claims * repeats
                tout = sum(OUT_TOKENS[r] for r in roles) * total_claims * repeats
                totals[mk] = (tin, tout)
            for mchoice in mistral_choices:
                cost = 0.0
                for mk, (tin, tout) in totals.items():
                    pk = list(PRICES)[0] if mk == "qwen" else list(PRICES)[1] if mk == "llama" else mchoice
                    pi, po = PRICES[pk]
                    cost += tin / 1e6 * pi + tout / 1e6 * po
                print(f"  scenario {scen[:2]} repeats={repeats} mistral={mchoice.split(' ')[0]}: ~${cost:.2f}  "
                      f"(total in {sum(t[0] for t in totals.values())/1e6:.1f}M tok, out {sum(t[1] for t in totals.values())/1e6:.2f}M tok)")


if __name__ == "__main__":
    main()
