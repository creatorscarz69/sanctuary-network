"""Local orchestrator: verify.request in, verify.result (or verify.refusal) out. Mock adapters only.

Pipeline: guards -> scoper (tier) -> [verification roles by tier] -> contradiction_finder -> aggregate (fixed rule)
-> optional bounded spawn -> gap_reporter -> assemble records -> schema validation -> PROV-O export.
"""
from __future__ import annotations

import subprocess
from dataclasses import asdict, dataclass, field
from pathlib import Path

import yaml

from sanctuary_p1 import prompts, validate
from sanctuary_p1.adapters.base import OwnerReviewNeeded, get_adapter, now_iso
from sanctuary_p1.energy import load_energy_config, meter
from sanctuary_p1.hashing import content_hash, sha256_text
from sanctuary_p1.paths import CONFIG, ROOT
from sanctuary_p1.records import MOCK_NOTE, NO_HUMAN, PROV_SCHEMA_VERSION, _agent, ids
from sanctuary_p1.runners import _source_records

from . import guards, prov as swarm_prov, roles as R, tb_export
from .config import load_config
from .envelope import SWARM_AGENT, make_refusal, make_result
from .spawn import SpawnPolicy

SWARM_SEED = 0  # mock plumbing seed. NOT the Phase One pre-registered seed.
MOCK_ENERGY_NOTE = (" MOCK RUN: this measures the Python orchestration and the mock adapter only. No model ran, so it says "
                    "nothing about the energy cost of real inference.")


class _Refuse(Exception):
    def __init__(self, r: guards.Refusal):
        self.r = r


@dataclass
class SwarmOutcome:
    ok: bool
    envelope: dict
    finding: dict | None = None
    provenance: dict | None = None
    report: dict | None = None
    turtle: str | None = None
    steps: list = field(default_factory=list)
    spawn_log: list = field(default_factory=list)
    is_mock: bool = True


def _load(name: str) -> dict:
    return yaml.safe_load((CONFIG / name).read_text(encoding="utf-8"))


class Orchestrator:
    def __init__(self, adapter: str = "mock", *, energy: bool = True, config_overrides: dict | None = None,
                 models_cfg: dict | None = None, exp_cfg: dict | None = None, adapter_obj=None, out_dir: Path | None = None):
        self.cfg = load_config(overrides=config_overrides)
        self.models_cfg = models_cfg or _load("models.yaml")
        self.exp_cfg = exp_cfg or _load("experiment.yaml")
        if adapter != "mock":
            # Live access is owner-review-needed. Refuse here first, then again in the Phase One live adapter.
            if self.cfg["owner_decision"].get("live_model_access") != "approved":
                raise OwnerReviewNeeded("owner-review-needed: live model access is undecided (phase2/swarm/swarm_config.yaml, "
                                        "OWNER_REVIEW_NEEDED.md). The swarm runs MOCK adapters only.")
            get_adapter(self.models_cfg, adapter)  # raises while models.yaml access_method is TBD
            raise OwnerReviewNeeded("live adapter is not implemented (Phase One live.py refuses by design)")
        self.adapter = adapter_obj or get_adapter(self.models_cfg, "mock")
        self.limits = self.cfg["limits_obj"]
        self.energy_cfg = load_energy_config()
        if not energy:
            self.energy_cfg["enabled"] = False
        self.out_dir = out_dir
        self.params = {**self.models_cfg["inference"], "seed": SWARM_SEED}
        self.params.pop("repeats_per_condition", None)

    # ------------------------------------------------------------------ run
    def run(self, request: dict) -> SwarmOutcome:
        refusal = guards.check_request(request, self.limits.max_claim_chars)
        if refusal:
            return self._refused(request, refusal)
        pl = dict(request["payload"])
        srcs = guards.normalize_sources(pl["sources"])
        if len(srcs) > self.limits.max_sources:
            pl["_sources_truncated"] = len(srcs) - self.limits.max_sources
            srcs = srcs[: self.limits.max_sources]
        claim_text = pl["claim_text"].strip()
        claim_id = pl.get("claim_id") or sha256_text(claim_text)[:12]
        commercial = bool(pl.get("commercial_use") or self.cfg["deployment"].get("commercial_use"))
        run_id = "swarm-" + sha256_text(request["id"])[:12]
        policy = SpawnPolicy(self.limits.max_spawn_depth, self.limits.max_children_per_run, self.limits.max_model_calls_per_run)
        ctx = R.Ctx(payload=pl, claim_id=claim_id, claim_text=claim_text, sources=srcs, adapter=self.adapter,
                    params=self.params, models_cfg=self.models_cfg, exp_cfg=self.exp_cfg, limits=self.limits,
                    spawn=policy, commercial_use=commercial)
        received_at = now_iso()
        energy_dir = None if self.out_dir is None else Path(self.out_dir) / "energy"
        try:
            with meter(self.energy_cfg, f"{run_id}:{claim_id}", energy_dir) as energy:
                self._pipeline(ctx)
        except _Refuse as e:
            return self._refused(request, e.r)
        energy = self._label_energy(energy)
        return self._assemble(request, ctx, policy, run_id, received_at, energy)

    def _refused(self, request: dict, r: guards.Refusal) -> SwarmOutcome:
        return SwarmOutcome(ok=False, envelope=make_refusal(request, r.code, r.message, r.retryable))

    def _label_energy(self, e: dict) -> dict:
        e = dict(e)
        if self.adapter.is_mock:
            e["notes"] = (e.get("notes") or "") + MOCK_ENERGY_NOTE
        return e

    # ------------------------------------------------------------------ pipeline
    def _pipeline(self, ctx: R.Ctx) -> None:
        R.execute(R.Scoper(), ctx)
        models = R.models_for_tier(ctx.tier, ctx.exp_cfg)
        if ctx.commercial_use:
            bad = [m for m in models if R.research_only(ctx.models_cfg, m)]
            if bad:
                raise _Refuse(guards.Refusal(
                    "payload_invalid", f"Tier {ctx.tier} needs research-license-only model(s) {bad} (for example the Mistral Research License MRL-0.1), "
                    "which may not be used for commercial work. Ask for a lower tier or end commercial use.", True))
        try:
            if ctx.tier == "single_model":
                R.execute(R.Verifier(models[0]), ctx)
            elif ctx.tier == "majority_vote":
                for m in models:
                    R.execute(R.Verifier(m), ctx)
            elif ctx.tier == "cross_checked":
                retr, ver, xc = models
                R.execute(R.Retriever(retr), ctx)
                R.execute(R.Verifier(ver), ctx)
                cross_step = R.execute(R.CrossChecker(xc, ver), ctx)
            if ctx.tier != "intake":
                R.execute(R.ContradictionFinder(), ctx)
            ctx.verdict = R.verdict_for(ctx)
            ctx.cited = self._cited(ctx)
            if ctx.tier == "cross_checked" and ctx.disagreement:
                self._maybe_spawn(ctx, cross_step.index)
        except R.BudgetExceeded as e:
            ctx.gaps.append(f"Stopped early: {e}.")
            ctx.verdict = "error"
        R.execute(R.GapReporter(), ctx)

    def _cited(self, ctx: R.Ctx) -> list:
        valid = {c["source_id"] for c in ctx.citation_checks if c["valid"] and c["by"] != "second_opinion"}
        return sorted(valid)

    def _maybe_spawn(self, ctx: R.Ctx, parent_step: int) -> None:
        used = {c.model_key for c in ctx.calls}
        free = [k for k, m in ctx.models_cfg["models"].items()
                if "single_model" in m.get("roles", []) and k not in used and not (ctx.commercial_use and R.research_only(ctx.models_cfg, k))]
        dec = ctx.spawn.request(
            parent_role="cross_checker", parent_depth=0, kind="second_opinion_verifier", trigger="unresolved_disagreement",
            gap="The verifier and the cross-checker did not reach the same verdict, or the cross-checker rejected the citations.",
            justification="One extra fixed-prompt verifier call on an unused model family adds a view without forcing consensus.",
            calls_used=len(ctx.calls), calls_needed=1, model_available=bool(free))
        if not dec.approved:
            return
        key = f"second_opinion:{free[0]}"
        child = R.SecondOpinionVerifier(free[0], key=key, depth=dec.child_depth, parent=parent_step)
        try:
            R.execute(child, ctx)
        except R.BudgetExceeded as e:
            ctx.gaps.append(f"Second opinion could not run: {e}.")
            return
        a = ctx.answers[key]
        v_label = next(iter(ctx.answers.values()))["label"]
        x_label = ctx.cross["label"] if ctx.cross else None
        rel = ("agrees with the verifier" if a["label"] == v_label else
               "agrees with the cross-checker" if a["label"] == x_label else "differs from both")
        ctx.child = {"model_key": free[0], "label": a["label"], "relation": rel, "decision": dec.as_dict(),
                     "challenge_text": f"second_opinion_verifier ({free[0]}; spawned child with a right to challenge its parent): "
                                       f"{a['label']} ({rel})"}
        if rel == "differs from both":
            ctx.contradictions.append(f"A third checker ({free[0]}) reached '{a['label']}', which differs from both the verifier and the cross-checker.")
        ctx.uncertainty_extra.append("A spawned second opinion was recorded. It does not change the verdict: the swarm does not force or average consensus.")

    # ------------------------------------------------------------------ assembly
    def _assemble(self, request, ctx: R.Ctx, policy: SpawnPolicy, run_id: str, received_at: str, energy: dict) -> SwarmOutcome:
        is_mock = bool(self.adapter.is_mock)
        trace_ids = {"run_id": run_id, "condition": "SW", "variant": "swarm", "claim_id": ctx.claim_id}
        prov_id, finding_id = ids(trace_ids)
        sources = [{**s, **{"content_hash": r["content_hash"]}} for s, r in
                   zip(ctx.sources, _source_records({"candidate_sources": ctx.sources}))]
        calls = [asdict(c) for c in ctx.calls]
        cs = request["consent_scope"]
        consent = (dict(NO_HUMAN, retention_or_deletion_note="Supplied inline by the requester; the swarm keeps nothing.")
                   if not cs["human_data_involved"] else
                   {"human_data_involved": True, "consent_status": cs["consent_status"], "opt_out_available": True,
                    "opted_out_or_withdrawn_at": cs.get("opted_out_or_withdrawn_at"),
                    "retention_or_deletion_note": "Not retained by the swarm; returned only to the requester."})
        uncertainty = self._uncertainty(ctx, is_mock)
        note = (MOCK_NOTE if is_mock else "") + f" Swarm run {run_id}."
        # ---- provenance
        agent_for = lambda st: (_agent(calls[st.call_indices[0]]) if st.kind == "model" and st.call_indices else
                                {"agent_id": f"urn:sanctuary:agent:swarm:{st.role}", "agent_type": "software",
                                 "display_name": f"Integrity Swarm code role: {st.role}", "model_family": None,
                                 "model_version": None, "quantization": None, "prompt_hash": None, "role": st.role})
        custody = [{"step_id": "observe", "sequence": 1, "activity": "observe_supplied_sources", "agent": dict(SWARM_AGENT),
                    "started_at": received_at, "ended_at": received_at, "input_hashes": [], "output_hash": None,
                    "notes": f"Fingerprinted {len(sources)} source(s) supplied in the request. No retrieval was performed."}]
        for st in ctx.steps:
            custody.append({"step_id": f"role-{st.index + 1}", "sequence": len(custody) + 1, "activity": st.role,
                            "agent": agent_for(st), "started_at": st.started_at, "ended_at": st.ended_at,
                            "input_hashes": [content_hash(calls[i]["prompt"]) for i in st.call_indices],
                            "output_hash": st.output_digest,
                            "notes": (("MOCK. " if is_mock and st.kind == "model" else "") + f"depth={st.depth}"
                                      + (f"; spawned by role-{st.parent + 1}" if st.parent is not None else "")
                                      + f"; {st.duration_seconds:.4f}s; {st.notes}")[:900]})
        for k, d in enumerate(policy.log, start=1):
            custody.append({"step_id": f"spawn-{k}", "sequence": len(custody) + 1, "activity": "spawn_decision",
                            "agent": dict(SWARM_AGENT), "started_at": d.decided_at, "ended_at": d.decided_at,
                            "input_hashes": [], "output_hash": None, "notes": f"approved={d.approved}; {d.reason}"})
        ended = ctx.steps[-1].ended_at
        custody.append({"step_id": "assemble", "sequence": len(custody) + 1, "activity": "assemble_and_validate",
                        "agent": dict(SWARM_AGENT), "started_at": ended, "ended_at": ended, "input_hashes": [],
                        "output_hash": None, "notes": "Findings and provenance assembled and validated against schemas/."})
        trace = {"run_id": run_id, "condition": "SW", "tier": ctx.tier, "variant": "swarm", "claim_id": ctx.claim_id,
                 "claim_text": ctx.claim_text, "sources": _source_records({"candidate_sources": ctx.sources}),
                 "calls": calls, "verdict": ctx.verdict, "cited_source_ids": ctx.cited, "minority_views": ctx.minority,
                 "contradictions": ctx.contradictions, "gaps": ctx.gaps, "energy": energy, "is_mock": is_mock,
                 "params": self.params, "prompt_version": prompts.PROMPT_VERSION}
        prov = {
            "schema_version": PROV_SCHEMA_VERSION, "provenance_id": prov_id, "finding_id": finding_id, "created_at": ended,
            "sources": [{"source_id": s["source_id"],
                         "identity": {"display_name": s["title"], "uri": s.get("uri"), "publisher": None,
                                      "identifier_type": "request-supplied", "identifier_value": s["source_id"],
                                      "license": s.get("license"), "accessed_locator": None, "archive_uri": None},
                         "retrieved_at": received_at, "retrieval_method": "supplied inline in the verify.request payload (no retrieval performed)",
                         "content_hash": s["content_hash"]} for s in sources],
            "chain_of_custody": custody,
            "verification": {"status": ctx.verdict, "tier": ctx.tier, "verifier": dict(SWARM_AGENT), "confidence": None,
                             "label_note": MOCK_NOTE if is_mock else None},
            # A verdict about a text is an interpretation. Measured items are listed in swarm_report.empirical.
            "epistemic_class": "speculation_or_interpretation", "consent": consent,
            "environmental_accounting": energy, "prov_export": {"format": "turtle", "serialization": None, "validated": False},
            "notes": note,
        }
        finding = {
            "schema_version": "0.1.0", "finding_id": finding_id, "claim_text": ctx.claim_text, "corpus": None,
            "gold_label": None, "epistemic_class": "speculation_or_interpretation",
            "verdict": {"status": ctx.verdict, "tier": ctx.tier, "condition": None, "verifier": dict(SWARM_AGENT), "confidence": None},
            "provenance_id": prov_id, "cited_source_ids": ctx.cited, "contradictions": ctx.contradictions, "gaps": ctx.gaps,
            "remaining_uncertainty": uncertainty, "minority_views": ctx.minority, "consent": consent,
            "environmental_accounting_ref": prov_id,
            "truthbeacon_interop": tb_export.interop_stub(ctx.claim_text, finding_id),
            "created_at": ended, "notes": note.strip(),
        }
        report = self._report(ctx, policy, calls, sources, energy, is_mock)
        # ---- PROV-O (Phase One exporter + swarm additions) and structural check
        ttl = swarm_prov.export_turtle(trace, ctx.steps, [d.as_dict() for d in policy.log],
                                       {"run_id": run_id, "is_mock": is_mock, "prompt_version": prompts.PROMPT_VERSION}, report)
        perr = swarm_prov.check_swarm_graph(ttl, len(ctx.steps), len(policy.log))
        prov["prov_export"] = {"format": "turtle", "serialization": "rdflib turtle via sanctuary_p1.prov_export + phase2/swarm/prov.py",
                               "validated": not perr}
        # ---- schema validation: hard failure, never a silent bad record
        bad = validate.errors("finding", finding) + validate.errors("provenance", prov)
        bad += [f"prov-o: {e}" for e in perr]
        self._assert_no_certain(finding)
        envelope = make_result(request, finding, prov, report, energy)
        bad += validate.errors("envelope", envelope)
        if bad:
            raise SwarmRecordInvalid("; ".join(bad[:5]))
        return SwarmOutcome(True, envelope, finding, prov, report, ttl, list(ctx.steps), [d.as_dict() for d in policy.log], is_mock)

    @staticmethod
    def _assert_no_certain(finding: dict) -> None:
        i = finding["truthbeacon_interop"]
        if finding["verdict"]["status"] in ("certain", "probable", "unresolved") or i.get("local_status") is not None:
            raise SwarmRecordInvalid("a Truth Beacon label was written into a Sanctuary record (never allowed)")

    @staticmethod
    def _license_note(ctx: R.Ctx) -> str:
        used = sorted({st.model_key for st in ctx.steps if st.model_key})
        bad = [m for m in used if R.research_only(ctx.models_cfg, m)]
        if bad:
            return (f"Research-license-only model(s) used: {', '.join(bad)}. No commercial use of this run. "
                    "Licenses are read from config/models.yaml; check them before any real use.")
        return ("No model used in this run is marked research-license-only in config/models.yaml. "
                "Hosted-API terms were not reviewed. Check each license before any real or commercial use.")

    def _uncertainty(self, ctx: R.Ctx, is_mock: bool) -> str:
        parts = []
        if is_mock:
            parts.append("MOCK RUN: every checker output is a deterministic placeholder chosen by hashing. It carries no information "
                         "about the claim and is not evidence.")
        if ctx.tier == "intake":
            parts.append("Nothing was verified at tier intake.")
        else:
            parts.append("Any verdict here is an interpretation of the supplied texts by automated checkers, not an established fact. "
                         "Agreement among checkers is not proof, and repetition does not make a claim true.")
        if ctx.verdict == "contested":
            parts.append("The checkers disagree and nothing here decides between them.")
        parts += ctx.uncertainty_extra
        return " ".join(parts)

    def _report(self, ctx, policy, calls, sources, energy, is_mock) -> dict:
        fam = sorted({c["model_family"] for c in calls})
        roles = []
        for st in ctx.steps:
            c = calls[st.call_indices[0]] if st.call_indices else None
            roles.append({"index": st.index + 1, "role": st.role, "kind": st.kind, "depth": st.depth,
                          "parent": None if st.parent is None else st.parent + 1,
                          "model_family": c["model_family"] if c else None, "model_key": st.model_key,
                          "stand_in": bool(c and c["is_mock"]), "duration_seconds": round(st.duration_seconds, 6), "summary": st.notes})
        empirical = [{"check": "source_sha256", "source_id": s["source_id"], "sha256": s["content_hash"]["value"]} for s in sources]
        empirical += [{k: v for k, v in c.items() if k in ("check", "source_id", "valid", "issue", "by")} for c in ctx.citation_checks]
        empirical.append({"check": "run_duration_seconds", "value": energy.get("duration_seconds"), "measured": bool(energy.get("measured")),
                          "method": energy.get("method"), "note": "run-level only; per-role energy is not metered"})
        interpretive = [{"role": a["role"], "key": k, "model_family": calls[a["call_index"]]["model_family"], "label": a["label"],
                         "stand_in": is_mock} for k, a in ctx.answers.items()]
        if ctx.cross is not None:
            interpretive.append({"role": "cross_checker", "key": ctx.cross["model_key"],
                                 "model_family": calls[ctx.cross["call_index"]]["model_family"], "label": ctx.cross["label"],
                                 "stand_in": is_mock})
        return {
            "kind": "swarm_report/0.1", "is_mock": is_mock,
            "label": ("MOCK OUTPUT. A pretend run of the swarm's plumbing. The verdict is a hash-chosen placeholder and says "
                      "nothing about the claim.") if is_mock else "Live run (not available in this build).",
            "tier": ctx.scope, "roles": roles, "families_participating": fam or [],
            "families_note": ("MOCK stand-ins for: " + ", ".join(fam)) if is_mock and fam else (", ".join(fam) or "none"),
            "empirical": empirical, "interpretive": interpretive, "spawn_log": [d.as_dict() for d in policy.log],
            "spawn_limits": {"max_depth": self.limits.max_spawn_depth, "max_children": self.limits.max_children_per_run,
                             "max_model_calls": self.limits.max_model_calls_per_run, "children_approved": policy.children_approved,
                             "model_calls_used": len(calls)},
            "ignored_model_requests": ctx.ignored_model_requests,
            "not_checked": list(ctx.gaps),
            "truth_beacon": {"mapping_status": "unmapped", "status_written": None,
                             "note": "Nothing was sent to Truth Beacon. No swarm output is ever mapped to CERTAIN."},
            "about_people": "This run checks a claim against texts. It says nothing about any person.",
            "license_note": self._license_note(ctx),
        }


class SwarmRecordInvalid(RuntimeError):
    """The swarm produced a record that failed schema or PROV-O validation. Never returned silently."""
