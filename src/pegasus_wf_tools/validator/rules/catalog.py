"""Cross-catalog consistency rules."""

from __future__ import annotations

from pegasus_wf_tools.models.dag import DAG
from pegasus_wf_tools.models.results import DiagnosticItem, Severity
from pegasus_wf_tools.models.trust import TrustProfile
from pegasus_wf_tools.parsing.resolver import ResolvedInput
from pegasus_wf_tools.validator.rules import ValidationRule


class CatalogConsistencyRule(ValidationRule):
    name = "catalog"
    description = "Check cross-catalog consistency"

    def check(
        self,
        resolved: ResolvedInput,
        dag: DAG | None = None,
        trust_profile: TrustProfile | None = None,
    ) -> list[DiagnosticItem]:
        diagnostics: list[DiagnosticItem] = []
        wf = resolved.workflow

        # Check transformations used in jobs are defined in TC
        if resolved.tc is not None:
            for job in wf.jobs:
                key = job.transformation_key
                if resolved.tc.lookup(key) is None:
                    diagnostics.append(
                        DiagnosticItem(
                            rule="catalog.transformation_defined",
                            severity=Severity.WARNING,
                            message=(
                                f"Job '{job.id}' uses transformation '{key}' "
                                f"which is not defined in the transformation catalog"
                            ),
                            suggestion="Add a transformation entry for this executable",
                        )
                    )

            # Check containers referenced by transformations exist
            for tx in resolved.tc.transformations:
                for site in tx.sites:
                    if site.container and site.container not in resolved.tc.container_names:
                        diagnostics.append(
                            DiagnosticItem(
                                rule="catalog.container_defined",
                                severity=Severity.ERROR,
                                message=(
                                    f"Transformation '{tx.key}' at site '{site.name}' "
                                    f"references container '{site.container}' "
                                    f"which is not defined in the transformation catalog"
                                ),
                            )
                        )

        # Check sites referenced in TC are defined in SC
        if resolved.tc is not None and resolved.sc is not None:
            sc_names = resolved.sc.site_names
            for tx in resolved.tc.transformations:
                for site in tx.sites:
                    if site.name not in sc_names:
                        diagnostics.append(
                            DiagnosticItem(
                                rule="catalog.site_defined",
                                severity=Severity.WARNING,
                                message=(
                                    f"Transformation '{tx.key}' references site '{site.name}' "
                                    f"which is not defined in the site catalog"
                                ),
                            )
                        )

        # Check that workflow input files with no producer have replicas
        if resolved.rc is not None:
            rc_lfns = resolved.rc.lfns
            produced = wf.all_outputs
            for lfn in wf.all_inputs:
                if lfn not in produced and lfn not in rc_lfns:
                    diagnostics.append(
                        DiagnosticItem(
                            rule="catalog.replica_for_input",
                            severity=Severity.WARNING,
                            message=(
                                f"Input file '{lfn}' is not produced by any job "
                                f"and has no entry in the replica catalog"
                            ),
                            suggestion="Add a replica entry or ensure another job produces this file",
                        )
                    )

        return diagnostics
