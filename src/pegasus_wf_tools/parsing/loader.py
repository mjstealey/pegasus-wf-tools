"""YAML file loading and directory auto-discovery."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

# Standard filenames Pegasus uses
WORKFLOW_FILENAMES = ("workflow.yml", "workflow.yaml")
TC_FILENAMES = ("transformations.yml", "transformations.yaml", "tc.yml", "tc.yaml")
RC_FILENAMES = ("replicas.yml", "replicas.yaml", "rc.yml", "rc.yaml")
SC_FILENAMES = ("sites.yml", "sites.yaml", "sc.yml", "sc.yaml")


def load_yaml(path: str | Path) -> dict[str, Any]:
    """Load a YAML file and return its contents as a dict."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    with open(path) as f:
        data = yaml.safe_load(f)
    if data is None:
        return {}
    if not isinstance(data, dict):
        raise ValueError(f"Expected YAML mapping in {path}, got {type(data).__name__}")
    return data


def _find_file(directory: Path, candidates: tuple[str, ...]) -> Path | None:
    """Find the first matching file in a directory."""
    for name in candidates:
        p = directory / name
        if p.exists():
            return p
    return None


def discover_files(directory: str | Path) -> dict[str, Path | None]:
    """Auto-discover standard Pegasus workflow files in a directory.

    Returns a dict with keys: workflow, tc, rc, sc.
    Values are Path objects or None if not found.
    """
    d = Path(directory)
    if not d.is_dir():
        raise NotADirectoryError(f"Not a directory: {d}")
    return {
        "workflow": _find_file(d, WORKFLOW_FILENAMES),
        "tc": _find_file(d, TC_FILENAMES),
        "rc": _find_file(d, RC_FILENAMES),
        "sc": _find_file(d, SC_FILENAMES),
    }
