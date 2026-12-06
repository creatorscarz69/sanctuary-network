"""SHA-256 helpers and canonical JSON (sorted keys, compact separators, UTF-8)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

CANONICAL_JSON = "json: sort_keys, separators=(',', ':'), ensure_ascii=False, utf-8"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def content_hash(text: str, canonicalization: str = "utf-8") -> dict:
    """A content_hash object matching schemas/provenance.schema.json."""
    return {"algorithm": "sha-256", "value": sha256_text(text), "canonicalization": canonicalization}
