"""Validation rules."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pegasus_wf_tools.models.results import DiagnosticItem
    from pegasus_wf_tools.parsing.resolver import ResolvedInput
    from pegasus_wf_tools.models.dag import DAG
    from pegasus_wf_tools.models.trust import TrustProfile


class ValidationRule(ABC):
    """Abstract base class for validation rules."""

    name: str = "unnamed"
    description: str = ""

    @abstractmethod
    def check(
        self,
        resolved: ResolvedInput,
        dag: DAG | None = None,
        trust_profile: TrustProfile | None = None,
    ) -> list[DiagnosticItem]:
        """Run this validation rule and return diagnostics."""
        ...
