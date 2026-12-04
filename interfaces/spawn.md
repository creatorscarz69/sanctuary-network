# Spawn

**Status:** stub, proposed / pending owner approval. **Out of scope for the 90-day Phase One experiment.** Recursive self-spawning swarms are parked in [FUTURE.md](../FUTURE.md). This stub exists so the handoff interface is named and constrained before any implementation.

Spawn would be how a swarm or module, having found a problem beyond its current capability, proposes or creates a specialized child agent or sub-swarm.

## Inputs (planned, not implemented)

- A statement of the gap or question the current agents cannot handle.
- The parent agent's identity and the charter constraints that must bind the child.
- A justification that spawning is proportionate (cost, consent, and scope).

## Outputs (planned, not implemented)

- A child agent description (role, scope, prompts or tools, parent id) and a custody / decision record.
- Environmental accounting for the spawn decision and any subsequent runs.
- An explicit right for the child to challenge the parent (handoff mandate item 5).

## Schema

- No spawn-specific schema at v0.1.0. A future revision would reference finding and provenance records for the gap that justified the spawn.

## Governance constraints

- Do not implement Spawn in Phase One.
- Do not force consensus or impose ideology on child swarms.
- Preserve minority views, honest uncertainty, and challenge rights, including the right to challenge the founder, the lead agent, and the parent swarm.
- A child inherits all charter non-negotiables, including no Seer paywalls. They cannot be waived by the parent.
- Spawning is gated by measured need and by owner-approved decisions (see [DECISIONS.md](../DECISIONS.md) ADR-0004), not by ambition alone.
