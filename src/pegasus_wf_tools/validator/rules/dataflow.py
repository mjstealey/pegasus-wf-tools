"""Data flow validation rules."""

from __future__ import annotations

from pegasus_wf_tools.models.dag import DAG
from pegasus_wf_tools.models.results import DiagnosticItem, Severity
from pegasus_wf_tools.models.trust import TrustProfile
from pegasus_wf_tools.parsing.resolver import ResolvedInput
from pegasus_wf_tools.validator.rules import ValidationRule


class DataflowValidationRule(ValidationRule):
    name = "dataflow"
    description = "Check data flow consistency"

    def check(
        self,
        resolved: ResolvedInput,
        dag: DAG | None = None,
        trust_profile: TrustProfile | None = None,
    ) -> list[DiagnosticItem]:
        diagnostics: list[DiagnosticItem] = []
        wf = resolved.workflow

        # Build maps of who produces and who consumes each file
        producers: dict[str, list[str]] = {}  # lfn -> [job_ids]
        consumers: dict[str, list[str]] = {}  # lfn -> [job_ids]

        for job in wf.jobs:
            for f in job.outputs:
                producers.setdefault(f.lfn, []).append(job.id)
            for f in job.inputs:
                consumers.setdefault(f.lfn, []).append(job.id)

        # Check for unresolved inputs (consumed but not produced and no replica)
        produced_lfns = set(producers.keys())
        rc_lfns = resolved.rc.lfns if resolved.rc else set()

        for lfn, consumer_ids in consumers.items():
            if lfn not in produced_lfns and lfn not in rc_lfns:
                for job_id in consumer_ids:
                    diagnostics.append(
                        DiagnosticItem(
                            rule="dataflow.unresolved_input",
                            severity=Severity.WARNING,
                            message=(
                                f"Job '{job_id}' uses input file '{lfn}' "
                                f"which is not produced by any job"
                                + (" and not in the replica catalog" if resolved.rc else "")
                            ),
                            suggestion="Ensure this file is available at runtime",
                        )
                    )

        # Check for dead outputs (produced but never consumed and not staged out)
        for job in wf.jobs:
            for f in job.outputs:
                if f.lfn not in consumers and not f.stage_out:
                    diagnostics.append(
                        DiagnosticItem(
                            rule="dataflow.dead_output",
                            severity=Severity.INFO,
                            message=(
                                f"Job '{job.id}' produces file '{f.lfn}' "
                                f"which is not consumed by any job and not staged out"
                            ),
                        )
                    )

        # Check for duplicate outputs (same file produced by multiple jobs)
        for lfn, producer_ids in producers.items():
            if len(producer_ids) > 1:
                ids_str = ", ".join(producer_ids)
                diagnostics.append(
                    DiagnosticItem(
                        rule="dataflow.duplicate_output",
                        severity=Severity.WARNING,
                        message=(
                            f"File '{lfn}' is produced by multiple jobs: {ids_str}"
                        ),
                        suggestion="Ensure only one job produces each output file",
                    )
                )

        return diagnostics
