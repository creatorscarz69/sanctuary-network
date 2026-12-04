# Phase Two: Accessible Sanctuary prototype — skeleton

**Status:** skeleton only, proposed / pending owner approval (2026-12-04, America/New_York).  
**Not a build plan and not an implementation.** No prototype is started in v0.1.0.

This is the handoff's "Phase Two," not the original proposal's "Phase II — Prototype Development." For the naming map, see [DECISIONS.md](../DECISIONS.md) ADR-0003.

---

## Mandate (from the handoff)

Operationalize: an **Accessible Sanctuary prototype**, **Monstrum Integrity Swarm agents**, and **interconnection with Monstrum Truth Beacon**, using the shared Observe, Exchange, Verify, Spawn, and Interconnect interfaces and the shared provenance / finding-record schemas.

## Success criteria (verbatim from the handoff)

- A person can enter the Sanctuary, explore a question voluntarily, and receive structured feedback without being labeled or required to prove worth.
- A claim can be investigated by the Monstrum Integrity Swarm and returned via Truth Beacon with provenance, contradictions, gaps, and remaining uncertainty.
- Findings flow between apps without creating new walls.
- Human participants control what they share and when they step back.

## Evidence gate (from the 90-day plan)

The 90-day plan's Week 13 rule (2027-03-01 to 2027-03-07, if the suggested window holds): do not expand to swarms, the language layer, or infrastructure until a measured result justifies it. Recursive self-spawning remains in [FUTURE.md](../FUTURE.md).

**Proposed default (ADR-0004):** keep this skeleton so the mandate is not lost; do not start the prototype or a new swarm product until the owner accepts a Week 13 go/no-go **or** explicitly directs earlier parallel work. Draft schemas and interface stubs may still be used in Phase One, because RQ1 itself needs them.

This scheduling conflict is an open question for the owner.

## Intended components (not built)

1. **Accessible Sanctuary prototype** — a voluntary place to explore a question and receive structured feedback, without labeling the person or requiring them to prove worth. This is not Truth Beacon's claim ledger and not Monstrum Twin's chat UI. Interaction design is TBD.
2. **Monstrum Integrity Swarm agents** — independent investigation of claims, returning provenance, contradictions, gaps, and remaining uncertainty. The swarm exists as a *concept* in the proposal; it is not a built API on disk. It is not Truth Beacon's local SWARM tab. A non-recursive Retriever / Verifier / Cross-checker in Phase One may inform this component later; that experiment must not be advertised as the swarm.
3. **Truth Beacon interconnect** — return findings with provenance into the existing local-first ledger, without treating `CERTAIN` as independent verification. See [interfaces/interconnect.md](../interfaces/interconnect.md). Mapping is TBD.

Spawn stays specified only as a constrained stub until a measured need and an owner decision exist.

## Open questions (Phase Two)

- Schedule: wait for Week 13, or start a narrow prototype in parallel?
- What "enter the Sanctuary" means in a first interface (local app, static page, or something else).
- How structured feedback is presented without ranking or diagnosing the person.
- Which Integrity Swarm agent roles, if any, are distinct from the Phase One code roles.
- Approved field mapping to Truth Beacon.
