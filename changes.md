# What I changed and why

The original proposal (about 290 lines) is thoughtful and honest about being pre-prototype. These changes are aimed at the specific reasons academic reviewers tend to put down an ambitious concept paper.

| # | Weakness in the original | Change made | Where |
|---|---|---|---|
| 1 | **No single problem statement.** It opens with a vision ("self-evolving knowledge and intelligence ecosystem") instead of a problem a reviewer can recognize. | Opens with one concrete problem: LLMs misattribute sources and invent citations, with no open method that checks claims, records provenance, and reports energy cost. | Summary §1 |
| 2 | **No falsifiable question.** The seven questions in §8 are broad "Can X…?" questions that no single study can settle. | Adds RQ1 with H1/H0, a numeric threshold (≥5 F1 points), a named benchmark type, and a statement that a negative result is still publishable. | Summary §2; Plan |
| 3 | **Five research divisions launched at once.** This reads as unfocused and impossible to fund. | Narrows the first 90 days to one experiment (division A only). Divisions B–E become staged, conditional layers, each gated on evidence. | Summary §6; Plan "Out of scope" |
| 4 | **Speculative biology mixed in with engineering.** Bioelectric signaling, neuroplasticity, and "other forms of information-processing intelligence" sat alongside software work. That costs credibility with CS and biology reviewers alike. | Separates *established* (bioelectric signaling in development and regeneration; neuroplasticity) from *hypothesis* (any bioelectric communication between biological and artificial intelligence). The topic moves to a labeled "Future directions (speculative)" note, kept out of the preprint's claims. | Summary §7 |
| 5 | **Grand or vague language**: "self-evolving," "fundamentally more responsible relationship," "new forms of intelligence," "new scientific disciplines," "what becomes possible." | Replaced with operational terms (retriever, verifier, cross-checker, PROV graph, Wh per claim). The author's core principle (accountability to evidence; measure consequences) is kept in the closing invitation. | Whole summary |
| 6 | **Unclear what exists.** Readers can't tell whether Monstrum, TruthBeacon, or any code is running. | Adds an explicit table: exists, not yet built, built in 90 days. Makes no performance or environmental claims before measurement. | Summary §3 |
| 7 | **No evaluation metrics for the AI work.** PUE and WUE were listed, but nothing measured truth-seeking quality. | Adds provenance accuracy, contradiction-detection precision/recall/F1, calibration, inter-model agreement, PROV completeness, and energy/tokens per claim. PUE/WUE apply only to later hardware phases. | Summary §5; Plan success criteria |
| 8 | **Vague ask to collaborators** ("intellectual participation"). | Lists concrete tasks by discipline, a time ask (30 minutes or a form), and credit through the CRediT taxonomy. | Summary §8; Feedback form Q9 |
| 9 | **No related-work anchoring.** Never mentions existing fact-verification research or provenance standards, so reviewers may assume the author doesn't know them. | Anchors the method in existing work: FEVER, SciFact, W3C PROV, CodeCarbon. The contribution is framed as combining verification, provenance, and energy reporting. | Summary §4, §7 |
| 10 | **Roadmap with no time frames or exit criteria.** | Adds a 13-week plan with weekly "done when" checks, pre-registration, a go/no-go rule in Week 13, risks and mitigations, and a $0–$300 budget. | 90-day plan |
| 11 | **Governance discussed in the abstract only.** | Concrete defaults: Apache-2.0 for code, CC BY 4.0 for data and documentation, CONTRIBUTORS/CRediT, opt-in naming, public or licensed corpora only, FAIR data cards, an IRB check if a university joins. | Summary §9; Plan governance |
| 12 | **Data-center ambition up front** (Phase V) invites skepticism about scale and cost. | Kept, but explicitly conditional ("only if measured evidence justifies"). It no longer appears in the first-phase pitch. | Summary §6 |
| 13 | **Minor structure issues:** "E. Regenerative Division" and §3 repeat the same content; long single-sentence paragraphs. | Merged into a single environmental-measurement thread. The summary uses short sections with headings. | Summary |

## What I deliberately kept
- The author's voice in the opening problem and the closing invitation ("I am not asking anyone to agree…").
- The ethical commitments: no centralized authority over knowledge, no harvesting of personal data, environmental accounting from day one.
- The long-term vision, presented as staged research rather than dropped.

## Placeholders Boris needs to fill in
- Surname, contact email, and repository URL (marked `[ ]` in the summary).
- Choice of the 2–3 specific models (depends on available hardware).
- Confirm the SciFact license and terms before redistributing any part of it.

---

## 2026-12-04 (America/New_York) — home base v0.1.0

Existing files above were not rewritten. The following were added alongside them, all marked proposed / pending owner approval:

- `CHARTER.md`, `DECISIONS.md`, `CHANGELOG.md`, and a root `README.md` (the original starter README remains in `repo-starter/`).
- Draft schemas in `schemas/` and interface stubs in `interfaces/`.
- `phases/phase-1-source-verification.md` (aligned with the 90-day plan and pre-registration) and `phases/phase-2-accessible-sanctuary.md` (skeleton only).
- Root working copies of LICENSE, PREREGISTRATION, CONTRIBUTING, CODE_OF_CONDUCT, FUTURE, and CONTRIBUTORS, with placeholders written as `[OWNER SURNAME TBD]`, `[CONTACT EMAIL TBD]`, and `[MODEL n TBD]`. The originals under `repo-starter/` are unchanged.
- `.gitignore` so outreach target lists, the internal handoff note, and generated `.docx` files stay out of the public repository.

Still missing and not invented: `Sanctuary_Network_Handoff_Specification.md` and `DISTRIBUTABLE_PROMPT.md`.

---

## 2026-12-04 (America/New_York) — v0.2.0 owner updates

Existing historical sections above were not rewritten. This batch records owner decisions and a primary-source license check:

- Contact email: `scarzfrmgod@gmail.com` (including Code of Conduct enforcement). Surname remains `[OWNER SURNAME TBD]`.
- SciFact / Corpus A: official GitHub `LICENSE.md` is CC BY 4.0 (claims/annotations), ODC-By 1.0 (abstracts), Apache-2.0 (upstream code) — not a single CC BY-NC 2.0 or Apache-2.0 data license. The Hugging Face `cc-by-nc-2.0` tag is documented as a discrepancy. See `data/DATA_CARD.md`.
- Model trio (accepted): Qwen2.5-72B-Instruct (retriever/verifier), Mistral-Large-Instruct-2411 (cross-checker), Llama-3.3-70B-Instruct (baseline). Quantization, hardware/API access, and seed remain TBD. See `data/MODEL_LICENSES.md`.
- Seer rewards program added to the Phase Two document (no “witness rewards” text was present in the existing Sanctuary Network files). **No Seer paywalls** added as charter non-negotiable 9.
- Promotion policy (`docs/PROMOTION_POLICY.md`): occasional labeled spots for *The Garden of Eve*, *A Scar Upon Creation*, and future Eternal Scars Saga books, on both free and paid app levels, never in the research experiment or its outputs, never gating Seer progress, skippable, not targeted with Seer data, Gumroad links only, now filled: *The Garden of Eve* https://wolfscar5.gumroad.com/l/etogb ; *A Scar Upon Creation* https://wolfscar5.gumroad.com/l/clhamu .

- Same day: Gumroad placeholders filled from owner-supplied URLs, checked against the live listing pages (*Garden of Eve*; *A Scar Upon Creation... 33 degrees of Cipher*).

---

## 2026-12-04 (America/New_York) — v0.3.0 MOS connector interface

Existing historical sections above were not rewritten. This batch adds a proposed Sanctuary-side interface for the separate Manifestation Operating System (MOS) app:

- `interfaces/mos-connector.md` maps MOS `ExternalNode` (`connect`, `disconnect`, `send`, `receive`) onto Observe, Exchange, Verify, and Interconnect. Spawn is refused. A Dart type sketch is included so a future MOS stub can match the envelope.
- `schemas/exchange-envelope.schema.json` defines the message envelope (id, type, schema version, provenance, consent scope, timestamps, hash, environmental accounting).
- ADR-0012 records the decision as proposed / pending owner approval.
- Hard rules restated from the charter: per-item consent (journals private by default), no diagnostic use of resonance or council outputs, delete/revocation propagation, environmental accounting on every envelope, no Seer paywalls on the connector.
- Transport, pairing, and a live Sanctuary endpoint are TBD and were not invented. The MOS starter's `SanctuaryConnector` was observed as an in-memory `StubNode` with no protocol; this repository does not modify that tree.


## 2026-12-06
- ADR-0013: owner confirmed MOS is Seer-facing; no paywalls in MOS.
- ADR-0014: owner name Richard Paul Shover II; Phase Two in parallel, start week pending.
- 2026-12-06 — ADR-0015: byline confirmed by the owner as Richard Paul Shover II (writing as Boris Scarz Sanctuary Wolf), Independent Researcher, The Sanctuary Network (legal name and declared pen name). repo-starter/ unchanged.

## 2026-12-06 (America/New_York) — v0.4.0 Phase One infrastructure (mock adapters)

- Carried out the owner-approved Phase One execution prompt v1.0 as far as open owner decisions allow (ADR-0016). Code, configs, tests, a proposed seed and split, Corpus B templates, and docs were added. Existing documents were not rewritten, except for the pointers listed in CHANGELOG 0.4.0.
- Halted and listed in `OWNER_REVIEW_NEEDED.md`: model access, quantization and fallback; live inference; the pre-registration lock; archive upload; Corpus B claims.
- Committed locally only. Not pushed, not uploaded.

## 2026-12-06 (America/New_York) — v0.5.0 owner answers and the Mistral retirement

- ADR-0017: owner answers applied (no fixed Phase Two week; mocks and no spending; suggested defaults; Corpus A = official dev set; seed confirmed; GitHub Discussions; Zenodo approved; push approved).
- ADR-0018 (proposed): Mistral-Large-Instruct-2411 retired on 2026-05-31; same-family substitute not yet chosen. The pre-registration stays unlocked (v1.0-rc) and says why.
- Corpus B draft candidate list added for the owner's review (not approved). Existing documents were edited only where the owner's answers changed them.

## 2026-12-06 (America/New_York) — v0.6.0 pre-registration locked

- Owner answered the five lock questions (5:52 AM). ADR-0018 accepted (Mistral Large 3 2512; retirement 2027-04-30 is a stated risk). ADR-0019: FP8 accepted, token-based energy estimates, macro-F1 over three labels, Corpus B reviewed as-is with a contamination caveat.
- PREREGISTRATION.md locked as v1.0 with deviations D1-D7 and open conditions O1-O5 listed; the lock-commit hash is the timestamp: `266ecd055a491ddfcbfc9840e06fd0f176a1ce4a` (docs/PREREGISTRATION_TIMESTAMP.md; tag `preregistration-v1.0`).
- A false statement was corrected: Corpus B was described as the "less-contaminated check", but its texts are famous and probably memorised.
