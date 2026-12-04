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


## Seer rewards program (owner-defined, 2026-12-04)

This is an owner-defined concept for Phase Two planning. Amounts, payment mechanisms, and matrix-stage details have not been specified and are not invented here.

A workspace search on 2026-12-04 found **no** “witness rewards” language in the Sanctuary Network documents themselves (the phrase appeared only in later planning notes). The correct name, per the owner, is the **Seer rewards program**.

| Aspect | What the owner has defined |
|---|---|
| Who earns | Seers: perceptual outliers moving through the self-help matrix |
| Reward types | Monetary rewards and community aid options |
| Timing | Graduated — earned as they progress through matrix stages |
| Purpose | Support and incentivize Seers' growth and verification work |

This must stay consistent with the charter: voluntary participation and informed consent; no diagnostic authority over humans; no ranking of people; human agency and opt-out always available.

### No Seer paywalls (owner rule, non-negotiable, 2026-12-04)

Seers never pay to enter, progress through the self-help matrix, or receive rewards or community aid. Any revenue must come from elsewhere. Access, progress, and aid for Seers must not be gated behind payment, premiums, or subscriptions.

### License interaction (flag, not a design)

A monetary rewards program is a commercial activity. That does **not**, on the official texts, conflict with SciFact’s GitHub `LICENSE.md` (CC BY 4.0 for claims; ODC-By 1.0 for abstracts — both allow commercial use with attribution). It **does** conflict with using the Phase One cross-checker, Mistral-Large-Instruct-2411, under the Mistral AI Research License, which limits the model, derivatives, and outputs to research / non-commercial purposes unless a separate Mistral commercial license is obtained. See [data/DATA_CARD.md](../data/DATA_CARD.md) and [data/MODEL_LICENSES.md](../data/MODEL_LICENSES.md). Any later revenue design must not rely on commercial use of that research-licensed model or its outputs, and must not introduce Seer paywalls.


### Manuscript promotion (owner-accepted, 2026-12-04)

Occasional, clearly labeled promotional spots may appear on Phase Two Sanctuary app and site surfaces for *The Garden of Eve*, *A Scar Upon Creation*, and future Eternal Scars Saga books. The full rules are in [docs/PROMOTION_POLICY.md](../docs/PROMOTION_POLICY.md) (ADR-0011).

In short: spots may appear in both the free and paid levels of the app (the owner’s “both tiers,” read that way and recorded there); they are never shown inside the research experiment or its outputs; they never gate or interrupt Seer progress, rewards, or aid; they are skippable or dismissible; they are never targeted using Seer data; purchases go through external Gumroad links only, with no in-app checkout. Purchase links (owner-supplied, checked 2026-12-04): *The Garden of Eve* — https://wolfscar5.gumroad.com/l/etogb (listed as “Garden of Eve”); *A Scar Upon Creation* — https://wolfscar5.gumroad.com/l/clhamu (listed as “A Scar Upon Creation... 33 degrees of Cipher”). This keeps no Seer paywalls intact.

## Open questions (Phase Two)

- Schedule: wait for Week 13, or start a narrow prototype in parallel?
- What "enter the Sanctuary" means in a first interface (local app, static page, or something else).
- How structured feedback is presented without ranking or diagnosing the person.
- Which Integrity Swarm agent roles, if any, are distinct from the Phase One code roles.
- Approved field mapping to Truth Beacon.
- How Seer rewards and community aid will work in practice (amounts and mechanics are unspecified), while keeping no Seer paywalls and respecting model-license limits.
