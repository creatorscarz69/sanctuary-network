# Sanctuary Network Phase One infrastructure. Status: proposed / pending owner approval.
# Model adapters are MOCK only. Live inference is halted (owner-review-needed).
PY ?= .venv/bin/python
SCIFACT_URL = https://scifact.s3-us-west-2.amazonaws.com/release/latest/data.tar.gz
SCIFACT_SHA256 = 11c621288d41ac144d29b13b0f8503b3820b7d6e8b1f6ff24dff335c196d76be

.PHONY: help setup data seed split verify-split model-access dry-run test lock reproduce archive

help:
	@echo "setup | data | seed | split | verify-split | model-access | dry-run | test | lock | reproduce | archive"

setup:
	uv venv .venv -p 3.13 && uv pip install --python .venv/bin/python -r requirements-lock.txt

data:  ## download the official SciFact release into the gitignored data/external/
	mkdir -p data/external/scifact
	cd data/external/scifact && curl -sSfL -o data.tar.gz $(SCIFACT_URL) \
	  && echo "$(SCIFACT_SHA256)  data.tar.gz" | sha256sum -c - && tar -xzf data.tar.gz \
	  && curl -sSfL -o LICENSE.md https://raw.githubusercontent.com/allenai/scifact/master/LICENSE.md

seed:  ## refuses to overwrite an existing seed
	./scripts/generate_proposed_seed.sh

split:
	$(PY) scripts/make_split.py && sha256sum data/scifact_split.json

verify-split:  ## rebuild twice in fresh processes and compare with the committed file
	$(PY) scripts/make_split.py --check && $(PY) scripts/make_split.py --check

model-access:  ## exits 2 while access is owner-review-needed
	-$(PY) scripts/check_model_access.py

dry-run:
	$(PY) -m sanctuary_p1.dry_run

test:
	$(PY) -m pytest -q

lock:
	$(PY) -m pip freeze > requirements-lock.txt

reproduce: verify-split test dry-run

archive:  ## local archive of HEAD, outside the repo; nothing is uploaded
	mkdir -p ../sanctuary-network-archives
	git archive --format=tar.gz -o ../sanctuary-network-archives/sanctuary-network-$$(git describe --always --dirty).tar.gz HEAD
	sha256sum ../sanctuary-network-archives/*.tar.gz
