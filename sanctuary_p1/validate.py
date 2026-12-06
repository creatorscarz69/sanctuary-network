"""JSON Schema 2020-12 validation against the files in schemas/."""
from __future__ import annotations

import json
from functools import lru_cache

from jsonschema import Draft202012Validator, FormatChecker

from .paths import SCHEMAS

SCHEMA_FILES = {
    "provenance": "provenance.schema.json",
    "finding": "finding-record.schema.json",
    "envelope": "exchange-envelope.schema.json",
}


@lru_cache(maxsize=None)
def validator(kind: str) -> Draft202012Validator:
    schema = json.loads((SCHEMAS / SCHEMA_FILES[kind]).read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def errors(kind: str, obj: dict) -> list[str]:
    return [f"{'/'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}" for e in validator(kind).iter_errors(obj)]
