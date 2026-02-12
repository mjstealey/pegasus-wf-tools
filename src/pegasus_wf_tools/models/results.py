"""Result models for validation and explanation."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Severity(Enum):
    """Severity level for a diagnostic item."""

    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass
class DiagnosticItem:
    """A single validation diagnostic."""

    rule: str
    severity: Severity
    message: str
    file: str | None = None  # which catalog file
    path: str | None = None  # JSON path within the file
    suggestion: str | None = None

    @property
    def is_error(self) -> bool:
        return self.severity == Severity.ERROR

    @property
    def is_warning(self) -> bool:
        return self.severity == Severity.WARNING


@dataclass
class ValidationResult:
    """Result of validating a workflow."""

    valid: bool = True
    diagnostics: list[DiagnosticItem] = field(default_factory=list)
    workflow_name: str = ""
    files_checked: list[str] = field(default_factory=list)

    @property
    def errors(self) -> list[DiagnosticItem]:
        return [d for d in self.diagnostics if d.is_error]

    @property
    def warnings(self) -> list[DiagnosticItem]:
        return [d for d in self.diagnostics if d.is_warning]

    @property
    def info(self) -> list[DiagnosticItem]:
        return [d for d in self.diagnostics if d.severity == Severity.INFO]

    @property
    def error_count(self) -> int:
        return len(self.errors)

    @property
    def warning_count(self) -> int:
        return len(self.warnings)

    def to_dict(self) -> dict[str, Any]:
        return {
            "valid": self.valid,
            "workflow_name": self.workflow_name,
            "files_checked": self.files_checked,
            "summary": {
                "errors": self.error_count,
                "warnings": self.warning_count,
                "info": len(self.info),
            },
            "diagnostics": [
                {
                    "rule": d.rule,
                    "severity": d.severity.value,
                    "message": d.message,
                    "file": d.file,
                    "path": d.path,
                    "suggestion": d.suggestion,
                }
                for d in self.diagnostics
            ],
        }


@dataclass
class ExplanationResult:
    """Result of explaining a workflow."""

    workflow_name: str = ""
    narrative: str = ""
    dot_graph: str = ""
    dot_dataflow: str = ""
    ascii_dag: str = ""
    shape_analysis: str = ""
    file_lineage: str = ""
    provenance_report: str = ""
    stats: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "workflow_name": self.workflow_name,
            "narrative": self.narrative,
            "dot_graph": self.dot_graph,
            "dot_dataflow": self.dot_dataflow,
            "ascii_dag": self.ascii_dag,
            "shape_analysis": self.shape_analysis,
            "file_lineage": self.file_lineage,
            "provenance_report": self.provenance_report,
            "stats": self.stats,
        }
