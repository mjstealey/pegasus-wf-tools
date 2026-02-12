"""Bundled Pegasus v5.0 JSON Schema files."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

_SCHEMA_DIR = Path(__file__).parent

SCHEMA_FILES = {
    "wf": "wf-5.0.yml",
    "tc": "tc-5.0.yml",
    "rc": "rc-5.0.yml",
    "sc": "sc-5.0.yml",
    "common": "common.yml",
}


def load_schema(name: str) -> dict[str, Any]:
    """Load a single schema by short name (wf, tc, rc, sc, common)."""
    filename = SCHEMA_FILES.get(name)
    if filename is None:
        raise ValueError(f"Unknown schema: {name!r}. Valid: {list(SCHEMA_FILES)}")
    path = _SCHEMA_DIR / filename
    with open(path) as f:
        return yaml.safe_load(f)


def load_all_schemas() -> dict[str, dict[str, Any]]:
    """Load all bundled schemas. Returns dict keyed by short name."""
    return {name: load_schema(name) for name in SCHEMA_FILES}


def schema_path(name: str) -> Path:
    """Return the filesystem path to a bundled schema file."""
    filename = SCHEMA_FILES.get(name)
    if filename is None:
        raise ValueError(f"Unknown schema: {name!r}. Valid: {list(SCHEMA_FILES)}")
    return _SCHEMA_DIR / filename
