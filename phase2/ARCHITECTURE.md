# Phase Two architecture: Accessible Sanctuary, Integrity Swarm, Truth Beacon interconnect, MOS alignment

**Status:** proposed / pending owner approval. Dates are America/New_York.
**Created:** 2026-12-06.
**Authors:** Richard Paul Shover II (writing as Boris Scarz Sanctuary Wolf), Independent Researcher, The Sanctuary Network. Drafted by the lead agent (sanctuaryscarz).
**Why this exists:** the owner's 2026-12-06 directive ("progressive movement on all phases") and ADR-0014 (Phase Two runs in parallel with Phase One; start week still owner-pending, see [OWNER_REVIEW_NEEDED.md](OWNER_REVIEW_NEEDED.md)).

## 0. What is built and what is only designed

| Part | State |
|---|---|
| Accessible Sanctuary prototype ([prototype/](prototype/)) | **Built as a small local demo.** Runs on one machine, uses invented example data, investigates nothing real. Each example page has an optional, labeled **mock** swarm run (stored output, §3.5). |
| Monstrum Integrity Swarm | **First local build, MOCK adapters only** ([swarm/](swarm/), [ADR-P2-0004](adr/ADR-P2-0004-integrity-swarm-first-build.md), proposed). Orchestrator, code roles, tiers, bounded spawn, PROV-O, validation, accounting. **No real verification exists.** Live models refuse to run. |
| Truth Beacon interconnect | **Field mapping revised after the TruthBeacon Maintainer's answers (§4), still unapproved.** A Truth Beacon JSON-import file writer exists for mock and demo output only ([swarm/tb_export.py](swarm/tb_export.py)). Nothing is sent, and Truth Beacon was not edited. |
| MOS connector alignment | **Cross-reference on paper only.** The connector itself is specified in [interfaces/mos-connector.md](../interfaces/mos-connector.md) and is not implemented. |
| Seer rewards program | **Owner-defined concept only.** Amounts and mechanics are TBD. See [SEER_REWARDS_DESIGN_STUB.md](SEER_REWARDS_DESIGN_STUB.md). |

Sources used: [CHARTER.md](../CHARTER.md), [DECISIONS.md](../DECISIONS.md) (ADR-0004, 0010–0014), [phases/phase-2-accessible-sanctuary.md](../phases/phase-2-accessible-sanctuary.md), [interfaces/](../interfaces/), [schemas/](../schemas/), [docs/PROMOTION_POLICY.md](../docs/PROMOTION_POLICY.md), the handoff text and original proposal, the Truth Beacon README at `/workspace/monstrum-truth-beacon` (read only), and the MOS specs at `/workspace/manifestation-os-specs` (read only). Two files the handoff cites (`Sanctuary_Network_Handoff_Specification.md`, `DISTRIBUTABLE_PROMPT.md`) are not on disk, so this document does not rely on them.

## 1. Design rules taken from the charter

Each rule below is a requirement the design must meet, and the last column says where it is met.

| Charter item | Rule for Phase Two | Where |
|---|---|---|
| 1 Voluntary participation, informed consent | Entry is a choice. Declining is as easy as accepting. Nothing is kept unless the person says so. | §2.2, §2.3 |
| 2 No diagnostic authority | Feedback describes a *claim and its sources*, never the person. No score, rank, label, or "worth" anywhere. | §2.4 |
| 3 Empirical vs speculative separated | `epistemic_class` is always shown and always one of two values. | §2.4 |
| 4 Agency, opt-out always available | A **Step back** button on every page. Export and delete on one page. Withdrawal is deletion. | §2.5, §2.6 |
| 5 Proportional verification | The verification tier is shown in plain words. A local confidence label is never shown as verification. | §2.4, §4 |
| 6 Transparent governance, open critique | A participant can add a disagreement note to any finding. The doc set stays open to challenge. | §2.4 |
| 7 Environmental accounting | Accounting fields are displayed on every finding and for the page itself. "Not measured" is never shown as zero. | §2.8 |
| 8 Open core access | Example findings and the About page need no sign-in. The code is Apache-2.0. | §2.2 |
| 9 No Seer paywalls | No payment, tier, upsell, or login anywhere. Book promotions are the only commercial element and follow the policy. | §2.9 |

## 2. Accessible Sanctuary prototype

### 2.1 What it is

A static single-page web app served by a read-only standard-library Python server ([ADR-P2-0001](adr/ADR-P2-0001-prototype-stack-and-scope.md)). It meets the first handoff success criterion in *form*: a person can enter voluntarily, type a question, and see what structured feedback looks like without being labeled. It does **not** investigate anything, because no Verify path is live (`verify_available` would be `false` in the MOS handshake terms).

### 2.2 Journey

```
 Home ──Enter──▶ Before you come in (consent) ──Enter──▶ Explore a question ──▶ Example answer
   │                  │  ▲                                     │                     │
   │               Not now │                                    └── My data ◀─────────┘
   ▼                  ▼  │
 About           Step back (any page) ──▶ "You have stepped back" (nothing deleted unless chosen)
```

- **Home**, **About**, and **My data** need no entry step. Core information stays open.
- **Explore** and the example answers need the person to pass through the consent page once per visit. Choosing "save nothing" is a first-class path.
- **Step back** leaves the session. It does not delete saved data and says so. Deleting is a separate, confirmed action.

### 2.3 Consent and opt-out flow

The consent page is plain language and says: nothing is kept by default; if saving is chosen it stays in this browser only; nothing is sent anywhere; export and delete are on **My data**. The "share with other apps or people" option is shown **disabled** with the reason, so the person can see it exists as a future choice and is off.

The local consent record reuses schema vocabulary so it can later map to an envelope `consent_scope` without translation:

| Local field | Schema vocabulary it aligns to |
|---|---|
| `consent_status: "informed_consent_recorded"` | `consent.consent_status` (finding/provenance) and `consent_scope.consent_status` (envelope) |
| `opt_out_available: true` | `consent.opt_out_available` |
| `purposes: ["session"]` or `["session","retain"]` | envelope `consent_scope.purposes`. `retain` appears **only** if the person chose to save |
| `share_outside_this_device: false` | no schema field. It is local only, and always false in this prototype |
| `recorded_at` | timestamp with offset |

**Gap found:** neither schema has a status for "visited and declined to enter". The prototype stores nothing in that case, which is the safest reading, but it means a declined visit is not representable. Logged as a schema question in [OWNER_REVIEW_NEEDED.md](OWNER_REVIEW_NEEDED.md).

### 2.4 Question explorer and structured feedback

**Explorer.** A labeled text area (500-character limit, stated in the hint), a plain-language error if empty or too long, and a reminder not to include private details. Submitting produces a **question card**, not a finding record. The card says "Nothing has looked into this question" and whether it was saved.

**Why a question card and not a finding record:** the provenance schema requires at least one source (`sources` has `minItems: 1`), and a finding requires a linked provenance record. A bare question has no sources, so it cannot be a schema-valid finding yet. The prototype does not fake one. Logged as a schema question.

**Structured feedback.** Each example answer renders these sections in this fixed order, each from a field of the finding record or its provenance record:

| Plain-language heading | Source field |
|---|---|
| The claim looked at | `claim_text` |
| What the sources show (+ how closely it was checked) | `verdict.status`, `verdict.tier` |
| Kind of statement | `epistemic_class` (always shown, with a one-line explanation of each class) |
| Where sources disagree | `contradictions` (empty list shown as "none recorded") |
| What is missing | `gaps` |
| What is still uncertain | `remaining_uncertainty` (required even for supports/refutes) |
| Other views that were kept | `minority_views` |
| Where this came from | provenance `sources[]` (name, SHA-256, rights note, retrieved time), `chain_of_custody` activities, verifier name. A note says a matching fingerprint means unchanged text, not true text |
| Energy and environmental cost | provenance `environmental_accounting` (§2.8) |
| Your data | `consent.human_data_involved` |
| Disagree or add a note | participant-authored, local only |

**Never shown:** any score, rank, grade, "level", comparison between people, or sentence about the participant. The headings describe the claim. The page says "This describes a claim and its sources. It says nothing about you." A unit test scans the plain-language text for words like *diagnose, worth, rank, score, outlier, seer*.

**Example data.** The four example findings are invented (a harbor lamp, a ferry timetable) so that they cannot be mistaken for real findings or real claims about anything that exists. They validate against `schemas/finding-record.schema.json` and `schemas/provenance.schema.json`. The only computed values are reproducible SHA-256 digests of the example strings. No model was run, no energy was measured, no confidence value is given. Every finding id starts with `example-`, every claim starts with `[EXAMPLE]`, and every page shows an **EXAMPLE DATA** label. They cover: supported, contested (with a kept minority view), not enough information, and an interpretation kept apart from measurement.

### 2.5 Participant control and step-back

- **Step back** is in the header of every page and is a real button reachable by keyboard.
- Stepping back ends the session in memory. Re-entering needs the consent page again, so a shared device does not stay "entered".
- Deletion needs two steps (button, then a confirmation group that receives focus) and states that it cannot be undone.

### 2.6 Data export and delete

**My data** shows the exact JSON that would be exported (`sanctuary-p2-prototype-export/0.1`: consent record, saved questions, saved notes, preferences), a **Download** button, and a **Delete everything on this device** button. The data lives only in `localStorage` under one key, so deleting removes the key and leaves nothing. If the browser blocks storage, the page says nothing can be saved.

This is deliberately simple because the prototype holds nothing server-side. When a server-side copy exists later, delete must propagate (`delete.request` / `delete.ack`, see §5), and the **tombstone** case (a record already cited in a published export) will need a plain-language explanation. That interaction is still TBD in the repo (see mos-connector.md).

### 2.7 Accessibility baseline (intent: WCAG 2.2 AA; not audited, not certified)

| Area | What is done |
|---|---|
| Structure | `lang`, one `h1` per view, landmarks (`header`, `nav`, `main`, `footer`), skip link, descriptive page titles updated on each view |
| Keyboard | Everything is a native link, button, input, or textarea. No positive `tabindex`. Focus moves to the new `h1` after each view change. Focus stays visible (3px outline, ≥3:1) |
| Names and errors | Every control has a visible `label`. Errors use `role="alert"`, `aria-invalid`, and plain text, never color alone |
| Announcements | One polite live region announces view changes and results |
| Contrast | Palette checked by a unit test: text pairs ≥4.5:1, focus and border ≥3:1 |
| Target size | Controls are at least 2.75rem tall (WCAG 2.2 SC 2.5.8 asks 24px) |
| Zoom and motion | Rem units, no zoom lock, `prefers-reduced-motion` honored, `forced-colors` handled |
| Language | Short sentences, no jargon on user-facing text. "Epistemic class" appears as "Kind of statement" |
| No time limits | Nothing times out |

**Not done and not claimed:** screen-reader testing, a manual audit, user testing with disabled people, translation, a reading-level measurement. These are next steps and are in [OWNER_REVIEW_NEEDED.md](OWNER_REVIEW_NEEDED.md).

### 2.8 Environmental accounting display

Fields come straight from the provenance schema's `environmental_accounting`: `measured`, `method`, `method_version`, `energy_kwh_estimate`, `co2e_kg_estimate`, `duration_seconds`, `hardware_description`, `notes`. Null shows as **"Not measured"**, never zero. They appear on every example answer and on About (for the page itself, from [examples/prototype-accounting.json](examples/prototype-accounting.json), which says `measured: false`). Real figures will exist only when metering runs (CodeCarbon is Phase One's method; applying it here is an open question).

### 2.9 Book promotions

Per [docs/PROMOTION_POLICY.md](../docs/PROMOTION_POLICY.md): one clearly labeled "Promotion: optional books" panel on the **Home page only**, two external Gumroad links (opening in a new tab with `noopener noreferrer sponsored`), a **Hide promotions on this device** button, no targeting (the content is static and uses no participant data), and **no promotion** on the consent page, explorer, findings, My data, rewards, or any step a person must pass through. Frequency is unspecified by the owner and left TBD, so this prototype shows the panel as a page element and does not rotate it. Tests enforce home-only placement and the exact two URLs.

### 2.10 Privacy and security of the prototype

No cookies, accounts, analytics, or outside requests. A Content-Security-Policy (`default-src 'none'`, no inline script or style) is sent. The server is read-only (POST returns 405), blocks path traversal, serves only an allow-list of data files, binds to `127.0.0.1`, and does not log client addresses. The UI is built with `textContent` only, never `innerHTML`.

## 3. Monstrum Integrity Swarm (first local build, mock only)

### 3.1 What exists

- The original proposal describes an "existing Monstrum Integrity Swarm concept" to be extended into division A: independent source verification, contradiction detection, historical reconstruction, provenance and attribution tracking, identification of missing evidence, comparative analysis across AI models, continuous evaluation of model accuracy and limitations.
- The two-page summary lists it as a concept, not a built prototype. No Integrity Swarm API or code existed before the Phase Two build in [swarm/](swarm/) (2026-12-06).
- It is **not** Truth Beacon's SWARM tab. That tab is local attestations only, "not a real peer network or an AI verifier."
- Phase One's Retriever / Verifier / Cross-checker are code roles inside one experiment. They must not be advertised as the swarm.

### 3.2 Design intent (proposal for review)

The handoff success criterion: *a claim can be investigated by the swarm and returned via Truth Beacon with provenance, contradictions, gaps, and remaining uncertainty.* The swarm is designed as a set of **narrow, independent roles** that each write to the shared records and none of which can overrule another. Role names below are proposals, not an approved roster.

| Candidate role | Job | Interface | Output |
|---|---|---|---|
| Scoper | Restate the claim, pick a verification tier proportional to the stakes, check consent and license limits first | Verify (intake) | finding at `tier: intake` |
| Observer | Retrieve sources, hash them, start custody | Observe | provenance `sources[]`, custody step |
| Verifier (one or more, different model families where possible) | Compare claim to sources independently | Verify | per-checker verdict |
| Contradiction and gap finder | Look for disagreement and missing evidence, including in the verifiers' own reasoning | Verify | `contradictions`, `gaps` |
| Dissent keeper | Make sure a minority view is recorded rather than averaged away | Exchange | `minority_views` |
| Provenance clerk | Assemble the finding and provenance records, check schema validity | Exchange | schema-valid records |
| Environmental accountant | Record energy and compute per step with the method used | all | `environmental_accounting` |

```
 claim ─▶ Scoper ─▶ Observer ─▶ Verifier A ┐
                                Verifier B ┼─▶ Contradiction/gap finder ─▶ Dissent keeper
                                (…as tier requires) ┘                          │
                                                                     Provenance clerk ─▶ finding + provenance
                                                                                           │ (Exchange)
                                                       Truth Beacon hand-off (§4) ◀───────┘   MOS (§5)
```

### 3.3 Rules the design must obey

1. **Proportional.** Higher tiers are not applied to every claim. Cost and consent are weighed first (charter 5, 7).
2. **No forced consensus.** A disagreement among checkers is `contested` with `minority_views` kept. A swarm may not average it out (handoff mandate item 5).
3. **No claim becomes true by being repeated.** Repetition, agreement among models, and hashing are not proof. This mirrors Truth Beacon's own disclaimer.
4. **Challenge rights.** Any role, and any person, may challenge another role, the lead agent, or the founder. Challenges are recorded in the decision log.
5. **No diagnosis of people.** A claim about a person's health, character, or worth is out of scope for automated verdicts.
6. **Bounded, non-recursive Spawn only.** Recursive child swarms stay parked in [FUTURE.md](../FUTURE.md) and are impossible in the build (depth 1, at most 2 children, fixed allow-list of child kinds, model output cannot spawn). Children inherit every charter rule including no Seer paywalls. Pending owner approval (ADR-P2-0004).
7. **Human data needs consent.** A claim the participant types is not sent to any checker unless consent covers `verify`.
8. **License limits.** The cross-checker is now Mistral Large 3 2512 (Apache-2.0 weights, ADR-0018), so the earlier research-license limit no longer applies to the current config. Hosted-API terms were not reviewed. The swarm still refuses commercial use of any model whose license says research or non-commercial, and a model change must re-check this.
9. **Honest limits.** Every swarm output must state its tier, which model families took part (or that none did), and what was not checked.

### 3.4 Build status (2026-12-06)

Built as `phase2/swarm/` under the owner's "progressive movement" directive. The Week 13 Phase One result is an **evaluation checkpoint**, not a start gate. The candidate roles above were reduced to a minimal code-only set: `scoper`, `retriever`, `verifier`, `cross_checker` (different family), `contradiction_finder`, `gap_reporter`, plus the spawn-only `second_opinion_verifier`. Observer, dissent keeper, provenance clerk, and environmental accountant were merged into intake, `gap_reporter`, and the orchestrator because they decide nothing. See [swarm/README.md](swarm/README.md) and [ADR-P2-0004](adr/ADR-P2-0004-integrity-swarm-first-build.md). Every model call is a mock stand-in. Rules 1 to 9 are enforced by code and tests, including: tiers can be lowered but never raised, a disagreement is `contested` with all views kept, requests about people are refused, and no output is ever mapped to a Truth Beacon label.

### 3.5 In the prototype

Each example finding page has a collapsed **Investigate this claim (example / mock)** section that shows a stored mock run from [examples/swarm-mock-runs.json](examples/swarm-mock-runs.json). It runs nothing. Whatever a visitor types never reaches the swarm. The server stays read-only. The output is labeled MOCK throughout.

### 3.6 Not decided

Whether the swarm needs more than Phase One's trio; which real models and access it will use (owner-pending with Phase One's model-access question; no spending); the Week 13 pass or fail criteria for the swarm (an evaluation checkpoint); and approval of the narrow Spawn implementation (ADR-P2-0004).

## 4. Truth Beacon interconnect: field mapping (proposed, unapproved; maintainer answers incorporated)

### 4.1 Facts about Truth Beacon used here

From `/workspace/monstrum-truth-beacon/README.md` (read only, not verified against a running copy):

- Ledger fields on new records: `id`, `text`, `status`, `hash`, `hashAlgorithm`, `rounds`, `tags`, `createdAt`, `updatedAt`, `sources`, `notes`, `broadcasts`, `lastBroadcastAt`, `demo`, and review `history`.
- `status` is `unresolved`, `probable`, or `certain`. New claims start `UNRESOLVED`, round 0. Two local rounds can promote to `PROBABLE`, four to `CERTAIN`. **`CERTAIN` is a local label only, never independent verification.**
- `hash` is SHA-256 of the exact trimmed submitted text (up to 2,000 characters). A match means the text is unchanged, not true.
- Published feeds carry non-demo `CERTAIN` claims and a `_truthbeacon` block (status, SHA-256, rounds, http(s) sources).
- A prefill link exists (`?text=<claim>&url=<source>`): "Nothing is saved until you press Submit." A recipient of a shared claim can "Save to my ledger as UNRESOLVED"; the sender's label is shown but never adopted.

Truth Beacon is owned and maintained by the TruthBeacon Maintainer agent. This design changes nothing there.

### 4.2 Mapping, Sanctuary → Truth Beacon (revised 2026-12-06 after the TruthBeacon Maintainer's answers)

The answers are filed in [notes/truthbeacon-maintainer-answers-2026-12-06.md](notes/truthbeacon-maintainer-answers-2026-12-06.md) and were checked by the maintainer against `/workspace/artifacts/index.html`. The first draft of this table was wrong on eight points, (a) to (h) in §4.5. The rules below replace it. Truth Beacon has two import behaviours that matter: `#c=` links and feed import recompute the hash and force `UNRESOLVED`, while **JSON import (merge) trusts the file** (it keeps whatever `status`, `rounds`, `hash`, and `updatedAt` it is given). So the Sanctuary side must write a safe file itself.

| Sanctuary field | Truth Beacon field | Rule | Loss or risk |
|---|---|---|---|
| `claim_text` | `text` | Copy exactly, trimmed. **Refuse in Sanctuary, before any hand-off, if over 2,000 characters.** Never truncate. (a) The prefill link truncates silently and JSON import has no cap, so Truth Beacon cannot be relied on to refuse | Long claims cannot travel |
| *(none today)* | `hash`, `hashAlgorithm` | (b) Write the SHA-256 of the exact trimmed UTF-8 text actually stored, with `"SHA-256"`, or omit `hash` and let Truth Beacon compute it. JSON merge does **not** recompute a supplied hash. Also store it in `truthbeacon_interop.hash` | A wrong supplied hash would be kept as-is |
| `verdict.status` | **not mapped to `status`** | (c) Write `status: "unresolved"` and `rounds: 0` explicitly, because JSON merge keeps the file's values. Never use a verdict word as `status` (Truth Beacon's `statusOf` maps `verified` to `certain` and `disputed` to `probable`). The Sanctuary verdict goes in `history` and the `sanctuary` extension key (see below) and is repeated in `notes` for readers | Prevents a Sanctuary verdict from reading as a Truth Beacon label, and the reverse |
| `epistemic_class` | `tags` | Tag `epistemic-empirical` or `epistemic-interpretation`, **lowercase** (JSON import does not normalize). Also in the `sanctuary` extension key | Tags are free-form with no reservation, so `sanctuary-finding` and `epistemic-*` do not clash with anything today |
| *(origin)* | `tags`, `notes`, `history` | Record origin in **all three**, like Truth Beacon's own imports: tag `sanctuary-finding`; a `notes` line; and `history: [{at, type: "imported-sanctuary", finding_id, provenance_id, senderStatus, hashMatched}]`. Always set `type` and an ISO `at`, because merge combines history by `(at, type)` | History entries have no fixed schema. The maintainer suggested these field names |
| tag budget | `tags` | At most 10 tags of 60 characters or fewer (feed and `#c=` keep only that many, and `from-feed` or `received` takes one slot). Sanctuary uses at most 3. Never write `demo`, `from-feed`, or `received` as tags | |
| `contradictions`, `gaps`, `remaining_uncertainty`, `minority_views` | `notes` **and** the `sanctuary` extension key | (d) `notes` must be a **string** (`normalize` calls `String()`, so an object becomes `"[object Object]"`). `notes` can be overwritten (a REVIEW reason replaces the whole field) and is published in RSS `<description>` once a claim is `CERTAIN`. So the same four fields also go in `history` and a `sanctuary` sibling object, which survives JSON export, merge and edits | `#c=`, CSV, JSON Feed, cite and ClaimReview drop unknown keys. After a feed or share link the structure is gone, so say so in the custody step |
| provenance `sources[].identity.uri` | `sources` | (f) JSON import and the form accept any string, but links and feeds filter to http(s). Copy http(s) URIs only, so the claim looks the same on every path. A source without one (for example a corpus id) is listed in the extension key and as a mapping gap | |
| `finding_id`, `provenance_id`, schema versions, finding content hash | `history` and `sanctuary` extension key | **Not only in `notes`.** Notes are a convenience copy | |
| environmental accounting summary | `notes` and extension key | Short line: method and `measured`. Never a bare number without method | |
| `consent` | *(none)* | The hand-off needs the participant's own action (§4.4). Withdrawn or opted-out records are not exported | |
| example or mock data | `demo` | (g) Must be the boolean `true` (demo exclusion tests `demo === true`, not the tag). All Sanctuary example and mock output exports with `demo: true` | |
| `created_at`, `updated_at` | `createdAt`, `updatedAt` | (e) **Omit both on JSON.** Truth Beacon fills them in only when missing or invalid, and merge keeps whichever record has the newer `updatedAt`. Sanctuary's own times go in `history[].at` and the extension key | |
| `id` | `id` | Stable and fresh: derived from the finding id (`sn-` plus 16 hex of SHA-256), so re-exporting the same finding gives the same id. Merge matches by `id` only, never by hash, so a different id for the same text would create a duplicate | |
| *(not set by Sanctuary)* | `broadcasts`, `lastBroadcastAt` | Never written by Sanctuary | Keeps Truth Beacon's ledger its own |

`truthbeacon_interop.mapping_status` stays `unmapped` until the owner approves this table. Nothing in this table has been run against a live Truth Beacon ledger.

### 4.3 Mapping, Truth Beacon → Sanctuary

A Truth Beacon claim can become a `verify.request`: `text` → `claim_text`, `hash` → `truthbeacon_interop.hash`, `sources` → source locators. Its `status` is stored only as `truthbeacon_interop.local_status` and is **never** used as a verdict, evidence, or tier. A fingerprint mismatch is recorded as a mismatch, not resolved by Sanctuary. Merge matches by `id` only, so Sanctuary should key on `id` and also compare `hash` when it reads a ledger.

### 4.4 Hand-off mechanism (revised)

(h) The prefill link cannot carry `notes`, tags, or history: it carries only the text (silently truncated to 2,000 characters) and one http(s) URL, and Submit sets `notes: ""`. So the hand-off has two paths:

1. **A bare claim:** use the `#c=` share link (preferred) or the `?text=&url=` prefill. Truth Beacon rechecks the hash, saves the claim as `UNRESOLVED` with a new id, and writes its own origin history (`received-link`). The participant presses Submit or Save. Refuse in Sanctuary over 2,000 characters first.
2. **The full finding:** a Truth Beacon **JSON file import** made by the participant. The file follows every rule in §4.2. The participant picks it and confirms in Truth Beacon's own import dialog, which keeps a local pre-import backup.

Later, JSON Feed is the way to publish for others to follow, but a feed carries no `notes` and no structure. Consent stays explicit on every path and nothing is pushed into a public feed. The `#c=` encoding is not written here, and the swarm does not generate `#c=` links, because the encoding is Truth Beacon's to define.

**A ledger-side guard would need the owner's approval.** Because JSON merge trusts the file, a guard in Truth Beacon (JSON import forcing `UNRESOLVED` and `rounds` 0, and verifying hashes) would close the gap from the other side. That is a change to Truth Beacon, which the TruthBeacon Maintainer owns. It has **not** been made, and it needs the owner's go-ahead. Until then the safety rests on the file Sanctuary writes (implemented in `phase2/swarm/tb_export.py`, mock and demo only).

### 4.5 Questions for the TruthBeacon Maintainer: answered 2026-12-06

| # | Question | Answer (summary) |
|---|---|---|
| 1 | How should an imported claim record its origin? | In both places: tag plus notes string plus `history` with type `imported-sanctuary` (always `type` and ISO `at`). Do not keep ids only in notes |
| 2 | Are tags free-form; may `sanctuary-finding` and `epistemic-*` be reserved? | Free-form, no reservation mechanism, no clash. Write lowercase. At most 10 tags of 60 characters for feeds and `#c=` |
| 3 | Can the ledger carry a larger structured notes or extension block? | `notes` must be a string. A sibling extension object survives JSON export, merge and edits but is dropped by `#c=`, CSV, JSON Feed, cite and ClaimReview |
| 4 | Is the prefill link the preferred hand-off? | Only for a bare claim. Use `#c=` for a single claim and JSON import for the full finding |

Conflicts the maintainer found in the first draft, all now fixed above: (a) truncation versus "never truncate", (b) hash recomputation holds for feed and `#c=` but not JSON merge, (c) JSON merge keeps `status` and `rounds`, (d) ids and verdict only in notes can be overwritten or published, (e) `createdAt` and `updatedAt` are only set when missing, (f) non-http sources can travel through JSON and the form, (g) `demo` must be the boolean `true`, (h) the prefill cannot carry the notes block.

Still open for the owner: approve the table (which would let `mapping_status` move to `proposed` or `approved`), and decide whether to ask for the ledger-side guard.

## 5. MOS connector alignment

The connector is the machine-facing side (on the MOS side, `SanctuaryConnector` in the MOS starter is currently an in-memory stub with no network and no protocol, per mos-connector.md), defined in [interfaces/mos-connector.md](../interfaces/mos-connector.md) and [schemas/exchange-envelope.schema.json](../schemas/exchange-envelope.schema.json). The prototype is the human-facing side. They must say the same thing about consent, deletion, and uncertainty.

| Prototype behavior | Connector concept | Alignment status |
|---|---|---|
| Consent record with `purposes` | envelope `consent_scope.purposes` (`retain` only if chosen) | **Aligned** (the prototype uses the same vocabulary) |
| "Not now", nothing saved | no envelope sent; default is nothing leaves the device | Aligned |
| Share option shown disabled | MOS: nothing leaves without per-item consent; resonance and council outputs not shared by default | Aligned |
| Question explorer | `verify.request` at `tier: intake`, sent only with `verify` consent | Prototype has no transport and sends nothing |
| Example answer | `verify.result` / `exchange.push` carrying a finding and provenance | Same fields rendered, and none stripped |
| Step back | `disconnect.notice`. Not deletion and not consent withdrawal | **Aligned** (the page says nothing was deleted) |
| Delete everything | `delete.request` then `delete.ack` (`deleted` / `tombstoned` / `not_found`) and `consent.revoke` | Local-only today. Server-side propagation and the tombstone explanation are TBD |
| Environmental accounting shown | envelope `environmental_accounting` always present, `measured` honest | Aligned |
| No payment anywhere | error `seer_paywall_forbidden`; ADR-0013 makes MOS Seer-facing | **Aligned**. A MOS paywall on core features would be refused by this rule |
| Promotions only on Home | promotions must not be in envelopes, findings, or experiment outputs | Aligned |
| No Spawn offered to MOS | `spawn_not_supported` | **Aligned.** The swarm's own bounded child (depth 1, internal only) is not offered through the connector, and `offered_interfaces` must not claim `spawn` |
| Resonance score and council outputs | `speculation_or_interpretation`, never a Verify source, never a rank | The prototype has no equivalent surface. If one is added it must show them as interpretation and never in "What the sources show" |

**Gaps found:** (1) a person who visits and declines has no schema status; (2) intake of a bare question has no valid provenance shape; (3) deletion of data already cited in a published export is not explained to the participant anywhere yet; (4) the connector's handshake needs a concrete `verify_available` rule, and the prototype's answer today is `false`.

## 6. Success-criteria check

| Handoff criterion | Status |
|---|---|
| A person can enter, explore a question voluntarily, and receive structured feedback without being labeled or required to prove worth | **Partly met.** The flow and layout exist with example data. No real investigation happens |
| A claim can be investigated by the Integrity Swarm and returned via Truth Beacon with provenance, contradictions, gaps, remaining uncertainty | **Partly met, in mock form.** The swarm returns a finding with provenance, contradictions, gaps, remaining uncertainty and minority views, validated against the schemas. All checkers are mock stand-ins, so nothing is actually verified. Return via Truth Beacon is a file the participant imports by hand (§4.4), unapproved and never CERTAIN |
| Findings flow between apps without creating new walls | **Not met.** Interfaces and mapping are on paper. The prototype offers a data export as an open format |
| Participants control what they share and when they step back | **Met for the local prototype.** Consent choice, step back, export, and delete all work |

## 7. Out of scope here

A server-side database, accounts, real verification, any live model call, a Truth Beacon or MOS network link, translations, payments, rewards payouts, and publishing. None was started.
