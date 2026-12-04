# Decision log

Dated Architecture Decision Records (ADRs) for The Sanctuary Network home base.

**Default status:** every entry below is **proposed / pending owner approval** until the owner marks it accepted, revised, or rejected. Critique of these decisions is in-bounds (see [CHARTER.md](CHARTER.md)).

Dates are in America/New_York.

---

## ADR-0001 — Establish a versioned home base

- **Date:** 2026-12-04
- **Status:** proposed / pending owner approval

**Context.** Project material already existed in `/workspace/sanctuary-network/` (proposal, two-page summary, 90-day plan, repo starter, feedback questions, outreach list, and a short handoff note). There was no git repository, no charter, no decision log, no shared provenance or finding-record schema, and no interface stubs. Two files cited by the handoff (`Sanctuary_Network_Handoff_Specification.md`, `DISTRIBUTABLE_PROMPT.md`) were not on disk.

**Decision.** On 2026-12-04, initialize this directory as the versioned home base: add `git`, this log, a charter, a changelog starting at v0.1.0, draft JSON Schemas, interface stubs, and Phase One / Phase Two documents **alongside** existing files. Do not overwrite or delete existing files. Do not invent missing specification files.

**Consequences.** Existing academic documents remain the documents of record for RQ1. New files must align with them rather than replace them. The first git commit is a local (and, once authorized, public) snapshot of that state.

---

## ADR-0002 — Public repository contents and exclusions

- **Date:** 2026-12-04
- **Status:** proposed / pending owner approval

**Context.** Open core access is a non-negotiable. The owner authorized publication to GitHub at `creatorscarz69/sanctuary-network` (public). Some workspace files are working notes or outreach lists, not public-facing documents.

**Decision.** The public repository root is this directory, with a `.gitignore` that keeps the following **out** of git and therefore out of the public repo:

- `sanctuary-network-outreach-targets.md` and `.csv` (outreach list; not for publication)
- `handoff/SANCTUARY_NETWORK_HANDOFF.md` (internal agent/operational note; also cites missing files and prior GitHub permission errors)
- generated `.docx` files and local conversion tooling (`.md2docx.py`)

Included, among other public files: the repo-starter documents promoted to the root (`README` is new; `LICENSE`, `PREREGISTRATION.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `FUTURE.md`, `CONTRIBUTORS.md` are working copies), the original `repo-starter/` pack preserved unchanged, the two-page summary, the 90-day plan, feedback-form questions, `changes.md`, `handoff/original-proposal.txt`, and the new charter, decision log, changelog, schemas, interfaces, and phase documents.

**Placeholders** (surname, contact email, model names, SciFact license confirmation, some seeds/hashes) stay visibly marked as TBD. Values are not invented.

**Consequences.** Anyone cloning the public repo will not receive the outreach list or the internal handoff note. Those files remain in the local workspace only.

---

## ADR-0003 — Phase naming

- **Date:** 2026-12-04
- **Status:** proposed / pending owner approval

**Context.** Three documents use the word "phase" differently:

- The original proposal’s roadmap: Phase I Concept Validation, Phase II Prototype Development, Phase III Experimental Research, Phase IV Institutional Collaboration, Phase V Sustainable Infrastructure Expansion.
- The 90-day plan and repo starter: “Phase 1” is the 13-week cross-model source-verification experiment (RQ1), starting Monday 2026-12-07.
- The handoff and agent mandate: “Phase One” is the source-verification experiment; “Phase Two” is the Accessible Sanctuary prototype, Monstrum Integrity Swarm agents, and Truth Beacon interconnect.

**Decision.** In this home base, **Phase One** and **Phase Two** follow the handoff and the 90-day plan (source verification, then Accessible Sanctuary / Integrity Swarm / Truth Beacon interconnect). The original proposal’s Phase I–V numbering is historical and is cited as “proposal Phase I,” etc., when it is meant. These labels are not a ranking of people or of research divisions.

**Consequences.** Readers of the original proposal need this mapping. It is repeated in the README and phase documents so the proposal is not silently rewritten.

---

## ADR-0004 — Scheduling Phase Two against the 90-day evidence gate

- **Date:** 2026-12-04
- **Status:** proposed / pending owner approval

**Context.** The handoff mandate says to operationalize Phase Two (Accessible Sanctuary prototype + Monstrum Integrity Swarm agents + Truth Beacon interconnect). The 90-day plan’s Week 13 decision rule says: do not expand to swarms, the language layer, or infrastructure until a measured result justifies it. Recursive self-spawning swarms are explicitly out of scope for the 90 days and are parked in `FUTURE.md`.

**Decision (proposed default).** Write a Phase Two **skeleton** now so the mandate, success criteria, and interconnect questions are not lost. Do not start building the Accessible Sanctuary prototype, recursive swarm spawning, or a new Integrity Swarm product until the owner either (a) accepts a Week 13 go/no-go based on RQ1, or (b) explicitly directs earlier parallel work. Draft schemas and interface stubs may still be designed now, because the 90-day experiment itself needs provenance records, finding records, and a Verify path.

**Consequences.** This is the decision that most needs the owner’s confirmation. If the owner wants Phase Two construction in parallel with RQ1, this ADR should be revised before substantial prototype work begins.

---

## ADR-0005 — No new specialist agents yet

- **Date:** 2026-12-04
- **Status:** proposed / pending owner approval

**Context.** The owner authorized the lead agent (sanctuaryscarz) to designate agents as necessary. Existing teammates already cover the live TruthBeacon app (TruthBeacon Maintainer) and the Monstrum Twin / OpenTwin personal digital clone (Scarzfrmavitarz).

**Decision.** Create **no new specialist agents** at v0.1.0. The lead maintains this home base, the draft schemas and interfaces, and the Phase One protocol. Existing teammates are not retasked. Future roles, and why they are not created now, are listed in the v0.1.0 report to the owner (and summarized below).

**Proposed future roles (not created; triggers only):**

- **Experiment engineer** — implement the Retriever / Verifier / Cross-checker pipeline, PROV export, and CodeCarbon metering when Week 3 coding starts, if the lead cannot also write and run that pipeline. This is not the TruthBeacon Maintainer’s job (different codebase; scientific protocol rather than the live local-first ledger). It is not Scarzfrmavitarz’s job (Monstrum Twin is a privacy-first personal clone, not a claim-verification bench).
- **Accessible Sanctuary prototype builder** — only if the owner directs Phase Two construction before or besides the Week 13 gate (handoff mandate item 2 and the first success criterion). Distinct from TruthBeacon’s claim console and from Twin’s chat UI.

**Consequences.** Fewer moving parts until the owner reviews the roster. Software “agents” in the 90-day plan (Retriever, Verifier, Cross-checker) remain **code roles in the experiment**, not new chat agents.

---

## ADR-0006 — Draft schemas align with, but do not claim to be, W3C PROV-O

- **Date:** 2026-12-04
- **Status:** proposed / pending owner approval

**Context.** The 90-day plan requires each run to be exported as a W3C PROV-O graph (JSON-LD or Turtle), with a target that ≥95% of verdicts have a complete, schema-valid PROV chain. JSON Schema drafts are also needed now for source identity, custody, verification, epistemic class, consent, and environmental accounting.

**Decision.** Publish JSON Schema drafts (`schemas/provenance.schema.json`, `schemas/finding-record.schema.json`) that can be mapped to PROV-O Entity–Activity–Agent later. An optional `prov_export` field is reserved. Completeness of a PROV-O mapping is **not** claimed at v0.1.0.

**Consequences.** A later ADR will be needed once a concrete JSON-LD or Turtle exporter exists and is validated.
