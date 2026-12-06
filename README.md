# The Sanctuary Network

A distributed, environmentally accountable research and knowledge infrastructure. This repository is the public home base: charter, decisions, draft schemas, interface stubs, and the pre-registered Phase One experiment.

**Core principle:** Difference is density, not rank.

**Status:** v0.4.0 draft / pre-prototype (2026-12-06, America/New_York). Phase One infrastructure exists with **mock** model adapters only ([docs/PHASE_ONE_INFRASTRUCTURE.md](docs/PHASE_ONE_INFRASTRUCTURE.md)). There are no experiment results yet. Open owner decisions: [OWNER_REVIEW_NEEDED.md](OWNER_REVIEW_NEEDED.md). Governance documents and schemas are **proposed, pending owner approval** unless an ADR is marked accepted. A negative result of the first experiment will be published.

**Author:** Richard Paul Shover II (writing as Boris Scarz Sanctuary Wolf), Independent Researcher, The Sanctuary Network  
**Contact:** scarzfrmgod@gmail.com  
**Repository:** https://github.com/creatorscarz69/sanctuary-network

---

## The first question (RQ1)

On a bounded corpus with human-annotated gold labels, does a pipeline in which 2–3 different language models independently check each other's source attributions identify correct sources and flag unsupported or contradicted claims more accurately than the best single model, and at what energy cost per claim?

Hypotheses, metrics, and the analysis plan are fixed in advance in [PREREGISTRATION.md](PREREGISTRATION.md). The operational protocol is in [phases/phase-1-source-verification.md](phases/phase-1-source-verification.md). The 13-week schedule is in [sanctuary-network-90-day-plan.md](sanctuary-network-90-day-plan.md) (suggested window: Monday 2026-12-07 to Sunday 2027-03-07).

## What is in scope for Phase One

- Corpus A: a fixed subset (~300 claims) of SciFact. Official licenses (GitHub `LICENSE.md`, checked 2026-12-04): claims and annotations **CC BY 4.0**; abstracts **ODC-By 1.0**; upstream code **Apache-2.0**. See [data/DATA_CARD.md](data/DATA_CARD.md). A Hugging Face `cc-by-nc-2.0` tag is not treated as authoritative.
- Corpus B: ~100 historical claims hand-annotated against public-domain primary sources.
- Three conditions: each single model; majority vote; a cross-checked pipeline (Retriever, Verifier, Cross-checker from a different model family).
- Every verdict exported as W3C PROV-O provenance (exporter not yet built); energy logged with CodeCarbon or a similar tool.
- Models (owner-selected, 2026-12-04): Retriever/Verifier **Qwen2.5-72B-Instruct** (Alibaba Qwen); Cross-checker **Mistral Large 3 (2512)** (replaces the retired Mistral-Large-Instruct-2411; ADR-0018); single-model baseline **Llama-3.3-70B-Instruct** (Meta Llama). Access: hosted APIs (DeepInfra for Qwen and Llama in FP8, Mistral API), not yet funded, so only mock adapters have run; see PREREGISTRATION.md section 9. Licenses: [data/MODEL_LICENSES.md](data/MODEL_LICENSES.md).

## Out of scope for Phase One

Recursive agent swarms, the living-language layer, biological/bioelectric research, federated nodes, and dedicated hardware. These remain in [FUTURE.md](FUTURE.md) until a measured result justifies them. Phase Two (Accessible Sanctuary prototype, Monstrum Integrity Swarm agents, Truth Beacon interconnect) is sketched in [phases/phase-2-accessible-sanctuary.md](phases/phase-2-accessible-sanctuary.md) and is not started as a build unless the owner directs it (see [DECISIONS.md](DECISIONS.md) ADR-0004).

---

## Repository structure

| Path | Role |
|---|---|
| [CHARTER.md](CHARTER.md) | Core principle, non-negotiables (including no Seer paywalls), open-critique clause, handoff success criteria |
| [DECISIONS.md](DECISIONS.md) | Dated decision log (all entries pending owner approval) |
| [CHANGELOG.md](CHANGELOG.md) | Version history of this home base |
| [PREREGISTRATION.md](PREREGISTRATION.md) | Locked RQ1 design |
| [LICENSE](LICENSE) | Apache-2.0 for code |
| [CONTRIBUTING.md](CONTRIBUTING.md) / [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) / [CONTRIBUTORS.md](CONTRIBUTORS.md) | Contribution and credit |
| [FUTURE.md](FUTURE.md) | Directions parked until Phase One produces a measured result |
| [schemas/](schemas/) | Draft JSON Schemas for provenance, finding records, and the exchange envelope |
| [interfaces/](interfaces/) | Stubs for Observe, Exchange, Verify, Spawn, Interconnect, and the MOS Sanctuary connector |
| [phases/](phases/) | Phase One protocol and Phase Two skeleton |
| [data/DATA_CARD.md](data/DATA_CARD.md) / [data/MODEL_LICENSES.md](data/MODEL_LICENSES.md) | Corpus A licenses (verified) and Phase One model licenses |
| [docs/PROMOTION_POLICY.md](docs/PROMOTION_POLICY.md) | Occasional book-promotion spots (Phase Two surfaces only) |
| [sanctuary-network-two-page-summary.md](sanctuary-network-two-page-summary.md) | Two-page research summary for reviewers |
| [sanctuary-network-90-day-plan.md](sanctuary-network-90-day-plan.md) | 13-week plan |
| [sanctuary-network-feedback-form-questions.md](sanctuary-network-feedback-form-questions.md) | Reviewer feedback form (feedback runs on GitHub Discussions) |
| [changes.md](changes.md) | Why the academic rewrite of the original proposal was made |
| [handoff/original-proposal.txt](handoff/original-proposal.txt) | Original proposal (historical document of record) |
| [repo-starter/](repo-starter/) | Original 2026-12-03 starter pack, preserved unchanged |

Documentation, annotations, and data we create are intended for CC BY 4.0, where upstream licenses allow. Each corpus will have its own data card stating its source license.

## How to help

Critique is the most useful contribution right now. See [CONTRIBUTING.md](CONTRIBUTING.md). Feedback happens in this repository's GitHub Discussions (see the Discussions tab) (questions are already in the form-questions file). Naming and acknowledgment are opt-in.

Feedback form: [link to be added]  
Contact: scarzfrmgod@gmail.com

---

## Related work that already exists (facts only)

These notes describe what is actually on disk or in public repos. They are not performance claims.

- **Monstrum Truth Beacon** is a free, static, local-first claim ledger (public repo: [creatorscarz69/monstrum-truth-beacon](https://github.com/creatorscarz69/monstrum-truth-beacon); the live site has also been served from [creatorscarz69/truthbeacon](https://github.com/creatorscarz69/truthbeacon)). Claims are SHA-256 fingerprinted. Status labels are `UNRESOLVED`, `PROBABLE`, and `CERTAIN`. The in-app **SWARM** tab runs **local attestations only**; it is not a peer network and not an AI verifier. The project's own documentation states that `CERTAIN` is a local confidence label, never independent verification. Interconnect with this experiment is not implemented; a possible field mapping is flagged as TBD in the Phase One protocol and the Interconnect stub.
- **Monstrum Integrity Swarm**, in the original proposal, is described as an existing *concept* that the Sanctuary Network would extend. The two-page summary records it as existing as a concept, not as a built multi-agent verification prototype. It must not be confused with Truth Beacon's local SWARM tab.
- **Monstrum Twin / OpenTwin** is a separate privacy-first personal digital clone ([creatorscarz69/monstrum-twin](https://github.com/creatorscarz69/monstrum-twin)). Its ecosystem notes name TruthBeacon as related, not implemented there.
- **Manifestation Operating System (MOS)** is a separate local-first Flutter / Riverpod / Drift app specified in a local specs folder (council, journal, goals, resonance score, experiment log, Integration Gateway). A Sanctuary connector is named in those specs; a live interconnect is not implemented. The proposed Sanctuary-side interface is [interfaces/mos-connector.md](interfaces/mos-connector.md). This is not a claim that a MOS product or a Sanctuary network endpoint is already running.
- The files `Sanctuary_Network_Handoff_Specification.md` and `DISTRIBUTABLE_PROMPT.md` are referenced in a local handoff note and were **not found** in this workspace. They are not invented here.

## Placeholders still open

- Owner surname (academic byline)
- Quantization and hardware or API access for the three selected models
- Pre-registration random seed and split-file hash
- Pre-registration lock and Zenodo DOI (see OWNER_REVIEW_NEEDED.md)
- Whether Phase Two construction waits for the Week 13 evidence gate or starts in parallel

## Licenses

Code: Apache-2.0 ([LICENSE](LICENSE)). Documentation, annotations, and data we create: CC BY 4.0, where upstream licenses allow.
