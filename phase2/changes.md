# Phase Two changes (and why)

| # | Change | Why | Where |
|---|---|---|---|
| 1 | Prototype is local-only: data stays in the browser | Charter 1 and 4: nothing leaves the device unless the participant chooses, and there is no approved server-side retention design yet | prototype/, ADR-P2-0001 |
| 2 | Questions are stored as "question cards", not finding records | The provenance schema requires at least one source, so a bare question cannot validly be a finding | ARCHITECTURE §2.4, OWNER_REVIEW_NEEDED #6 |
| 3 | Example findings are invented (a harbor lamp, a ferry timetable) and labeled | To avoid presenting any real claim as investigated, and to avoid inventing facts about existing systems | examples/ |
| 4 | Imports to Truth Beacon always arrive `unresolved` | `CERTAIN` is a local label, not verification. Sanctuary verdicts must not read as Truth Beacon labels, or the reverse | ARCHITECTURE §4 |
| 5 | Integrity Swarm kept as design only | It exists only as a concept in the proposal. The 90-day plan gates swarm expansion on a measured result | ARCHITECTURE §3 |
| 6 | Seer rewards left as a stub | The owner defined the concept but no amounts or mechanics | SEER_REWARDS_DESIGN_STUB.md |
| 7 | Promotions on the Home page only | PROMOTION_POLICY: never inside findings, never an interruption on a Seer's path | prototype/static/app.js |

| 8 | Seer rewards v0.1 is no-cost recognition only; paid rewards wait on funding, legal review, and license gates | Owner: the store is the present income priority; commit no money; no Seer paywalls | SEER_REWARDS_DESIGN_STUB.md, ADR-P2-0003 |
| 9 | Matrix stage names left TBD; prototype acknowledgements record actions, not stages or ranks | No stage names exist in the repo or handoff; charter: difference is density, not rank | prototype, SEER_REWARDS_DESIGN_STUB.md |
| 10 | Book promo at Home and at the end of each prototype-flow stage, never inside findings | Owner chose A & B, 2026-12-06 | PROMOTION_POLICY.md, ADR-P2-0002, app.js |
| 11 | Promo dismissal remembered only if saving is on | Matches "nothing is kept unless you say so" | app.js |
| 12 | Agent-run accessibility audit now; real-user and real screen-reader testing still pending | Owner: use an agent when one is free | ACCESSIBILITY_REPORT.md |
