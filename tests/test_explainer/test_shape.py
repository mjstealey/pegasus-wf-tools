"""Tests for shape analysis."""

from pegasus_wf_tools.parsing.resolver import InputResolver
from pegasus_wf_tools.dag.builder import build_dag
from pegasus_wf_tools.dag.analysis import analyze_dag
from pegasus_wf_tools.explainer.shape import generate_shape_analysis


class TestShapeAnalysis:
    def test_diamond_shape(self, diamond_dir):
        resolved = InputResolver.from_directory(diamond_dir)
        dag = build_dag(resolved.workflow)
        stats = analyze_dag(dag)
        analysis = generate_shape_analysis(resolved.workflow, dag, stats)
        assert "diamond" in analysis.lower()
        assert "## Execution Shape Analysis" in analysis
        assert "### Parallelism" in analysis
        assert "### Level Breakdown" in analysis

    def test_pipeline_shape(self, pipeline_dir):
        resolved = InputResolver.from_directory(pipeline_dir)
        dag = build_dag(resolved.workflow)
        stats = analyze_dag(dag)
        analysis = generate_shape_analysis(resolved.workflow, dag, stats)
        assert "pipeline" in analysis.lower()

    def test_split_shape(self, split_dir):
        resolved = InputResolver.from_directory(split_dir)
        dag = build_dag(resolved.workflow)
        stats = analyze_dag(dag)
        analysis = generate_shape_analysis(resolved.workflow, dag, stats)
        assert "split" in analysis.lower() or "fan-out" in analysis.lower()

    def test_merge_shape(self, merge_dir):
        resolved = InputResolver.from_directory(merge_dir)
        dag = build_dag(resolved.workflow)
        stats = analyze_dag(dag)
        analysis = generate_shape_analysis(resolved.workflow, dag, stats)
        assert "merge" in analysis.lower() or "fan-in" in analysis.lower()
