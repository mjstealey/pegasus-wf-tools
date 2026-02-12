"""File lineage narrative."""

from __future__ import annotations

from pegasus_wf_tools.models.workflow import Workflow
from pegasus_wf_tools.models.dag import DAG


def generate_lineage(workflow: Workflow, dag: DAG) -> str:
    """Generate a file lineage narrative showing how data flows through jobs."""
    lines: list[str] = []
    lines.append("## File Lineage")
    lines.append("")

    # Build producer/consumer maps
    producers: dict[str, str] = {}  # lfn -> job_id
    consumers: dict[str, list[str]] = {}  # lfn -> [job_ids]

    for job in workflow.jobs:
        for f in job.outputs:
            producers[f.lfn] = job.id
        for f in job.inputs:
            consumers.setdefault(f.lfn, []).append(job.id)

    # All unique files
    all_files = sorted(set(producers.keys()) | set(consumers.keys()))

    if not all_files:
        lines.append("No file references found in this workflow.")
        return "\n".join(lines)

    for lfn in all_files:
        producer = producers.get(lfn)
        consumer_list = consumers.get(lfn, [])

        lines.append(f"### `{lfn}`")
        if producer:
            producer_job = workflow.job_by_id(producer)
            name = producer_job.name if producer_job else producer
            lines.append(f"- **Produced by**: {producer} (`{name}`)")
        else:
            lines.append("- **External input** (not produced by any workflow job)")

        if consumer_list:
            parts = []
            for cid in consumer_list:
                consumer_job = workflow.job_by_id(cid)
                name = consumer_job.name if consumer_job else cid
                parts.append(f"{cid} (`{name}`)")
            lines.append(f"- **Consumed by**: {', '.join(parts)}")
        else:
            # Check if staged out
            if producer:
                stageout_job = workflow.job_by_id(producer)
                if stageout_job:
                    for f in stageout_job.outputs:
                        if f.lfn == lfn and f.stage_out:
                            lines.append("- **Final output** (staged out)")
                            break
                    else:
                        lines.append("- Not consumed by any job")
        lines.append("")

    return "\n".join(lines)
