#!/usr/bin/env bash
# Generates the PROPOSED pre-registration master seed (section A of the Phase One
# execution prompt). Refuses to overwrite an existing seed file, so a seed is never
# silently replaced. The seed is NOT owner-confirmed until PREREGISTRATION.md says so.
set -euo pipefail
cd "$(dirname "$0")/.."
OUT=data/PROPOSED_SEED.txt
if [ -e "$OUT" ]; then
  echo "Refusing to overwrite $OUT (a seed already exists). Delete it deliberately and record why in DECISIONS.md if a new seed is truly needed." >&2
  exit 1
fi
SEED=$(openssl rand -hex 32)
SEED_SHA=$(printf '%s' "$SEED" | sha256sum | cut -d' ' -f1)
NOW=$(date -Iseconds)
cat > "$OUT" <<TXT
# STATUS: PROPOSED — NOT OWNER-CONFIRMED. Do not treat as the locked pre-registration seed.
# Generated: $NOW (box clock, America/New_York) with: openssl rand -hex 32
# seed_sha256 is SHA-256 of the 64 hex characters below, as UTF-8, no trailing newline.
seed_hex=$SEED
seed_sha256=$SEED_SHA
TXT
echo "Wrote $OUT"; cat "$OUT"
