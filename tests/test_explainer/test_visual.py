"""Tests for DOT and ASCII DAG generation."""

from pegasus_wf_tools.parsing.resolver import InputResolver
from pegasus_wf_tools.dag.builder import build_dag
from pegasus_wf_tools.dag.analysis import analyze_dag
from pegasus_wf_tools.explainer.visual import generate_dot, generate_ascii


class TestDOT:
    def test_diamond_dot(self, diamond_dir):
        resolved = InputResolver.from_directory(diamond_dir)
        dag = build_dag(resolved.workflow)
        stats = analyze_dag(dag)
        dot = generate_dot(resolved.workflow, dag, stats)
        assert "digraph" in dot
        assert "diamond" in dot
        assert "ID0000001" in dot
        assert "ID0000004" in dot
        assert "->" in dot

    def test_pipeline_dot(self, pipeline_dir):
        resolved = InputResolver.from_directory(pipeline_dir)
        dag = build_dag(resolved.workflow)
        stats = analyze_dag(dag)
        dot = generate_dot(resolved.workflow, dag, stats)
        assert "digraph" in dot
        assert "pipeline" in dot

    def test_dot_ends_with_brace(self, diamond_dir):
        resolved = InputResolver.from_directory(diamond_dir)
        dag = build_dag(resolved.workflow)
        stats = analyze_dag(dag)
        dot = generate_dot(resolved.workflow, dag, stats)
        assert dot.strip().endswith("}")


class TestASCII:
    def test_diamond_ascii(self, diamond_dir):
        resolved = InputResolver.from_directory(diamond_dir)
        dag = build_dag(resolved.workflow)
        stats = analyze_dag(dag)
        ascii_dag = generate_ascii(resolved.workflow, dag, stats)
        assert "diamond" in ascii_dag
        assert "preprocess" in ascii_dag
        assert "analyze" in ascii_dag

    def test_pipeline_ascii(self, pipeline_dir):
        resolved = InputResolver.from_directory(pipeline_dir)
        dag = build_dag(resolved.workflow)
        stats = analyze_dag(dag)
        ascii_dag = generate_ascii(resolved.workflow, dag, stats)
        assert "pipeline" in ascii_dag

    def test_empty_ascii(self):
        from pegasus_wf_tools.models.workflow import Workflow
        from pegasus_wf_tools.models.dag import DAG, DAGStats
        wf = Workflow(name="empty", pegasus_version="5.0")
        dag = DAG()
        stats = DAGStats()
        ascii_dag = generate_ascii(wf, dag, stats)
        assert "empty" in ascii_dag
