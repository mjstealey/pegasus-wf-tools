"""DOT graph and ASCII DAG generation."""

from __future__ import annotations

from pegasus_wf_tools.models.workflow import Workflow
from pegasus_wf_tools.models.dag import DAG, DAGStats
from pegasus_wf_tools.dag.aggregation import (
    aggregate_by_transformation,
    should_aggregate,
)


def generate_dot(workflow: Workflow, dag: DAG, stats: DAGStats) -> str:
    """Generate a Graphviz DOT representation of the workflow."""
    lines: list[str] = []
    lines.append(f'digraph "{workflow.name}" {{')
    lines.append("  rankdir=TB;")
    lines.append(f'  label="{workflow.name} ({stats.shape})";')
    lines.append("  labelloc=t;")
    lines.append('  node [shape=box, style=filled, fillcolor="#e8e8e8"];')
    lines.append("")

    if should_aggregate(dag):
        lines.extend(_dot_aggregated(dag))
    else:
        lines.extend(_dot_detailed(workflow, dag, stats))

    lines.append("}")
    return "\n".join(lines)


def _dot_detailed(workflow: Workflow, dag: DAG, stats: DAGStats) -> list[str]:
    """Detailed DOT with individual nodes."""
    lines: list[str] = []

    # Group by level using subgraphs for alignment
    for level in range(stats.num_levels):
        node_ids = dag.nodes_at_level(level)
        if not node_ids:
            continue
        lines.append(f"  subgraph level_{level} {{")
        lines.append("    rank=same;")
        for nid in sorted(node_ids):
            node = dag.nodes[nid]
            job = workflow.job_by_id(nid)
            label = f"{nid}\\n{job.name}" if job else nid
            fillcolor = "#a8d5e2" if node.is_root else "#f5d6c8" if node.is_leaf else "#e8e8e8"
            lines.append(f'    "{nid}" [label="{label}", fillcolor="{fillcolor}"];')
        lines.append("  }")
        lines.append("")

    # Edges
    for edge in dag.edges:
        style = "solid" if edge.edge_type == "explicit" else "dashed"
        label = f' [label="{edge.via_file}", style={style}]' if edge.via_file else f" [style={style}]"
        lines.append(f'  "{edge.parent_id}" -> "{edge.child_id}"{label};')

    return lines


def _dot_aggregated(dag: DAG) -> list[str]:
    """Aggregated DOT collapsing parallel nodes."""
    lines: list[str] = []
    agg = aggregate_by_transformation(dag)

    for group in agg.nodes:
        label = f"{group.transformation_key}\\n({group.count} jobs)"
        lines.append(f'  "{group.group_key}" [label="{label}"];')

    for src, dst in agg.edges:
        lines.append(f'  "{src}" -> "{dst}";')

    return lines


def generate_dot_dataflow(workflow: Workflow, dag: DAG, stats: DAGStats) -> str:
    """Generate a DOT graph with files as distinct nodes showing data flow."""
    lines: list[str] = []
    lines.append(f'digraph "{workflow.name}" {{')
    lines.append("  rankdir=TB;")
    lines.append(f'  label="{workflow.name} — data flow ({stats.shape})";')
    lines.append("  labelloc=t;")
    lines.append("")

    # Default node styles
    lines.append("  // Job nodes")
    lines.append('  node [shape=box, style=filled, fillcolor="#e8e8e8", fontname="Helvetica"];')
    for job in workflow.jobs:
        node = dag.nodes.get(job.id)
        fillcolor = "#a8d5e2" if node and node.is_root else "#f5d6c8" if node and node.is_leaf else "#e8e8e8"
        lines.append(f'  "{job.id}" [label="{job.id}\\n{job.name}", fillcolor="{fillcolor}"];')
    lines.append("")

    # Collect all unique files and classify them
    workflow_inputs = workflow.all_inputs - workflow.all_outputs  # files never produced
    workflow_outputs = {f.lfn for j in workflow.jobs for f in j.outputs if f.stage_out}
    intermediate = (workflow.all_inputs | workflow.all_outputs) - workflow_inputs - workflow_outputs

    lines.append("  // File nodes")
    lines.append('  node [shape=ellipse, style=filled, fontname="Helvetica"];')
    for lfn in sorted(workflow_inputs):
        lines.append(f'  "file:{lfn}" [label="{lfn}", fillcolor="#c8e6c9"];')  # green — input
    for lfn in sorted(workflow_outputs):
        lines.append(f'  "file:{lfn}" [label="{lfn}", fillcolor="#fff9c4"];')  # yellow — output
    for lfn in sorted(intermediate):
        lines.append(f'  "file:{lfn}" [label="{lfn}", fillcolor="#e1d5e7"];')  # lavender — intermediate
    lines.append("")

    # Edges: file -> job (inputs) and job -> file (outputs)
    lines.append("  // Data flow edges")
    for job in workflow.jobs:
        for fref in job.inputs:
            lines.append(f'  "file:{fref.lfn}" -> "{job.id}";')
        for fref in job.outputs:
            lines.append(f'  "{job.id}" -> "file:{fref.lfn}";')

    lines.append("}")
    return "\n".join(lines)


def generate_ascii(workflow: Workflow, dag: DAG, stats: DAGStats) -> str:
    """Generate an ASCII representation of the DAG."""
    if stats.num_nodes == 0:
        return "(empty workflow)"

    lines: list[str] = []
    lines.append(f"Workflow: {workflow.name} ({stats.shape})")
    lines.append("")

    for level in range(stats.num_levels):
        node_ids = dag.nodes_at_level(level)
        if not node_ids:
            continue

        # Build node labels
        labels = []
        for nid in sorted(node_ids):
            job = workflow.job_by_id(nid)
            name = job.name if job else nid
            labels.append(f"[{nid}: {name}]")

        # Join with spaces
        node_line = "  ".join(labels)
        indent = "  " * level
        lines.append(f"{indent}{node_line}")

        # Draw connector lines to next level
        if level < stats.num_levels - 1:
            next_ids = dag.nodes_at_level(level + 1)
            if next_ids:
                # Simple vertical connectors
                connectors = []
                for nid in sorted(node_ids):
                    children = dag.children_of(nid)
                    child_at_next = [c for c in children if c in next_ids]
                    if child_at_next:
                        connectors.append("|")
                    else:
                        connectors.append(" ")
                next_indent = "  " * level
                lines.append(f"{next_indent}{'  '.join(connectors)}")

    lines.append("")
    lines.append(f"Nodes: {stats.num_nodes}  Edges: {stats.num_edges}  Depth: {stats.num_levels}")
    return "\n".join(lines)
