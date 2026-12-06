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

**Placeholders remaining after later 2026-12-04 owner updates (see ADR-0007 through ADR-0011):** owner surname, quantization, hardware or API access, and pre-registration seed and split-file hash. Values are not invented. Contact email, the model trio, SciFact license verification, Seer rewards / no Seer paywalls, and the promotion policy were filled or decided in those later ADRs.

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

---

## ADR-0007 — Phase One model trio

- **Date:** 2026-12-04
- **Status:** accepted by the owner

**Context.** The pre-registration required 2–3 models from different families. The owner selected the trio.

**Decision.**

| Role | Model | Family | Hugging Face |
|---|---|---|---|
| Retriever / Verifier | Qwen2.5-72B-Instruct | Alibaba Qwen | https://huggingface.co/Qwen/Qwen2.5-72B-Instruct |
| Cross-checker | Mistral-Large-Instruct-2411 (Mistral-Large-2, 2411) | Mistral AI | https://huggingface.co/mistralai/Mistral-Large-Instruct-2411 |
| Single-model baseline | Llama-3.3-70B-Instruct | Meta Llama | https://huggingface.co/meta-llama/Llama-3.3-70B-Instruct |

Quantization, hardware or API access, and the experiment random seed remain **[QUANTIZATION TBD]**, **[HARDWARE / API ACCESS TBD]**, and **[SEED TBD]**. License notes, checked against primary sources the same day, are in [data/MODEL_LICENSES.md](data/MODEL_LICENSES.md). In particular, Mistral-Large-Instruct-2411 is under the Mistral AI Research License (research / non-commercial use unless a separate commercial license is obtained).

**Consequences.** The pre-registration model slots are filled. A commercial Seer-rewards or app-revenue design must not rely on commercial use of the Mistral research-licensed model or its outputs.

---

## ADR-0008 — SciFact (Corpus A) licenses, verified

- **Date:** 2026-12-04
- **Status:** accepted as a verification finding (primary sources checked 2026-12-04)

**Context.** Earlier notes disagreed: one said SciFact was CC BY-NC 2.0 (non-commercial); another pointed at Apache-2.0. The 90-day plan and v0.1.0 documents left the license unconfirmed.

**Decision.** Treat the dataset authors’ GitHub file as authoritative: https://github.com/allenai/scifact/blob/master/LICENSE.md (fetched 2026-12-04).

- Claims and evidence annotations (`claims_*.jsonl`): **CC BY 4.0**
- Corpus abstracts (`corpus.jsonl`, from S2ORC): **ODC-By 1.0** (permits commercial use with attribution)
- Upstream repository code: **Apache License 2.0**

The Hugging Face dataset card for `allenai/scifact` lists `license: cc-by-nc-2.0` in YAML, but its own “Licensing Information” section links to the GitHub `LICENSE.md`. The `cc-by-nc-2.0` tag is recorded as an inconsistency, not as a replacement for the official file. The paper (Wadden et al., EMNLP 2020) states that data and code are publicly available at that repository and does not state a conflicting formal data-statement license.

The finding is documented in [data/DATA_CARD.md](data/DATA_CARD.md). This project’s code stays Apache-2.0; Corpus A keeps its upstream licenses. Required attribution is the Wadden et al. 2020 EMNLP citation.

**Consequences.** Official data licenses do not, on their face, forbid commercial use with attribution. Because of the Hugging Face metadata discrepancy, promotional spots and other commercial surfaces are still kept out of the research experiment and its outputs (ADR-0011). The tighter commercial constraint in Phase One is the Mistral research license (ADR-0007), not SciFact’s official `LICENSE.md`.

---

## ADR-0009 — Public contact email

- **Date:** 2026-12-04
- **Status:** accepted by the owner

**Context.** The Code of Conduct, README, and related documents needed a contact address. The owner supplied one and asked that it be used, including as the CoC enforcement contact.

**Decision.** Use **scarzfrmgod@gmail.com** everywhere a contact email was reserved. The academic surname remains **[OWNER SURNAME TBD]**.

**Consequences.** The address is in the public repository and will attract unsolicited mail.

---

## ADR-0010 — Seer rewards program and no Seer paywalls

- **Date:** 2026-12-04
- **Status:** accepted by the owner

**Context.** The owner corrected planning language: the program is the **Seer rewards program**, not “witness” rewards. Seers are perceptual outliers moving through the self-help matrix, earning monetary rewards and community aid options, graduated as they progress. The owner also directed: **no Seer paywalls**. A workspace search found no “witness rewards” text in the existing Sanctuary Network documents (only in later planning notes).

**Decision.** Add the Seer rewards program to the Phase Two document as an owner-defined concept, without inventing amounts or mechanics. Add “No Seer paywalls” as charter non-negotiable 9: Seers never pay to enter, to progress through the self-help matrix, or to receive rewards or community aid; any revenue must come from elsewhere. Access, progress, and aid must not be gated behind payment, premiums, or subscriptions.

**Consequences.** Monetary rewards are compatible with the charter only if they are not funded by charging Seers and only if model-license limits (especially MRL-0.1 on the Phase One cross-checker) are respected. ADR-0011 is one permitted revenue path that does not charge Seers.

---

## ADR-0011 — Occasional promotional spots for the owner's manuscripts

- **Date:** 2026-12-04
- **Status:** accepted by the owner

**Context.** The owner asked whether *The Garden of Eve*, *A Scar Upon Creation*, and later Eternal Scars Saga books could be promoted occasionally, in the manner of a clearly labeled commercial, with purchases via Gumroad rather than in-app checkout. The owner said this would apply to “both tiers” (original message: “both tears”). The owner later provided the two Gumroad links, which were checked against the live listing pages on 2026-12-04.

**Decision.** Adopt the policy in [docs/PROMOTION_POLICY.md](docs/PROMOTION_POLICY.md):

- Occasional, clearly labeled promotional spots for *The Garden of Eve*, *A Scar Upon Creation*, and future Eternal Scars Saga books.
- They may appear in **both tiers**, read here as the **free and paid levels of the app** (not as Phase One and Phase Two). That reading is recorded because it was not spelled out further. It does not authorize a Seer paywall: paid app levels, if any, must not be required for Seer entry, matrix progress, rewards, or aid.
- They are never shown inside the research experiment or its outputs. A conservative rule is used because SciFact’s official licenses allow commercial use with attribution, but Hugging Face currently tags the dataset CC BY-NC 2.0.
- They never gate or interrupt Seer progress, rewards, or aid.
- They are skippable or dismissible and are never targeted using Seer data.
- Purchases go through **external Gumroad links only**; there is no in-app checkout. Links (checked 2026-12-04): *The Garden of Eve* (listing title “Garden of Eve”) https://wolfscar5.gumroad.com/l/etogb ; *A Scar Upon Creation* (listing title “A Scar Upon Creation... 33 degrees of Cipher”) https://wolfscar5.gumroad.com/l/clhamu .

**Consequences.** Optional book purchases are a form of “revenue from elsewhere” under ADR-0010. Implementation of the spots still waits on Phase Two surfaces; the purchase URLs are now recorded.

---

## ADR-0012 — Sanctuary-side interface for the MOS Sanctuary connector

- **Date:** 2026-12-04
- **Status:** proposed / pending owner approval

**Context.** A separate owner app, the Manifestation Operating System (MOS), is specified as a local-first Flutter / Riverpod / Drift application with a 72-agent advisory council, a journal, goal tracking, a resonance score, an experiment log, and an Integration Gateway that includes a Sanctuary connector. The MOS architecture names a generic `ExternalNode` (`connect`, `disconnect`, `send`, `receive`). Specs used: `/workspace/manifestation-os-specs/` (`01-architecture.md`, `02-folder-structure.txt`, `03-riverpod-state.md`, `04-drift-repository.md`). The MOS starter at `/workspace/manifestation-os` includes an in-memory `SanctuaryConnector` (`lib/features/integrations/connectors/sanctuary_connector.dart`) that extends `StubNode`, implements `ExternalNode`, performs no network I/O, and assumes no protocol. `receive()` is already a `Stream<NodeMessage>` (`Map<String, Object?>`). The owner asked (via the Boris agent) that Sanctuary define its side of this interface. ADR-0004 already allows draft schemas and interface stubs to be designed now; it does not authorize starting Phase Two construction.

**Decision.** Publish a proposed Sanctuary-side stub, [interfaces/mos-connector.md](interfaces/mos-connector.md), and a transport-agnostic envelope schema, [schemas/exchange-envelope.schema.json](schemas/exchange-envelope.schema.json), that:

- Map MOS `connect` / `disconnect` to Interconnect (handshake, capabilities, teardown) and dispatch `send` / `receive` to Observe, Exchange, or Verify by envelope type. Spawn is not offered; requests for it are refused.
- Require an envelope with `id`, `type`, schema version, compact provenance, consent scope, timestamps, SHA-256 content hash, and environmental accounting.
- Default to nothing leaving the MOS device without explicit per-item consent; journal entries are private by default.
- Treat resonance scores and council outputs as self-reflection only: if ever sent, they are `speculation_or_interpretation`, never diagnostic or ranking signals, and never Verify sources.
- Require opt-out, consent revocation, and a `delete.request` that propagates to copies Sanctuary holds.
- Leave transport, authentication, encryption in transit, retry schedules, and a live Verify endpoint as TBD. Do not invent a running Sanctuary or MOS network service.

**Consequences.** A MOS connector stub can be written to match the envelope and the Dart sketch without waiting for a live Sanctuary server. No Phase Two prototype is started by this ADR. Findings exchanged later must still preserve uncertainty, minority views, consent, and environmental accounting. Implementation of a transport or a queue in either codebase is a later, separately approved step.

## ADR-0013 — MOS is a Seer-facing surface; no paywalls in MOS

**Status.** Accepted by owner, 2026-12-06 (America/New_York).

**Decision.** The Manifestation Operating System (MOS) is a Seer-facing Sanctuary surface. Charter constraint 9 (no Seer paywalls) binds the MOS UI and features as well as the connector: no Seer may be required to pay for entry, matrix progress, the council, the journal, goals, the experiment log, findings, rewards, or community aid. Promotional spots, if any, follow docs/PROMOTION_POLICY.md.

## ADR-0014 — Owner name and Phase Two runs in parallel

**Status.** Accepted by owner, 2026-12-06 (America/New_York), through the owner placeholder resolution form, signed Richard Paul Shover II.

**Decision.**
1. Owner name for authorship: **Richard Paul Shover II**. It replaces `[OWNER SURNAME TBD]` in the root LICENSE, PREREGISTRATION, README, CONTRIBUTORS and two-page summary. The full byline format was later confirmed by the owner in ADR-0015 (2026-12-06). The originals in `repo-starter/` stay unchanged as an archive.
2. Phase Two **starts in parallel** with the 90-day plan instead of waiting for the Week 13 go/no-go. This supersedes ADR-0004's default of waiting. **Amended 2026-12-06 (ADR-0017):** the start week is not fixed. In the owner's words: "That was a draft we don't have to stick to it completely so is each app evolves will just keep it moving progressively and still trying to make the deadline." Phase Two progresses in parallel while the overall 90-day deadline (2027-03-07) is held. The Week 13 result is an evaluation checkpoint, not a start gate. `[PHASE TWO START WEEK TBD]` is closed as "no fixed week".

**Still open from the form:** ~~byline format~~ (ADR-0015), ~~quantization, fallback, random seed, split hash, OSF vs commit hash, feedback platform~~ (ADR-0017); hardware/API access for each of the three models remains open (no funds; ADR-0017, ADR-0018).

## ADR-0015 — Confirmed byline (legal name and pen name)

- **Date:** 2026-12-06
- **Status:** Accepted by owner, 2026-12-06 (America/New_York), relayed through the owner's Boris agent in the owner's exact words.

**Context.** ADR-0014 recorded the owner name Richard Paul Shover II and left the full byline format open. The owner then sent a draft byline using the pen name only, which conflicted with ADR-0014, and was asked which to use.

**Decision.** The byline is **Richard Paul Shover II (writing as Boris Scarz Sanctuary Wolf)**, affiliation **Independent Researcher, The Sanctuary Network**. Legal name: Richard Paul Shover II. Declared pen name: Boris Scarz Sanctuary Wolf. Applied in the root PREREGISTRATION.md, README.md, CONTRIBUTORS.md, LICENSE (copyright line `Copyright 2026 Richard Paul Shover II (writing as Boris Scarz Sanctuary Wolf)`), data/DATA_CARD.md, sanctuary-network-two-page-summary.md, and the Phase One protocol. The contact email scarzfrmgod@gmail.com appears only where a contact is needed (README contact, CODE_OF_CONDUCT, the PREREGISTRATION contact line, and the summary). `repo-starter/` stays unchanged as an archive.

**Consequences.** The byline is no longer an open owner question. ORCID or other identifiers were not supplied and are not invented.

## ADR-0016 — Phase One infrastructure with mock adapters; proposed seed and split

- **Date:** 2026-12-06
- **Status:** proposed / pending owner approval. Carries out the owner-approved *Phase One Agent Execution Prompt v1.0* (2026-12-06) as far as the open owner decisions allow.

**Context.** The execution prompt asks for pre-registration finalization (A), Corpus A/B preparation (B), model access, quantization and CodeCarbon (C), condition runners, schemas and a PROV-O exporter (D), a dry run and reproducibility (E), and docs (F). The owner has not yet decided how the models run, the quantization, the fallback, the seed and timestamp route, the feedback platform, or the Corpus B claim list. The prompt's own rule says: halt only the blocked subsection, label it owner-review-needed, and continue. The owner also directed "progressive movement": roll into the next unblocked subsection without waiting.

**Decision.**
1. **A.** Generate a master seed with `openssl rand -hex 32` into `data/PROPOSED_SEED.txt` with its SHA-256, and build the split and its hash. Both are marked PROPOSED. PREREGISTRATION.md keeps `[SEED TBD]` / `[SPLIT FILE HASH TBD]`, is **not** locked, and no `preregistration-v1.0` tag or archive upload is made.
2. **B.** Download Corpus A from the official SciFact release (tarball hash recorded) into gitignored `data/external/`. Re-check the upstream `LICENSE.md` (unchanged: CC BY 4.0 claims, ODC-By 1.0 abstracts, Apache-2.0 code). Commit only claim IDs, procedure, and hashes. Proposed sampling: 300 claims from labelled train+dev, stratified by label, 100 dev / 200 test. Corpus B gets templates and blank gold-label sheets only (blocked on the owner's list).
3. **C.** C6–C7 halted with BLOCKED rows in `reports/model_access_log.csv`. C8 done: CodeCarbon offline tracker around every call group, configured in `config/energy_logger.yaml`.
4. **D.** Runners for C1/C2/C3, the records builder, JSON Schema 2020-12 validation of the existing schemas, and a PROV-O Turtle exporter, all running through **mock** adapters that are deterministic and labelled as mock everywhere. A `live` adapter exists only to refuse with `OwnerReviewNeeded`.
5. **E.** 5-claim-per-condition dev dry run (mock). The split was rebuilt identically in separate processes, the dry-run prompt/response/verdict digest is identical across runs, temperature is 0, `requirements-lock.txt` comes from `pip freeze`, and pytest passes. `scripts/reproduce.sh` mirrors `make reproduce`, because this box has no `make`.
6. **F.** OWNER_REVIEW_NEEDED.md, docs/PHASE_ONE_INFRASTRUCTURE.md, reports/week0-infrastructure-complete.md, and this ADR.

**Conflicts with the execution prompt, resolved in favour of the charter, the pre-registration, or truthfulness.** C1 runs all three single models (PREREGISTRATION §4), not only Llama. There is no train split (the pre-registration says dev/test). No LOCKED status, no tags, and no "infrastructure complete" commit message, because live inference and the lock are still blocked. "Week 0" is recorded as a partial pre-Week-1 row. The existing schema file names are kept. Details are in OWNER_REVIEW_NEEDED.md.

**Consequences.** Week 1 can start on pre-registration confirmation and the feedback form as soon as the owner answers Q5/Q6. Model work (Week 3) needs Q2–Q4. Switching from mock to live is an adapter change, not a rewrite. Mock outputs must never be scored or reported.

## ADR-0017 — Owner answers to the open Phase One questions (2026-12-06)

- **Date:** 2026-12-06
- **Status:** Accepted by owner, 2026-12-06 (America/New_York), in the owner's own words relayed by the Boris agent. Items marked *(drafter's choice)* were not decided by the owner.

**Decisions.**
1. **Phase Two start week:** none fixed; progresses in parallel while the 90-day deadline is held (see ADR-0014 amendment).
2. **Model access:** undecided. Owner: "I'm not sure on what to do there get me prices cuz I have to get some money together I'm broke right now". Stay on mock adapters; spend nothing; open no paid account; lowest-cost path, free tiers acceptable. There is no free path for these three models (docs/PROVIDER_CHECKS.md). Hardware country is pending a provider (US for DeepInfra, EU for Mistral).
3. **Suggested defaults adopted ("Use all the suggested defaults"):** quantization = full precision via API; fallback = the same model from another provider, otherwise stop and report, never a different family; timestamp = the GitHub commit hash instead of OSF; `contested` verdicts scored as NOT ENOUGH INFO; `handoff/PHASE_ONE_EXECUTION_PROMPT.md` stays private. Note: "full precision" is not offered by the cheapest hosts (FP8), see ADR-0018.
4. **Corpus A = SciFact's official dev set** (`claims_dev.jsonl`, 300 claims: 112 NEI / 124 SUPPORTS / 64 REFUTES). The custom 300-claim sample from train+dev is replaced. *(Drafter's choice, documented:)* the pre-registration needs a build/held-out division, so the 300 claims are split 100 `dev` / 200 `test`, stratified by label, ordered by the seed. 100 keeps prompt tuning and dry runs small and leaves 200 untouched claims for the one confirmatory run. Split file SHA-256 `7281c4c3f6aa48ae118fd37636d2be3a02427624571d842b19fb00b989cd978e`.
5. **Seed confirmed:** the seed from the earlier proposal is the pre-registration seed (`data/SEED.txt`; SHA-256 of the seed `5f2b74244621f48112810fde7b05e2016f55d7326aa90dac529e4aa6044159b8`). The seed itself is published in PREREGISTRATION.md because the split must be reproducible. It is not a secret.
6. **Pre-registration NOT locked.** The seed and split hash are filled in, but locking now would misstate the design: the named cross-checker is retired (ADR-0018), "full precision via API" cannot be honoured for two of the three models, and hosted-API energy cannot be measured by CodeCarbon. It is kept as version 1.0-rc with section 9 listing the deviations, and is to be locked after the owner decides D1-D3. No tag was made.
7. **Feedback platform = GitHub Discussions** (enabled on the repository; see CHANGELOG 0.5.0). Discussions are public, so the earlier promise that feedback is stored privately is replaced by a notice and an email alternative.
8. **Corpus B:** the owner asked for a draft candidate list. `data/corpus_b/CANDIDATES_FOR_OWNER_REVIEW.csv` holds 74 candidates, each with a verbatim excerpt (or a checked absence) from a fetched public-domain text. DRAFT - NOT APPROVED; gold labels blank.
9. **Zenodo:** upload of the pre-registration approved. No Zenodo token exists on the box and no account was created, so a package and step-by-step instructions were prepared in `/workspace/sanctuary-network-archives/zenodo/` and nothing was uploaded.
10. **GitHub push:** approved for github.com/creatorscarz69/sanctuary-network.

**Consequences.** Week 1 can proceed once D1-D3 are decided. Everything else in Phase One still runs on mocks.

## ADR-0018 — Pre-registration deviation: the cross-checker model is retired

- **Date:** 2026-12-06
- **Status:** **Accepted by owner, 2026-12-06 (America/New_York, 5:52 AM)**, relayed by the Boris agent: "Mistral Large 3 2512 (not Medium 3.5)". Written first as a proposal; the text below is unchanged except where marked.

**Context.** ADR-0007 fixed the cross-checker as Mistral-Large-Instruct-2411. Checked against Mistral's models overview on 2026-12-06: `mistral-large-2411` was deprecated 2026-02-27 and retired 2026-05-31 (named alternative: Mistral Medium 3.5). OpenRouter's model list has no such model. Mistral Large 3 (2512) is deprecated since 2026-10-31 and retires 2027-04-30; Mistral says to use Mistral Large 4. The owner's fallback rule forbids a different family. Evidence and prices: docs/PROVIDER_CHECKS.md.

**Decision (proposed).** Log the retirement as pre-registration deviation D1, with the same-family substitute **Mistral Large 3 2512** proposed as the default (Apache-2.0 weights, $0.50/$1.50 per 1M tokens, live until 2027-04-30, which covers the window ending 2027-03-07), and **Mistral Large 4** as the alternative (current, $0.70/$2.10 on OpenRouter, licence unverified). Also record: FP8 hosting and the Turbo Llama variant (D3); no remote-GPU energy measurement from CodeCarbon (D4); temperature 0 not bit-deterministic across hosts. The substitute changes the cross-checker's licence from research-only (MRL-0.1) to Apache-2.0, which removes the commercial-use tension noted in data/MODEL_LICENSES.md for that model only. Nothing is bought; mocks stay.

**Owner's decision.** Large 3 2512 chosen (not Medium 3.5, not Large 4). Its retirement on 2027-04-30 is a recorded risk, with the fallback rule: same model from another provider, else stop and report. FP8 Llama and Qwen on DeepInfra accepted as a documented deviation (ADR-0019).

**Consequences.** (Before the decision:) The pre-registration cannot be locked until the owner picks a substitute. Estimated full-run cost about $0.8 to $4.2 for 400 claims, budget $5 (scripts/estimate_cost.py). H1 is tested against a different cross-checker than first planned, which must be stated in the preprint.

## ADR-0019 — Lock of PREREGISTRATION.md v1.0 and the remaining operational decisions

- **Date:** 2026-12-06
- **Status:** Accepted by owner for items 1-5, in his words relayed by the Boris agent at 5:52 AM (America/New_York). The lock (item 6) is the executor's application of those answers and the lock rule; it is a release action, not a new decision by the owner.

**Decisions.**
1. **FP8 accepted** for Qwen2.5-72B-Instruct and Llama-3.3-70B-Instruct (DeepInfra Turbo variant) as a documented deviation from "full precision via API" (PREREGISTRATION D3).
2. **Energy** for remote calls = estimate from token counts, labelled as an estimate (D4). Implemented as `sanctuary_p1/energy.py: estimate_hosted` with empty coefficients in `config/energy_logger.yaml`; no coefficient is invented, so until sourced values are committed the result is "not measured", never zero.
3. **Metric** = macro-F1 over supports, refutes and NEI; contested counts as NEI (D5, D6). H1's phrase "contradiction-detection macro-F1" is clarified to name that metric.
4. **Corpus B:** the owner reviews the 74 drafted claims as they are; no broadening to ~100. Memorisation caveat added to PREREGISTRATION (sections 3, 7), DATA_CARD and the candidates file (D7). The earlier statement that Corpus B is the "less-contaminated check" was wrong for these texts and is removed.
5. **Config:** `config/experiment.yaml` and `config/models.yaml` now use `mistral-large-2512` as the cross-checker; the 2411 entry stays as a retired record.
6. **Lock:** PREREGISTRATION.md set to version 1.0, LOCKED, tag `preregistration-v1.0`. The lock is accurate because every deviation is stated (D1-D7) and what is still open is stated as operational conditions O1-O5 (funding, exact model IDs, energy coefficients, Corpus B approval and annotation, model availability) rather than hidden. No model output exists, no live model has been called, nothing has been spent. The timestamp of record is the hash of the lock commit (`docs/PREREGISTRATION_TIMESTAMP.md`).

**Consequences.** The study cannot start until the owner funds access (O1). Any change to models, providers, precision or scoring after the lock is a dated amendment in the change log, made before the test split is run.

