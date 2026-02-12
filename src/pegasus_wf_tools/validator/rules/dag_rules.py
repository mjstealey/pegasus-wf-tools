"""DAG structural validation rules."""

from __future__ import annotations

from pegasus_wf_tools.models.dag import DAG
from pegasus_wf_tools.models.results import DiagnosticItem, Severity
from pegasus_wf_tools.models.trust import TrustProfile
from pegasus_wf_tools.dag.analysis import detect_cycles, find_cycles
from pegasus_wf_tools.parsing.resolver import ResolvedInput
from pegasus_wf_tools.validator.rules import ValidationRule


class DAGValidationRule(ValidationRule):
    name = "dag"
    description = "Check DAG structural properties"

    def check(
        self,
        resolved: ResolvedInput,
        dag: DAG | None = None,
        trust_profile: TrustProfile | None = None,
    ) -> list[DiagnosticItem]:
        if dag is None:
            return []

        diagnostics: list[DiagnosticItem] = []

        # Check for cycles
        if detect_cycles(dag):
            cycles = find_cycles(dag)
            for cycle in cycles:
                cycle_str = " -> ".join(cycle)
                diagnostics.append(
                    DiagnosticItem(
                        rule="dag.no_cycles",
                        severity=Severity.ERROR,
                        message=f"Cycle detected: {cycle_str}",
                        suggestion="Remove circular dependencies between jobs",
                    )
                )

        # Check for orphan nodes (jobs referenced in dependencies but not defined)
        wf = resolved.workflow
        defined_ids = wf.job_ids
        for dep in wf.job_dependencies:
            if dep.parent_id not in defined_ids:
                diagnostics.append(
                    DiagnosticItem(
                        rule="dag.no_orphans",
                        severity=Severity.ERROR,
                        message=f"Dependency parent '{dep.parent_id}' is not a defined job",
                    )
                )
            for child_id in dep.children_ids:
                if child_id not in defined_ids:
                    diagnostics.append(
                        DiagnosticItem(
                            rule="dag.no_orphans",
                            severity=Severity.ERROR,
                            message=(
                                f"Dependency child '{child_id}' "
                                f"(parent: '{dep.parent_id}') is not a defined job"
                            ),
                        )
                    )

        # Check for duplicate job IDs
        seen_ids: set[str] = set()
        for job in wf.jobs:
            if job.id in seen_ids:
                diagnostics.append(
                    DiagnosticItem(
                        rule="dag.unique_ids",
                        severity=Severity.ERROR,
                        message=f"Duplicate job ID: '{job.id}'",
                    )
                )
            seen_ids.add(job.id)

        # Check for implicit dependencies (data flow edges not in explicit deps)
        explicit_pairs: set[tuple[str, str]] = set()
        for dep in wf.job_dependencies:
            for child_id in dep.children_ids:
                explicit_pairs.add((dep.parent_id, child_id))

        for edge in dag.edges:
            if edge.edge_type == "dataflow":
                pair = (edge.parent_id, edge.child_id)
                if pair not in explicit_pairs:
                    diagnostics.append(
                        DiagnosticItem(
                            rule="dag.implicit_dependency",
                            severity=Severity.INFO,
                            message=(
                                f"Implicit data-flow dependency: {edge.parent_id} -> "
                                f"{edge.child_id} via file '{edge.via_file}' "
                                f"(not in jobDependencies)"
                            ),
                        )
                    )

        return diagnostics
