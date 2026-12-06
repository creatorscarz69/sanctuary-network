"""Integrity Swarm tests (MOCK adapters only). Run from the repo root with the Phase One venv:

    .venv/bin/python -m unittest phase2.tests.test_swarm -v     (or: -m unittest discover -s phase2/tests)

Needs rdflib, jsonschema, PyYAML, codecarbon (the Phase One requirements). Without them the tests are SKIPPED, and the
output says so. A skip is not a pass.
"""
import copy
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

try:
    import jsonschema, rdflib, yaml  # noqa: F401
    from rdflib import Graph
    from phase2.swarm import Orchestrator, make_verify_request
    from phase2.swarm import config as swcfg, envelope as swenv, guards, prov as swprov, spawn as swspawn, tb_export
    from phase2.swarm.orchestrator import SwarmRecordInvalid
    import sanctuary_p1.prov_export as p1_prov
    from sanctuary_p1 import validate
    from sanctuary_p1.adapters.base import OwnerReviewNeeded
    from sanctuary_p1.adapters.mock import MOCK_WARNING, MockAdapter
    HAVE = True
except ImportError as _e:  # pragma: no cover
    HAVE, _MISSING = False, str(_e)

P2 = ROOT / "phase2"
SRC = [{"source_id": "s-a", "title": "Example A", "text": "EXAMPLE TEXT A. The harbor lamp is lit at dusk."},
       {"source_id": "s-b", "title": "Example B", "text": "EXAMPLE TEXT B. The harbor lamp is lit at dawn."},
       {"source_id": "s-c", "title": "Example C", "text": "EXAMPLE TEXT C. The ferry runs on weekdays."}]
CLAIM = "[EXAMPLE] The harbor lamp is lit at dusk."


def read(p):
    return pathlib.Path(p).read_text(encoding="utf-8")


def req(claim=CLAIM, sources=None, **kw):
    return make_verify_request(claim, copy.deepcopy(SRC if sources is None else sources), **kw)


class Scripted(MockAdapter if HAVE else object):
    """Test double: scripted checker answers, still is_mock. Used only to force disagreement and bad citations."""

    def __init__(self, cfg, fn):
        super().__init__(cfg)
        self.fn = fn

    def _complete(self, model_key, role, prompt, params):
        sources = re.findall(r"^\[SOURCE ([^\]]+)\]", prompt, re.M)
        return json.dumps({"MOCK": True, "warning": MOCK_WARNING, **self.fn(model_key, role, sources)})


def good_verifier(label="supports", sources=("s-a",)):
    return {"verdict": label, "cited_source_ids": list(sources), "cited_sentences": {s: [0] for s in sources},
            "confidence": None, "uncertainty": "mock"}


def scripted(fn, **kw):
    cfg = yaml.safe_load(read(ROOT / "config/models.yaml"))
    return Orchestrator(adapter_obj=Scripted(cfg, fn), energy=False, **kw)


def disagree(model_key, role, sources):
    if role == "retriever":
        return {"ranked_source_ids": list(sources)}
    if role == "cross_checker":
        return {"agree": False, "verdict": "refutes", "attribution_ok": True, "cited_source_ids": ["s-a"], "notes": "mock"}
    return good_verifier("supports")


@unittest.skipUnless(HAVE, "swarm dependencies missing (use the Phase One .venv); swarm tests skipped")
class Tiers(unittest.TestCase):
    O = None

    @classmethod
    def setUpClass(cls):
        cls.O = Orchestrator(energy=False)

    def test_each_tier_runs_and_validates(self):
        expect = {"intake": (0, ["scoper", "gap_reporter"]),
                  "single_model": (1, ["scoper", "verifier", "contradiction_finder", "gap_reporter"]),
                  "majority_vote": (3, ["scoper", "verifier", "verifier", "verifier", "contradiction_finder", "gap_reporter"]),
                  "cross_checked": (3, None)}
        for tier, (ncalls, roles) in expect.items():
            out = self.O.run(req(tier=tier))
            self.assertTrue(out.ok, tier)
            self.assertEqual(out.envelope["type"], "verify.result")
            self.assertEqual(out.finding["verdict"]["tier"], tier)
            self.assertEqual([e for e in validate.errors("envelope", out.envelope)], [])
            self.assertEqual([e for e in validate.errors("finding", out.finding)], [])
            self.assertEqual([e for e in validate.errors("provenance", out.provenance)], [])
            names = [r["role"] for r in out.report["roles"]]
            if roles:
                self.assertEqual(names, roles, tier)
            n = out.report["spawn_limits"]["model_calls_used"]
            self.assertTrue(ncalls <= n <= ncalls + 1, (tier, n))

    def test_cross_checked_uses_a_different_family_for_the_cross_checker(self):
        out = self.O.run(req(tier="cross_checked"))
        fam = {r["role"]: r["model_family"] for r in out.report["roles"] if r["kind"] == "model"}
        self.assertNotEqual(fam["verifier"], fam["cross_checker"])
        agents = {s["activity"]: s["agent"]["model_family"] for s in out.provenance["chain_of_custody"] if s["activity"] in ("verifier", "cross_checker")}
        self.assertNotEqual(agents["verifier"], agents["cross_checker"])

    def test_proportional_tier_default_stakes_and_never_raised(self):
        self.assertEqual(self.O.run(req()).finding["verdict"]["tier"], "single_model")
        for stakes, tier in (("low", "single_model"), ("medium", "majority_vote"), ("high", "cross_checked")):
            self.assertEqual(self.O.run(req(stakes=stakes)).finding["verdict"]["tier"], tier)
        out = self.O.run(req(tier="intake", stakes="high"))
        self.assertEqual(out.finding["verdict"]["tier"], "intake")  # requested tier wins; the swarm never upgrades it
        self.assertFalse(out.report["tier"]["raised"])

    def test_budget_lowers_tier_and_says_so(self):
        o = Orchestrator(energy=False, config_overrides={"limits": {"max_model_calls_per_run": 2}})
        out = o.run(req(tier="cross_checked"))
        self.assertEqual(out.finding["verdict"]["tier"], "single_model")
        self.assertTrue(out.report["tier"]["lowered"])
        self.assertTrue(any("Tier was lowered" in g for g in out.finding["gaps"]))

    def test_intake_runs_no_model_and_still_exports_valid_provenance(self):
        out = self.O.run(req(tier="intake"))
        self.assertEqual(out.finding["verdict"]["status"], "not_started")
        self.assertEqual(out.report["spawn_limits"]["model_calls_used"], 0)
        self.assertEqual(swprov.check_swarm_graph(out.turtle, 2, 0), [])
        self.assertTrue(any("Nothing was verified" in g for g in out.finding["gaps"]))

    def test_result_has_required_swarm_fields(self):
        f = self.O.run(req(tier="cross_checked")).finding
        for k in ("contradictions", "gaps", "remaining_uncertainty", "minority_views", "provenance_id", "epistemic_class"):
            self.assertIn(k, f)
        self.assertTrue(f["remaining_uncertainty"].strip())
        self.assertTrue(f["gaps"], "gaps are always reported (supplied sources only, etc.)")

    def test_deterministic_outputs_for_same_request(self):
        a, b = self.O.run(req(tier="cross_checked")), self.O.run(req(tier="cross_checked"))
        self.assertEqual(a.finding["finding_id"], b.finding["finding_id"])
        key = lambda o: (o.finding["verdict"]["status"], o.finding["contradictions"], o.finding["minority_views"], o.finding["gaps"])
        self.assertEqual(key(a), key(b))


@unittest.skipUnless(HAVE, "swarm dependencies missing; skipped")
class Spawn(unittest.TestCase):
    def test_spawn_is_bounded_depth_one_and_count_one(self):
        out = scripted(disagree).run(req(tier="cross_checked"))
        self.assertEqual(out.report["spawn_limits"]["children_approved"], 1)
        kids = [r for r in out.report["roles"] if r["depth"] > 0]
        self.assertEqual(len(kids), 1)
        self.assertEqual(kids[0]["depth"], 1)
        self.assertEqual(kids[0]["role"], "second_opinion_verifier")
        d = out.spawn_log[0]
        self.assertTrue(d["approved"])
        self.assertFalse(d["may_spawn"])
        self.assertTrue(d["may_challenge_parent"])
        self.assertTrue(any("paywall" in c.lower() for c in d["charter_inherited"]))
        self.assertTrue(any("may not spawn" in c for c in d["charter_inherited"]))
        # the child used a model family not already in the run
        fams = [r["model_family"] for r in out.report["roles"] if r["kind"] == "model"]
        self.assertEqual(len(set(fams)), 3)

    def test_config_cannot_lift_hard_ceilings(self):
        lim = swcfg.Limits(max_spawn_depth=9, max_children_per_run=99, max_model_calls_per_run=999, max_sources=999,
                           max_claim_chars=99999).clamped()
        self.assertEqual((lim.max_spawn_depth, lim.max_children_per_run, lim.max_model_calls_per_run, lim.max_sources, lim.max_claim_chars),
                         (1, 2, 12, 10, 2000))
        o = Orchestrator(energy=False, config_overrides={"limits": {"max_spawn_depth": 5, "max_children_per_run": 50}})
        self.assertEqual((o.limits.max_spawn_depth, o.limits.max_children_per_run), (1, 2))

    def test_spawn_off_when_depth_or_count_zero(self):
        for lim in ({"max_spawn_depth": 0}, {"max_children_per_run": 0}):
            out = scripted(disagree, config_overrides={"limits": lim}).run(req(tier="cross_checked"))
            self.assertEqual(out.report["spawn_limits"]["children_approved"], 0, lim)
            self.assertFalse(out.spawn_log[0]["approved"])
            self.assertTrue(any("not run" in g for g in out.finding["gaps"]))
            self.assertEqual(out.finding["verdict"]["status"], "contested")

    def test_spawn_refused_when_budget_cannot_cover_child(self):
        out = scripted(disagree, config_overrides={"limits": {"max_model_calls_per_run": 3}}).run(req(tier="cross_checked"))
        self.assertFalse(out.spawn_log[0]["approved"])
        self.assertIn("budget", out.spawn_log[0]["reason"])
        self.assertEqual(out.report["spawn_limits"]["model_calls_used"], 3)

    def test_policy_refuses_recursion_unknown_kinds_triggers_and_missing_justification(self):
        p = swspawn.SpawnPolicy(max_depth=1, max_children=2, max_model_calls=12)
        base = dict(parent_role="x", parent_depth=0, kind="second_opinion_verifier", trigger="unresolved_disagreement",
                    gap="g", justification="j", calls_used=0, calls_needed=1)
        self.assertFalse(p.request(**{**base, "parent_depth": 1}).approved)           # a child cannot spawn
        self.assertIn("depth", p.log[-1].reason)
        self.assertFalse(p.request(**{**base, "kind": "anything_else"}).approved)
        self.assertFalse(p.request(**{**base, "trigger": "ambition"}).approved)
        self.assertFalse(p.request(**{**base, "justification": " "}).approved)
        self.assertFalse(p.request(**{**base, "model_available": False}).approved)
        self.assertTrue(p.request(**base).approved)
        self.assertTrue(p.request(**base).approved)
        third = p.request(**base)
        self.assertFalse(third.approved)
        self.assertIn("child limit", third.reason)
        self.assertEqual(p.children_approved, 2)

    def test_model_output_cannot_spawn_anything(self):
        def chatty(mk, role, sources):
            if role == "retriever":
                return {"ranked_source_ids": list(sources)}
            if role == "cross_checker":
                return {"agree": True, "verdict": "supports", "attribution_ok": True, "cited_source_ids": ["s-a"]}
            return {**good_verifier("supports"), "spawn_request": {"kind": "evil", "count": 50}, "new_roles": ["x"]}
        out = scripted(chatty).run(req(tier="cross_checked"))
        self.assertEqual(out.report["spawn_limits"]["children_approved"], 0)
        self.assertEqual(out.spawn_log, [])
        self.assertTrue(out.report["ignored_model_requests"])
        self.assertTrue(any("models cannot spawn" in g for g in out.finding["gaps"]))

    def test_child_never_forces_consensus_and_is_kept_as_a_view(self):
        def child_agrees(mk, role, sources):
            if role == "cross_checker":
                return {"agree": False, "verdict": "refutes", "attribution_ok": True, "cited_source_ids": ["s-a"]}
            if role == "retriever":
                return {"ranked_source_ids": list(sources)}
            return good_verifier("supports")        # verifier AND the spawned child both say supports
        out = scripted(child_agrees).run(req(tier="cross_checked"))
        self.assertEqual(out.finding["verdict"]["status"], "contested")   # two to one does not become a verdict
        self.assertTrue(any("cross_checker" in m and "refutes" in m for m in out.finding["minority_views"]))
        self.assertTrue(any("second_opinion_verifier" in m and "right to challenge" in m for m in out.finding["minority_views"]))


@unittest.skipUnless(HAVE, "swarm dependencies missing; skipped")
class Findings(unittest.TestCase):
    def test_disagreement_is_contested_and_every_view_is_kept(self):
        out = scripted(disagree, config_overrides={"limits": {"max_children_per_run": 0}}).run(req(tier="cross_checked"))
        f = out.finding
        self.assertEqual(f["verdict"]["status"], "contested")
        self.assertTrue(f["contradictions"])
        self.assertTrue(any("cross_checker" in m for m in f["minority_views"]))

    def test_invalid_citation_is_a_contradiction_and_a_failed_empirical_check(self):
        def bad(mk, role, sources):
            return {"verdict": "supports", "cited_source_ids": ["nope", "s-a"], "cited_sentences": {"s-a": [7]}}
        out = scripted(bad).run(req(tier="single_model"))
        self.assertTrue(any("Invalid citation" in c for c in out.finding["contradictions"]))
        self.assertTrue(any(e.get("check") == "citation" and e["valid"] is False for e in out.report["empirical"]))
        self.assertNotIn("nope", out.finding["cited_source_ids"])

    def test_verdict_without_valid_citation_is_flagged(self):
        out = scripted(lambda mk, r, s: {"verdict": "refutes", "cited_source_ids": [], "cited_sentences": {}}).run(req(tier="single_model"))
        self.assertTrue(any("without any valid citation" in c for c in out.finding["contradictions"]))

    def test_unparseable_answers_become_error_and_gap_not_a_crash(self):
        class Junk(MockAdapter):
            def _complete(self, *a):
                return "not json at all"
        cfg = yaml.safe_load(read(ROOT / "config/models.yaml"))
        out = Orchestrator(adapter_obj=Junk(cfg), energy=False).run(req(tier="single_model"))
        self.assertEqual(out.finding["verdict"]["status"], "error")
        self.assertTrue(any("unparseable" in g for g in out.finding["gaps"]))

    def test_empirical_and_interpretive_are_separated(self):
        out = Orchestrator(energy=False).run(req(tier="cross_checked"))
        self.assertEqual(out.finding["epistemic_class"], "speculation_or_interpretation")
        self.assertEqual(out.provenance["epistemic_class"], "speculation_or_interpretation")
        hashes = {e["source_id"]: e["sha256"] for e in out.report["empirical"] if e["check"] == "source_sha256"}
        self.assertEqual(set(hashes), {"s-a", "s-b", "s-c"})
        for s in out.provenance["sources"]:
            self.assertEqual(hashes[s["source_id"]], s["content_hash"]["value"])
            self.assertTrue(re.fullmatch(r"[0-9a-f]{64}", s["content_hash"]["value"]))
        self.assertTrue(out.report["interpretive"])
        self.assertTrue(all(i["stand_in"] for i in out.report["interpretive"]))
        self.assertFalse({"source_sha256", "citation", "run_duration_seconds"} & {i.get("check") for i in out.report["interpretive"]})

    def test_mock_is_labeled_everywhere(self):
        out = Orchestrator(energy=False).run(req(tier="cross_checked"))
        self.assertIn("MOCK", out.report["label"])
        self.assertIn("MOCK", out.finding["notes"])
        self.assertIn("MOCK", out.finding["remaining_uncertainty"])
        self.assertIn("MOCK", out.provenance["verification"]["label_note"])
        self.assertTrue(out.is_mock)
        self.assertIn("MOCK stand-ins", out.report["families_note"])

    def test_never_mapped_to_truth_beacon_labels(self):
        o = Orchestrator(energy=False)
        n = 0
        for i in range(12):
            for tier in swcfg.TIERS:
                out = o.run(req(claim=f"[EXAMPLE] Claim number {i} about the harbor lamp.", tier=tier))
                f = out.finding
                self.assertNotIn(f["verdict"]["status"], ("certain", "probable", "unresolved"))
                self.assertNotIn("local_status", f["truthbeacon_interop"])
                self.assertEqual(f["truthbeacon_interop"]["mapping_status"], "unmapped")
                self.assertIsNone(out.report["truth_beacon"]["status_written"])
                self.assertNotRegex(json.dumps(out.envelope).lower(), r'"(local_status|status)":\s*"(certain|probable)"')
                n += 1
        self.assertEqual(n, 48)

    def test_assert_guard_blocks_a_truth_beacon_label(self):
        bad = {"verdict": {"status": "certain"}, "truthbeacon_interop": {"mapping_status": "unmapped"}}
        with self.assertRaises(SwarmRecordInvalid):
            Orchestrator._assert_no_certain(bad)

    def test_sources_over_limit_are_capped_and_reported(self):
        many = [{"source_id": f"s{i}", "title": f"T{i}", "text": f"Text {i}."} for i in range(8)]
        out = Orchestrator(energy=False).run(req(sources=many, tier="single_model"))
        self.assertEqual(len(out.provenance["sources"]), 5)
        self.assertTrue(any("3 supplied source(s) were not considered" in g for g in out.finding["gaps"]))


@unittest.skipUnless(HAVE, "swarm dependencies missing; skipped")
class Guards(unittest.TestCase):
    O = None

    @classmethod
    def setUpClass(cls):
        cls.O = Orchestrator(energy=False)

    def refused(self, request, code):
        out = self.O.run(request)
        self.assertFalse(out.ok)
        self.assertEqual(out.envelope["type"], "verify.refusal")
        self.assertEqual(out.envelope["error"]["code"], code, out.envelope["error"]["message"])
        self.assertEqual(validate.errors("envelope", out.envelope), [])
        self.assertIsNone(out.finding)
        return out

    def test_people_are_never_judged(self):
        for text in ("I have depression, am I broken?", "You are a narcissist and worthless.", "She was diagnosed with bipolar disorder.",
                     "My boss is mentally ill.", "Does he have ADHD?"):
            self.refused(req(claim=text), "diagnostic_use_forbidden")
        self.refused(req(claim_about="person"), "diagnostic_use_forbidden")
        self.assertTrue(self.O.run(req(claim="Vitamin D supplementation reduces fracture risk in older adults.")).ok)
        self.assertTrue(self.O.run(req()).ok)

    def test_consent_rules(self):
        self.refused(req(human_data_involved=True, consent_status="pending"), "consent_missing")
        self.refused(req(human_data_involved=True, purposes=["session"]), "consent_missing")
        self.refused(req(human_data_involved=True, consent_status="withdrawn"), "consent_withdrawn")
        self.refused(req(human_data_involved=True, consent_status="opted_out"), "consent_withdrawn")
        out = self.O.run(req(human_data_involved=True))
        self.assertTrue(out.ok)
        self.assertTrue(out.finding["consent"]["human_data_involved"])
        self.assertTrue(out.finding["consent"]["opt_out_available"])

    def test_sources_rules(self):
        self.refused(req(sources=[]), "payload_invalid")
        bad = [{"source_id": "r", "title": "Resonance", "text": "score 0.9", "kind": "resonance_score"}]
        self.refused(req(sources=bad), "self_reflection_not_evidence")
        self.refused(req(sources=[{"source_id": "a", "title": "T"}]), "payload_invalid")
        self.refused(req(sources=SRC[:1] + [dict(SRC[0])]), "payload_invalid")
        self.refused(req(sources=[{**SRC[0], "uri": "not a uri"}]), "payload_invalid")

    def test_claim_limits_and_tier_names(self):
        self.refused(req(claim="x" * 2001), "payload_invalid")
        self.assertTrue(self.O.run(req(claim="Lamp. " + "x" * 1990)).ok)
        self.refused(req(tier="ultra"), "payload_invalid")

    def test_envelope_must_be_a_valid_verify_request(self):
        r = req()
        r["type"] = "observe.request"
        self.refused(r, "unsupported_message_type")
        r2 = req(); del r2["consent_scope"]
        self.refused(r2, "schema_mismatch")
        out = self.O.run("nonsense")
        self.assertEqual(out.envelope["error"]["code"], "payload_invalid")

    def _research_only_cfg(self):
        """Fixture: the shipped config with the cross-checker's license set to a research-only one (the guard logic is what is tested)."""
        import copy
        cfg = copy.deepcopy(yaml.safe_load(read(ROOT / "config/models.yaml")))
        cfg["models"]["mistral-large-2512"]["license"] = "Mistral AI Research License MRL-0.1 (research / non-commercial)"
        return cfg

    def test_commercial_use_refuses_research_only_models(self):
        cfg = self._research_only_cfg()
        o = Orchestrator(energy=False, models_cfg=cfg)
        for tier in ("cross_checked",):
            out = o.run(req(tier=tier, commercial_use=True))
            self.assertFalse(out.ok)
            self.assertEqual(out.envelope["error"]["code"], "payload_invalid")
        out = o.run(req(tier="single_model", commercial_use=True))
        self.assertTrue(out.ok)  # the single_model verifier is Qwen, not research-only
        o2 = Orchestrator(energy=False, models_cfg=cfg, config_overrides={"deployment": {"commercial_use": True}})
        self.assertFalse(o2.run(req(tier="cross_checked")).ok)
        # without commercial use the research-only fixture is not refused
        self.assertTrue(o.run(req(tier="cross_checked")).ok)

    def test_shipped_config_has_no_research_only_model_in_use(self):
        from phase2.swarm import roles as R
        cfg = yaml.safe_load(read(ROOT / "config/models.yaml"))
        self.assertFalse(R.research_only(cfg, "mistral-large-2512"))
        out = Orchestrator(energy=False).run(req(tier="cross_checked", commercial_use=True))
        self.assertTrue(out.ok)
        self.assertNotIn("2411", out.report["license_note"])

    def test_refusals_say_nothing_was_kept_or_measured_as_zero(self):
        out = self.refused(req(sources=[]), "payload_invalid")
        self.assertIs(out.envelope["environmental_accounting"]["measured"], False)
        self.assertIsNone(out.envelope["environmental_accounting"]["energy_kwh_estimate"])


@unittest.skipUnless(HAVE, "swarm dependencies missing; skipped")
class LiveRefuses(unittest.TestCase):
    def test_live_adapter_refuses_until_owner_decides(self):
        with self.assertRaises(OwnerReviewNeeded) as cm:
            Orchestrator("live")
        self.assertIn("owner-review-needed", str(cm.exception))

    def test_even_if_config_says_approved_the_phase_one_live_adapter_still_refuses(self):
        with self.assertRaises(OwnerReviewNeeded):
            Orchestrator("live", config_overrides={"owner_decision": {"live_model_access": "approved"}})

    def test_config_ships_undecided_and_non_commercial(self):
        c = swcfg.load_config()
        self.assertEqual(c["owner_decision"]["live_model_access"], "undecided")
        self.assertFalse(c["deployment"]["commercial_use"])

    def test_cli_live_exits_2(self):
        py = ROOT / ".venv/bin/python"
        r = subprocess.run([str(py if py.exists() else sys.executable), "-m", "phase2.swarm", "--adapter", "live"],
                           capture_output=True, text=True, cwd=str(ROOT))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("owner-review-needed", r.stderr)

    def test_swarm_code_has_no_network_or_secret_access(self):
        for f in (P2 / "swarm").glob("*.py"):
            t = re.sub(r"#[^\n]*|\"\"\".*?\"\"\"", "", read(f), flags=re.S)
            for bad in ("import requests", "urllib", "import socket", "http.client", "openai", "anthropic", "os.environ", "getenv", "api_key"):
                self.assertNotIn(bad, t, f"{f.name}: {bad}")


@unittest.skipUnless(HAVE, "swarm dependencies missing; skipped")
class Reuse(unittest.TestCase):
    def test_phase_one_components_are_reused_not_copied(self):
        self.assertIs(swprov.add_trace, p1_prov.add_trace)
        self.assertIs(swprov.check_graph, p1_prov.check_graph)
        o = Orchestrator(energy=False)
        self.assertIsInstance(o.adapter, MockAdapter)
        self.assertIs(o.adapter.is_mock, True)
        import phase2.swarm.roles as roles
        from sanctuary_p1 import runners
        self.assertIs(roles.parse_answer, runners.parse_answer)
        src = read(P2 / "swarm/orchestrator.py")
        self.assertIn("from sanctuary_p1", src)
        self.assertIn("meter", src)

    def test_phase_one_files_are_unchanged_by_the_swarm_commit(self):
        # The swarm adds files under phase2/ plus ARCHITECTURE section 4 and docs. It must not touch these paths.
        r = subprocess.run(["git", "log", "-1", "--format=%H", "--", "phase2/swarm"], capture_output=True, text=True, cwd=str(ROOT))
        if not r.stdout.strip():
            self.skipTest("swarm not committed yet")
        c = r.stdout.strip()
        changed = subprocess.run(["git", "show", "--name-only", "--format=", c], capture_output=True, text=True, cwd=str(ROOT)).stdout.split()
        for f in changed:
            self.assertFalse(f.startswith(("sanctuary_p1/", "data/", "tests/")) or f == "PREREGISTRATION.md", f)


@unittest.skipUnless(HAVE, "swarm dependencies missing; skipped")
class ProvAndEnergy(unittest.TestCase):
    def test_prov_o_graph_has_roles_spawn_and_phase_one_structure(self):
        out = scripted(disagree).run(req(tier="cross_checked"))
        g = Graph()
        g.parse(data=out.turtle, format="turtle")
        roles = list(g.subjects(rdflib.RDF.type, swprov.SW.RoleRun))
        self.assertEqual(len(roles), len(out.steps))
        self.assertEqual(len(list(g.subjects(rdflib.RDF.type, p1_prov.SN.ModelCall))), 4)
        self.assertEqual(len(list(g.subjects(rdflib.RDF.type, swprov.SW.SpawnDecision))), 1)
        self.assertEqual(len(list(g.subjects(swprov.SW.spawnedBy, None))), 1)
        self.assertEqual(swprov.check_swarm_graph(out.turtle, len(out.steps), 1), [])
        self.assertTrue(out.provenance["prov_export"]["validated"])
        self.assertIn("unmapped", out.turtle)
        self.assertNotIn('"certain"', out.turtle.lower())

    def test_check_swarm_graph_detects_a_broken_graph(self):
        out = Orchestrator(energy=False).run(req(tier="single_model"))
        self.assertTrue(swprov.check_swarm_graph(out.turtle, len(out.steps) + 1, 0))

    def test_custody_records_every_role_and_every_spawn_decision(self):
        out = scripted(disagree, config_overrides={"limits": {"max_children_per_run": 0}}).run(req(tier="cross_checked"))
        acts = [s["activity"] for s in out.provenance["chain_of_custody"]]
        for a in ("observe_supplied_sources", "scoper", "retriever", "verifier", "cross_checker", "contradiction_finder",
                  "spawn_decision", "gap_reporter", "assemble_and_validate"):
            self.assertIn(a, acts)
        seqs = [s["sequence"] for s in out.provenance["chain_of_custody"]]
        self.assertEqual(seqs, list(range(1, len(seqs) + 1)))

    def test_energy_is_accounted_per_run_with_codecarbon(self):
        out = Orchestrator(energy=True).run(req(tier="cross_checked"))
        e = out.provenance["environmental_accounting"]
        self.assertEqual(e, out.envelope["environmental_accounting"])
        if e["measured"]:
            self.assertIn("codecarbon", e["method"])
            self.assertGreaterEqual(e["energy_kwh_estimate"], 0)
            self.assertIsNotNone(e["duration_seconds"])
        else:
            self.assertIsNone(e["energy_kwh_estimate"])
        self.assertIn("MOCK RUN", e["notes"])
        self.assertIn("nothing about the energy cost of real inference", e["notes"])
        self.assertEqual(out.finding["environmental_accounting_ref"], out.provenance["provenance_id"])

    def test_not_measured_is_never_zero(self):
        e = Orchestrator(energy=False).run(req(tier="single_model")).provenance["environmental_accounting"]
        self.assertIs(e["measured"], False)
        self.assertIsNone(e["energy_kwh_estimate"])
        self.assertIsNone(e["co2e_kg_estimate"])

    def test_schema_validation_failure_is_loud(self):
        o = Orchestrator(energy=False)
        orig = swenv.make_result
        import phase2.swarm.orchestrator as om
        om.make_result = lambda *a, **k: {**orig(*a, **k), "type": "nonsense"}
        try:
            with self.assertRaises(SwarmRecordInvalid):
                o.run(req(tier="single_model"))
        finally:
            om.make_result = orig


@unittest.skipUnless(HAVE, "swarm dependencies missing; skipped")
class TruthBeaconExport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = Orchestrator(energy=False).run(req(tier="cross_checked", sources=[{**SRC[0], "uri": "https://example.org/a"}, SRC[1], SRC[2]]))
        cls.claim = tb_export.to_truthbeacon_claim(cls.out.finding, cls.out.provenance, demo=True, at="2026-12-06T06:00:00-05:00")

    def test_every_maintainer_rule(self):
        c = self.claim
        self.assertEqual((c["status"], c["rounds"]), ("unresolved", 0))
        self.assertIs(c["demo"], True)
        self.assertNotIn("createdAt", c)
        self.assertNotIn("updatedAt", c)
        self.assertEqual(c["hash"], hashlib.sha256(c["text"].encode()).hexdigest())
        self.assertEqual(c["hashAlgorithm"], "SHA-256")
        self.assertIsInstance(c["notes"], str)
        self.assertTrue(all(t == t.lower() and len(t) <= 60 for t in c["tags"]))
        self.assertLessEqual(len(c["tags"]), 10)
        self.assertFalse({"demo", "from-feed", "received"} & set(c["tags"]))
        self.assertIn("sanctuary-finding", c["tags"])
        h = c["history"][0]
        self.assertEqual(h["type"], "imported-sanctuary")
        self.assertRegex(h["at"], r"^\d{4}-\d\d-\d\dT")
        self.assertEqual((h["finding_id"], h["provenance_id"]), (self.out.finding["finding_id"], self.out.finding["provenance_id"]))
        self.assertIn("senderStatus", h)
        self.assertTrue(h["hashMatched"])
        # ids are NOT only in notes: also in history and the extension key
        self.assertEqual(c["sanctuary"]["finding_id"], self.out.finding["finding_id"])
        self.assertEqual(c["sanctuary"]["mapping_status"], "unmapped")
        self.assertEqual(c["sources"], ["https://example.org/a"])
        self.assertEqual(c["sanctuary"]["sources_without_http_uri"], ["s-b", "s-c"])
        self.assertNotIn("certain", json.dumps([c["status"], c["tags"], c["history"]]).lower())

    def test_status_is_never_a_verdict_word(self):
        self.assertNotIn(self.claim["status"], tb_export.VERDICT_WORDS - {"unresolved"})
        self.assertEqual(self.claim["sanctuary"]["sanctuary_verdict"]["status"], self.out.finding["verdict"]["status"])
        self.assertIn("NOT a Truth Beacon label", self.claim["notes"])

    def test_id_is_stable_and_fresh(self):
        again = tb_export.to_truthbeacon_claim(self.out.finding, self.out.provenance, demo=True, at="2027-01-01T00:00:00-05:00")
        self.assertEqual(again["id"], self.claim["id"])
        other = Orchestrator(energy=False).run(req(claim="[EXAMPLE] Another claim.", tier="single_model"))
        self.assertNotEqual(tb_export.to_truthbeacon_claim(other.finding, other.provenance, demo=True, at="2026-12-06T06:00:00-05:00")["id"], self.claim["id"])
        self.assertRegex(self.claim["id"], r"^sn-[0-9a-f]{16}$")
        self.assertEqual(self.out.finding["truthbeacon_interop"]["id"], self.claim["id"])

    def test_refusals(self):
        f, p = copy.deepcopy(self.out.finding), self.out.provenance
        with self.assertRaises(tb_export.TruthBeaconExportRefused):
            tb_export.to_truthbeacon_claim(f, p, demo=False, at="2026-12-06T06:00:00-05:00")
        with self.assertRaises(tb_export.TruthBeaconExportRefused):
            tb_export.to_truthbeacon_claim({**f, "claim_text": "x" * 2001}, p, demo=True, at="2026-12-06T06:00:00-05:00")
        with self.assertRaises(tb_export.TruthBeaconExportRefused):
            tb_export.to_truthbeacon_claim({**f, "consent": {**f["consent"], "consent_status": "withdrawn"}}, p, demo=True, at="2026-12-06T06:00:00-05:00")

    def test_unsafe_files_are_rejected(self):
        for mutate in (lambda c: c.update(status="certain"), lambda c: c.update(status="supports"), lambda c: c.update(rounds=2),
                       lambda c: c.update(createdAt="2026-01-01T00:00:00Z"), lambda c: c.update(demo="true"),
                       lambda c: c.update(notes={"a": 1}), lambda c: c.update(hash="0" * 64),
                       lambda c: c.update(tags=["Sanctuary-Finding"]), lambda c: c.update(tags=["demo"]),
                       lambda c: c.update(history=[{"type": "imported-sanctuary"}]),
                       lambda c: c.update(tags=["t%d" % i for i in range(11)])):
            c = copy.deepcopy(self.claim)
            mutate(c)
            with self.assertRaises(tb_export.TruthBeaconExportRefused):
                tb_export.assert_safe(c)

    def test_ledger_json_is_an_array_a_participant_can_import(self):
        arr = json.loads(tb_export.ledger_json([self.claim]))
        self.assertIsInstance(arr, list)
        self.assertEqual(arr[0]["id"], self.claim["id"])


@unittest.skipUnless(HAVE, "swarm dependencies missing; skipped")
class ShippedExamples(unittest.TestCase):
    runs = json.loads(read(P2 / "examples/swarm-mock-runs.json"))

    def test_file_is_labeled_and_schema_valid(self):
        self.assertIn("MOCK OUTPUT", self.runs["label"])
        self.assertEqual(len(self.runs["runs"]), 4)
        for r in self.runs["runs"]:
            self.assertEqual(validate.errors("finding", r["finding"]), [])
            self.assertEqual(validate.errors("provenance", r["provenance"]), [])
            self.assertIn("MOCK", r["report"]["label"])
            self.assertNotIn(r["finding"]["verdict"]["status"], ("certain", "probable"))

    def test_committed_examples_match_a_fresh_mock_build(self):
        sys.path.insert(0, str(P2 / "swarm"))
        import importlib
        bm = importlib.import_module("build_mock_runs")
        fresh = bm.build(energy=False)
        sig = lambda run: (run["example_finding_id"], run["finding"]["verdict"], run["finding"]["contradictions"],
                           run["finding"]["gaps"], run["finding"]["minority_views"], [x["role"] for x in run["report"]["roles"]])
        self.assertEqual([sig(r) for r in fresh["runs"]], [sig(r) for r in self.runs["runs"]])

    def test_truthbeacon_demo_file_is_safe(self):
        arr = json.loads(read(P2 / "examples/swarm-mock-truthbeacon-import-demo.json"))
        self.assertEqual(len(arr), 4)
        for c in arr:
            tb_export.assert_safe(c)
            self.assertIs(c["demo"], True)

    def test_ttl_parses(self):
        parts = [p for p in re.split(r"^# ---- .*$", read(P2 / "examples/swarm-mock-runs.ttl"), flags=re.M) if p.strip()]
        self.assertEqual(len(parts), 4)
        for p in parts:
            Graph().parse(data=p, format="turtle")


class Docs(unittest.TestCase):
    def test_adr_and_owner_review_and_architecture(self):
        adr = read(P2 / "adr/ADR-P2-0004-integrity-swarm-first-build.md")
        self.assertIn("proposed / pending owner approval", adr)
        self.assertIn("MOCK", adr)
        orn = read(P2 / "OWNER_REVIEW_NEEDED.md")
        row7 = [l for l in orn.splitlines() if re.match(r"^\| 7 \|", l)]
        self.assertTrue(row7 and "started" in row7[0].lower() and "ADR-P2-0004" in row7[0], row7)
        arch = read(P2 / "ARCHITECTURE.md")
        s4 = arch[arch.index("### 4.5"):arch.index("## 5.")]
        for needle in ("answered", "#c=", "JSON file import", "ledger-side guard", "owner's approval", "imported-sanctuary", "unmapped"):
            self.assertIn(needle, arch[arch.index("### 4.2"):arch.index("## 5.")], needle)
        self.assertNotIn("not asked yet", s4)
        self.assertTrue((P2 / "notes/truthbeacon-maintainer-answers-2026-12-06.md").is_file())
        for letter in "abcdefgh":
            self.assertIn(f"({letter})", arch[arch.index("### 4.2"):arch.index("## 5.")], letter)

    def test_swarm_readme_and_changelog(self):
        self.assertIn("MOCK", read(P2 / "swarm/README.md"))
        self.assertIn("Integrity Swarm", read(P2 / "README.md"))
        self.assertIn("swarm", read(P2 / "CHANGELOG.md").lower())


class SwarmUiNode(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_swarm_ui_suite(self):
        r = subprocess.run(["node", "--test", str(P2 / "tests/swarm_ui.test.js")], capture_output=True, text=True, cwd=str(ROOT))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"fail 0")


if __name__ == "__main__":
    unittest.main()
