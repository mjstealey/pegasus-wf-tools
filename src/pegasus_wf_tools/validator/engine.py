"""Validation engine: rule registry, runner, and diagnostic aggregation."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pegasus_wf_tools.models.results import DiagnosticItem, Severity, ValidationResult
from pegasus_wf_tools.models.trust import TrustProfile
from pegasus_wf_tools.parsing.resolver import InputResolver, ResolvedInput
from pegasus_wf_tools.dag.builder import build_dag
from pegasus_wf_tools.dag.analysis import analyze_dag
from pegasus_wf_tools.validator.rules import ValidationRule
from pegasus_wf_tools.validator.rules.schema import SchemaValidationRule
from pegasus_wf_tools.validator.rules.catalog import CatalogConsistencyRule
from pegasus_wf_tools.validator.rules.dag_rules import DAGValidationRule
from pegasus_wf_tools.validator.rules.dataflow import DataflowValidationRule
from pegasus_wf_tools.validator.rules.trust import TrustValidationRule


class ValidationEngine:
    """Orchestrates validation rules and produces results."""

    def __init__(self) -> None:
        self.rules: list[ValidationRule] = [
            SchemaValidationRule(),
            CatalogConsistencyRule(),
            DAGValidationRule(),
            DataflowValidationRule(),
            TrustValidationRule(),
        ]

    def validate(
        self,
        source: str | Path | dict[str, Any] | Any,
        *,
        tc: str | Path | None = None,
        rc: str | Path | None = None,
        sc: str | Path | None = None,
        trust_profile: str | Path | TrustProfile | None = None,
        verbose: bool = False,
    ) -> ValidationResult:
        """Run all validation rules against the source."""
        resolved = self._resolve_input(source, tc=tc, rc=rc, sc=sc)
        dag = build_dag(resolved.workflow)
        analyze_dag(dag)

        tp = self._load_trust_profile(trust_profile)

        all_diagnostics: list[DiagnosticItem] = []

        # Add warnings from resolver
        for warning in resolved.warnings:
            all_diagnostics.append(
                DiagnosticItem(
                    rule="resolver",
                    severity=Severity.WARNING,
                    message=warning,
                )
            )

        # Run each rule
        for rule in self.rules:
            diagnostics = rule.check(resolved, dag=dag, trust_profile=tp)
            all_diagnostics.extend(diagnostics)

        has_errors = any(d.severity == Severity.ERROR for d in all_diagnostics)

        return ValidationResult(
            valid=not has_errors,
            diagnostics=all_diagnostics,
            workflow_name=resolved.workflow.name,
            files_checked=resolved.files_loaded,
        )

    def _resolve_input(
        self,
        source: str | Path | dict[str, Any] | Any,
        *,
        tc: str | Path | None = None,
        rc: str | Path | None = None,
        sc: str | Path | None = None,
    ) -> ResolvedInput:
        """Resolve the input to a ResolvedInput."""
        if isinstance(source, (str, Path)):
            p = Path(source)
            if p.is_dir():
                return InputResolver.from_directory(p, tc_path=tc, rc_path=rc, sc_path=sc)
            else:
                return InputResolver.from_files(p, tc_path=tc, rc_path=rc, sc_path=sc)
        elif isinstance(source, dict):
            return InputResolver.from_dicts(
                source,
                tc_data=tc if isinstance(tc, dict) else None,
                rc_data=rc if isinstance(rc, dict) else None,
                sc_data=sc if isinstance(sc, dict) else None,
            )
        else:
            return InputResolver.from_api_objects(source, tc_obj=tc, rc_obj=rc, sc_obj=sc)

    def _load_trust_profile(
        self, trust_profile: str | Path | TrustProfile | None
    ) -> TrustProfile | None:
        if trust_profile is None:
            return None
        if isinstance(trust_profile, TrustProfile):
            return trust_profile
        return TrustProfile.from_yaml(str(trust_profile))
