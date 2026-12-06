# Data card: Corpus A (SciFact)

**Status:** verified against primary sources on 2026-12-04 (America/New_York).  
**Card maintained for The Sanctuary Network by:** Richard Paul Shover II (writing as Boris Scarz Sanctuary Wolf), Independent Researcher, The Sanctuary Network. (SciFact itself is by Wadden et al., 2020; see the attribution below.)  
**Corpus:** Phase One Corpus A, SciFact's official dev set (300 claims; seed, split hash and division recorded in [PREREGISTRATION.md](../PREREGISTRATION.md), locked v1.0). Corpus B is described in the last section of this card.  
**This repository does not redistribute SciFact text.** Since v0.4.0 it commits only claim IDs, the split procedure, and file hashes (`data/scifact_split.json`). The SciFact files are downloaded into gitignored `data/external/`. When a subset is added, it must carry the attribution below and the asset-specific licenses in this card.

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

---

## Phase One preparation (2026-12-06, America/New_York; ADR-0016)

- **Source used:** the official release tarball named in the upstream README, https://scifact.s3-us-west-2.amazonaws.com/release/latest/data.tar.gz, downloaded 2026-12-06 05:21 (America/New_York). SHA-256 `11c621288d41ac144d29b13b0f8503b3820b7d6e8b1f6ff24dff335c196d76be`. Stored in gitignored `data/external/scifact/`. Per-file hashes are recorded in `data/scifact_split.json`.
- **License re-check:** `LICENSE.md` fetched the same minute from https://raw.githubusercontent.com/allenai/scifact/master/LICENSE.md (SHA-256 `56ee69bc639cbab8f0b2e4b67091ec5e9390aa99a1d65f0a35e4274686c9a806`). Its terms are unchanged from the 2026-12-04 check: claims CC BY 4.0, abstracts ODC-By 1.0, code Apache-2.0. Compliance: attribution is kept here and in the split file, no license notices are removed, and no SciFact text is committed.
- **Counts observed in the release:** claims_train 809 (304 NEI / 332 SUPPORT / 173 CONTRADICT at claim level), claims_dev 300 (112 / 124 / 64), claims_test 300 with no labels. No claim mixes SUPPORT and CONTRADICT evidence. corpus.jsonl has 5,183 abstracts, and every cited doc is present.
- **Subset (owner decision 2026-12-06, ADR-0017):** SciFact's **official dev set**, `claims_dev.jsonl`: all 300 claims (112 NEI / 124 supports / 64 refutes, counted from the file). The earlier custom 300-claim sample from train+dev was dropped. Our build/held-out division is 100 `dev` (38/41/21) and 200 `test` (74/83/43), stratified by label and ordered by the confirmed seed in `data/SEED.txt`; split file SHA-256 `7281c4c3f6aa48ae118fd37636d2be3a02427624571d842b19fb00b989cd978e`. These two names are ours and are not SciFact's own dev/test files. Details and rationale: `data/scifact_split.manifest.json`, PREREGISTRATION.md section 3.

## Corpus B (historical claims): draft, not approved, with a memorisation caveat

- **What exists:** `data/corpus_b/CANDIDATES_FOR_OWNER_REVIEW.csv`, 74 candidate claims (46 supports, 15 contradicts, 13 unclear, as proposed by the drafter), about nine American texts from 1620-1865 from Project Gutenberg (public-domain works; Gutenberg's transcription terms are noted per row). Each supports/contradicts claim has a verbatim excerpt checked against the fetched text; each "unclear" claim lists terms checked as absent. No claim is annotated; `gold_label` is blank. The owner is reviewing the 74 as they are and chose not to broaden to about 100 for now (2026-12-06). DRAFT - NOT APPROVED.
- **Contamination caveat (stated in PREREGISTRATION.md sections 3 and 7):** these texts (Declaration of Independence, Constitution, Bill of Rights, Gettysburg Address and similar) are among the most reproduced documents in English. The models have very likely memorised them, so Corpus B is **not** a clean low-contamination check and its results are exploratory only. The earlier plan to treat Corpus B as the less-contaminated check no longer holds.
- **Other limits:** narrow slice of history (American, 1620-1865); label mix skewed to supports; the "unclear" absence checks cover only the listed terms.
- **Licence of the claims:** drafted by this project for this study; to be released under CC BY 4.0 with the rest of the documentation once approved.

