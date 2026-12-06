#!/usr/bin/env python3
"""Build data/corpus_b/CANDIDATES_FOR_OWNER_REVIEW.csv from corpus_b_candidates_data.py.

Refuses to write a row whose quote is not found verbatim in the locally fetched source text, or
whose `unclear` absent-terms ARE found. Fetch the sources first (see --fetch). DRAFT, NOT APPROVED.
"""
import csv
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT))
from corpus_b_candidates_data import CLAIMS, DOCS  # noqa: E402
from sanctuary_p1.hashing import sha256_file  # noqa: E402

SRC = ROOT / "data" / "external" / "corpus_b_sources"
OUT = ROOT / "data" / "corpus_b" / "CANDIDATES_FOR_OWNER_REVIEW.csv"
BANNER = ("# DRAFT - NOT APPROVED. Candidate Corpus B claims drafted for owner review. "
          "Labels are the drafter's PROPOSALS; gold_label is blank on purpose (owner and annotators decide). "
          "Nothing here is annotated data. CONTAMINATION CAVEAT: these are famous, widely reproduced American texts that the models have very likely memorised, so Corpus B is NOT a clean low-contamination check (owner reviewing as-is, 2026-12-06). Lines starting with # are comments.")


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s)


def body(n: int) -> str:
    raw = (SRC / f"pg{n}.txt").read_text(encoding="utf-8")
    m = re.search(r"\*\*\* START OF.*?\*\*\*(.*?)\*\*\* END OF", raw, re.S)
    return norm(m.group(1)) if m else norm(raw)


def fetch():
    SRC.mkdir(parents=True, exist_ok=True)
    for n, _ in DOCS.values():
        subprocess.run(["curl", "-sSfL", "-m", "30", "-A", "Mozilla/5.0 sanctuary-network-research", "-o", str(SRC / f"pg{n}.txt"),
                        f"https://www.gutenberg.org/cache/epub/{n}/pg{n}.txt"], check=True)


def main():
    if "--fetch" in sys.argv:
        fetch()
    texts = {k: body(n) for k, (n, _) in DOCS.items()}
    rows, problems = [], []
    for i, (doc, claim, label, quote, absent) in enumerate(CLAIMS, start=1):
        n, title = DOCS[doc]
        f = SRC / f"pg{n}.txt"
        if quote is not None and norm(quote) not in texts[doc]:
            problems.append(f"quote not found: {doc}: {quote}")
        absent_ok = ""
        if absent:
            hits = [t for t in absent if re.search(re.escape(t), texts[doc], re.I)]
            if hits:
                problems.append(f"absent-term present in {doc}: {hits} for claim: {claim}")
            absent_ok = "; ".join(absent)
        rows.append({
            "candidate_id": f"CB-DRAFT-{i:03d}",
            "claim_text": claim,
            "source_id": f"gutenberg:{n}",
            "source_title": title,
            "source_url": f"https://www.gutenberg.org/ebooks/{n}",
            "fetched_text_url": f"https://www.gutenberg.org/cache/epub/{n}/pg{n}.txt",
            "fetched_at": datetime.fromtimestamp(f.stat().st_mtime).astimezone().isoformat(timespec="seconds"),
            "fetched_text_sha256": sha256_file(f),
            "source_excerpt_verbatim": quote or "",
            "excerpt_check": "found verbatim in fetched text (whitespace-normalised)" if quote else "n/a (no excerpt: claim not addressed)",
            "terms_checked_absent": absent_ok,
            "proposed_support_type": label,
            "label_status": "proposed by drafter; not a gold label",
            "gold_label": "",
            "source_rights_note": "Underlying work is public domain (published 1620-1865). Text is the Project Gutenberg transcription; see the Gutenberg licence note in the fetched file.",
            "approval_status": "DRAFT - NOT APPROVED",
        })
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    OUT.parent.mkdir(exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        fh.write(BANNER + "\n")
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    c = Counter(r["proposed_support_type"] for r in rows)
    print(f"wrote {OUT}: {len(rows)} candidates", dict(c))


if __name__ == "__main__":
    main()
