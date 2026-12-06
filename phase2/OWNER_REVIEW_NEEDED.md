# Owner review needed (Phase Two)

**Updated:** 2026-12-06 (America/New_York). Items here are blocked or undecided, or have been resolved and kept for the record. Nothing below was answered on the owner's behalf except where a dated owner answer is quoted.

The byline is **resolved**: "Richard Paul Shover II (writing as Boris Scarz Sanctuary Wolf), Independent Researcher, The Sanctuary Network" (owner, 2026-12-06).

## A. Resolved on 2026-12-06 (kept for the record)

| # | Item | Owner answer | What was done |
|---|---|---|---|
| 1 | Phase Two start week | No fixed start week. "That was a draft we don't have to stick to it completely so is each app evolves will just keep it moving progressively and still trying to make the deadline." | Work continues in parallel, holding the overall deadline. No week number was invented |
| 2 / 13 | Seer rewards | "Work on a structure that works best for now because the store is priority because that's my main source of income." | v0.1 no-cost recognition structure and a local opt-in acknowledgement display. Amounts, payment, matrix stage names, funding, and legal review remain TBD. See [SEER_REWARDS_DESIGN_STUB.md](SEER_REWARDS_DESIGN_STUB.md) |
| 3 / 14 | Promotion frequency and placement | "A & B": keep the Home panel and also show it at the end of each stage | Policy, ADR-P2-0002, and the prototype updated. Numeric frequency (every N visits) is still unspecified and was not invented. Dismissal is remembered only if saving is on |
| 7 | Swarm build gate | Standing directive covers this: start the Integrity Swarm build now; Week 13 is an evaluation checkpoint, not a start gate | **Build started 2026-12-06.** First local mock-only swarm in [swarm/](swarm/) ([ADR-P2-0004](adr/ADR-P2-0004-integrity-swarm-first-build.md), proposed). Live models refuse to run until model access is decided |
| 8 (questions) | Truth Beacon mapping questions | The owner allowed direct coordination. TruthBeacon Maintainer answered on 2026-12-06 ([notes](notes/truthbeacon-maintainer-answers-2026-12-06.md)) | ARCHITECTURE §4.2 to §4.5 revised to match (items 1 to 4 and conflicts (a) to (h)); §4.5 marked answered. The mapping is still **unapproved** until the owner signs off. A ledger-side guard in Truth Beacon would need the owner's approval and was not made |
| 10 / 17 | Accessibility testers | "Will use one of our agents when they're free or well assign one." Use agent-run testing now | Agent-run audit in [ACCESSIBILITY_REPORT.md](ACCESSIBILITY_REPORT.md). **Real-user and real screen-reader testing is still pending** |
| 11 (form) | Feedback platform | GitHub Discussions | The About page still also names scarzfrmgod@gmail.com for accessibility problems (already public, ADR-0009) |

## B. Still owner-pending or lead-pending

| # | Item | Why it still matters |
|---|---|---|
| 4 | Approve [ADR-P2-0001](adr/ADR-P2-0001-prototype-stack-and-scope.md), [ADR-P2-0002](adr/ADR-P2-0002-promotion-placement.md), and [ADR-P2-0003](adr/ADR-P2-0003-seer-rewards-v0.1.md). Merge into DECISIONS.md is for the lead | Formal log |
| 5 | Schema: no `consent_status` for "visited and chose not to enter" | The prototype stores nothing in that case |
| 6 | Schema: a bare question has no source, but provenance requires ≥1 source | The prototype keeps question cards that are not findings |
| 8 (approval) | Approve the revised Truth Beacon field mapping | Maintainer answers are in; owner sign-off is not |
| 9 | Environmental accounting for the prototype itself: apply CodeCarbon, or keep "not measured"? | Currently "not measured" |
| 10b | Real-user and real screen-reader testing, and whether a manual audit is wanted before any public release | Agent-run testing is not a substitute |
| 12 | Model-license boundary for any later paid rewards or revenue-bearing swarm | Phase One's cross-checker is now Mistral Large 3 2512 (Apache-2.0 weights, ADR-0018), so no model in the current config is research-only. The earlier Mistral-Large-Instruct-2411 (research license, retired) is no longer used. Hosted-API terms were not reviewed. The swarm still refuses commercial use of any model whose license says research or non-commercial. v0.1 recognition uses no model |
| 13b | Delete vs. published exports (tombstones) | Still open when a server copy exists |
| 14b | Pushing is for the Phase One worker under the owner's 2026-12-06 approval. This update is committed locally only | |
| 15 | Matrix stage **names**, number, order, and how progress is recognized without ranking people | Required before any stage badges. Not found in the repo or handoff |
| 16 | Funding, legal/tax review, and amounts if paid rewards are ever turned on | Gates G1–G6 in the rewards document. No money is committed now |

## C. Charter conflicts found

None in this update. v0.1 recognition is opt-in, non-monetary, non-ranking, and non-diagnostic. Promotions stay labeled, dismissible, external, and out of findings, consent, and the front of recognition.

## D. Integrity Swarm questions (added with the swarm build, 2026-12-06)

| # | Question |
|---|---|
| S1 | **Approve [ADR-P2-0004](adr/ADR-P2-0004-integrity-swarm-first-build.md)**, including the narrow, bounded Spawn (depth 1, at most 2 children, one fixed child kind, a child never changes the verdict). `interfaces/spawn.md` still says "do not implement in Phase One" and ADR-0004 gates Spawn on owner approval. That stub was not edited |
| S2 | **Which real models and access should the swarm use**, once Phase One's model-access question (API prices, own hardware) is answered? Phase One's cross-checker is now Mistral Large 3 2512 (Apache-2.0 weights; Mistral retires it 2027-04-30; hosted-API terms not reviewed). Until then every swarm call is a mock stand-in and nothing is verified. No money is spent |
| S3 | **Ledger-side guard for Truth Beacon JSON import** (force `unresolved` and `rounds` 0, verify hashes). It is a change to Truth Beacon, owned by the TruthBeacon Maintainer, and needs the owner's approval. Not made. Until then safety rests on the file the swarm writes |
| S4 | **Week 13 checkpoint:** should the Phase One result define pass or fail criteria for the swarm (for example, must the cross-checked tier beat single-model on the pre-registered metrics before any real-model swarm is used)? |
| S5 | The person-claim guard is a crude, cautious text screen and will refuse some harmless claims that mention a person and a health or worth word. Acceptable for now, or should it be loosened or replaced? |
