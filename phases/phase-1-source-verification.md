# Phase One: Cross-model source verification — draft experiment protocol

**Status:** draft, proposed / pending owner approval (2026-12-04, America/New_York).  
**Version:** 0.1.0, aligned with [PREREGISTRATION.md](../PREREGISTRATION.md) (v0.1 draft) and [sanctuary-network-90-day-plan.md](../sanctuary-network-90-day-plan.md). If this document and the pre-registration ever conflict on hypotheses, metrics, or the analysis plan, the pre-registration wins.

This is an operational protocol for the first experiment. It does not replace the pre-registration or the 90-day plan, and it does not start outreach, publication of results, or redistribution of any corpus.

Suggested window (from the 90-day plan; dates are relative and may shift): Monday 2026-12-07 to Sunday 2027-03-07.

---

## 1. Hypothesis and question

**RQ1.** On a bounded corpus with human-annotated gold labels, does a pipeline in which 2–3 different language models independently check each other's source attributions identify correct sources and flag unsupported or contradicted claims more accurately than the best single model, and at what energy cost per claim?

**H1.** The cross-checked pipeline improves contradiction-detection macro-F1 on Corpus A by at least 5 points over the best single model, with a 95% bootstrap confidence interval that excludes 0.

**H0.** The improvement is under 5 points or its confidence interval includes 0.

The 90-day plan's wording of H1 uses "contradiction-detection F1" and "≥5 points"; the pre-registration specifies **macro-F1** over SUPPORTS / REFUTES / NOT ENOUGH INFO on Corpus A, and a 5-point improvement on contradiction-detection macro-F1. Both documents are cited here. **Open question for the owner:** confirm that the confirmatory metric is macro-F1 on Corpus A as written in the pre-registration, including how "contradiction-detection" is computed if it is narrower than all three labels.

**Secondary (exploratory, not confirmatory):** the same comparison on Corpus B; energy per verified claim for each condition; inter-model error correlation.

A negative result will be published. The Week 13 decision rule in the 90-day plan and the pre-registration stands: if H1 is not supported, publish, analyse why, and test at most one revised hypothesis; do not expand to swarms, the language layer, or infrastructure without a measured result.

---

## 2. What counts as a source and a finding

### Source

A **source** is a concrete, retrievable work against which a claim is checked: an abstract, article, or public-domain primary text, with identity, a retrieval time, and a hash of the bytes (or canonicalized text) actually used. In Phase One:

- **Corpus A:** the passages provided by the chosen benchmark (SciFact, Wadden et al., 2020 — scientific claims paired with abstracts labeled SUPPORTS / REFUTES / not enough info). The benchmark's own pairing of claim to abstract is the source inventory for that corpus. Official licenses, checked 2026-12-04: claims and evidence annotations **CC BY 4.0**; abstracts **ODC-By 1.0**; upstream code **Apache-2.0**. See [data/DATA_CARD.md](../data/DATA_CARD.md). Redistribute only with the required attribution. The Hugging Face `cc-by-nc-2.0` tag is not treated as authoritative.
- **Corpus B:** public-domain primary sources (the 90-day plan gives Library of Congress digital collections or Internet Archive texts as examples). Two annotators; agreement reported; disagreements adjudicated; ambiguous items labeled `contested` and analysed separately.

A URL alone is not a complete source record until it has been retrieved, identified, and hashed (see [schemas/provenance.schema.json](../schemas/provenance.schema.json) and [interfaces/observe.md](../interfaces/observe.md)). A fingerprint match shows integrity of the text, not that the claim is true.

### Finding

A **finding** is one claim under examination, recorded as a finding record: the claim text, an `epistemic_class` (`empirical_measurement` or `speculation_or_interpretation` — a hard required field), a verdict, a link to provenance, plus contradictions, gaps, remaining uncertainty, minority views, and consent state ([schemas/finding-record.schema.json](../schemas/finding-record.schema.json)).

A finding is not a declaration of truth. Gold labels are human annotations used for scoring; models under test must not be given the test-split gold labels.

---

## 3. Sampling plan

| Element | Plan (from the 90-day plan / pre-registration) | Still open |
|---|---|---|
| Corpus A | SciFact's official dev set, 300 claims (ADR-0017). Dev/test split and random seed recorded in the pre-registration **before** the test split is used. Licenses: [data/DATA_CARD.md](../data/DATA_CARD.md). | Done 2026-12-06: seed and split hash recorded in the locked pre-registration; 300 claims confirmed. |
| Corpus B | About 100 historical claims, newly hand-annotated against public-domain primary sources. Annotation guide in Week 6; first 50 claims that week; 100 finished by Week 8. | Source collection, annotator recruitment, and the annotation guide do not exist yet. |
| Splits | Only the dev split is used while building. The test split is run once after the code is frozen (tag `v0.1-frozen`). | Exact split procedure to be committed with the seed. |
| Models | Owner-selected trio (2026-12-04, ADR-0007): Retriever/Verifier **Qwen2.5-72B-Instruct** (Alibaba Qwen); Cross-checker **Mistral Large 3 (2512)** (Mistral AI; replaces the retired Mistral-Large-Instruct-2411, ADR-0018); single-model baseline **Llama-3.3-70B-Instruct** (Meta Llama). Run through hosted APIs (DeepInfra for Qwen and Llama in FP8; Mistral API), not yet funded; see PREREGISTRATION.md section 9. Prompts fixed and version-controlled; 3 seeds per condition. Licenses: [data/MODEL_LICENSES.md](../data/MODEL_LICENSES.md). | Quantization: FP8 on DeepInfra (accepted deviation D3); funding open (O1); seed recorded in PREREGISTRATION.md. |
| Conditions | (1) each single model as verifier; (2) majority vote; (3) Retriever → Verifier → Cross-checker pipeline, with the cross-checker from a different model family. | Pipeline details below; no code yet. |

Out of scope for these 90 days: recursive self-spawning swarms, the living-language layer, the bioelectric/biological research line, federated multi-institution nodes, and hardware or data-center work.

---

## 4. Verification procedure and proportional tiers

Verification is **proportional**: not every claim is run through the most expensive path as a matter of course. In this experiment the tier is assigned by condition, so that single-model, majority, and cross-checked pipelines can be compared fairly.

| Tier | Name | What happens | Typical use in RQ1 |
|---|---|---|---|
| 0 | `intake` | Claim and sources are recorded, hashed, and stored as a finding with status `not_started` or `in_progress`. No model verdict. | All items, first. Comparable in spirit to an unresolved ledger entry, **without** borrowing Truth Beacon's local labels. |
| 1 | `single_model` | One model, acting as Verifier, labels the claim `supports`, `refutes`, or `not_enough_info` (or `error`) and cites the passage it used. | Condition (1); also the baseline in Weeks 4–5. |
| 2 | `majority_vote` | Independent Verifier outputs from the participating models are aggregated by majority. Ties or split votes are recorded; they may be labeled `contested` rather than forced. | Condition (2). |
| 3 | `cross_checked` | Retriever finds or confirms candidate sources; Verifier labels and cites; a **different model family** audits the verifier (source attribution and label). Disagreement is kept as minority views, not erased. | Condition (3); the H1 pipeline. |

Software roles (Retriever, Verifier, Cross-checker) are **code roles**, not new chat agents (ADR-0005). Prompts stay under version control. Environmental accounting runs at every tier that uses compute.

No tier may write a Truth Beacon `PROBABLE` or `CERTAIN` label as if it were an experiment verdict (see §6).

---

## 5. Metrics

From the pre-registration and the two-page summary. Primary and confirmatory metrics must not be changed after the test split is used, except by a dated pre-registration change-log entry.

- **Primary / confirmatory:** macro-F1 over SUPPORTS / REFUTES / NOT ENOUGH INFO on Corpus A, with the H1 threshold of at least 5 points over the best single model and a 95% bootstrap CI (10,000-sample bootstrap over claims) that excludes 0. See the open wording question in §1.
- Precision and recall per label.
- **Provenance accuracy:** share of claims linked to the correct source passage (gold-label match).
- **Provenance completeness:** share of verdicts with a complete, schema-valid PROV chain (target ≥95%). At v0.1.0 the JSON Schemas exist; the PROV-O exporter does not. Until it does, report schema-valid provenance records and treat PROV-O completeness as not yet measurable.
- **Calibration:** expected calibration error where model confidence is available.
- **Inter-model agreement:** Cohen's or Fleiss' kappa, plus error correlation (exploratory).
- **Time-to-verify:** wall-clock time per claim and per condition (the 90-day plan already logs duration).
- **Energy:** kWh and estimated CO₂e per verified claim, for every condition, with method recorded.
- **Error types:** a hand-examined taxonomy of at least 30 errors (pre-registration §6). Suggested starting classes (revisable on the dev split only): wrong source, missed contradiction, hallucinated citation, over-confident `supports`, over-confident `refutes`, spurious `not_enough_info`, retrieval failure, schema/provenance failure, other. Final labels should come from the examined errors, not from this list alone.

Every condition is reported, whether or not H1 is supported.

---

## 6. How Monstrum Truth Beacon and the Integrity Swarm plug in

Only what is actually known is stated as fact. The rest is marked assumption or TBD.

### Truth Beacon (observed)

Monstrum Truth Beacon is a running, local-first claim ledger (public repositories: `creatorscarz69/monstrum-truth-beacon` and the earlier `creatorscarz69/truthbeacon`). Relevant, documented behavior:

- Claims are SHA-256 fingerprinted; new claims start as `UNRESOLVED`.
- The in-app SWARM function is **local attestation**, not a peer network and not an AI verifier. Two local rounds can yield `PROBABLE`, four can yield `CERTAIN`. Documentation states that `CERTAIN` is a local confidence label, **never independent verification**.
- Export formats include JSON backups, CSV, RSS, and a JSON Feed 1.1 of non-demo `CERTAIN` claims, with a `_truthbeacon` extension block (status, hash, rounds, sources).

**Phase One plug-in (proposed, not implemented):** use the same hash algorithm (SHA-256) and keep an optional `truthbeacon_interop` field on finding records. Do **not** map `supports` / `refutes` / `not_enough_info` onto `certain` / `probable` / `unresolved`. A possible later path is to offer an export of findings as new `UNRESOLVED` ledger entries, with provenance attached, for a human to review — TBD, and not required to answer RQ1.

### Monstrum Integrity Swarm

The original proposal presents the Integrity Swarm as an existing *concept* that division A would extend. The two-page summary lists it under "exists (concept)" and states that a working prototype, dataset, or benchmark result is not yet built. The Integrity Swarm is **not** the Truth Beacon SWARM tab.

**Phase One plug-in (assumption / TBD):** the experiment's Retriever, Verifier, and Cross-checker are a *narrow, non-recursive* trial of cross-model checking that could later inform an Integrity Swarm, if evidence supports it. They are not that swarm, and they must not be described as such in a preprint. Recursive spawning stays in `FUTURE.md`.

---

## 7. Environmental accounting method

Required from day one (charter non-negotiable 7; 90-day plan energy row).

- Meter each condition with [CodeCarbon](https://codecarbon.io/) or a similar tool, as the 90-day plan already specifies. Record method name, version, hardware description, duration, energy (kWh), and estimated CO₂e.
- If metering fails, set `measured` to `false` and leave quantities null or clearly estimated. Do not report zero as if the run were free.
- Figures are hardware-dependent estimates. The 90-day plan also points at ML.ENERGY and the Hugging Face AI Energy Score as related references; using them is optional and not claimed here.
- PUE and WUE apply only if dedicated hardware is used in a later phase; they are not Phase One metrics.
- Every provenance record has an `environmental_accounting` object ([schemas/provenance.schema.json](../schemas/provenance.schema.json)).

Week 3 of the 90-day plan: install metering and run a smoke test on 10 claims per model.

---

## 8. Consent and opt-out

- Phase One uses only public or openly licensed corpora, plus volunteer annotation of public-domain texts and an optional reviewer feedback form (naming is opt-in; responses stored privately and deleted on request — 90-day plan, governance basics).
- Annotators and reviewers are current human participants: `human_data_involved` is true for their contributions; `opt_out_available` must be true; informed consent is recorded before their data is kept.
- The 90-day plan notes that volunteer annotation is not, on its face, human-subjects research about those volunteers, and that if a university-affiliated collaborator joins, their IRB should be asked about the reviewer survey.
- Withdrawal: a participant can opt out; their identifiers are removed on request; already-published aggregate results cannot always be un-computed, which must be stated at consent time.
- No diagnostic authority over annotators, reviewers, or anyone discussed in historical sources.
- This protocol does not authorize outreach. Personalized review requests in Week 7 are to be sent only by the owner, or with a later explicit approval of the exact recipients and text.

---

## 9. Risks

The 90-day plan's risk table is adopted rather than rewritten. In summary: scope creep (mitigated by pre-registration and `FUTURE.md`); correlated model errors (a legitimate finding; report correlation); benchmark contamination of SciFact (Corpus B is NOT a clean low-contamination check; its texts are famous and probably memorised); limited compute (small quantized models, ~300 claims); low reviewer response; annotator disagreement (guidelines, adjudication, kappa, `contested`); speculative content leaking into claims (keep it out of the preprint's main claims); license problems (public-domain or confirmed open licenses only); over-claiming (confidence intervals, negative results, outside review).

Additional protocol risks:

- Treating Truth Beacon local labels as independent verification.
- Describing this experiment as the Monstrum Integrity Swarm.
- Shipping a PROV completeness metric before a PROV-O exporter exists (report the gap).

---

## 10. Open questions for Boris

As of v0.4.0 (2026-12-06) the consolidated, current list is [OWNER_REVIEW_NEEDED.md](../OWNER_REVIEW_NEEDED.md). The infrastructure is described in [docs/PHASE_ONE_INFRASTRUCTURE.md](../docs/PHASE_ONE_INFRASTRUCTURE.md).


1. ~~Byline~~ Resolved 2026-12-06 (ADR-0015): Richard Paul Shover II (writing as Boris Scarz Sanctuary Wolf), Independent Researcher, The Sanctuary Network. Contact email: scarzfrmgod@gmail.com.
2. ~~Quantization and access~~ Decided 2026-12-06 (ADR-0018, ADR-0019): hosted APIs, FP8 Qwen and Llama on DeepInfra accepted as a documented deviation; cross-checker Mistral Large 3 2512; funding still open.
3. ~~Metric~~ Confirmed 2026-12-06 (ADR-0019): macro-F1 over supports, refutes and NEI on Corpus A; contested = NEI.
4. ~~OSF or commit only?~~ Resolved 2026-12-06 (ADR-0017): the GitHub commit hash is the timestamp, with a Zenodo deposit. Original question: should we register the pre-registration on OSF in Week 1, or only commit it here? Seed and split hash are now recorded.
5. Should Phase Two construction (Accessible Sanctuary prototype and Integrity Swarm agents) wait for the Week 13 evidence gate, as the 90-day plan says, or start in parallel, as the handoff mandate can be read to require? See [phase-2-accessible-sanctuary.md](phase-2-accessible-sanctuary.md) and ADR-0004.
6. If a fuller handoff exists (`Sanctuary_Network_Handoff_Specification.md` or a standalone `DISTRIBUTABLE_PROMPT.md`), can it be added to the workspace? Those files were not found.
7. Please note the SciFact license finding in [data/DATA_CARD.md](../data/DATA_CARD.md): the official GitHub `LICENSE.md` is CC BY 4.0 / ODC-By 1.0 / Apache-2.0 for code, not the Hugging Face `cc-by-nc-2.0` tag. Also note that Mistral-Large-Instruct-2411 is under the Mistral AI Research License (research / non-commercial unless a separate commercial license is obtained), which interacts with any later Seer monetary-rewards design.

Items 1, 2, and 5 most affect whether Week 1 can be closed on schedule.
