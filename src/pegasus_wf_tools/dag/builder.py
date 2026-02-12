"""Build DAG from Workflow model."""

from __future__ import annotations

from pegasus_wf_tools.models.workflow import Workflow
from pegasus_wf_tools.models.dag import DAG, DAGEdge, DAGNode


def build_dag(workflow: Workflow) -> DAG:
    """Build a DAG from a workflow's jobs and dependencies.

    Combines explicit dependencies (jobDependencies) with inferred
    data-flow edges (output of one job = input of another).
    """
    dag = DAG()

    # Create nodes for all jobs
    for job in workflow.jobs:
        dag.nodes[job.id] = DAGNode(
            job_id=job.id,
            job_name=job.name,
            transformation_key=job.transformation_key,
        )
        dag.adjacency[job.id] = []
        dag.reverse_adjacency[job.id] = []

    # Add explicit edges from jobDependencies
    explicit_pairs: set[tuple[str, str]] = set()
    for dep in workflow.job_dependencies:
        for child_id in dep.children_ids:
            if dep.parent_id in dag.nodes and child_id in dag.nodes:
                pair = (dep.parent_id, child_id)
                if pair not in explicit_pairs:
                    explicit_pairs.add(pair)
                    dag.edges.append(
                        DAGEdge(parent_id=dep.parent_id, child_id=child_id, edge_type="explicit")
                    )
                    dag.adjacency[dep.parent_id].append(child_id)
                    dag.reverse_adjacency[child_id].append(dep.parent_id)

    # Infer data-flow edges: if job A produces file X and job B consumes file X,
    # add an edge A -> B (if not already present via explicit deps)
    output_map: dict[str, str] = {}  # lfn -> producer job_id
    for job in workflow.jobs:
        for f in job.outputs:
            output_map[f.lfn] = job.id

    for job in workflow.jobs:
        for f in job.inputs:
            producer_id = output_map.get(f.lfn)
            if producer_id and producer_id != job.id:
                pair = (producer_id, job.id)
                if pair not in explicit_pairs:
                    explicit_pairs.add(pair)
                    dag.edges.append(
                        DAGEdge(
                            parent_id=producer_id,
                            child_id=job.id,
                            edge_type="dataflow",
                            via_file=f.lfn,
                        )
                    )
                    dag.adjacency[producer_id].append(job.id)
                    dag.reverse_adjacency[job.id].append(producer_id)

    # Compute degrees
    for node_id, node in dag.nodes.items():
        node.out_degree = len(dag.adjacency[node_id])
        node.in_degree = len(dag.reverse_adjacency[node_id])

    # Compute levels via BFS from roots
    _compute_levels(dag)

    return dag


def _compute_levels(dag: DAG) -> None:
    """Compute topological levels using longest-path from roots."""
    # Initialize all levels to 0
    for node in dag.nodes.values():
        node.level = 0

    # Use Kahn's algorithm approach: process nodes in topological order
    in_degree_count = {nid: node.in_degree for nid, node in dag.nodes.items()}
    queue = [nid for nid, count in in_degree_count.items() if count == 0]

    while queue:
        next_queue = []
        for node_id in queue:
            for child_id in dag.adjacency[node_id]:
                new_level = dag.nodes[node_id].level + 1
                if new_level > dag.nodes[child_id].level:
                    dag.nodes[child_id].level = new_level
                in_degree_count[child_id] -= 1
                if in_degree_count[child_id] == 0:
                    next_queue.append(child_id)
        queue = next_queue

    # Set depth = level for compatibility
    for node in dag.nodes.values():
        node.depth = node.level
