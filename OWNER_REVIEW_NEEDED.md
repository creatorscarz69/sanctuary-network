# Owner review needed

**Label:** `owner-review-needed`  
**Opened:** 2026-12-06 (America/New_York), during the Phase One execution prompt v1.0 (ADR-0016).  
**Why this file exists:** the execution prompt says that when something is blocked, an issue labelled "owner-review-needed" is filed, that subsection halts, and the rest continues. Opening a GitHub issue is public and needs the owner's approval, so the issue lives here as a file. Nothing below has been assumed; each suggested default is only a suggestion until the owner says yes.

Resolved since the earlier list: **byline** (ADR-0015, accepted 2026-12-06).

---

## What is blocked right now

| Subsection | Blocked by | State |
|---|---|---|
| C6 model access check, latency test, cost estimate | Q2 | Halted. `reports/model_access_log.csv` has BLOCKED rows. |
| C7 quantized weights or API rate limits/batching; one test inference per model | Q2, Q3, Q4 | Halted. `sanctuary_p1/adapters/live.py` refuses to run while access is TBD. |
| E12 live inference in the dry run | Q2–Q4 | Halted. The dry run uses MOCK adapters only. |
| A: locking PREREGISTRATION.md, tag `preregistration-v1.0`, archive upload | Q5 | Seed and split hash generated as **PROPOSED**; PREREGISTRATION.md left **unlocked**; no tag; no upload. |
| B: Corpus B (about 100 historical claims) | Q7 | Templates and blank gold-label sheets only. No claims collected or annotated. |

## Questions for the owner

**Q1. Phase Two start week.** You chose "Phase Two starts in parallel at Week ___" (ADR-0014). Which week of the 90-day plan, and in a sentence, why in parallel?

**Q2. How the three models run.** Your own GPU, a hosted API, or free/academic credits? If an API: which provider(s), and what spending cap? Fact from this computer: 8 CPU threads, 15.6 GiB RAM, no GPU, so it cannot run 70B-class models itself. The 90-day plan budgets $0–$300.
*Suggested default:* a hosted API that serves all three exact models, with a hard cap you set.

**Q3. Quantization.** *Suggested default:* if hosted, record whatever precision the provider serves and do not change it mid-study. If local, use one 4-bit quantization for all three, recorded by exact file hash.

**Q4. Fallback if a model is unavailable.** *Suggested default:* the same model from a second provider. If that fails too, halt and report. Do not substitute a different model family, because that would change the pre-registered trio (ADR-0007).

**Q5. Seed, split hash and timestamp.**
- Confirm the proposed seed in `data/PROPOSED_SEED.txt` (SHA-256 of the seed: `5f2b74244621f48112810fde7b05e2016f55d7326aa90dac529e4aa6044159b8`) or ask for a new one.
- Confirm the proposed split `data/scifact_split.json` (SHA-256: `b3bb8716e469cca91df4107491aed0bdc9aae06768ad19a6f9dfaf086fcc255d`).
- Timestamp: register on OSF, or use the GitHub commit hash? *Suggested default:* the commit hash. A commit is only a public timestamp once it is pushed, and pushing needs your approval.
- Zenodo or another archive: upload, yes or no? Nothing has been uploaded.
Once you confirm, the values go into PREREGISTRATION.md and it is marked LOCKED and tagged `preregistration-v1.0`.

**Q6. Feedback form platform.** Google Forms or Tally (both listed in the 90-day plan), or something else?

**Q7. Corpus B claim list.** The execution prompt says Corpus B is your curated list of about 100 historical claims, each tied to a public-domain primary source. It isn't on this computer. Please send it, or approve a way to build one (for example, from Library of Congress or Internet Archive texts) and who annotates.

**Q8. Corpus A sampling (proposed, needs your yes).** The pre-registration says "fixed subset of ~300 claims" with a dev/test split but no procedure. Proposed: 300 claims drawn from SciFact's labelled train and dev claims, stratified by label, then 100 dev / 200 test, all ordered by the seed. SciFact's own test labels are not public, so they can't be used. *Alternative:* use SciFact's official 300-claim dev set as the whole subset.

**Q9. Disagreement handling (proposed).** C2 three-way split → `contested`. C3 cross-checker disagrees → `contested`, with both views kept. The pre-registration scores macro-F1 over three labels and doesn't say how `contested` is scored. Options: count it as wrong, count it as NOT ENOUGH INFO, or report it separately. This sits with the open metric-wording question in the Phase One protocol, §10 Q3.

**Q10. Energy country.** CodeCarbon needs the country where inference hardware runs. The placeholder is `USA`. Please confirm or correct once Q2 is decided.

**Q11. Execution prompt in the public repo?** `handoff/PHASE_ONE_EXECUTION_PROMPT.md` is gitignored for now, like the other agent handoff notes (ADR-0002). Should it be public?

**Q12. Push.** All Phase One work is committed **locally only**. Push to `creatorscarz69/sanctuary-network`: yes or no?

## Conflicts between the execution prompt and the charter, pre-registration or ADRs

These were resolved in favour of the charter or pre-registration and are logged in ADR-0016:

1. **C1 runs every model, not just Llama.** The prompt's C1 is Llama-3.3-70B only. PREREGISTRATION §4 says "each single model as verifier". All three run, and Llama is flagged as the designated baseline.
2. **No train split.** The prompt asks for train/dev/test. The pre-registration specifies dev/test, and nothing is trained. `train` is an empty list with a note.
3. **No lock, no tag, no "complete".** The prompt's final commit message ("Phase One infrastructure complete — ready for Week 1 execution") and the tags `preregistration-v1.0` and `infrastructure-v1.0` would claim things that are not true yet (live inference blocked, pre-registration unlocked). The commit uses an accurate message and no tags were made.
4. **"Week 0".** The 90-day plan has no Week 0. A pre-Week-1 row was added and marked **partial**, not complete.
5. **Schema file names.** The prompt names `provenance.json`, `finding_record.json` and `exchange_envelope.json`. The existing schemas (`schemas/*.schema.json`, ADR-0006/0012) were kept and validated as JSON Schema 2020-12. They were not renamed.
6. **Temperature 0 vs "3 seeds per condition".** Both are kept. At temperature 0, repeat seeds may give identical outputs on many backends. That will be reported, not hidden.
