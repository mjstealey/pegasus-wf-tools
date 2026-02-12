"""DAG (Directed Acyclic Graph) models."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class DAGNode:
    """A node in the workflow DAG."""

    job_id: str
    job_name: str
    transformation_key: str
    depth: int = 0
    level: int = 0  # topological level (longest path from root)
    in_degree: int = 0
    out_degree: int = 0

    @property
    def is_root(self) -> bool:
        return self.in_degree == 0

    @property
    def is_leaf(self) -> bool:
        return self.out_degree == 0


@dataclass
class DAGEdge:
    """An edge in the workflow DAG."""

    parent_id: str
    child_id: str
    edge_type: str = "explicit"  # explicit (from jobDependencies) or dataflow (inferred)
    via_file: str | None = None  # LFN if dataflow edge


@dataclass
class DAGStats:
    """Summary statistics for a DAG."""

    num_nodes: int = 0
    num_edges: int = 0
    num_roots: int = 0
    num_leaves: int = 0
    max_depth: int = 0
    num_levels: int = 0
    max_parallelism: int = 0  # max nodes at any single level
    has_cycles: bool = False
    shape: str = "unknown"  # diamond, pipeline, split, merge, complex, single


@dataclass
class DAG:
    """A directed acyclic graph of workflow jobs."""

    nodes: dict[str, DAGNode] = field(default_factory=dict)
    edges: list[DAGEdge] = field(default_factory=list)
    adjacency: dict[str, list[str]] = field(default_factory=dict)  # parent -> children
    reverse_adjacency: dict[str, list[str]] = field(default_factory=dict)  # child -> parents
    stats: DAGStats = field(default_factory=DAGStats)

    def children_of(self, node_id: str) -> list[str]:
        return self.adjacency.get(node_id, [])

    def parents_of(self, node_id: str) -> list[str]:
        return self.reverse_adjacency.get(node_id, [])

    def roots(self) -> list[str]:
        return [nid for nid, node in self.nodes.items() if node.is_root]

    def leaves(self) -> list[str]:
        return [nid for nid, node in self.nodes.items() if node.is_leaf]

    def nodes_at_level(self, level: int) -> list[str]:
        return [nid for nid, node in self.nodes.items() if node.level == level]
