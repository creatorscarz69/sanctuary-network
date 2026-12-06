# Corpus B (historical claims): templates only

**Status: DRAFT candidate list for owner review (not approved).** See [OWNER_REVIEW_NEEDED.md](../../OWNER_REVIEW_NEEDED.md), Q7.

## Candidate list (added 2026-12-06)
`CANDIDATES_FOR_OWNER_REVIEW.csv` has **74 candidate claims** about what nine public-domain American historical texts say (Mayflower Compact, Declaration of Independence, Common Sense, Constitution, Federalist Papers, Bill of Rights, Gettysburg Address, Emancipation Proclamation, Lincoln's Second Inaugural, all from Project Gutenberg). The first line is a `#` banner: DRAFT - NOT APPROVED. `gold_label` is blank on purpose. `proposed_support_type` is the drafter's proposal: 46 supports, 15 contradicts, 13 unclear. How each row was checked:
- `supports` / `contradicts`: the quoted excerpt in `source_excerpt_verbatim` was found word for word in the text fetched on 2026-12-06 (SHA-256 of the fetched text is recorded). For `contradicts` the excerpt is the passage that states the opposite.
- `unclear`: the source is silent. The terms listed in `terms_checked_absent` were searched for and are not in the text. Silence is proved only for those terms, so the owner should still read these.
- Built by `scripts/build_corpus_b_candidates.py` from `scripts/corpus_b_candidates_data.py`; the build stops if a quote or absence check fails. The fetched texts are in gitignored `data/external/corpus_b_sources/`.

Known weaknesses the owner should weigh: (1) these documents are famous and almost certainly memorised by the models, so they are a weak test of a "less contaminated" corpus; (2) all are American texts (1620-1865), a narrow slice of history; (3) the label mix is skewed to supports. Annotators (two, PREREGISTRATION section 3) must still label independently; the proposed types are not gold labels. Project Gutenberg's transcription licence terms are noted per row; the underlying works are public domain.

## Templates

The execution prompt calls for an **owner-curated list of about 100 historical claims**, each mapped to a public-domain primary source. The owner's own list is not on this computer, so a candidate list was drafted for review (above). Nothing is annotated. Annotation (90-day plan Weeks 6–8) cannot start until the owner approves, edits or replaces the candidates.

The template files below are empty (header row only):

| File | Purpose |
|---|---|
| `annotation_template.csv` | One row per claim–source pair: `claim_id`, `claim_text`, `source_id`, `source_text`, `support_type`, `annotator_notes` |
| `gold_labels_annotator_1.csv`, `gold_labels_annotator_2.csv` | Blank gold-label sheets, one per annotator, same columns (two annotators, PREREGISTRATION.md §3) |
| `adjudication.csv` | Disagreement resolution; ambiguous items are labelled `contested` and analysed separately |

`support_type` values (from the execution prompt): `supports`, `contradicts`, `unclear`. Mapping to the experiment's verdict vocabulary is proposed as `supports`→`supports`, `contradicts`→`refutes`, `unclear`→`not_enough_info`, with `contested` reserved for adjudication. That mapping is **proposed**, not yet owner-approved.

Rules carried from the charter and the Phase One protocol: public-domain or openly licensed sources only, with the license recorded per source; annotators give informed consent and can opt out; no diagnostic claims about annotators or about people in the historical sources; annotator naming is opt-in.
