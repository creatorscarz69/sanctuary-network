# The Sanctuary Network: Cross-Model Source Verification (Phase 1)

**Status:** pre-prototype. No code or results yet. This repository will hold a small, pre-registered experiment and everything needed to reproduce it.

## The question (RQ1)
On a bounded corpus with human-annotated gold labels, does a pipeline in which 2-3 different language models independently check each other's source attributions identify correct sources and flag unsupported or contradicted claims more accurately than the best single model, and at what energy cost per claim?

The hypotheses, metrics and analysis plan are fixed in advance in [`PREREGISTRATION.md`](PREREGISTRATION.md). A negative result will be published.

## What is in scope
- Corpus A: a fixed subset (~300 claims) of a public claim-verification benchmark (SciFact, license to be confirmed before redistribution).
- Corpus B: ~100 historical claims hand-annotated against public-domain primary sources.
- Three conditions: each single model, majority vote, cross-checked pipeline (Retriever, Verifier, Cross-checker from a different model family).
- Every verdict exported as W3C PROV-O provenance; energy logged with CodeCarbon.

## Out of scope for Phase 1
Recursive agent swarms, the living-language layer, biological/bioelectric research, federated nodes and hardware. These are parked in [`FUTURE.md`](FUTURE.md) until a measured result justifies them.

## How to help
- Review the design (a 30-minute read is the most useful thing right now): see the feedback form link below.
- Annotate historical claims (Week 6 onward).
- Try to reproduce results once v0.1 is tagged.
See [`CONTRIBUTING.md`](CONTRIBUTING.md).

Feedback form: [link to be added]
Contact: [email to be added]

## Licenses
Code: Apache-2.0 ([`LICENSE`](LICENSE)). Documentation, annotations and data we create: CC BY 4.0, where upstream licenses allow. Each corpus has its own data card stating its source license.
