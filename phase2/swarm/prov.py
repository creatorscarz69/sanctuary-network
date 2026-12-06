"""PROV-O export for a swarm run, built on Phase One's exporter (sanctuary_p1.prov_export, unmodified).

Phase One's add_trace() writes the claim, sources, run activity, model calls (prompt/response chain),
energy and verdict. This module adds what the swarm has and Phase One does not: one prov:Activity per role
(code roles included), who spawned whom (prov:wasInformedBy), and every spawn decision with its reason.
For tier 'intake' there are no model calls, so Phase One's add_trace() cannot run and a minimal graph is built.
"""
from __future__ import annotations

from rdflib import RDF, RDFS, XSD, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS, PROV

from sanctuary_p1.prov_export import SN, _dt, add_run, add_trace, check_graph, new_graph
from sanctuary_p1.records import ids

SW = Namespace("https://github.com/creatorscarz69/sanctuary-network/ns/p2-swarm#")


def _base(trace: dict) -> str:
    return ids(trace)[0].replace("urn:sanctuary:prov:", "urn:sanctuary:x:")


def export_turtle(trace: dict, steps: list, spawn_log: list, run_meta: dict, report: dict) -> str:
    g = new_graph()
    g.bind("sw", SW)
    run = add_run(g, run_meta)
    base = _base(trace)
    finding_id = URIRef(ids(trace)[1])
    crun = URIRef(f"{base}:activity")
    if trace["calls"]:
        add_trace(g, trace, run)
    else:  # intake: no model calls. Minimal graph with the same entity names Phase One uses.
        claim = URIRef(f"urn:sanctuary:claim:{trace['claim_id']}")
        g.add((claim, RDF.type, PROV.Entity)); g.add((claim, RDF.type, SN.Claim))
        g.add((claim, PROV.value, Literal(trace["claim_text"])))
        for s in trace["sources"]:
            su = URIRef(f"urn:sanctuary:source:{s['source_id']}")
            g.add((su, RDF.type, PROV.Entity)); g.add((su, RDF.type, SN.Source))
            g.add((su, DCTERMS.title, Literal(s["title"]))); g.add((su, SN.sha256, Literal(s["content_hash"]["value"])))
        g.add((crun, RDF.type, PROV.Activity)); g.add((crun, RDF.type, SN.ClaimRun))
        g.add((crun, DCTERMS.isPartOf, run)); g.add((crun, SN.condition, Literal(trace["condition"])))
        g.add((crun, SN.tier, Literal(trace["tier"]))); g.add((crun, PROV.used, claim))
        g.add((crun, PROV.startedAtTime, _dt(steps[0].started_at))); g.add((crun, PROV.endedAtTime, _dt(steps[-1].ended_at)))
        en = trace["energy"]
        g.add((crun, SN.energyMeasured, Literal(bool(en.get("measured")))))
        g.add((crun, SN.energyMethod, Literal(en.get("method") or "unmeasured")))
        for key, prop in (("energy_kwh_estimate", SN.energyKwh), ("co2e_kg_estimate", SN.co2eKg), ("duration_seconds", SN.durationSeconds)):
            if en.get(key) is not None:
                g.add((crun, prop, Literal(float(en[key]), datatype=XSD.double)))
        g.add((finding_id, RDF.type, PROV.Entity)); g.add((finding_id, RDF.type, SN.Verdict))
        g.add((finding_id, SN.verdictStatus, Literal(trace["verdict"])))
        g.add((finding_id, SN.isMock, Literal(bool(trace["is_mock"]))))
        g.add((finding_id, PROV.wasGeneratedBy, crun))
    # ---- swarm additions
    g.add((crun, RDF.type, SW.SwarmRun))
    g.add((crun, SW.tier, Literal(trace["tier"])))
    g.add((finding_id, SW.epistemicClass, Literal("speculation_or_interpretation")))
    g.add((finding_id, SW.truthBeaconMapping, Literal("unmapped")))
    for c in trace["contradictions"]:
        g.add((finding_id, SW.contradiction, Literal(c)))
    for gp in trace["gaps"]:
        g.add((finding_id, SW.gap, Literal(gp)))
    acts = {}
    for st in steps:
        act = URIRef(f"{base}:role-{st.index + 1}")
        acts[st.index] = act
        agent = URIRef(f"urn:sanctuary:agent:swarm:{st.role}") if st.kind == "code" else None
        g.add((act, RDF.type, PROV.Activity)); g.add((act, RDF.type, SW.RoleRun))
        g.add((act, SW.role, Literal(st.role))); g.add((act, SW.kind, Literal(st.kind)))
        g.add((act, SW.depth, Literal(st.depth))); g.add((act, SW.sequence, Literal(st.index + 1)))
        g.add((act, PROV.startedAtTime, _dt(st.started_at))); g.add((act, PROV.endedAtTime, _dt(st.ended_at)))
        g.add((act, DCTERMS.isPartOf, crun))
        g.add((act, SW.outputSha256, Literal(st.output_digest["value"])))
        if agent is not None:
            g.add((agent, RDF.type, PROV.SoftwareAgent)); g.add((agent, RDFS.label, Literal(f"Integrity Swarm code role: {st.role}")))
            g.add((act, PROV.wasAssociatedWith, agent))
        for ci in st.call_indices:
            call = URIRef(f"{base}:call-{ci + 1}")
            g.add((act, SW.usedCall, call))
            g.add((act, PROV.wasAssociatedWith, URIRef(f"urn:sanctuary:agent:{trace['calls'][ci]['adapter']}:{trace['calls'][ci]['model_key']}")))
    for st in steps:
        if st.parent is not None:
            g.add((acts[st.index], PROV.wasInformedBy, acts[st.parent]))
            g.add((acts[st.index], SW.spawnedBy, acts[st.parent]))
    for k, d in enumerate(spawn_log, start=1):
        sp = URIRef(f"{base}:spawn-{k}")
        g.add((sp, RDF.type, PROV.Entity)); g.add((sp, RDF.type, SW.SpawnDecision))
        g.add((sp, SW.approved, Literal(bool(d["approved"])))); g.add((sp, SW.reason, Literal(d["reason"])))
        g.add((sp, SW.childKind, Literal(d["kind"]))); g.add((sp, SW.trigger, Literal(d["trigger"])))
        g.add((sp, SW.parentDepth, Literal(d["parent_depth"])))
        g.add((sp, PROV.wasGeneratedBy, crun))
    return g.serialize(format="turtle")


def check_swarm_graph(ttl: str, expect_roles: int, expect_spawn_decisions: int) -> list[str]:
    from rdflib import Graph
    g = Graph()
    g.parse(data=ttl, format="turtle")
    errs: list[str] = []
    if list(g.subjects(RDF.type, SN.ModelCall)):
        errs += check_graph(ttl)           # Phase One structural checks, unchanged
    else:
        if not list(g.subjects(RDF.type, SN.Verdict)):
            errs.append("no sn:Verdict entity")
        for crun in g.subjects(RDF.type, SN.ClaimRun):
            if g.value(crun, SN.energyMeasured) is None:
                errs.append(f"{crun}: no energy accounting")
    roles = list(g.subjects(RDF.type, SW.RoleRun))
    if len(roles) != expect_roles:
        errs.append(f"expected {expect_roles} role activities, found {len(roles)}")
    for r in roles:
        for p in (PROV.startedAtTime, PROV.endedAtTime, PROV.wasAssociatedWith if g.value(r, SW.kind) == Literal("code") else SW.role):
            if g.value(r, p) is None:
                errs.append(f"{r}: missing {p}")
    if len(list(g.subjects(RDF.type, SW.SpawnDecision))) != expect_spawn_decisions:
        errs.append("spawn decisions in graph do not match the spawn log")
    for r in g.subjects(SW.spawnedBy, None):
        if g.value(r, PROV.wasInformedBy) is None:
            errs.append(f"{r}: spawned role without prov:wasInformedBy")
    return errs
