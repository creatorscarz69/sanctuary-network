"""W3C PROV-O exporter (RDF/Turtle) for runner traces.

Covers model versions, timestamps, energy per claim, and the full prompt/response chain.
Uses PROV-O terms (http://www.w3.org/ns/prov#) plus a small project namespace for
domain fields. Validation here is structural (required triples present, Turtle parses);
it is not a W3C PROV-CONSTRAINTS validation (ADR-0006).
"""
from __future__ import annotations

from rdflib import RDF, RDFS, XSD, BNode, Graph, Literal, Namespace, URIRef  # noqa: F401
from rdflib.namespace import DCTERMS, PROV

from .records import SOURCE_LICENSE, ids

SN = Namespace("https://github.com/creatorscarz69/sanctuary-network/ns/p1#")


def _dt(s: str) -> Literal:
    return Literal(s, datatype=XSD.dateTime)


def new_graph() -> Graph:
    g = Graph()
    g.bind("prov", PROV)
    g.bind("sn", SN)
    g.bind("dcterms", DCTERMS)
    g.bind("xsd", XSD)
    return g


def add_run(g: Graph, run_meta: dict) -> URIRef:
    run = URIRef(f"urn:sanctuary:run:{run_meta['run_id']}")
    g.add((run, RDF.type, PROV.Bundle))
    g.add((run, RDF.type, SN.Run))
    g.add((run, SN.isMock, Literal(bool(run_meta["is_mock"]))))
    for k in ("git_commit", "split_sha256", "seed_sha256", "split_name", "prompt_version", "seed_status"):
        if run_meta.get(k) is not None:
            g.add((run, SN[k], Literal(str(run_meta[k]))))
    if run_meta["is_mock"]:
        g.add((run, RDFS.comment, Literal("MOCK DRY RUN - placeholder outputs, not results.")))
    return run


def add_trace(g: Graph, trace: dict, run: URIRef) -> URIRef:
    prov_id, finding_id = ids(trace)
    base = prov_id.replace("urn:sanctuary:prov:", "urn:sanctuary:x:")
    claim = URIRef(f"urn:sanctuary:claim:{trace['claim_id']}")
    g.add((claim, RDF.type, PROV.Entity))
    g.add((claim, RDF.type, SN.Claim))
    g.add((claim, PROV.value, Literal(trace["claim_text"])))

    srcs = []
    for s in trace["sources"]:
        su = URIRef(f"urn:sanctuary:source:{s['source_id']}")
        srcs.append(su)
        g.add((su, RDF.type, PROV.Entity))
        g.add((su, RDF.type, SN.Source))
        g.add((su, DCTERMS.title, Literal(s["title"])))
        g.add((su, SN.sha256, Literal(s["content_hash"]["value"])))
        g.add((su, DCTERMS.license, Literal(SOURCE_LICENSE)))

    crun = URIRef(f"{base}:activity")
    g.add((crun, RDF.type, PROV.Activity))
    g.add((crun, RDF.type, SN.ClaimRun))
    g.add((crun, DCTERMS.isPartOf, run))
    g.add((crun, SN.condition, Literal(trace["condition"])))
    g.add((crun, SN.tier, Literal(trace["tier"])))
    g.add((crun, SN.variant, Literal(trace["variant"])))
    g.add((crun, PROV.startedAtTime, _dt(trace["calls"][0]["started_at"])))
    g.add((crun, PROV.endedAtTime, _dt(trace["calls"][-1]["ended_at"])))
    g.add((crun, PROV.used, claim))
    en = trace["energy"]
    g.add((crun, SN.energyMeasured, Literal(bool(en.get("measured")))))
    g.add((crun, SN.energyMethod, Literal(en.get("method") or "unmeasured")))
    if en.get("method_version"):
        g.add((crun, SN.energyMethodVersion, Literal(en["method_version"])))
    for key, prop in (("energy_kwh_estimate", SN.energyKwh), ("co2e_kg_estimate", SN.co2eKg),
                      ("duration_seconds", SN.durationSeconds)):
        if en.get(key) is not None:
            g.add((crun, prop, Literal(float(en[key]), datatype=XSD.double)))
    if en.get("hardware_description"):
        g.add((crun, SN.hardwareDescription, Literal(en["hardware_description"])))

    responses = []
    for i, c in enumerate(trace["calls"], start=1):
        act = URIRef(f"{base}:call-{i}")
        agent = URIRef(f"urn:sanctuary:agent:{c['adapter']}:{c['model_key']}")
        prompt = URIRef(f"{base}:call-{i}:prompt")
        resp = URIRef(f"{base}:call-{i}:response")
        g.add((agent, RDF.type, PROV.SoftwareAgent))
        g.add((agent, RDFS.label, Literal(("MOCK adapter for " if c["is_mock"] else "") + c["model_display_name"])))
        g.add((agent, SN.modelFamily, Literal(c["model_family"])))
        g.add((agent, SN.modelVersion, Literal(c["model_version"])))
        g.add((agent, SN.isMock, Literal(bool(c["is_mock"]))))
        if c["quantization"]:
            g.add((agent, SN.quantization, Literal(c["quantization"])))
        g.add((act, RDF.type, PROV.Activity))
        g.add((act, RDF.type, SN.ModelCall))
        g.add((act, SN.role, Literal(c["role"])))
        g.add((act, SN.sequence, Literal(i)))
        g.add((act, PROV.startedAtTime, _dt(c["started_at"])))
        g.add((act, PROV.endedAtTime, _dt(c["ended_at"])))
        g.add((act, PROV.wasAssociatedWith, agent))
        g.add((act, PROV.used, prompt))
        g.add((act, DCTERMS.isPartOf, crun))
        for k, v in sorted(c["params"].items()):
            g.add((act, SN[f"param_{k}"], Literal(v)))
        g.add((prompt, RDF.type, PROV.Entity))
        g.add((prompt, RDF.type, SN.Prompt))
        g.add((prompt, PROV.value, Literal(c["prompt"])))
        g.add((prompt, SN.templateSha256, Literal(c["prompt_template_hash"])))
        g.add((prompt, PROV.wasDerivedFrom, claim))
        for su in srcs:
            g.add((prompt, PROV.wasDerivedFrom, su))
        if responses:  # chain: later prompts may embed earlier answers (e.g. the cross-checker)
            g.add((prompt, PROV.wasDerivedFrom, responses[-1]))
        g.add((resp, RDF.type, PROV.Entity))
        g.add((resp, RDF.type, SN.Response))
        g.add((resp, PROV.value, Literal(c["response"])))
        g.add((resp, PROV.wasGeneratedBy, act))
        g.add((resp, PROV.generatedAtTime, _dt(c["ended_at"])))
        g.add((resp, PROV.wasAttributedTo, agent))
        responses.append(resp)

    verdict = URIRef(finding_id)
    g.add((verdict, RDF.type, PROV.Entity))
    g.add((verdict, RDF.type, SN.Verdict))
    g.add((verdict, SN.verdictStatus, Literal(trace["verdict"])))
    g.add((verdict, SN.isMock, Literal(bool(trace["is_mock"]))))
    g.add((verdict, PROV.wasGeneratedBy, crun))
    g.add((verdict, SN.provenanceRecord, URIRef(prov_id)))
    for r in responses:
        g.add((verdict, PROV.wasDerivedFrom, r))
    for mv in trace["minority_views"]:
        g.add((verdict, SN.minorityView, Literal(mv)))
    return verdict


def export_turtle(traces: list[dict], run_meta: dict) -> str:
    g = new_graph()
    run = add_run(g, run_meta)
    for t in traces:
        add_trace(g, t, run)
    return g.serialize(format="turtle")


def check_graph(ttl: str) -> list[str]:
    """Structural completeness checks. Returns a list of problems (empty = complete)."""
    g = Graph()
    g.parse(data=ttl, format="turtle")
    errs = []
    for act in g.subjects(RDF.type, SN.ModelCall):
        for p in (PROV.startedAtTime, PROV.endedAtTime, PROV.wasAssociatedWith, PROV.used):
            if g.value(act, p) is None:
                errs.append(f"{act}: missing {p}")
        agent = g.value(act, PROV.wasAssociatedWith)
        if agent is not None and g.value(agent, SN.modelVersion) is None:
            errs.append(f"{agent}: missing sn:modelVersion")
        prompt = g.value(act, PROV.used)
        if prompt is not None and g.value(prompt, PROV.value) is None:
            errs.append(f"{prompt}: prompt text missing")
        if not any(g.value(r, PROV.value) is not None for r in g.subjects(PROV.wasGeneratedBy, act)):
            errs.append(f"{act}: no response entity with text")
    verdicts = list(g.subjects(RDF.type, SN.Verdict))
    if not verdicts:
        errs.append("no sn:Verdict entities")
    for v in verdicts:
        crun = g.value(v, PROV.wasGeneratedBy)
        if crun is None:
            errs.append(f"{v}: not generated by an activity")
            continue
        if g.value(crun, SN.energyMeasured) is None:
            errs.append(f"{crun}: no energy accounting")
        if g.value(crun, SN.energyMeasured) == Literal(True) and g.value(crun, SN.energyKwh) is None:
            errs.append(f"{crun}: measured but no kWh")
        if not list(g.objects(v, PROV.wasDerivedFrom)):
            errs.append(f"{v}: no derivation from responses")
    return errs
