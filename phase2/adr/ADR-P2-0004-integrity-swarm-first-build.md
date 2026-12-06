# ADR-P2-0004: Integrity Swarm, first local build (mock adapters only)

- **Date:** 2026-12-06 (America/New_York)
- **Status:** proposed / pending owner approval. To be merged into the root `DECISIONS.md` by the lead (not edited here).
- **Related:** ADR-0004 and ADR-0014 (Phase Two in parallel), ADR-0007 (model trio), ADR-P2-0001 (prototype stack); CHARTER 1 to 9; `interfaces/verify.md`, `spawn.md`, `interconnect.md`, `mos-connector.md`; `phase2/ARCHITECTURE.md` §3 and §4.
- **Numbering note:** the build brief suggested ADR-P2-0002. That number and 0003 were already taken (promotion placement, Seer rewards v0.1), so this is 0004.

## Context

The owner's standing directive ("Progressive movement on all phases if one is done we keep moving") was relayed on 2026-12-06 as: start the Integrity Swarm build now, in parallel, and treat the Week 13 Phase One result as an **evaluation checkpoint, not a start gate** (OWNER_REVIEW_NEEDED item 7). Handoff success criterion 2: a claim can be investigated by the swarm and returned with provenance, contradictions, gaps, and remaining uncertainty. Model access is undecided and no money may be spent, so only MOCK adapters can run. Phase One already has adapters, prompts, schema validation, a PROV-O exporter, and a CodeCarbon meter. Another worker has been editing the prototype at the same time.

## Decision

1. **Build `phase2/swarm/`**, a local orchestrator. Input: a `verify.request` envelope (payload: `claim_text`, optional `tier` or `stakes`, inline `sources`). Output: a `verify.result` envelope carrying a schema-valid finding, its provenance, and a `swarm_report`, or a `verify.refusal`. Nothing is sent anywhere.
2. **Roles are code, not chat agents.** Minimal set, with disposition of each candidate role from ARCHITECTURE §3.2:

   | Candidate role | Disposition |
   |---|---|
   | Scoper | **Kept** (`scoper`): chooses a proportional tier, may lower it, never raises it |
   | Observer | **Merged** into intake: the orchestrator fingerprints the sources it is given. No retrieval, because Observe is only a stub and the swarm has no network access |
   | Verifier | **Kept** (`verifier`, mock stand-in for the Phase One verifier model) |
   | Cross-checker | **Kept** (`cross_checker`, a different model family from the verifier) |
   | Retriever (Phase One C3) | **Kept** (`retriever`): orders the supplied sources |
   | Contradiction and gap finder | **Split in two, both code**: `contradiction_finder` (rule-based consistency checks) and `gap_reporter` (what was not checked, uncertainty) |
   | Dissent keeper | **Merged** into `gap_reporter`: any view different from the verdict is kept in `minority_views` |
   | Provenance clerk | **Merged** into the orchestrator's assemble and validate step (not a role: it decides nothing) |
   | Environmental accountant | **Merged** into the orchestrator: one CodeCarbon meter per run (not a role) |
   | `second_opinion_verifier` | **New, spawn-only child**; see 4 |

3. **Proportional tiers** reuse the four schema tiers and Phase One's condition definitions (read from `config/experiment.yaml`): `intake` (no model), `single_model` (C3's verifier model), `majority_vote` (C2's models, tie is `contested`), `cross_checked` (retriever, verifier, cross-checker; disagreement is `contested`). The requested tier wins; otherwise declared `stakes` (low, medium, high) map to a tier; otherwise the cheapest verifying tier. A model-call budget can **lower** the tier, and the reason is recorded. It is never raised.
4. **Spawn is implemented as a bounded policy gate**, not as recursion. A role may ask for one pre-defined child kind (`second_opinion_verifier`: the fixed verifier prompt on a model family not already used). Hard ceilings in code (config may only lower them): depth 1 (a child cannot spawn), at most 2 children per run (default 1), at most 12 model calls per run (default 6). Only a named trigger (`unresolved_disagreement`) qualifies, a gap statement and justification are required, and every decision (approved or refused) is logged with its reason in provenance. A model reply can never spawn anything (it is ignored and logged). The child inherits all charter rules, may challenge its parent (its view is recorded), and **never changes the verdict**, so consensus is never forced. This implements, narrowly, what `interfaces/spawn.md` describes. `FUTURE.md` still parks *recursive* spawning, which stays impossible here. `spawn.md` itself is not edited.
5. **Records.** Findings and provenance validate against `schemas/` (a failure raises `SwarmRecordInvalid`; it is never returned). `epistemic_class` is always `speculation_or_interpretation` for a checker verdict. Measured facts (source SHA-256, citation checks, run duration and energy) are listed separately in `swarm_report.empirical`, and the checkers' labels in `swarm_report.interpretive`.
6. **PROV-O** goes through Phase One's `sanctuary_p1.prov_export` (unmodified), plus swarm additions in `phase2/swarm/prov.py`: one activity per role (code roles too), `prov:wasInformedBy` for spawned children, and spawn decisions with reasons.
7. **Environmental accounting** is one `sanctuary_p1.energy.meter` per run, recorded on the provenance, finding reference, and envelope. A mock run's figure measures the Python plumbing only, and the record says so. Per-role energy is not metered.
8. **Mock only.** Live adapters refuse (`OwnerReviewNeeded`) unless `owner_decision.live_model_access` is `approved` and Phase One's `models.yaml` access is set; the Phase One live adapter then refuses again because it is not implemented. A request with `commercial_use` (or a deployment flag) is refused for any tier that needs a research-license-only model (for example the Mistral Research License MRL-0.1). No model in Phase One's current config is in that class; the guard is tested with a research-only fixture.
9. **Guards.** The swarm checks claims, never people: it refuses (`diagnostic_use_forbidden`) a `claim_about: person` request and, with a crude cautious screen, text that pairs a person word with a health or worth word. It also refuses missing or withdrawn consent, resonance or council output used as a source, no sources, claims over 2,000 characters (never truncated), and unknown tiers.
10. **Truth Beacon.** No swarm output is ever mapped to CERTAIN (or to any Truth Beacon status). `phase2/swarm/tb_export.py` can build a Truth Beacon **JSON-import file** for the participant to import by hand, following the TruthBeacon Maintainer's rules (ARCHITECTURE §4.2): `status: unresolved`, `rounds: 0`, lowercase tags, history type `imported-sanctuary` with ISO `at`, ids in history and a `sanctuary` extension key (not only in notes), no `createdAt` or `updatedAt`, stable ids, hash of the exact trimmed text, `demo: true`. It refuses non-demo export, claims over 2,000 characters, and withdrawn consent. `mapping_status` stays `unmapped`. Nothing is written to a ledger.
11. **Prototype.** Each example finding page gets an optional, collapsed **Investigate this claim (example / mock)** section that shows a stored mock run (`examples/swarm-mock-runs.json`). Nothing the visitor types reaches the swarm, the server stays read-only, and the output is labeled MOCK throughout.

## Consequences

- Positive: criterion 2 is met in form (provenance, contradictions, gaps, remaining uncertainty, minority views) and the plumbing is tested before any model budget is spent. Switching to live is an adapter and policy change, not a rewrite.
- Negative and limits: **no real verification exists**. Mock verdicts mean nothing. Sources must be supplied by the requester (no retrieval, no web). The contradiction finder checks consistency among role outputs and citations, not whether a source is true. The person-claim screen is crude and will refuse some harmless claims. Confidence is not calibrated. Per-role energy is not measured.
- Reuse over duplication, but three Phase One private helpers (`runners._verdict`, `runners._source_records`, `records._agent`) are imported, so a rename in Phase One would break the swarm tests (which is the intended alarm).
- Phase One behavior, `PREREGISTRATION.md`, and `data/` are not modified.

## Open (owner)

1. Approve this ADR, including the narrow Spawn implementation (the `spawn.md` stub says it is gated by owner-approved decisions, ADR-0004).
2. Which real models and access will the swarm use once Phase One's model-access question is answered? Phase One has chosen Mistral Large 3 2512 as the cross-checker (ADR-0018). Its weights are Apache-2.0, so the swarm's license guard no longer blocks it, but Mistral marks it deprecated and retires it on 2027-04-30, and hosted-API terms were not reviewed. The guard remains for any model whose license says research or non-commercial (for example the retired Mistral-Large-Instruct-2411, MRL-0.1).
3. Whether to ask the TruthBeacon Maintainer for a ledger-side guard. That is a Truth Beacon change, and it needs the owner's go-ahead.
4. Whether the Phase One Week 13 result should define pass or fail criteria for the swarm (an evaluation checkpoint, per the directive).
