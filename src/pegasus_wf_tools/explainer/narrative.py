"""Markdown narrative generation for workflow explanation."""

from __future__ import annotations

from pegasus_wf_tools.models.workflow import Workflow
from pegasus_wf_tools.models.catalog import TransformationCatalog, ReplicaCatalog, SiteCatalog
from pegasus_wf_tools.models.dag import DAG, DAGStats
from pegasus_wf_tools.dag.aggregation import (
    aggregate_by_transformation,
    should_aggregate,
)


def generate_narrative(
    workflow: Workflow,
    dag: DAG,
    stats: DAGStats,
    *,
    tc: TransformationCatalog | None = None,
    rc: ReplicaCatalog | None = None,
    sc: SiteCatalog | None = None,
) -> str:
    """Generate a markdown narrative describing the workflow."""
    lines: list[str] = []

    # Title and overview
    lines.append(f"# Workflow: {workflow.name}")
    lines.append("")
    lines.append(f"**Pegasus Version**: {workflow.pegasus_version}")
    if workflow.version:
        lines.append(f"**Workflow Version**: {workflow.version}")
    lines.append(f"**Shape**: {stats.shape}")
    lines.append(f"**Jobs**: {stats.num_nodes}")
    lines.append(f"**Edges**: {stats.num_edges}")
    lines.append(f"**Depth**: {stats.num_levels} level(s)")
    lines.append(f"**Max Parallelism**: {stats.max_parallelism}")
    lines.append("")

    if should_aggregate(dag):
        lines.extend(_aggregated_narrative(workflow, dag, stats, tc=tc))
    else:
        lines.extend(_detailed_narrative(workflow, dag, stats, tc=tc))

    # Input files
    external_inputs = workflow.all_inputs - workflow.all_outputs
    if external_inputs:
        lines.append("## External Inputs")
        lines.append("")
        for lfn in sorted(external_inputs):
            replica_info = ""
            if rc:
                r = rc.lookup(lfn)
                if r:
                    sites = ", ".join(p.site for p in r.pfns)
                    replica_info = f" (available at: {sites})"
            lines.append(f"- `{lfn}`{replica_info}")
        lines.append("")

    # Final outputs (staged out)
    final_outputs = []
    for job in workflow.jobs:
        for f in job.outputs:
            if f.stage_out:
                final_outputs.append(f.lfn)
    if final_outputs:
        lines.append("## Final Outputs")
        lines.append("")
        for lfn in sorted(set(final_outputs)):
            lines.append(f"- `{lfn}`")
        lines.append("")

    # Sites
    if sc:
        lines.append("## Sites")
        lines.append("")
        for site in sc.sites:
            desc_parts = [f"**{site.name}**"]
            if site.arch:
                desc_parts.append(f"({site.arch})")
            if site.os_type:
                desc_parts.append(f"[{site.os_type}]")
            lines.append(f"- {' '.join(desc_parts)}")
            for d in site.directories:
                lines.append(f"  - {d.dir_type}: `{d.path or '(no path)'}`")
        lines.append("")

    return "\n".join(lines)


def _detailed_narrative(
    workflow: Workflow,
    dag: DAG,
    stats: DAGStats,
    *,
    tc: TransformationCatalog | None = None,
) -> list[str]:
    """Generate a detailed per-job narrative."""
    lines: list[str] = []
    lines.append("## Jobs")
    lines.append("")

    # Process by level
    for level in range(stats.num_levels):
        node_ids = dag.nodes_at_level(level)
        if not node_ids:
            continue
        lines.append(f"### Level {level}")
        lines.append("")

        for nid in sorted(node_ids):
            job = workflow.job_by_id(nid)
            if not job:
                continue

            lines.append(f"**{job.id}**: `{job.name}`")

            # Transformation info
            if tc:
                tx = tc.lookup(job.transformation_key)
                if tx:
                    site_info = ", ".join(
                        f"{s.name} ({s.site_type})" for s in tx.sites
                    )
                    lines.append(f"  - Executable available at: {site_info}")

            # Inputs/outputs
            if job.inputs:
                inputs = ", ".join(f"`{f.lfn}`" for f in job.inputs)
                lines.append(f"  - Reads: {inputs}")
            if job.outputs:
                outputs = ", ".join(f"`{f.lfn}`" for f in job.outputs)
                lines.append(f"  - Writes: {outputs}")

            # Arguments
            if job.arguments:
                args_str = " ".join(str(a) for a in job.arguments)
                lines.append(f"  - Arguments: `{args_str}`")

            lines.append("")

    return lines


def _aggregated_narrative(
    workflow: Workflow,
    dag: DAG,
    stats: DAGStats,
    *,
    tc: TransformationCatalog | None = None,
) -> list[str]:
    """Generate a grouped narrative for large workflows."""
    lines: list[str] = []
    lines.append("## Job Groups (aggregated)")
    lines.append("")

    agg = aggregate_by_transformation(dag)
    for group in sorted(agg.nodes, key=lambda g: g.level):
        lines.append(f"**{group.transformation_key}** ({group.count} job(s), level {group.level}+)")
        if tc:
            tx = tc.lookup(group.transformation_key)
            if tx:
                site_info = ", ".join(f"{s.name}" for s in tx.sites)
                lines.append(f"  - Available at: {site_info}")
        lines.append("")

    return lines
