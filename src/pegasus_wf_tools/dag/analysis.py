"""DAG analysis: cycles, critical path, levels, shape classification."""

from __future__ import annotations

from pegasus_wf_tools.models.dag import DAG, DAGStats


def analyze_dag(dag: DAG) -> DAGStats:
    """Compute full statistics for a DAG."""
    stats = DAGStats()
    stats.num_nodes = len(dag.nodes)
    stats.num_edges = len(dag.edges)
    stats.num_roots = len(dag.roots())
    stats.num_leaves = len(dag.leaves())

    if stats.num_nodes == 0:
        dag.stats = stats
        return stats

    # Max depth / levels
    stats.max_depth = max(n.level for n in dag.nodes.values())
    stats.num_levels = stats.max_depth + 1

    # Max parallelism: max nodes at any single level
    level_counts: dict[int, int] = {}
    for node in dag.nodes.values():
        level_counts[node.level] = level_counts.get(node.level, 0) + 1
    stats.max_parallelism = max(level_counts.values()) if level_counts else 0

    # Cycle detection
    stats.has_cycles = detect_cycles(dag)

    # Shape classification
    stats.shape = classify_shape(dag, stats)

    dag.stats = stats
    return stats


def detect_cycles(dag: DAG) -> bool:
    """Detect cycles using DFS with coloring."""
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {nid: WHITE for nid in dag.nodes}

    def dfs(node_id: str) -> bool:
        color[node_id] = GRAY
        for child_id in dag.adjacency.get(node_id, []):
            if color[child_id] == GRAY:
                return True  # back edge = cycle
            if color[child_id] == WHITE and dfs(child_id):
                return True
        color[node_id] = BLACK
        return False

    for node_id in dag.nodes:
        if color[node_id] == WHITE:
            if dfs(node_id):
                return True
    return False


def find_cycles(dag: DAG) -> list[list[str]]:
    """Find all cycles in the DAG. Returns list of cycle paths."""
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {nid: WHITE for nid in dag.nodes}
    path: list[str] = []
    cycles: list[list[str]] = []

    def dfs(node_id: str) -> None:
        color[node_id] = GRAY
        path.append(node_id)
        for child_id in dag.adjacency.get(node_id, []):
            if color[child_id] == GRAY:
                # Found a cycle — extract it
                idx = path.index(child_id)
                cycles.append(path[idx:] + [child_id])
            elif color[child_id] == WHITE:
                dfs(child_id)
        path.pop()
        color[node_id] = BLACK

    for node_id in dag.nodes:
        if color[node_id] == WHITE:
            dfs(node_id)
    return cycles


def critical_path(dag: DAG) -> list[str]:
    """Find the critical path (longest path from any root to any leaf).

    Returns list of job IDs in the critical path.
    """
    if not dag.nodes:
        return []

    # Longest path via dynamic programming on topologically sorted nodes
    dist: dict[str, int] = {nid: 0 for nid in dag.nodes}
    pred: dict[str, str | None] = {nid: None for nid in dag.nodes}

    # Process nodes in topological order (by level, then ID for stability)
    sorted_nodes = sorted(dag.nodes.keys(), key=lambda nid: (dag.nodes[nid].level, nid))

    for node_id in sorted_nodes:
        for child_id in dag.adjacency.get(node_id, []):
            if dist[node_id] + 1 > dist[child_id]:
                dist[child_id] = dist[node_id] + 1
                pred[child_id] = node_id

    # Find the leaf with maximum distance
    leaves = dag.leaves()
    if not leaves:
        # All nodes are in cycles or isolated
        return []

    end_node = max(leaves, key=lambda nid: dist[nid])

    # Trace back
    path = []
    current: str | None = end_node
    while current is not None:
        path.append(current)
        current = pred[current]
    path.reverse()
    return path


def classify_shape(dag: DAG, stats: DAGStats | None = None) -> str:
    """Classify the overall shape of the DAG."""
    if stats is None:
        stats = DAGStats(
            num_nodes=len(dag.nodes),
            num_edges=len(dag.edges),
            num_roots=len(dag.roots()),
            num_leaves=len(dag.leaves()),
        )

    n = stats.num_nodes
    if n == 0:
        return "empty"
    if n == 1:
        return "single"

    roots = stats.num_roots
    leaves = stats.num_leaves

    # Pipeline: linear chain (each node has at most 1 child and 1 parent)
    max_out = max(node.out_degree for node in dag.nodes.values())
    max_in = max(node.in_degree for node in dag.nodes.values())

    if max_out <= 1 and max_in <= 1:
        return "pipeline"

    # Diamond: 1 root, fan-out, fan-in, 1 leaf with some intermediate parallelism
    if roots == 1 and leaves == 1 and max_out > 1 and max_in > 1:
        return "diamond"

    # Split (fan-out): 1 root, multiple leaves, fan-out but no fan-in
    if roots == 1 and leaves > 1 and max_out > 1 and max_in <= 1:
        return "split"

    # Merge (fan-in): multiple roots, 1 leaf, fan-in but no fan-out
    if roots > 1 and leaves == 1 and max_in > 1 and max_out <= 1:
        return "merge"

    return "complex"
