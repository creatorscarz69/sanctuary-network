# The Sanctuary Network: 90-Day Plan (Minimum Viable Experiment)

**Suggested window:** Monday Dec 7, 2026 to Sunday Mar 7, 2027 (13 weeks). The holiday weeks are deliberately light. Dates are relative, so shift them as needed.
**Single goal:** answer RQ1 with a public, reproducible result.
**Phase Two:** has no fixed start week (owner decision 2026-12-06, ADR-0014 as amended). It progresses in parallel with these 13 weeks while the overall 90-day deadline (Sunday Mar 7, 2027) is held. The Week 13 result is an evaluation checkpoint, not a start gate for Phase Two.

> **RQ1.** On a bounded corpus with human-annotated gold labels, does a pipeline in which 2–3 different language models independently check each other's source attributions identify correct sources and flag unsupported or contradicted claims more accurately than the best single model, and at what energy cost per claim?

**Out of scope for these 90 days:** recursive self-spawning swarms, the living-language layer, the bioelectric/biological research line, federated multi-institution nodes, and any hardware or data-center work. All of these stay in the "future directions" section of the preprint.

---

## Scope of the first experiment
| Element | Choice |
|---|---|
| Corpus A (science) | A public claim-verification benchmark with gold labels. Recommended: **SciFact** (Wadden et al., 2020): scientific claims paired with abstracts labeled SUPPORTS / REFUTES / not enough info. Use a fixed subset of about 300 claims. Licenses were checked on 2026-12-04 and are documented in `data/DATA_CARD.md` (claims/annotations CC BY 4.0; abstracts ODC-By 1.0; upstream code Apache-2.0). The Hugging Face `cc-by-nc-2.0` tag is inconsistent with the official GitHub `LICENSE.md` and is not treated as authoritative. |
| Corpus B (history) | About 100 claims hand-annotated against public-domain primary sources (e.g., Library of Congress digital collections or Internet Archive texts). Two annotators, with inter-annotator agreement reported. |
| Models | Owner-selected trio (2026-12-04): Retriever/Verifier **Qwen2.5-72B-Instruct** (Alibaba Qwen); Cross-checker **Mistral Large 3 (2512)** (Mistral AI; replaces the retired Mistral-Large-Instruct-2411, ADR-0018; retires 2027-04-30); single-model baseline **Llama-3.3-70B-Instruct** (Meta Llama). Run through hosted APIs (DeepInfra for Qwen and Llama, FP8; Mistral API), not yet funded (about $0.8 to $4.2 for the full run). Licenses: `data/MODEL_LICENSES.md` (Mistral Large 3 2512 weights are Apache-2.0). |
| Agents | Retriever → Verifier → Cross-checker (a different model), with fixed prompts kept under version control. |
| Conditions | (1) each single model; (2) majority vote; (3) cross-checked pipeline. |
| Provenance | Each run is exported as a W3C PROV-O graph (JSON-LD or Turtle). |
| Energy | CodeCarbon (or similar) logs energy, duration, and estimated CO₂e for each condition. |

## Success criteria (defined before any results)
1. **Delivery:** a public repo that reproduces every reported number with one command; a preprint posted (e.g., on arXiv or Zenodo/OSF with a DOI).
2. **Science:** RQ1 is answered either way. H1 is supported if cross-checking improves contradiction-detection F1 by ≥5 points over the best single model on Corpus A, with a 95% bootstrap confidence interval that excludes 0. Otherwise H0 is reported honestly.
3. **Provenance:** ≥95% of verdicts have a complete, schema-valid PROV chain.
4. **Measurement:** energy per verified claim is reported for every condition.
5. **Community:** ≥10 completed reviewer feedback forms; ≥3 people from relevant fields willing to keep reviewing or co-author; ≥1 external person who successfully reproduces the results.

## Weekly milestones
| Week | Dates (approx.) | Milestone | Done when |
|---|---|---|---|
| 0 (pre-Week 1, added 2026-12-06) | Dec 6 | Phase One infrastructure (execution prompt v1.0, ADR-0016): proposed seed and split, Corpus A loader and data-card check, CodeCarbon, C1–C3 runners, PROV-O exporter, tests, all with **mock** model adapters. | **Partial.** Mock dry run passes. Seed and split are confirmed and recorded. Model access (no funds), the cross-checker substitution (Mistral-Large-Instruct-2411 retired), the pre-registration lock and Corpus B approval wait on the owner (`OWNER_REVIEW_NEEDED.md`). |
| 1 | Dec 7–13 | Lock scope. Write a one-page pre-registration (RQ1, hypotheses, metrics, analysis plan). Create the public repo with LICENSE, README, CONTRIBUTING, CODE_OF_CONDUCT. | Pre-registration committed with a timestamp (optionally registered on OSF). |
| 2 | Dec 14–20 | Publish the feedback form (questions in `sanctuary-network-feedback-form-questions.md`). Post the 2-page summary in the repo. Download Corpus A and check its license. | Form link live; Corpus A loader and data card committed. |
| 3 | Dec 21–27 | *Light (holidays).* Set up local model serving; run a smoke test on 10 claims per model; install energy metering. | Smoke-test log committed. |
| 4 | Dec 28–Jan 3 | *Light (holidays).* Write the single-model baseline (verifier only) and the scoring script (precision, recall, F1, provenance accuracy). | Baseline numbers on the dev split. |
| 5 | Jan 4–10 | Build the cross-checker agent and majority vote. Export PROV-O from every run and validate it. | All 3 conditions run end-to-end on the dev split. |
| 6 | Jan 11–17 | Write the Corpus B annotation guide; recruit 1–2 volunteer annotators (e.g., history or digital humanities students); annotate the first 50 claims. | Annotation guide plus 50 labeled claims; agreement (kappa) reported. |
| 7 | Jan 18–24 | Start targeted outreach (see the outreach list). Ask about 10 people for a 30-minute review of the design, not the results. | ≥10 personalized requests sent by Boris; responses tracked in a sheet. |
| 8 | Jan 25–31 | Finish Corpus B (100 claims). Freeze prompts and code (tag v0.1). | Git tag `v0.1-frozen`. |
| 9 | Feb 1–7 | Run the full experiment on the test splits for A and B, with 3 seeds per condition. | Raw outputs plus energy logs committed. |
| 10 | Feb 8–14 | Analysis: bootstrap confidence intervals, calibration, inter-model agreement, error taxonomy (≥30 errors examined by hand). | Results notebook plus figures. |
| 11 | Feb 15–21 | Draft the preprint (6–8 pages): problem, related work, method, results, limitations, future directions (clearly marked speculative). | Full draft shared with reviewers. |
| 12 | Feb 22–28 | Revise using reviewer feedback; ask one outside person to reproduce the results from the README. | Reproduction confirmed (or the issues found are fixed). |
| 13 | Mar 1–7 | Post the preprint and tag release v1.0. Short write-up of results and next steps. Evaluate the RQ1 result as a checkpoint for the Phase Two work already in progress (not a start gate). | Preprint URL/DOI live; go/no-go note committed. |

## Phase-2 decision rule (Week 13)
- **H1 supported:** extend to a third corpus, add a provenance query interface, and apply for small grants or compute credits with real results in hand.
- **H1 not supported:** publish the negative result, analyze why (correlated model errors? retrieval failure?), and test one revised hypothesis.
- In either case, do not expand to swarms, the language layer, or infrastructure until a measured result justifies it.

## Risks and mitigations
| Risk | Mitigation |
|---|---|
| Scope creeps back toward the full vision | Pre-registration plus an explicit out-of-scope list; new ideas go into a `FUTURE.md` file. |
| Models make correlated errors, so cross-checking adds nothing | This is a legitimate finding. Use models from different families and report error correlation. |
| Benchmark contamination (models saw SciFact during training) | Note it as a limitation; Corpus B (74 drafted claims about famous American texts) is NOT a clean check, since the models have probably memorised those texts; stated in the pre-registration. |
| Not enough compute | Small open models (7–14B, quantized); subsample of about 300 claims; free or academic credits (below). |
| Low reviewer response | Ask for a 30-minute review, not collaboration; personalize each request; offer credit (CRediT). |
| Annotator disagreement on historical claims | Written guidelines, adjudication, and kappa reported; ambiguous items kept and labeled "contested". |
| Credibility harmed by speculative content | Keep the bioelectric/neuroplasticity topics out of the preprint's main claims, in the future-directions section only. |
| License or copyright problems with sources | Use only public-domain or openly licensed texts; keep a data card with the license for each source. |
| Over-claiming results | Report confidence intervals, limitations, and negative results; have an outside reviewer read before posting. |

## Budget-light options (all verified to load, Dec 3, 2026)
- **Run models locally:** Ollama, https://ollama.com/ ; models and datasets on Hugging Face, https://huggingface.co/
- **Energy metering:** CodeCarbon, https://codecarbon.io/ ; ML.ENERGY Initiative, https://ml.energy/ ; Hugging Face AI Energy Score, https://huggingface.github.io/AIEnergyScore/
- **Compute credits (eligibility varies; usually needs an academic affiliation or partner):** NSF NAIRR, https://www.nsf.gov/focus-areas/ai/nairr ; NSF ACCESS, https://access-ci.org/ ; Google TPU Research Cloud, https://sites.research.google/trc/about/ ; AWS Cloud Credit for Research, https://aws.amazon.com/government-education/research-and-technical-computing/cloud-credit-for-research/
- **Preprint and DOI:** arXiv, https://arxiv.org/ (new authors may need an endorsement) ; Zenodo, https://zenodo.org/ ; OSF, https://osf.io/
- **Feedback:** GitHub Discussions on the project repository (owner decision 2026-12-06, ADR-0017). The form questions in `sanctuary-network-feedback-form-questions.md` become a pinned discussion. No outside form tool is needed.
- **Estimated cash cost:** $0–$300 (a domain name and optional API calls for one hosted reference model). Everything else can run on free tiers or a single consumer GPU.

## Governance basics (set up in Week 1)
- **Licenses:** code under Apache-2.0 (https://www.apache.org/licenses/LICENSE-2.0); text, annotations, and documentation under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/), where upstream licenses allow.
- **Attribution:** a `CONTRIBUTORS.md` using the CRediT contributor taxonomy; preprint authorship decided under written criteria agreed before drafting.
- **Data consent:** only public or openly licensed corpora. Feedback is given in GitHub Discussions, which are public and carry the poster's GitHub name, so participants are told not to post private information and may answer privately by email instead; no personal data is published by us without explicit opt-in; private responses are deleted on request.
- **Data management:** FAIR principles (https://www.go-fair.org/fair-principles/); a data card for each corpus.
- **Risk framing:** mention the NIST AI RMF (https://www.nist.gov/itl/ai-risk-management-framework) in the limitations section.
- **Decision-making:** for now, the project lead decides after public discussion in repo issues. A lightweight steering group is formed only once ≥3 active contributors exist.
- **Human subjects:** annotation by volunteers is not human-subjects research about those volunteers. However, if any university-affiliated collaborator joins, ask whether their institution's IRB needs to review the reviewer survey.
