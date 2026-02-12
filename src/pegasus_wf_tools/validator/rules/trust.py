"""Trust policy validation rules (stubbed for v1)."""

from __future__ import annotations

from pegasus_wf_tools.models.dag import DAG
from pegasus_wf_tools.models.results import DiagnosticItem, Severity
from pegasus_wf_tools.models.trust import TrustProfile
from pegasus_wf_tools.parsing.resolver import ResolvedInput
from pegasus_wf_tools.validator.rules import ValidationRule


class TrustValidationRule(ValidationRule):
    name = "trust"
    description = "Trust and provenance policy checks"

    def check(
        self,
        resolved: ResolvedInput,
        dag: DAG | None = None,
        trust_profile: TrustProfile | None = None,
    ) -> list[DiagnosticItem]:
        if trust_profile is None:
            return []

        diagnostics: list[DiagnosticItem] = []

        # Stub: report what would be checked
        diagnostics.append(
            DiagnosticItem(
                rule="trust.profile_loaded",
                severity=Severity.INFO,
                message=f"Trust profile '{trust_profile.name}' loaded",
            )
        )

        if trust_profile.required_checksums:
            diagnostics.append(
                DiagnosticItem(
                    rule="trust.checksums",
                    severity=Severity.INFO,
                    message=(
                        "Checksum verification requested but not yet implemented "
                        "(trust framework v2)"
                    ),
                )
            )

        if trust_profile.required_signatures:
            diagnostics.append(
                DiagnosticItem(
                    rule="trust.signatures",
                    severity=Severity.INFO,
                    message=(
                        "Signature verification requested but not yet implemented "
                        "(trust framework v2)"
                    ),
                )
            )

        if trust_profile.allowed_sites:
            diagnostics.append(
                DiagnosticItem(
                    rule="trust.allowed_sites",
                    severity=Severity.INFO,
                    message=(
                        f"Site allowlist policy: {trust_profile.allowed_sites} "
                        f"(enforcement in trust framework v2)"
                    ),
                )
            )

        if trust_profile.allowed_containers:
            diagnostics.append(
                DiagnosticItem(
                    rule="trust.allowed_containers",
                    severity=Severity.INFO,
                    message=(
                        f"Container allowlist policy: {trust_profile.allowed_containers} "
                        f"(enforcement in trust framework v2)"
                    ),
                )
            )

        return diagnostics
