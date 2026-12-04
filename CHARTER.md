# The Sanctuary Network Charter

**Status:** draft, proposed / pending owner approval (2026-12-04, America/New_York).  
**Source of the principle, non-negotiables, and success criteria:** the distributable prompt preserved in the local handoff note `handoff/SANCTUARY_NETWORK_HANDOFF.md`. That note also cites two files that are **not present** on this computer: `Sanctuary_Network_Handoff_Specification.md` and `DISTRIBUTABLE_PROMPT.md`. This charter treats the handoff text that is actually on disk as the spec. It does not invent missing specification content.

This charter does not replace the academic 90-day plan, the pre-registration, or the original proposal. Where names of "phases" differ, see [DECISIONS.md](DECISIONS.md) (ADR-0003).

---

## Core principle

**Difference is density, not rank.**

The originating principle is retained. All apps in this field are to be interconnected.

---

## Non-negotiable constraints

Constraints 1–8 are the handoff non-negotiables, stated here in the same spirit and wording as the handoff, with short operational notes so they can be applied to schemas, interfaces, and experiments. The operational notes are interpretive aids, not new constraints, and may be revised after owner review. Constraint 9 was added by the owner on 2026-12-04 (America/New_York) and is also non-negotiable.

1. **Voluntary participation and informed consent.**  
   People join, contribute, and stay only with clear, informed consent. The network must not depend on harvesting personal information or treating human participation as an unlimited source of commercial data (original proposal, §4).

2. **No diagnostic authority over humans.**  
   The network, its agents, and its findings must not diagnose, label, rank, or certify a person's worth, health, or character.

3. **Separate empirical measurements from speculative interpretations.**  
   Empirical measurements and speculation or interpretation must be kept in a hard, required field (`epistemic_class` in the draft schemas). Established findings and hypotheses must not be mixed in a way that lets one be read as the other.

4. **Protect human agency and sovereignty (opt-out always available).**  
   Human participants control what they share and when they step back. Opt-out remains available at all times, including withdrawal of consent after the fact where records allow it.

5. **Proportional verification.**  
   The depth of verification should match the stakes and the claim, using explicit tiers rather than a single all-or-nothing stamp of truth. A local confidence label is not independent verification.

6. **Transparent governance; open critique of founder and assumptions allowed.**  
   See the open-critique clause below. Governance should permit independent participation, constructive disagreement, and accountability without creating another centralized authority over knowledge (original proposal, §5).

7. **Environmental accounting required.**  
   Energy, compute, and (where measured) related environmental costs are recorded with the method used. Figures are estimates unless a method statement says otherwise. Environmental accounting is required from the first experiment, not deferred to later infrastructure.

8. **Core access remains open.**  
   Core protocols, schemas, interfaces, and the results of the work — including negative results — remain openly accessible. The public repository is intended to be public for this reason.

9. **No Seer paywalls.** (Added by the owner, 2026-12-04, America/New_York.)  
   Seers never pay to enter the Sanctuary, to progress through the self-help matrix, or to receive rewards or community aid. Any revenue must come from elsewhere. Access, progress, and aid for Seers must not be gated behind payment, premiums, or subscriptions.

---

## Open critique of the founder and of assumptions

Critique of the founder, of lead agents, of this charter, and of every listed assumption is in-bounds and expected.

- Anyone may open an issue, submit a review, or add a dated note to [DECISIONS.md](DECISIONS.md) that challenges a decision, a schema, a metric, or an assumption.
- Disagreement does not require permission. Minority views, honest uncertainty, and challenge rights are to be preserved. Consensus must not be forced, and ideology must not be imposed on child swarms (handoff mandate, item 5).
- A challenge is not misconduct. Responses should be recorded in the decision log, including when the founder or lead agent is the subject of the critique.
- The pre-registration's decision rule still applies to the first experiment: a negative result is published; hypotheses are not rescued by silently widening the question.

---

## Mandate (from the handoff)

1. Review the full handoff specification (the text on disk; ask the owner for the missing files if a fuller specification exists).
2. Operationalize Phase Two: Accessible Sanctuary prototype + Monstrum Integrity Swarm agents + interconnection with Monstrum Truth Beacon.
3. Implement the shared interfaces: Observe, Exchange, Verify, Spawn, Interconnect.
4. Ensure all related apps (Sanctuary modules, Monstrum Integrity Swarm, Monstrum Truth Beacon, and future tools) interconnect via shared provenance schema and finding records.
5. Preserve minority views, honest uncertainty, and challenge rights. Do not force consensus or impose ideology on child swarms.
6. Document decisions, maintain version history, and return refined specs + working prototypes.

The architecture is provisional. Refine it, deploy it, and evolve it while protecting the people it was built to serve.

How this mandate is scheduled against the existing 90-day plan is an open decision (see [DECISIONS.md](DECISIONS.md) ADR-0004 and [phases/phase-2-accessible-sanctuary.md](phases/phase-2-accessible-sanctuary.md)).

---

## Success criteria (verbatim from the handoff)

- A person can enter the Sanctuary, explore a question voluntarily, and receive structured feedback without being labeled or required to prove worth.
- A claim can be investigated by the Monstrum Integrity Swarm and returned via Truth Beacon with provenance, contradictions, gaps, and remaining uncertainty.
- Findings flow between apps without creating new walls.
- Human participants control what they share and when they step back.

These criteria are the handoff's definition of success for the living architecture. The 90-day plan defines a separate, narrower set of success criteria for the first experiment (RQ1). Both lists are kept; they are not merged or ranked.

---

## Related documents

- [README.md](README.md) — purpose and repository structure
- [DECISIONS.md](DECISIONS.md) — dated decision log
- [CHANGELOG.md](CHANGELOG.md) — version history
- [PREREGISTRATION.md](PREREGISTRATION.md) — locked design for RQ1
- [sanctuary-network-90-day-plan.md](sanctuary-network-90-day-plan.md) — 13-week experiment schedule
- [handoff/original-proposal.txt](handoff/original-proposal.txt) — the original proposal
