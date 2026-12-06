# Phase Two: Accessible Sanctuary prototype

**Status:** local prototype, proposed / pending owner approval. **It uses invented example data and investigates nothing.** No Integrity Swarm, Truth Beacon link, MOS link, rewards, or accounts exist here.

Authors: Richard Paul Shover II (writing as Boris Scarz Sanctuary Wolf), Independent Researcher, The Sanctuary Network. Code: Apache-2.0 (see the root `LICENSE`).

## Contents

| Path | What |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Design: prototype, Integrity Swarm (first local mock build), Truth Beacon field mapping (maintainer answers incorporated), MOS alignment |
| [prototype/](prototype/) | The runnable app: `server.py` and `static/` (HTML, CSS, JS) |
| [swarm/](swarm/) | **Integrity Swarm, first local build, mock adapters only.** See [swarm/README.md](swarm/README.md) |
| [notes/](notes/) | Filed answers from other agents (TruthBeacon Maintainer) |
| [examples/](examples/) | Invented example findings and provenance, and the page's own accounting file |
| [SEER_REWARDS_DESIGN_STUB.md](SEER_REWARDS_DESIGN_STUB.md) | v0.1 no-cost recognition structure. Amounts, stage names, and paid rewards TBD |
| [OWNER_REVIEW_NEEDED.md](OWNER_REVIEW_NEEDED.md) | Blocked items and owner questions |
| [ACCESSIBILITY_REPORT.md](ACCESSIBILITY_REPORT.md) | Agent-run accessibility audit. Real-user testing is still pending |
| [adr/](adr/) | Proposed ADR for the stack |
| [tests/](tests/) | Python and Node tests |
| [CHANGELOG.md](CHANGELOG.md), [changes.md](changes.md) | Phase Two history |

## Run it

Needs Python 3.8+ (developed on 3.13). No packages to install.

```bash
cd /workspace/sanctuary-network      # or wherever the repo is cloned
python3 phase2/prototype/server.py   # http://127.0.0.1:8765/
python3 phase2/prototype/server.py --port 9000
```

Open the address in a browser. Press Ctrl+C to stop. The server only listens on `127.0.0.1` unless you pass `--host`. It is read-only, sets no cookies, and keeps nothing.

### Try these

1. **Home**: read the page. A labeled, dismissible book promotion is here (and also at the end of later stages, never inside a finding).
2. **Enter the Sanctuary**: the consent page. "Save on this device" and optional acknowledgements are off by default. There is no promo on this page.
3. **Explore a question**: type a question. It is not investigated. After you submit it, a labeled promo may appear under your question, then four **EXAMPLE DATA** answers. If you opted in, a participation acknowledgement can be recorded.
4. **Step back** (top of every page): leaves without deleting anything. A promo may appear at the bottom.
5. **My data**: preview, download, or delete everything; change acknowledgement choices. A promo may appear at the very end, after recognition.
6. **Keyboard only**: Tab through everything. A skip link is first. Focus lands on each page's heading.

## Test

From the repo root:

```bash
python3 -m unittest discover -s phase2/tests -v    # Python tests, runs the Node tests too if node is installed
node --test phase2/tests/core.test.js              # logic tests only
```

Two optional extras make the checks fuller. Neither is needed to run the app.

```bash
python3 -m venv /tmp/venv && /tmp/venv/bin/pip install -r phase2/requirements-dev.txt
/tmp/venv/bin/python -m unittest discover -s phase2/tests -v   # adds JSON Schema validation of the examples
# jsdom UI smoke test: install jsdom somewhere and point NODE_PATH at its node_modules
npm install --prefix /tmp/jsd jsdom && NODE_PATH=/tmp/jsd/node_modules python3 -m unittest discover -s phase2/tests -v
```

Without `jsonschema` and `jsdom` those tests are **skipped**, and the output says so. A skip is not a pass.

## Regenerating example data

```bash
python3 phase2/examples/build_examples.py
```

## What the tests cover

- Examples validate against `schemas/finding-record.schema.json` and `schemas/provenance.schema.json` (needs `jsonschema`), are labeled as example data, carry reproducible SHA-256 values, and contain no invented measurements or confidence.
- Truth Beacon labels (`unresolved`, `probable`, `certain`) are never used as verdicts.
- Server: allowed routes, read-only, path traversal blocked, no cookies, strict Content-Security-Policy.
- Source checks: accessibility baseline in HTML and CSS, color contrast ratios computed from the palette (4.5:1 text, 3:1 focus and borders), no `innerHTML`, no outside URLs, no analytics, no paywall wording, promotions only on Home and only the two Gumroad links.
- Logic (Node): consent record, validation, save, export and delete leaves nothing behind, "Not measured" is never zero, finding view keeps all uncertainty fields, no person-labeling words.
- UI (jsdom, optional): entry needs consent, nothing is stored by default, errors and focus, step back keeps data, delete removes it, finding page sections and no promotion in findings.

## What is not tested or not claimed

Screen-reader behavior, real browsers, mobile devices, a full WCAG audit, readability scores, load, or any real verification. See ARCHITECTURE §2.7.

## Integrity Swarm (first local build, mock only)

**Status:** proposed / pending owner approval ([ADR-P2-0004](adr/ADR-P2-0004-integrity-swarm-first-build.md)). Code: [swarm/](swarm/), documented in [swarm/README.md](swarm/README.md). **Every model call goes through a MOCK adapter. Mock verdicts are hash-chosen placeholders, not results.** Live model access refuses to run until the owner decides model access.

```bash
.venv/bin/python -m phase2.swarm --example example-finding-002 --tier cross_checked --out /tmp/swarm-out --truthbeacon-demo-file
.venv/bin/python -m phase2.swarm --adapter live            # refuses (exit 2): owner-review-needed
.venv/bin/python phase2/swarm/build_mock_runs.py           # regenerates examples/swarm-mock-runs.*
.venv/bin/python -m unittest phase2.tests.test_swarm -v    # swarm tests
NODE_PATH=/tmp/jsd/node_modules node --test phase2/tests/swarm_ui.test.js
```

The `.venv` is the Phase One environment (rdflib, jsonschema, PyYAML, codecarbon). The swarm tests skip, visibly, if those are missing.

In the prototype, each example answer page has an optional **Investigate this claim (example / mock)** section (collapsed by default). It shows a stored mock run from `examples/swarm-mock-runs.json`. It runs nothing, and what a visitor types is never used.

## Rules this prototype keeps

No Seer paywalls (charter 9). No labels, scores, or rankings of people. No data leaves the device. Promotions follow [docs/PROMOTION_POLICY.md](../docs/PROMOTION_POLICY.md). Nothing is published or pushed without the owner's explicit approval.
