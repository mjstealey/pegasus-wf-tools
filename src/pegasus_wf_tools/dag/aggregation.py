"""DAG aggregation for large workflows."""

from __future__ import annotations

from dataclasses import dataclass, field

from pegasus_wf_tools.models.dag import DAG


@dataclass
class AggregatedNode:
    """A meta-node representing a group of similar jobs."""

    group_key: str  # transformation name or level
    count: int = 1
    job_ids: list[str] = field(default_factory=list)
    level: int = 0
    transformation_key: str = ""


@dataclass
class AggregatedDAG:
    """A collapsed DAG for display of large workflows."""

    nodes: list[AggregatedNode] = field(default_factory=list)
    edges: list[tuple[str, str]] = field(default_factory=list)  # group_key -> group_key


AGGREGATION_THRESHOLD = 20


def should_aggregate(dag: DAG) -> bool:
    """Determine if the DAG should be aggregated for display."""
    return len(dag.nodes) > AGGREGATION_THRESHOLD


def aggregate_by_transformation(dag: DAG) -> AggregatedDAG:
    """Group nodes by transformation type."""
    groups: dict[str, AggregatedNode] = {}

    for node_id, node in dag.nodes.items():
        key = node.transformation_key
        if key not in groups:
            groups[key] = AggregatedNode(
                group_key=key,
                transformation_key=key,
                level=node.level,
            )
        groups[key].count += 0 if groups[key].count > 0 and groups[key].job_ids else 0
        groups[key].job_ids.append(node_id)
        groups[key].count = len(groups[key].job_ids)
        # Use min level for the group
        if node.level < groups[key].level:
            groups[key].level = node.level

    # Build edges between groups
    edge_set: set[tuple[str, str]] = set()
    for edge in dag.edges:
        parent_key = dag.nodes[edge.parent_id].transformation_key
        child_key = dag.nodes[edge.child_id].transformation_key
        if parent_key != child_key:
            edge_set.add((parent_key, child_key))

    return AggregatedDAG(
        nodes=list(groups.values()),
        edges=list(edge_set),
    )


def aggregate_by_level(dag: DAG) -> AggregatedDAG:
    """Group nodes by their topological level."""
    groups: dict[int, AggregatedNode] = {}

    for node_id, node in dag.nodes.items():
        level = node.level
        if level not in groups:
            groups[level] = AggregatedNode(
                group_key=f"level-{level}",
                level=level,
            )
        groups[level].job_ids.append(node_id)
        groups[level].count = len(groups[level].job_ids)

    # Build edges between levels
    edge_set: set[tuple[str, str]] = set()
    for edge in dag.edges:
        parent_level = dag.nodes[edge.parent_id].level
        child_level = dag.nodes[edge.child_id].level
        if parent_level != child_level:
            edge_set.add((f"level-{parent_level}", f"level-{child_level}"))

    return AggregatedDAG(
        nodes=list(groups.values()),
        edges=list(edge_set),
    )
