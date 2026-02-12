"""DAG construction and analysis."""

from pegasus_wf_tools.dag.builder import build_dag
from pegasus_wf_tools.dag.analysis import analyze_dag, classify_shape, critical_path, detect_cycles
from pegasus_wf_tools.dag.aggregation import aggregate_by_transformation, aggregate_by_level

__all__ = [
    "aggregate_by_level",
    "aggregate_by_transformation",
    "analyze_dag",
    "build_dag",
    "classify_shape",
    "critical_path",
    "detect_cycles",
]
