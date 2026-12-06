#!/usr/bin/env bash
# Build the Zenodo upload package for the pre-registration. Uploads NOTHING. Needs: .venv with `markdown`, libreoffice (optional, for the PDF).
# Usage: scripts/build_zenodo_package.sh [OUT_DIR]   (default /workspace/sanctuary-network-archives/zenodo)
set -euo pipefail
cd "$(dirname "$0")/.."
OUT="${1:-/workspace/sanctuary-network-archives/zenodo}"
COMMIT="$(git rev-parse HEAD)"
mkdir -p "$OUT"
cp PREREGISTRATION.md "$OUT/PREREGISTRATION.md"
.venv/bin/python - "$OUT" "$COMMIT" <<'PY'
import json, sys, re, hashlib, subprocess, pathlib, markdown
out = pathlib.Path(sys.argv[1]); commit = sys.argv[2]
md = (out / "PREREGISTRATION.md").read_text(encoding="utf-8")
status = "LOCKED" if re.search(r"\*\*Status:\s*LOCKED", md) or "Status: LOCKED" in md else "RELEASE CANDIDATE (not locked)"
html = markdown.markdown(md, extensions=["tables"])
(out / "PREREGISTRATION.html").write_text("<html><head><meta charset='utf-8'><style>body{font-family:serif;font-size:11pt}table{border-collapse:collapse}td,th{border:1px solid #888;padding:3px;font-size:9pt}</style></head><body>" + html + "</body></html>", encoding="utf-8")
meta = {"metadata": {
  "title": "The Sanctuary Network, Phase One pre-registration (RQ1: cross-checked verification pipeline vs single models)" + ("" if status == "LOCKED" else " - release candidate 1.0-rc"),
  "upload_type": "publication",
  "publication_type": "other",
  "description": "<p>Pre-registration for Research Question 1 of The Sanctuary Network: does a cross-checked, source-grounded verification pipeline improve macro-F1 over the best single open-weight model on SciFact (official dev set, 300 claims; 100 build / 200 held-out)? Contains hypotheses, metrics, analysis plan, the confirmed random seed, the split-file hash and the open deviations. Status at deposit: <b>" + status + "</b>. No model output existed when it was written. The authoritative timestamp is the GitHub commit hash listed under related identifiers.</p>",
  "creators": [{"name": "Richard Paul Shover II (writing as Boris Scarz Sanctuary Wolf)", "affiliation": "Independent Researcher, The Sanctuary Network"}],
  "license": "cc-by-4.0",
  "access_right": "open",
  "keywords": ["pre-registration", "fact-checking", "claim verification", "SciFact", "multi-agent", "provenance", "open-weight models", "energy accounting"],
  "language": "eng",
  "version": "1.0-rc" if status != "LOCKED" else "1.0",
  "related_identifiers": [
    {"relation": "isSupplementTo", "identifier": "https://github.com/creatorscarz69/sanctuary-network", "resource_type": "software", "scheme": "url"},
    {"relation": "isIdenticalTo", "identifier": "https://github.com/creatorscarz69/sanctuary-network/blob/" + commit + "/PREREGISTRATION.md", "resource_type": "publication-other", "scheme": "url"}],
  "notes": "Repository commit of this file: " + commit + ". Seed and split hash are inside the document."}}
(out / "zenodo_metadata.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
files = ["PREREGISTRATION.md", "PREREGISTRATION.html", "zenodo_metadata.json"]
print("status:", status, "commit:", commit)
PY
if command -v libreoffice >/dev/null; then
  (cd "$OUT" && libreoffice --headless --convert-to pdf PREREGISTRATION.html >/dev/null 2>&1 || echo "PDF conversion failed; upload the .md instead")
fi
(cd "$OUT" && sha256sum PREREGISTRATION.* zenodo_metadata.json > SHA256SUMS.txt)
echo "package in $OUT"; ls -l "$OUT"
