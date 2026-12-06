# Monstrum Integrity Swarm: first local build (mock only)

**Status:** proposed / pending owner approval ([ADR-P2-0004](../adr/ADR-P2-0004-integrity-swarm-first-build.md)). Apache-2.0, like the rest of the repo.

> **Every model call here goes through a MOCK adapter.** Mock verdicts are chosen by hashing the prompt. They carry no information about any claim and are not results, evidence, or scores. **Live model access refuses to run** until the owner decides model access (`OwnerReviewNeeded`). Mistral-Large-Instruct-2411 is research-license only, so no commercial use of any run that uses it.

## What it does

`Orchestrator.run(verify_request)` takes a `verify.request` envelope (a claim plus the sources the requester supplies) and returns a `verify.result` envelope. It carries a schema-valid **finding** (verdict, tier, `contradictions`, `gaps`, `remaining_uncertainty`, `minority_views`, consent, accounting reference), its **provenance** (sources with SHA-256, one custody step per role, spawn decisions), a **PROV-O** Turtle export, and a **`swarm_report`** that keeps measured facts (`empirical`) apart from checker readings (`interpretive`). Or it returns a `verify.refusal` with a schema error code. That is handoff success criterion 2, in mock form. Nothing is transmitted anywhere.

## Roles (all code, not chat agents)

| Role | Kind | Job |
|---|---|---|
| `scoper` | code | Chooses a proportional tier. May lower it (budget). Never raises it. Records why |
| `retriever` | model stand-in | Orders the **supplied** sources. No retrieval from outside |
| `verifier` | model stand-in | Compares claim and sources, cites source ids and sentence numbers |
| `cross_checker` | model stand-in, **different family** | Audits the verifier's answer and citations independently |
| `contradiction_finder` | code | Rule-based: checker disagreement, rejected attribution, invalid citations, verdicts without a valid citation |
| `gap_reporter` | code | What was not checked, remaining uncertainty, every dissenting view kept (never averaged) |
| `second_opinion_verifier` | model stand-in, **spawn-only child (depth 1)** | One extra view on an unused model family when checkers disagree. Can challenge. Cannot spawn. Never changes the verdict |

Roles never overrule each other. The verdict comes from a fixed rule (`roles.verdict_for`) that mirrors Phase One's C1 to C3 policies (a disagreement is `contested`, not forced). The Observer, dissent keeper, provenance clerk, and environmental accountant from ARCHITECTURE §3.2 are merged into intake, `gap_reporter`, and the orchestrator because they decide nothing (see the ADR for the disposition of each).

## Tiers (proportional)

| Tier | Roles run | Model calls |
|---|---|---|
| `intake` | scoper, gap_reporter | 0. Sources are fingerprinted, nothing is verified |
| `single_model` | + verifier, contradiction_finder | 1 |
| `majority_vote` | three verifiers (Phase One C2 models), contradiction_finder | 3. A three-way split is `contested` |
| `cross_checked` | retriever, verifier, cross_checker, contradiction_finder (+ optional child) | 3 (+1) |

Requested `tier` wins. Otherwise declared `stakes` (`low`/`medium`/`high`) choose. Otherwise `single_model`. A `max_model_calls_per_run` budget can lower the tier, and the lowering is reported in `gaps`.

## Spawn limits (`spawn.py`)

Hard ceilings in code (the config can only lower them): **depth 1** (a child cannot spawn), **2 children** per run (default 1), **12 model calls** per run (default 6). A spawn needs a named trigger (`unresolved_disagreement`), a gap statement, and a justification, and is refused when depth, count, or budget say so. Every decision is logged in provenance with its reason. A model reply that asks for more agents is ignored and recorded. Children inherit every charter rule (including no Seer paywalls) and keep a right to challenge their parent.

## Guards

Refuses (and says why, as `verify.refusal`): a claim about a person (`claim_about: person`, or a cautious text screen pairing a person word with a health or worth word) with `diagnostic_use_forbidden`; missing or withdrawn consent; resonance scores, council outputs or journal text as a source; no sources; claims over 2,000 characters (never truncated); unknown tier; commercial use of a tier that needs a research-only model.

## Run it

```bash
cd /workspace/sanctuary-network
.venv/bin/python -m phase2.swarm --example example-finding-002 --tier cross_checked
.venv/bin/python -m phase2.swarm --example example-finding-002 --tier cross_checked --out /tmp/swarm-out --truthbeacon-demo-file
.venv/bin/python -m phase2.swarm --request my-verify-request.json --no-energy
.venv/bin/python -m phase2.swarm --adapter live        # exits 2: owner-review-needed
```

From Python:

```python
from phase2.swarm import Orchestrator, make_verify_request
req = make_verify_request("[EXAMPLE] The harbor lamp is lit at dusk.",
                          [{"source_id": "s-a", "title": "Example A", "text": "EXAMPLE TEXT A. The lamp is lit at dusk."}],
                          tier="cross_checked")
out = Orchestrator().run(req)       # SwarmOutcome: .ok .envelope .finding .provenance .report .turtle
```

`--out DIR` writes `finding.json`, `provenance.json`, `envelope.json`, `report.json`, `prov.ttl` (and with `--truthbeacon-demo-file`, `truthbeacon-import-demo.json`). Energy metering writes CSV under `DIR/energy/`.

## Limits and settings

`swarm_config.yaml`: `limits` (spawn depth and count, model calls, sources, claim length), `deployment.commercial_use` (default false), `owner_decision.live_model_access` (default `undecided`). Models and conditions come from Phase One's `config/models.yaml` and `config/experiment.yaml`, read only.

## Truth Beacon

No swarm output is ever mapped to a Truth Beacon status, and never to CERTAIN. `tb_export.py` builds a **JSON-import file** (an array of one or more claims) that a participant may import into Truth Beacon by hand, following the TruthBeacon Maintainer's rules in [ARCHITECTURE §4.2](../ARCHITECTURE.md): `status: "unresolved"`, `rounds: 0`, lowercase tags, a `history` entry of type `imported-sanctuary` with an ISO `at`, ids in history and a `sanctuary` extension key (and only as a copy in `notes`), no `createdAt` or `updatedAt`, a stable `sn-…` id, a SHA-256 of the exact trimmed text, `demo: true`. It refuses non-demo export, claims over 2,000 characters, and withdrawn consent. `mapping_status` stays `unmapped` until the owner approves. Nothing is written to a ledger or sent. A ledger-side guard in Truth Beacon would need the owner's approval and has not been made.

## What is real and what is not

| Real | Not real |
|---|---|
| Orchestration, tiers, spawn limits, guards, schema validation, PROV-O export, citation checks, source fingerprints, run-level CodeCarbon figure (an estimate of the **Python plumbing**, not of any model) | Any verification. Mock verdicts and every checker "opinion" are placeholders |
| Refusals (people, consent, license, live access) | Retrieval: sources must be supplied; the swarm never browses |
| | Calibrated confidence, per-role energy, any live model |

## Tests

```bash
.venv/bin/python -m unittest phase2.tests.test_swarm -v
NODE_PATH=/tmp/jsd/node_modules node --test phase2/tests/swarm_ui.test.js     # needs jsdom; skipped otherwise
```

Tests use a scripted test double (still `is_mock`) to force disagreement, bad citations, and chatty model output. That double is test code, not a shipped adapter. Regenerate the stored examples with `.venv/bin/python phase2/swarm/build_mock_runs.py`.

## Files

`orchestrator.py` (pipeline, assembly, validation), `roles.py`, `spawn.py`, `guards.py`, `envelope.py`, `prov.py`, `tb_export.py`, `config.py`, `swarm_config.yaml`, `__main__.py` (CLI), `build_mock_runs.py`.
