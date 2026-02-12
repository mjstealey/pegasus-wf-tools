"""Trust and provenance models (stubbed for v1)."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class TrustLevel(Enum):
    """Trust level for a workflow component."""

    UNKNOWN = "unknown"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class TrustFinding:
    """A single trust-related finding."""

    rule: str
    message: str
    level: TrustLevel = TrustLevel.UNKNOWN
    component: str | None = None  # which part of the workflow


@dataclass
class TrustProfile:
    """A trust profile specifying policies for workflow validation."""

    name: str = "default"
    policies: dict[str, Any] = field(default_factory=dict)
    required_checksums: bool = False
    required_signatures: bool = False
    allowed_sites: list[str] = field(default_factory=list)
    allowed_containers: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> TrustProfile:
        """Create a TrustProfile from a dictionary."""
        return cls(
            name=data.get("name", "default"),
            policies=data.get("policies", {}),
            required_checksums=data.get("required_checksums", False),
            required_signatures=data.get("required_signatures", False),
            allowed_sites=data.get("allowed_sites", []),
            allowed_containers=data.get("allowed_containers", []),
        )

    @classmethod
    def from_yaml(cls, path: str) -> TrustProfile:
        """Load a TrustProfile from a YAML file."""
        import yaml

        with open(path) as f:
            data = yaml.safe_load(f)
        return cls.from_dict(data)


@dataclass
class ProvenanceReport:
    """Provenance report for a workflow (stubbed)."""

    workflow_name: str = ""
    source: str = "unknown"  # manual, api, llm-generated
    findings: list[TrustFinding] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
