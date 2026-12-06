# TruthBeacon Maintainer answers on the Sanctuary to Truth Beacon mapping (2026-12-06)
Checked by the TruthBeacon Maintainer against /workspace/artifacts/index.html; the L-numbers are line references in that file. No changes were made to TruthBeacon.

1. Origin: record it in both tags/notes AND history. Feed import adds tag `from-feed`, a notes string, and history `{at,type:'imported-feed',feed,senderStatus,hashMatched}` (L229-230); `#c=` uses type `received-link` (L369). History entries have no fixed schema, but always set `type` plus an ISO `at`, because merge combines history by (at,type) (L203). Suggested: `type:'imported-sanctuary'` with finding_id, provenance_id, senderStatus and hashMatched. Don't keep ids only in notes.
2. Tags: free-form, with no reservation mechanism. Write them lowercase, since JSON import doesn't normalize. Feed and `#c=` keep at most 10 tags of 60 characters or fewer, and from-feed/received takes one slot. App-used tags: demo, from-feed, received. Demo exclusion uses the boolean `demo===true`.
3. notes must be a string (normalize calls String(), L89). Unknown sibling keys (e.g. a `sanctuary` extension object) survive JSON export, merge and edits, but `#c=`, CSV, JSON Feed, cite and ClaimReview drop them. A REVIEW reason replaces notes (L379). RSS publishes notes once a claim is CERTAIN (L337).
4. Hand-off: prefill (`?text=&url=`) carries only text, truncated to 2000 characters, plus one http(s) URL; Submit sets notes:'' (L373). Use `#c=` for a single bare claim (it rechecks the hash, saves as UNRESOLVED with a new id, and writes origin history). Use TruthBeacon JSON file import for the full finding. Use JSON Feed later for public follow (it strips structure).

Conflicts with §4.2:
(a) Prefill truncates (L187) and JSON import has no cap, so refuse over-length claims in Sanctuary before any hand-off.
(b) Hash recompute holds only for feed and `#c=`; JSON merge keeps the supplied hash. Omit it, or supply the SHA-256 of the exact trimmed text.
(c) JSON merge keeps status and rounds, so write status:'unresolved', rounds:0 yourself. Never use verdict words as status (statusOf maps verified→certain and disputed→probable, L66).
(d) Don't keep verdicts, ids or contradictions only in notes (they can be overwritten or published via RSS). Also put them in history or an extension key.
(e) Omit createdAt/updatedAt on JSON import (merge matches by id; the newer updatedAt wins).
(f) Non-http sources do travel via JSON and the form; only links and feeds filter to http(s).
(g) `demo` must be the boolean true.
(h) §4.4: revise to prefill or `#c=` for the bare claim, and JSON import for the full finding.
Merge matches by id only, not hash, so use stable, fresh ids. A ledger-side guard (e.g. JSON import forcing UNRESOLVED and verifying hashes) would need the owner's go-ahead.
