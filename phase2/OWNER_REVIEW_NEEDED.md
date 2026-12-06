# Owner review needed (Phase Two)

**Created:** 2026-12-06 (America/New_York). Items here are blocked or undecided. Nothing below was answered on the owner's behalf. Work continues around each item.

The byline is **resolved** and is not listed as an open item: "Richard Paul Shover II (writing as Boris Scarz Sanctuary Wolf), Independent Researcher, The Sanctuary Network" (owner, 2026-12-06).

## A. Blocking or owner-pending

| # | Item | Why it matters | Worked around by |
|---|---|---|---|
| 1 | **Phase Two start week** (and the justification for running it in parallel). ADR-0014 recorded "in parallel" with the week left blank | Needed for the schedule and for what counts as "week 1" of Phase Two | The prototype and docs proceed without a week. No dates were invented |
| 2 | **Seer reward amounts and mechanics**: amounts, payment method, matrix stages, who judges progress, funding source, legal review | Cannot design or build rewards without them. See [SEER_REWARDS_DESIGN_STUB.md](SEER_REWARDS_DESIGN_STUB.md) §3 | Stub records only owner-defined concepts |
| 3 | **Promotion frequency** ("every now and then" is not a number). PROMOTION_POLICY leaves it unspecified | The prototype shows one dismissible panel on Home and does not rotate it | Home-only static panel |

## B. Decisions for the owner or lead (not blocking the prototype)

| # | Question |
|---|---|
| 4 | **Approve [ADR-P2-0001](adr/ADR-P2-0001-prototype-stack-and-scope.md)** (static web app + stdlib Python server, local-only, example data only). Merge into DECISIONS.md is for the lead, not done here |
| 5 | **Schema question: declined visit.** `consent_status` has no value for "visited and chose not to enter". The prototype stores nothing in that case |
| 6 | **Schema question: question intake.** A bare question has no source, but the provenance schema needs ≥1 source (`minItems: 1`) and a finding needs a provenance record. Options: allow an `intake` provenance with zero sources plus a custody note, or keep local question cards that are not findings. The prototype uses question cards |
| 7 | **Swarm build gate.** The Integrity Swarm is design only. Does the owner want a build to wait for the Phase One measured result (the 90-day plan's Week 13 rule), or start now under the "progressive movement" directive? The design lists candidate roles (not an approved roster) |
| 8 | **Truth Beacon hand-off.** Approve the field mapping in ARCHITECTURE §4 and the proposed first mechanism (prefill link; participant presses Submit). Needs the **TruthBeacon Maintainer** to answer four questions (ARCHITECTURE §4.5). No message was sent to that agent |
| 9 | **Environmental accounting for the prototype itself.** Apply CodeCarbon (Phase One's method) to Phase Two, or keep "not measured"? Currently "not measured" |
| 10 | **Accessibility verification.** The prototype is built toward WCAG 2.2 AA and is not audited. Who tests with a screen reader and with disabled users, and is a manual audit wanted before any public release? |
| 11 | **Feedback channel.** About page names scarzfrmgod@gmail.com as the contact for accessibility problems (the contact already public in the repo, ADR-0009). Confirm, or name a different channel. The feedback platform from the Phase One form is still blank |
| 12 | **Model license boundary for any revenue path.** The Phase One cross-checker (Mistral-Large-Instruct-2411) is research-license only. If any later swarm or Seer-reward function must be commercial, a different model, or a Mistral commercial license, is needed |
| 13 | **Delete vs. published exports.** Local delete is simple. When a server copy exists, how are tombstoned records (already in a published export) explained to participants? (Open in mos-connector.md too) |
| 14 | **Publishing.** Nothing here was pushed, published, or announced. Pushing the Phase Two commits needs the owner's explicit approval in his own words |

## C. Charter conflicts found

None. Items 5 and 6 are schema gaps, not conflicts. The prototype stays inside constraints 1 to 9 as far as its (local, example-only) scope allows. See ARCHITECTURE §1 for the traceability table.
