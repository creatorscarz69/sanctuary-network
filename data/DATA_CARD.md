# Data card: Corpus A (SciFact)

**Status:** verified against primary sources on 2026-12-04 (America/New_York).  
**Card maintained for The Sanctuary Network by:** Richard Paul Shover II (writing as Boris Scarz Sanctuary Wolf), Independent Researcher, The Sanctuary Network. (SciFact itself is by Wadden et al., 2020; see the attribution below.)  
**Corpus:** Phase One Corpus A, a fixed subset of about 300 claims from SciFact (exact subset, split, and `[SEED TBD]` still to be recorded in [PREREGISTRATION.md](../PREREGISTRATION.md)).  
**This repository does not yet redistribute SciFact files.** When a subset is added, it must carry the attribution below and the asset-specific licenses in this card.

---

## Official licenses (authoritative source)

The dataset authors’ license file is:

- https://github.com/allenai/scifact/blob/master/LICENSE.md  
- Raw copy fetched 2026-12-04: https://raw.githubusercontent.com/allenai/scifact/master/LICENSE.md

That file splits the assets. **Code and data are not under a single license.**

| Asset | Path in the upstream repo | License | Official license text |
|---|---|---|---|
| Claims and evidence annotations | `claims_*.jsonl` | **CC BY 4.0** (Creative Commons Attribution 4.0 International) | https://creativecommons.org/licenses/by/4.0/ |
| Corpus abstracts | `corpus.jsonl`, from Semantic Scholar [S2ORC](https://github.com/allenai/s2orc) | **ODC-By 1.0** (Open Data Commons Attribution License 1.0) | https://opendatacommons.org/licenses/by/1-0/ |
| Repository code | the `allenai/scifact` codebase | **Apache License 2.0** | https://www.apache.org/licenses/LICENSE-2.0 |

CC BY 4.0 and ODC-By 1.0 both require attribution. ODC-By 1.0’s own text states that the rights granted include commercial use and do not exclude any field of endeavour (plain-language and legal text: https://opendatacommons.org/licenses/by/1-0/). CC BY 4.0 likewise permits commercial use, provided attribution and the other license terms are met. **Neither official data license is a non-commercial (NC) license.**

The upstream README (https://github.com/allenai/scifact/blob/master/README.md) points to the same repository for data and code and does not state a different data license.

---

## Hugging Face metadata discrepancy (not treated as authoritative)

The Hugging Face dataset card for `allenai/scifact` currently lists `license: cc-by-nc-2.0` in its YAML front matter:

- https://huggingface.co/datasets/allenai/scifact  
- Front matter also visible at https://huggingface.co/datasets/allenai/scifact/blob/main/README.md

The **same card’s “Licensing Information” section** does not quote CC BY-NC 2.0. It points to the GitHub file: https://github.com/allenai/scifact/blob/master/LICENSE.md

This project therefore treats **GitHub `LICENSE.md` as authoritative**. The Hugging Face `cc-by-nc-2.0` tag is recorded here as an inconsistency, not as a second license that replaces the official file. A note given to the owner that Corpus A is “CC BY-NC 2.0, non-commercial only” is **not confirmed** by the official `LICENSE.md`. If Allen AI later changes `LICENSE.md`, this card must be updated from that file.

---

## Paper and data statement

- Paper: David Wadden, Shanchuan Lin, Kyle Lo, Lucy Lu Wang, Madeleine van Zuylen, Arman Cohan, and Hannaneh Hajishirzi. “Fact or Fiction: Verifying Scientific Claims.” *Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing (EMNLP)*, 2020, pp. 7534–7550. https://aclanthology.org/2020.emnlp-main.609 — DOI: 10.18653/v1/2020.emnlp-main.609 — arXiv: https://arxiv.org/abs/2004.14974
- The paper states that data and code are publicly available at https://github.com/allenai/scifact. A review of the paper text on 2026-12-04 did not find a separate formal data-statement license that differs from the repository `LICENSE.md`.

### Required attribution / citation

Use the authors’ citation (from the official repository README / ACL Anthology):

```bibtex
@inproceedings{wadden-etal-2020-fact,
    title = "Fact or Fiction: Verifying Scientific Claims",
    author = "Wadden, David  and
      Lin, Shanchuan  and
      Lo, Kyle  and
      Wang, Lucy Lu  and
      van Zuylen, Madeleine  and
      Cohan, Arman  and
      Hajishirzi, Hannaneh",
    booktitle = "Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing (EMNLP)",
    month = nov,
    year = "2020",
    address = "Online",
    publisher = "Association for Computational Linguistics",
    url = "https://aclanthology.org/2020.emnlp-main.609",
    doi = "10.18653/v1/2020.emnlp-main.609",
    pages = "7534--7550",
}
```

Also retain attribution required by CC BY 4.0 and ODC-By 1.0 when redistributing or adapting those assets.

---

## Implications for this project

- **Research use and redistribution of a SciFact subset** (with attribution, and without removing existing license notices) is consistent with the official CC BY 4.0 / ODC-By 1.0 terms. Do not flatten the three upstream licenses into a single “Apache-2.0 dataset” or a single “CC BY-NC 2.0 dataset.” This project’s own code remains Apache-2.0; documentation we write remains intended for CC BY 4.0; **Corpus A keeps its upstream licenses**.
- **Commercial use of the SciFact claims and abstracts**, including derived annotations, is not forbidden by the official data licenses, provided attribution and the other license terms are met. That is a different question from model licenses (see [MODEL_LICENSES.md](MODEL_LICENSES.md)).
- **Promotional spots** for the owner's manuscripts (ADR-0011, [docs/PROMOTION_POLICY.md](../docs/PROMOTION_POLICY.md)) must never appear inside this experiment or its outputs, as a conservative rule while the Hugging Face `cc-by-nc-2.0` tag remains inconsistent with the official `LICENSE.md`.
- **Seer rewards and revenue.** A later Seer monetary-rewards program would be a commercial activity. It is **not** blocked by SciFact’s official data licenses, but it **is** in tension with the Phase One cross-checker, which is under the Mistral AI Research License (research / non-commercial use only, unless a separate commercial license is obtained). Any revenue must also obey the owner rule of **no Seer paywalls**: Seers never pay to enter, progress, or receive rewards or aid; revenue must come from elsewhere. See [phases/phase-2-accessible-sanctuary.md](../phases/phase-2-accessible-sanctuary.md) and [CHARTER.md](../CHARTER.md).
- Test-set labels are not public in the official release; official test evaluation is through the SciFact leaderboard. The 90-day plan’s fixed subset must respect that (do not invent or scrape hidden test labels).
