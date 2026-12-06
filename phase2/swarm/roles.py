"""Swarm roles. Each role is code (a class with run()), not a chat agent.

Role set (minimal, justified in ADR-P2-0002 and phase2/swarm/README.md):
  scoper               code   pick a proportional tier, record why (never silently raise stakes)
  retriever            model  rank the SUPPLIED sources (no retrieval from outside)
  verifier             model  compare claim and sources
  cross_checker        model  independent check by a DIFFERENT model family
  contradiction_finder code   rule-based consistency checks over the other roles' outputs
  gap_reporter         code   what was not checked, remaining uncertainty, dissent kept (not averaged)
  second_opinion_verifier  model  spawned child (depth 1), fixed prompt, can challenge, cannot spawn
Roles never overrule each other: aggregation is a fixed rule in the orchestrator.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field

from sanctuary_p1 import prompts
from sanctuary_p1.adapters.base import ModelCall, now_iso
from sanctuary_p1.hashing import content_hash
from sanctuary_p1.runners import _verdict, parse_answer

from .config import STAKES_TO_TIER, TIERS, DEFAULT_TIER

FAMILY_NOTE = "none (MOCK stand-ins; no model was run)"


class BudgetExceeded(RuntimeError):
    pass


@dataclass
class Step:
    index: int
    role: str
    kind: str
    depth: int
    parent: int | None
    started_at: str
    ended_at: str
    duration_seconds: float
    call_indices: list
    model_key: str | None
    output_digest: dict
    notes: str


@dataclass
class Ctx:
    payload: dict
    claim_id: str
    claim_text: str
    sources: list            # normalized sources (all, already capped to max_sources)
    adapter: object
    params: dict
    models_cfg: dict
    exp_cfg: dict
    limits: object
    spawn: object
    commercial_use: bool
    calls: list = field(default_factory=list)
    steps: list = field(default_factory=list)
    tier: str = "intake"
    scope: dict = field(default_factory=dict)
    chosen: list = field(default_factory=list)       # sources passed on after retrieval
    retrieved_ids: list = field(default_factory=list)
    answers: dict = field(default_factory=dict)      # key -> {label, ans, call_index, model_key}
    cross: dict | None = None
    contradictions: list = field(default_factory=list)
    gaps: list = field(default_factory=list)
    minority: list = field(default_factory=list)
    citation_checks: list = field(default_factory=list)
    verdict: str = "not_started"
    cited: list = field(default_factory=list)
    disagreement: bool = False
    child: dict | None = None
    ignored_model_requests: list = field(default_factory=list)
    uncertainty_extra: list = field(default_factory=list)

    def call(self, model_key: str, prompt_role: str, prompt: str) -> tuple[ModelCall, int]:
        if len(self.calls) >= self.limits.max_model_calls_per_run:
            raise BudgetExceeded(f"model-call budget {self.limits.max_model_calls_per_run} exhausted")
        c = self.adapter.call(model_key, prompt_role, prompt, prompts.template_hash(prompt_role), self.params)
        self.calls.append(c)
        return c, len(self.calls) - 1

    def note_model_requests(self, role: str, ans: dict) -> None:
        """A model reply may not spawn, add roles, or change limits. Any such request is ignored and logged."""
        for k in ("spawn_request", "spawn", "request_agents", "new_roles"):
            if k in ans:
                self.ignored_model_requests.append(f"{role}: model output asked for '{k}'; ignored (models cannot spawn)")


class Role:
    name = "role"
    kind = "code"
    model_key: str | None = None

    def __init__(self, depth: int = 0, parent: int | None = None):
        self.depth, self.parent = depth, parent

    def run(self, ctx: Ctx) -> tuple[str, str]:  # returns (output text for digest, notes)
        raise NotImplementedError


def execute(role: Role, ctx: Ctx) -> Step:
    started, t0, n0 = now_iso(), time.perf_counter(), len(ctx.calls)
    out, notes = role.run(ctx)
    dt = time.perf_counter() - t0
    step = Step(index=len(ctx.steps), role=role.name, kind=role.kind, depth=role.depth, parent=role.parent,
                started_at=started, ended_at=now_iso(), duration_seconds=dt,
                call_indices=list(range(n0, len(ctx.calls))), model_key=role.model_key,
                output_digest=content_hash(out), notes=notes)
    ctx.steps.append(step)
    return step


# ---------------------------------------------------------------- scoper
def calls_needed(tier: str, exp_cfg: dict) -> int:
    return {"intake": 0, "single_model": 1, "majority_vote": len(exp_cfg["conditions"]["C2"]["models"]),
            "cross_checked": 3}[tier]


def models_for_tier(tier: str, exp_cfg: dict) -> list[str]:
    c = exp_cfg["conditions"]
    if tier == "single_model":
        return [c["C3"]["verifier"]]
    if tier == "majority_vote":
        return list(c["C2"]["models"])
    if tier == "cross_checked":
        return [c["C3"]["retriever"], c["C3"]["verifier"], c["C3"]["cross_checker"]]
    return []


def research_only(models_cfg: dict, key: str) -> bool:
    lic = str(models_cfg["models"][key].get("license", "")).lower()
    return "research" in lic or "non-commercial" in lic


class Scoper(Role):
    name = "scoper"

    def run(self, ctx: Ctx):
        pl = ctx.payload
        requested = pl.get("tier")
        basis = "requested tier" if requested else None
        if not requested:
            st = pl.get("stakes")
            requested = STAKES_TO_TIER.get(st, DEFAULT_TIER)
            basis = f"declared stakes {st!r}" if st in STAKES_TO_TIER else "default (cheapest verifying tier)"
        assigned, reasons = requested, [f"basis: {basis}"]
        while assigned != "intake" and calls_needed(assigned, ctx.exp_cfg) > ctx.limits.max_model_calls_per_run:
            lower = TIERS[TIERS.index(assigned) - 1]
            reasons.append(f"lowered {assigned} -> {lower}: needs {calls_needed(assigned, ctx.exp_cfg)} model calls, "
                           f"budget is {ctx.limits.max_model_calls_per_run}")
            assigned = lower
        ctx.tier = assigned
        ctx.scope = {"requested": requested, "assigned": assigned, "lowered": assigned != requested,
                     "reasons": reasons, "raised": TIERS.index(assigned) > TIERS.index(requested)}
        assert not ctx.scope["raised"], "the scoper may lower a tier but never raise it"
        if assigned == "intake":
            ctx.gaps.append("Nothing was verified: the claim was received and its sources were fingerprinted (tier intake).")
        return f"tier={assigned}; {'; '.join(reasons)}", "; ".join(reasons)


# ---------------------------------------------------------------- model roles
def _cite_check(ans: dict, sources: list) -> list[dict]:
    by_id = {s["source_id"]: s for s in sources}
    out = []
    ids = list(ans.get("cited_source_ids") or [])
    sents = ans.get("cited_sentences") or {}
    for sid in ids:
        if sid not in by_id:
            out.append({"check": "citation", "source_id": sid, "valid": False, "issue": "cited source id was not among the supplied sources"})
            continue
        bad = [i for i in (sents.get(sid) or []) if not isinstance(i, int) or i < 0 or i >= len(by_id[sid]["sentences"])]
        out.append({"check": "citation", "source_id": sid, "valid": not bad,
                    "issue": f"sentence number(s) {bad} out of range" if bad else None})
    return out


class Retriever(Role):
    name = "retriever"
    kind = "model"

    def __init__(self, model_key, **kw):
        super().__init__(**kw)
        self.model_key = model_key

    def run(self, ctx: Ctx):
        c, i = ctx.call(self.model_key, "retriever", prompts.render("retriever", ctx.claim_text, ctx.sources))
        ans = parse_answer(c.response)
        ctx.note_model_requests(self.name, ans)
        by_id = {s["source_id"]: s for s in ctx.sources}
        k = ctx.exp_cfg["conditions"]["C3"].get("retriever_top_k", 2)
        ranked = [s for s in (ans.get("ranked_source_ids") or []) if s in by_id][:k]
        ctx.retrieved_ids = ranked
        ctx.chosen = [by_id[s] for s in ranked] or list(ctx.sources)
        if not ranked:
            ctx.gaps.append("The retriever returned no usable ranking, so every supplied source was passed to the verifier.")
        return c.response, f"ranked {len(ranked)} of {len(ctx.sources)} supplied sources"


class Verifier(Role):
    name = "verifier"
    kind = "model"

    def __init__(self, model_key, key=None, **kw):
        super().__init__(**kw)
        self.model_key, self.key = model_key, key or model_key

    def run(self, ctx: Ctx):
        srcs = ctx.chosen or ctx.sources
        c, i = ctx.call(self.model_key, "verifier", prompts.render("verifier", ctx.claim_text, srcs))
        ans = parse_answer(c.response)
        ctx.note_model_requests(self.name, ans)
        label = _verdict(ans)
        ctx.answers[self.key] = {"label": label, "ans": ans, "call_index": i, "model_key": self.model_key,
                                 "response": c.response, "role": self.name}
        if "_parse_error" in ans:
            ctx.gaps.append(f"{self.model_key} gave an unparseable answer ({ans['_parse_error']}).")
        ctx.citation_checks += [{**x, "by": self.key} for x in _cite_check(ans, srcs)]
        return c.response, f"label={label}"


class CrossChecker(Role):
    name = "cross_checker"
    kind = "model"

    def __init__(self, model_key, verifier_key, **kw):
        super().__init__(**kw)
        self.model_key, self.verifier_key = model_key, verifier_key

    def run(self, ctx: Ctx):
        srcs = ctx.chosen or ctx.sources
        v = ctx.answers[self.verifier_key]
        c, i = ctx.call(self.model_key, "cross_checker",
                        prompts.render("cross_checker", ctx.claim_text, srcs, verifier_answer=v["response"]))
        ans = parse_answer(c.response)
        ctx.note_model_requests(self.name, ans)
        label = _verdict(ans)
        ctx.cross = {"label": label, "ans": ans, "call_index": i, "model_key": self.model_key,
                     "agree": bool(ans.get("agree")), "attribution_ok": ans.get("attribution_ok")}
        if "_parse_error" in ans:
            ctx.gaps.append(f"The cross-checker gave an unparseable answer ({ans['_parse_error']}).")
        ctx.citation_checks += [{**x, "by": "cross_checker"} for x in _cite_check(ans, srcs)]
        return c.response, f"label={label}; agree={ctx.cross['agree']}"


class SecondOpinionVerifier(Verifier):
    """Spawned child. Fixed verifier prompt. Depth 1. Cannot spawn. May challenge its parent."""
    name = "second_opinion_verifier"
    can_spawn = False


# ---------------------------------------------------------------- contradiction finder (code)
class ContradictionFinder(Role):
    name = "contradiction_finder"

    def run(self, ctx: Ctx):
        found: list[str] = []
        labels = {k: a["label"] for k, a in ctx.answers.items()}
        if len(set(labels.values())) > 1:
            found.append(f"Checkers disagree: {labels}.")
            ctx.disagreement = True
        if ctx.cross is not None:
            v = next(iter(ctx.answers.values()))
            if not ctx.cross["agree"] or ctx.cross["label"] != v["label"]:
                found.append(f"The cross-checker ({ctx.cross['model_key']}) did not confirm the verifier's verdict "
                             f"(agree={ctx.cross['agree']}, cross-checker label={ctx.cross['label']}, verifier label={v['label']}).")
                ctx.disagreement = True
            if ctx.cross["attribution_ok"] is False:
                found.append("The cross-checker reports that the verifier's citations do not support its verdict (attribution_ok=false).")
                ctx.disagreement = True
            if ctx.cross["agree"] and ctx.cross["label"] != v["label"]:
                found.append("The cross-checker's own answer is inconsistent: agree=true but its label differs from the verifier's.")
        for chk in ctx.citation_checks:
            if not chk["valid"]:
                found.append(f"Invalid citation by {chk['by']}: {chk['source_id']}: {chk['issue']}.")
        for k, a in ctx.answers.items():
            if a["label"] in ("supports", "refutes"):
                good = [c for c in ctx.citation_checks if c["by"] == k and c["valid"]]
                if not good:
                    found.append(f"{k} gave '{a['label']}' without any valid citation. That verdict is not backed by a checkable source.")
        ctx.contradictions += found
        return "\n".join(found) or "none", f"{len(found)} contradiction(s) found"


# ---------------------------------------------------------------- gap / uncertainty reporter (code)
class GapReporter(Role):
    name = "gap_reporter"

    def run(self, ctx: Ctx):
        n = len(ctx.sources)
        ctx.gaps.append(f"Only the {n} source(s) supplied with the request were considered. No retrieval from the web or any "
                        "archive was performed, so evidence outside them is unchecked.")
        ctx.gaps.append("The supplied sources were not checked for authenticity, accuracy, or independence from each other.")
        if ctx.tier == "single_model":
            ctx.gaps.append("One checker only: there is no independent second opinion at this tier.")
        if ctx.tier == "majority_vote":
            ctx.gaps.append("Several checkers voted, but none was asked to audit another's reasoning or citations.")
        if ctx.tier in ("single_model", "majority_vote", "cross_checked"):
            ctx.gaps.append("Checker confidence was not calibrated; no confidence figure is reported.")
        if ctx.scope.get("lowered"):
            ctx.gaps.append("Tier was lowered from the one requested: " + "; ".join(ctx.scope["reasons"][1:]))
        if ctx.payload.get("_sources_truncated"):
            ctx.gaps.append(f"{ctx.payload['_sources_truncated']} supplied source(s) were not considered (limit {ctx.limits.max_sources}).")
        for d in ctx.spawn.log:
            if not d.approved:
                ctx.gaps.append(f"A second opinion was wanted but not run: {d.reason}.")
        ctx.gaps += ctx.ignored_model_requests
        # dissent keeper: every view that differs from the final verdict stays on the record
        for k, a in ctx.answers.items():
            if a["role"] == "verifier" and a["label"] != ctx.verdict:
                ctx.minority.append(f"{k}: {a['label']}")
        if ctx.cross is not None and ctx.cross["label"] != ctx.verdict:
            ctx.minority.append(f"cross_checker ({ctx.cross['model_key']}): {ctx.cross['label']}")
        if ctx.child is not None:
            ctx.minority.append(ctx.child["challenge_text"])
        ctx.minority = list(dict.fromkeys(ctx.minority))
        return "\n".join(ctx.gaps), f"{len(ctx.gaps)} gap(s); {len(ctx.minority)} minority view(s)"


def verdict_for(ctx: Ctx) -> str:
    """Fixed aggregation rule (same policies as Phase One C1-C3). A spawned child never changes it."""
    exp = ctx.exp_cfg["conditions"]
    labels = {k: a["label"] for k, a in ctx.answers.items() if a["role"] == "verifier"}
    if ctx.tier == "intake":
        return "not_started"
    if ctx.tier == "single_model":
        return next(iter(labels.values()))
    if ctx.tier == "majority_vote":
        from collections import Counter
        top, n = Counter(labels.values()).most_common(1)[0]
        if n * 2 > len(labels) and top != "error":
            return top
        return "contested" if exp["C2"].get("tie_policy") == "contested" else "error"
    v = next(iter(labels.values()))
    agree = ctx.cross is not None and ctx.cross["agree"] and ctx.cross["label"] == v
    if agree and v != "error":
        return v
    return "contested" if exp["C3"].get("disagreement_policy") == "contested" else v
