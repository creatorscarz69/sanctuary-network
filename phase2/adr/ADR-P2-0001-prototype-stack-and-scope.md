# ADR-P2-0001: Phase Two prototype stack and scope

- **Date:** 2026-12-06 (America/New_York)
- **Status:** proposed / pending owner approval. To be merged into the root `DECISIONS.md` by the lead (not edited here, to avoid colliding with the Phase One worker).
- **Related:** ADR-0004 (superseded in part by ADR-0014), ADR-0010, 0011, 0012, 0013, 0014; CHARTER constraints 1 to 9.

## Context

ADR-0014 (accepted 2026-12-06) lets Phase Two start in parallel with Phase One. The owner's directive of 2026-12-06 asks for progress on all phases and a small runnable prototype of the Accessible Sanctuary. The box has Python 3.13 and Node 24. FastAPI, Flask, jsonschema, and pytest are not installed. Participant data and consent are central constraints, and no server, database, or transport exists for Sanctuary.

## Decision

1. **Stack.** A static single-page web app (plain HTML, CSS, and JavaScript, no framework, no build step) served by a read-only, standard-library Python server (`http.server`). No runtime dependencies.
2. **Data location.** Participant data (consent record, saved questions, notes, preferences) stays in the browser's `localStorage`, and only if the participant chooses "save on this device". The server holds no participant data, sets no cookies, makes no outside requests, and does not log client addresses.
3. **Scope.** The prototype covers consent and opt-out, a question explorer, structured feedback rendered from invented example findings that validate against the repo schemas, export and delete, an accessibility baseline, and environmental accounting display. It does **not** investigate, call any model, connect to Truth Beacon or MOS, process payments, or implement rewards.
4. **Example data.** All findings shown are invented, labeled **EXAMPLE DATA**, and use `example-` ids. Only reproducible SHA-256 digests are computed.
5. **Promotions.** One labeled, dismissible panel on the Home page only, with the two owner-supplied Gumroad links (ADR-0011). None in findings, consent, explorer, My data, or any step a person must pass through.
6. **Integrity Swarm and Truth Beacon.** Design and field mapping only (`phase2/ARCHITECTURE.md`). Not built.
7. **Tests.** Python `unittest` (schema validation when `jsonschema` is available) and Node's built-in test runner (`node --test`). A jsdom UI smoke test runs only if jsdom is installed. It is not a project dependency.

## Why this stack

- A server-rendered or API-backed app (for example FastAPI) would invite storing participant data on a server before any retention, deletion, or transport design is approved. Local-only storage makes "nothing leaves your device" literally true in this prototype.
- Plain HTML with native controls gives the best accessibility baseline for the least code.
- No dependencies means anyone can run it with the Python already on most machines, which fits charter 8 (open access) and avoids supply-chain exposure.

## Consequences

- Positive: simple to audit, privacy by construction, easy to delete, runs offline.
- Negative: no server-side features, no multi-device continuity, no real verification. A later server-backed version needs its own ADR covering retention, delete propagation (including tombstones), transport and authentication, and a live Verify path.
- `localStorage` is readable by anyone using the same browser profile. The consent page and the stepped-back page say what is stored. A shared-device warning is a candidate improvement.
- The UI test depends on jsdom, which is not installed by default. It is skipped, and the skip is visible in test output.

## Alternatives considered

- **FastAPI + HTML.** Rejected for now (not installed; implies server storage).
- **A framework SPA (React, etc.).** Rejected (build step, dependencies, larger accessibility surface).
- **Flutter web to share code with MOS.** Rejected (heavier, and MOS is a separate project that this work must not edit).

## Open

Approval of this ADR, and the owner questions in `phase2/OWNER_REVIEW_NEEDED.md`.
