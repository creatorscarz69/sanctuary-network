# The Sanctuary Network
## Accountable, Energy-Measured Multi-Agent Verification of Knowledge Claims
*Two-page research summary for academic reviewers · Richard Paul Shover II (writing as Boris Scarz Sanctuary Wolf), Independent Researcher, The Sanctuary Network · Pre-prototype, December 2026 · Draft for feedback*

### 1. The problem
Large language models now summarize history and science for millions of people, but they routinely attach claims to the wrong sources, invent citations, and present contested interpretations as settled. Users usually cannot see where a claim came from, whether independent systems agree, or what it cost in energy to produce. There is no widely used, open method that (a) checks a claim against its primary source, (b) records the chain of evidence in a standard provenance format, and (c) reports the compute and energy spent doing so.

### 2. First research question (falsifiable)
**RQ1. On a bounded corpus with human-annotated gold labels, does a pipeline in which 2–3 different language models independently check each other's source attributions identify correct sources and flag unsupported or contradicted claims more accurately than the best single model, and at what energy cost per claim?**

- **H1:** Cross-model verification improves contradiction-detection F1 by at least 5 percentage points over the best single model.
- **H0:** The difference is under 5 points, or the gain disappears once energy per claim is accounted for. Either result is publishable and shapes the next step.
- **Corpus (proposed):** a public scientific claim-verification benchmark with gold labels (e.g., SciFact, Wadden et al., 2020), plus a small hand-annotated set (about 100 claims) drawn from public-domain historical primary sources, so the method is tested on both science and history.

### 3. What exists today, and what does not
| Status | Item |
|---|---|
| **Exists (concept)** | This architecture; related author concepts (Monstrum Integrity Swarm / OpenTwin, TruthBeacon). |
| **Not yet built** | Any working prototype, dataset, benchmark result, or infrastructure. No performance or environmental claims are made yet. |
| **Built in the next 90 days** | An open-source prototype for RQ1, a public repository, a short preprint, and a reviewer feedback form (see the 90-day plan). |

### 4. Approach (minimum viable experiment)
1. **Agents:** a *retriever* (finds candidate sources), a *verifier* (labels each claim as supported, contradicted, or not enough evidence, and cites the passage), and a *cross-checker* (a different model that audits the verifier). Models are open-weight where possible (for example, models from different families run locally) so results can be reproduced.
2. **Provenance:** every claim, source, agent action, and verdict is recorded as a W3C PROV graph (Entity–Activity–Agent), so anyone can audit how a conclusion was reached and re-run it.
3. **Measurement:** energy is metered per run with open tools (e.g., CodeCarbon) and reported next to accuracy.
4. **Baselines:** each single model alone; majority vote; and the cross-checked pipeline.

### 5. Evaluation metrics
- **Provenance accuracy:** share of claims linked to the correct source passage (gold-label match).
- **Contradiction detection:** precision, recall, and F1 for "contradicted" and "not enough evidence" labels.
- **Calibration:** whether stated confidence matches observed accuracy (expected calibration error).
- **Inter-model agreement:** Cohen's/Fleiss' kappa, and an analysis of cases where the models disagree.
- **Provenance completeness:** share of verdicts with a full, valid PROV chain.
- **Efficiency:** energy (Wh) and tokens per verified claim; wall-clock time; estimated CO₂e.
- **Infrastructure (later phases only):** PUE and WUE if and when dedicated hardware is used. These are reported only from measured data.

### 6. Long-term vision (staged, conditional on evidence)
The broader proposal imagines a federated research network: agent swarms that can create specialized sub-swarms, a "living language" layer that tracks how terms change in meaning, federated knowledge graphs that institutions contribute to without giving up control of their data, and computing infrastructure held to measured environmental standards. **Each layer is a separate research question and is attempted only if the previous one shows measurable value.** A dedicated data center is considered only if measured technical, environmental, and economic evidence justifies one.

### 7. Established science versus hypothesis
- **Established and used now:** claim verification as an NLP task (e.g., FEVER, SciFact); the W3C PROV provenance standard; multi-agent LLM methods; energy metering for ML; PUE and WUE as data-center efficiency metrics.
- **Open research questions:** whether recursive self-spawning agent swarms improve accuracy or only add cost; whether automated "conceptual gap detection" in language can be validated.
- **Future directions (speculative; not part of the current work):** links between bioelectric signaling, neuroplasticity, and AI systems. Bioelectric signaling in tissue development and regeneration, and neuroplasticity, are active and established fields of biology. However, any form of bioelectric "communication" between biological and artificial intelligence is a hypothesis with no evidence yet. It is listed only as a topic for future discussion with domain experts.

### 8. What collaborators would concretely do
- **NLP / IR researchers:** critique the RQ1 design, suggest baselines and benchmarks, co-author the preprint.
- **Knowledge-graph / provenance specialists:** review the PROV data model and query design.
- **Historians and digital humanists:** help select and annotate the historical claim set; judge the quality of the provenance.
- **Green computing researchers:** review the energy-measurement protocol.
- **Ethicists and epistemologists:** stress-test how "contested" and "unsupported" are defined, and advise on governance.
- **Students:** run the evaluation, reproduce results, or extend it to a new corpus (possible capstone or thesis projects).
- **Time asked:** a 30-minute review, the feedback form, or optional co-authorship. Every contribution is credited using the CRediT contributor taxonomy.

### 9. Governance basics
Code under Apache-2.0; documentation and data under CC BY 4.0 where source licenses permit. Corpus A (SciFact) keeps its upstream licenses, documented in [`data/DATA_CARD.md`](data/DATA_CARD.md). Only public, properly licensed corpora are used. No personal data is collected beyond what reviewers choose to give on the feedback form. All contributions are attributed. Results are published openly, including negative ones.

### 10. The invitation
I am not asking anyone to agree with the full vision. I am asking for help testing its first, smallest claim honestly. If cross-model verification with transparent provenance does not beat a single model at a reasonable energy cost, we will publish that and change course. Contact: scarzfrmgod@gmail.com · https://github.com/creatorscarz69/sanctuary-network.
