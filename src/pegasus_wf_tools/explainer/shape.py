"""Execution shape analysis narrative."""

from __future__ import annotations

from pegasus_wf_tools.models.dag import DAG, DAGStats
from pegasus_wf_tools.models.workflow import Workflow


SHAPE_DESCRIPTIONS = {
    "pipeline": (
        "This is a **pipeline** workflow — a linear chain of jobs where each "
        "job depends on the previous one. Jobs execute sequentially."
    ),
    "diamond": (
        "This is a **diamond** workflow — it starts with a single job that "
        "fans out to parallel jobs, which then converge to a single final job. "
        "The middle level(s) can execute in parallel."
    ),
    "split": (
        "This is a **split** (fan-out) workflow — a single root job produces "
        "data consumed by multiple independent leaf jobs. The leaf jobs can "
        "all execute in parallel."
    ),
    "merge": (
        "This is a **merge** (fan-in) workflow — multiple independent root "
        "jobs produce data that converges into a single final job."
    ),
    "single": (
        "This workflow contains a single job with no dependencies."
    ),
    "complex": (
        "This is a **complex** workflow with a mix of fan-out, fan-in, and "
        "pipeline patterns. See the DAG visualization for the full structure."
    ),
    "empty": "This workflow contains no jobs.",
    "unknown": "The workflow shape could not be determined.",
}


def generate_shape_analysis(workflow: Workflow, dag: DAG, stats: DAGStats) -> str:
    """Generate a narrative about the workflow's execution shape."""
    lines: list[str] = []
    lines.append("## Execution Shape Analysis")
    lines.append("")

    shape = stats.shape
    lines.append(SHAPE_DESCRIPTIONS.get(shape, SHAPE_DESCRIPTIONS["unknown"]))
    lines.append("")

    if stats.num_nodes == 0:
        return "\n".join(lines)

    # Parallelism analysis
    lines.append("### Parallelism")
    lines.append("")
    lines.append(f"- **Max parallelism**: {stats.max_parallelism} jobs at level ", )
    max_level = _find_widest_level(dag, stats)
    lines[-1] += f"{max_level}"
    lines.append(f"- **Total levels**: {stats.num_levels}")
    lines.append(f"- **Critical path length**: {stats.num_levels} steps")
    lines.append("")

    # Level breakdown
    lines.append("### Level Breakdown")
    lines.append("")
    for level in range(stats.num_levels):
        node_ids = dag.nodes_at_level(level)
        names = set()
        for nid in node_ids:
            job = workflow.job_by_id(nid)
            if job:
                names.add(job.name)
        name_str = ", ".join(sorted(names))
        lines.append(f"- Level {level}: {len(node_ids)} job(s) — {name_str}")
    lines.append("")

    return "\n".join(lines)


def _find_widest_level(dag: DAG, stats: DAGStats) -> int:
    """Find the level with the most nodes."""
    best_level = 0
    best_count = 0
    for level in range(stats.num_levels):
        count = len(dag.nodes_at_level(level))
        if count > best_count:
            best_count = count
            best_level = level
    return best_level
