# Corpus B (historical claims): templates only

**Status: BLOCKED, owner-review-needed** (see [OWNER_REVIEW_NEEDED.md](../../OWNER_REVIEW_NEEDED.md)).

The execution prompt calls for an **owner-curated list of about 100 historical claims**, each mapped to a public-domain primary source. That list is not on this computer. No claims have been invented, collected, or annotated. Annotation (90-day plan Weeks 6–8) cannot start until the owner supplies the list or approves a sourcing procedure.

What is here (all empty, header row only):

| File | Purpose |
|---|---|
| `annotation_template.csv` | One row per claim–source pair: `claim_id`, `claim_text`, `source_id`, `source_text`, `support_type`, `annotator_notes` |
| `gold_labels_annotator_1.csv`, `gold_labels_annotator_2.csv` | Blank gold-label sheets, one per annotator, same columns (two annotators, PREREGISTRATION.md §3) |
| `adjudication.csv` | Disagreement resolution; ambiguous items are labelled `contested` and analysed separately |

`support_type` values (from the execution prompt): `supports`, `contradicts`, `unclear`. Mapping to the experiment's verdict vocabulary is proposed as `supports`→`supports`, `contradicts`→`refutes`, `unclear`→`not_enough_info`, with `contested` reserved for adjudication. That mapping is **proposed**, not yet owner-approved.

Rules carried from the charter and the Phase One protocol: public-domain or openly licensed sources only, with the license recorded per source; annotators give informed consent and can opt out; no diagnostic claims about annotators or about people in the historical sources; annotator naming is opt-in.
